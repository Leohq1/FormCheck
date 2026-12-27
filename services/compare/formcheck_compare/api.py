"""FastAPI app implementing design doc section 5.3.

Endpoints (polling design):

* ``POST /api/upload``                   upload user video, start pose detection
* ``GET  /api/pose/{video_id}``          pose status/result (user or reference)
* ``GET  /api/pose3d/{video_id}``        3D view status/result, made after the pose
* ``POST /api/compare``                  start alignment + diff + RAG + tips
* ``GET  /api/comparison/{id}``          comparison status/result
* ``GET  /api/reference-videos``         list pre-processed references

Four additions. ``GET /api/pose3d/{video_id}`` gives the 3D view (docs/3d-view-plan.md).
``POST /api/practice-session`` builds a practice session from a typed
request (see ``sessions.py``). ``POST /api/ask`` answers a typed question directly and lists its
sources (see ``ask.py``); the question is not logged. ``GET /api/reference-videos/{video_id}/video`` streams the
reference footage, because the doc's API has no other way to deliver it to the
side-by-side player.

Run: ``uvicorn formcheck_compare.api:app --port 8001``
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Annotated, Any

from fastapi import BackgroundTasks, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from formcheck_compare.answers import AnswerWriter, answer_writer_from_env
from formcheck_compare.ask import MAX_QUESTION_CHARS, CoachSearch
from formcheck_compare.meaning import meaning_model
from formcheck_compare.pose import MediaPipeExtractor, PoseExtractor
from formcheck_compare.pose3d import Pose3DMaker, SubprocessPose3DMaker, pose3d_available
from formcheck_compare.retrieval import CoachingRetriever
from formcheck_compare.schemas import (
    AskRequest,
    AskResponse,
    CompareRequest,
    CompareResponse,
    ComparisonResponse,
    Pose3DResponse,
    PoseResponse,
    PracticeRequest,
    PracticeResponse,
    ReferenceList,
    ReferenceVideo,
    UploadResponse,
)
from formcheck_compare.service import Pipeline
from formcheck_compare.sessions import SessionBuilder, SessionPicker, session_picker_from_env
from formcheck_compare.settings import Settings, settings_from_env
from formcheck_compare.store import JsonStore
from formcheck_compare.tips import TipGenerator, tip_generator_from_env

log = logging.getLogger(__name__)

CHUNK_BYTES = 1024 * 1024


LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1", "::1"})


def _on_this_computer(request: Request) -> bool:
    """Whether the request comes from a browser on the machine running the service.

    A tunnel or proxy on this machine also connects locally, so the address the
    browser asked for must be local too, and nothing may have been forwarded.
    """
    return (
        request.client is not None
        and request.client.host in LOCAL_HOSTS
        and request.url.hostname in LOCAL_HOSTS
        and "x-forwarded-for" not in request.headers
        and "forwarded" not in request.headers
    )


def _may_see(record: dict[str, Any], request: Request) -> bool:
    """Private-use references are hidden from every other computer."""
    return not record.get("private_use") or _on_this_computer(request)


def create_app(
    settings: Settings | None = None,
    *,
    extractor: PoseExtractor | None = None,
    tips: TipGenerator | None = None,
    answers: AnswerWriter | None = None,
    picker: SessionPicker | None = None,
    maker: Pose3DMaker | None = None,
) -> FastAPI:
    if settings is None:
        settings = settings_from_env()
        answers = answers or answer_writer_from_env(settings.environ)
        picker = picker or session_picker_from_env(settings.environ)
    store = JsonStore(settings.data_dir, ttl_seconds=settings.ttl_seconds)
    if extractor is None and settings.model_path is not None:
        extractor = MediaPipeExtractor(settings.model_path)
    if maker is None and settings.pose3d_model_dir is not None:
        if pose3d_available(settings.pose3d_model_dir):
            maker = SubprocessPose3DMaker(settings.pose3d_model_dir)
        else:
            log.warning(
                "The 3D view is off: FORMCHECK_3D_MODEL_DIR has no usable model, "
                "or requirements-3d.txt is not installed."
            )
    pipeline = Pipeline(
        store=store,
        extractor=extractor,
        retriever=CoachingRetriever(
            settings.corpus_manifest, settings.private_corpus_manifest
        ),
        tips=tips or tip_generator_from_env(settings.environ),
        maker=maker,
    )

    meaning = meaning_model(settings.meaning_folder) if settings.meaning_folder else None
    coach = CoachSearch(
        settings.corpus_manifest, settings.private_corpus_manifest, answers, meaning
    )
    sessions = SessionBuilder(
        coach, (settings.corpus_manifest, settings.private_corpus_manifest), picker, meaning
    )

    app = FastAPI(title="Badminton Movement Assistant", version="0.1.0")
    app.state.pipeline = pipeline
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.cors_origins),
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )

    @app.post("/api/upload", response_model=UploadResponse)
    def upload(
        background: BackgroundTasks,
        video: Annotated[UploadFile, File()],
        shot_type: Annotated[str, Form()],
    ) -> UploadResponse:
        store.sweep()
        if shot_type not in settings.shot_types:
            raise HTTPException(400, f"Unsupported shot_type; use one of {settings.shot_types}.")
        suffix = Path(video.filename or "").suffix.lower()
        if suffix not in settings.allowed_extensions:
            raise HTTPException(400, "Invalid file type; upload an MP4 or MOV video.")
        if video.content_type and video.content_type not in settings.allowed_content_types:
            raise HTTPException(400, "Invalid file type; upload an MP4 or MOV video.")
        if pipeline.extractor is None:
            raise HTTPException(
                500, "Pose detection is not configured: set MEDIAPIPE_POSE_MODEL_PATH."
            )
        video_id = JsonStore.new_id("vid")
        target = store.upload_path(video_id, suffix)
        size = 0
        try:
            with target.open("wb") as handle:
                while chunk := video.file.read(CHUNK_BYTES):
                    size += len(chunk)
                    if size > settings.max_upload_bytes:
                        raise HTTPException(400, "File too large.")
                    handle.write(chunk)
        except HTTPException:
            target.unlink(missing_ok=True)
            raise
        if size == 0:
            target.unlink(missing_ok=True)
            raise HTTPException(400, "The uploaded file is empty.")
        store.put_video(
            {
                "video_id": video_id,
                "kind": "user",
                "shot_type": shot_type,
                "label": "Your swing",
                "status": "processing",
                "error": None,
            }
        )
        background.add_task(pipeline.process_upload, video_id, target)
        return UploadResponse(video_id=video_id, status="processing")

    @app.get("/api/pose/{video_id}", response_model=PoseResponse)
    def pose(video_id: str, request: Request) -> PoseResponse:
        record = store.get_video(video_id)
        if record is None or not _may_see(record, request):
            raise HTTPException(404, "Unknown video_id.")
        status = record["status"]
        data = store.get_pose(video_id) if status == "done" else None
        return PoseResponse(
            video_id=video_id, status=status, pose_data=data, error=record.get("error")
        )

    @app.get("/api/pose3d/{video_id}", response_model=Pose3DResponse)
    def pose3d(video_id: str) -> Pose3DResponse:
        result = pipeline.pose3d_status(video_id)
        if result is None:
            raise HTTPException(404, "Unknown video_id.")
        return result

    @app.post("/api/compare", response_model=CompareResponse)
    def compare(
        body: CompareRequest, background: BackgroundTasks, request: Request
    ) -> CompareResponse:
        store.sweep()
        user = store.get_video(body.user_video_id)
        reference = store.get_video(body.reference_video_id)
        if user is None or reference is None or not _may_see(reference, request):
            raise HTTPException(404, "Unknown video_id.")
        if reference.get("kind") != "reference":
            raise HTTPException(400, "reference_video_id is not a reference video.")
        if user.get("status") != "done" or reference.get("status") != "done":
            raise HTTPException(400, "Video(s) not yet pose-processed.")
        if user.get("shot_type") != reference.get("shot_type"):
            raise HTTPException(400, "The user and reference videos show different shots.")
        comparison_id = JsonStore.new_id("cmp")
        store.put_comparison(
            {
                "comparison_id": comparison_id,
                "status": "processing",
                "user_video_id": body.user_video_id,
                "reference_video_id": body.reference_video_id,
                "shot_type": user["shot_type"],
            }
        )
        background.add_task(pipeline.run_comparison, comparison_id)
        return CompareResponse(comparison_id=comparison_id, status="processing")

    @app.get("/api/comparison/{comparison_id}", response_model=ComparisonResponse)
    def comparison(comparison_id: str) -> ComparisonResponse:
        record = store.get_comparison(comparison_id)
        if record is None:
            raise HTTPException(404, "Unknown comparison_id.")
        return ComparisonResponse.model_validate(record)

    @app.get("/api/reference-videos", response_model=ReferenceList)
    def references(request: Request) -> ReferenceList:
        return ReferenceList(
            references=[
                ReferenceVideo(
                    video_id=item["video_id"],
                    shot_type=item["shot_type"],
                    label=item["label"],
                    video_url=f"/api/reference-videos/{item['video_id']}/video",
                    private_use=bool(item.get("private_use")),
                )
                for item in store.list_videos("reference")
                if item.get("status") == "done" and _may_see(item, request)
            ]
        )

    @app.get("/api/reference-videos/{video_id}/video")
    def reference_video(video_id: str, request: Request) -> FileResponse:
        record = store.get_video(video_id)
        if record is None or record.get("kind") != "reference" or not record.get("video_file"):
            raise HTTPException(404, "Unknown reference video.")
        if not _may_see(record, request):
            raise HTTPException(404, "Unknown reference video.")
        path = (store.root / record["video_file"]).resolve()
        if store.root.resolve() not in path.parents or not path.is_file():
            raise HTTPException(404, "Unknown reference video.")
        media = "video/quicktime" if path.suffix == ".mov" else "video/mp4"
        return FileResponse(path, media_type=media)

    @app.post("/api/ask", response_model=AskResponse)
    def ask(body: AskRequest) -> AskResponse:
        question = body.question.strip()
        if not question:
            raise HTTPException(400, "Type a question first.")
        if len(question) > MAX_QUESTION_CHARS:
            raise HTTPException(400, f"Keep the question under {MAX_QUESTION_CHARS} characters.")
        answer = coach.ask(question)
        # A copy, because the coach keeps its own answers for repeat questions.
        return answer.model_copy(update={"session": sessions.suggest(question, answer)})

    @app.post("/api/practice-session", response_model=PracticeResponse)
    def practice_session(body: PracticeRequest) -> PracticeResponse:
        text = body.request.strip()
        if not text:
            raise HTTPException(400, "Type what you want to practise first.")
        if len(text) > MAX_QUESTION_CHARS:
            raise HTTPException(400, f"Keep the request under {MAX_QUESTION_CHARS} characters.")
        return sessions.build(body.model_copy(update={"request": text}))

    @app.get("/api/health")
    def health() -> dict[str, object]:
        return {
            "status": "ok",
            "pose_detection": pipeline.extractor is not None,
            "pose_3d": pipeline.maker is not None,
        }

    return app


def __getattr__(name: str) -> object:
    # ``uvicorn formcheck_compare.api:app`` builds the app lazily from the environment.
    if name == "app":
        return create_app()
    raise AttributeError(name)
