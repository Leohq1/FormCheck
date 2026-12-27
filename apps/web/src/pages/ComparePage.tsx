import { useMutation, useQuery } from '@tanstack/react-query'
import { useEffect, useMemo, useRef, useState, type FormEvent } from 'react'
import { AskBox } from '@/ask/AskBox'
import { questionForFault } from '@/ask/questions'
import { CompareApiError, compareApi, pollUntilSettled } from '@/compare/api'
import { KEY_MOMENT_LABELS } from '@/compare/overlay'
import { PoseOverlayVideo } from '@/compare/PoseOverlayVideo'
import { ReferencePicker } from '@/compare/ReferencePicker'
import { Swing3DCard } from '@/compare/Swing3DCard'
import type { Check, ComparisonResponse, PoseData, ReferenceVideo, ShotType } from '@/compare/types'
import { VideoDropzone } from '@/components/VideoDropzone'
import { validateVideoFile } from '@/lib/videoValidation'

const SHOT_LABELS: Record<ShotType, string> = { smash: 'Smash', clear: 'Clear' }
const MODE_LABELS: Record<Mode, string> = {
  compare: 'Compare my swing',
  view3d: 'See my swing in 3D',
}
const CHECK_LABELS: Record<Check['status'], string> = {
  ok: 'Similar',
  fault: 'Needs work',
  not_assessed: 'Not assessed',
}

/** Bring fresh results into view when they first appear. */
function showResults(heading: HTMLElement | null) {
  heading?.scrollIntoView?.({ block: 'center' })
}

/** Compare with a player, or only see the swing in 3D. */
type Mode = 'compare' | 'view3d'

interface Swing {
  videoId: string
  pose: PoseData
}

interface Compared {
  comparison: ComparisonResponse
  reference: ReferenceVideo
  referencePose: PoseData | null
}

interface Outcome {
  mode: Mode
  swing: Swing
  userUrl: string
  compared: Compared | null
  /** Kept beside the swing, so a failed comparison does not cost the player the 3D view. */
  comparisonError: string | null
}

function errorText(error: unknown): string {
  if (error instanceof CompareApiError || error instanceof Error) return error.message
  return 'Something went wrong.'
}

async function readSwing(
  file: File,
  shotType: ShotType,
  setStep: (step: string) => void,
  signal: AbortSignal,
): Promise<Swing> {
  setStep('Uploading your video…')
  const uploaded = await compareApi.upload(file, shotType)
  setStep('Detecting your pose…')
  const pose = await pollUntilSettled(() => compareApi.pose(uploaded.video_id), { signal })
  if (pose.status === 'failed' || !pose.pose_data) {
    throw new Error(pose.error ?? 'Pose detection failed.')
  }
  return { videoId: uploaded.video_id, pose: pose.pose_data }
}

async function compareSwing(
  videoId: string,
  reference: ReferenceVideo,
  signal: AbortSignal,
): Promise<Compared> {
  const started = await compareApi.compare(videoId, reference.video_id)
  const comparison = await pollUntilSettled(
    () => compareApi.comparison(started.comparison_id),
    { signal },
  )
  if (comparison.status === 'failed') {
    throw new Error(comparison.error ?? 'Comparison failed.')
  }
  const referencePose = await compareApi.pose(reference.video_id)
  return { comparison, reference, referencePose: referencePose.pose_data }
}

/**
 * Design doc core flow: upload your swing, compare it with a reference swing,
 * and review both videos side by side (independent scrubbers, skeleton overlays)
 * with coaching tips alongside.
 */
export function ComparePage() {
  const [shotType, setShotType] = useState<ShotType>('smash')
  const [file, setFile] = useState<File | null>(null)
  const [referenceId, setReferenceId] = useState<string>('')
  const [step, setStep] = useState('')
  const [formErrors, setFormErrors] = useState<string[]>([])

  const references = useQuery({
    queryKey: ['compare-references'],
    queryFn: compareApi.referenceVideos,
  })
  const available = useMemo(
    () => (references.data ?? []).filter((item) => item.shot_type === shotType),
    [references.data, shotType],
  )
  const chosenReference =
    available.find((item) => item.video_id === referenceId) ?? available[0] ?? null

  const health = useQuery({ queryKey: ['compare-health'], queryFn: compareApi.health })
  const view3d = health.data?.pose_3d === true
  // Only once we know there is no player, so the main button does not change while loading.
  const only3d = view3d && references.isSuccess && available.length === 0

  // Leaving the page stops whatever the current run is waiting for.
  const running = useRef<AbortController | null>(null)
  useEffect(() => () => running.current?.abort(), [])

  const run = useMutation({
    mutationFn: async (mode: Mode): Promise<Outcome> => {
      if (!file || (mode === 'compare' && !chosenReference)) {
        throw new Error('Choose a video and a reference.')
      }
      const controller = new AbortController()
      running.current = controller
      const { signal } = controller
      const swing = await readSwing(file, shotType, setStep, signal)
      let compared: Compared | null = null
      let comparisonError: string | null = null
      if (mode === 'compare' && chosenReference) {
        setStep('Aligning with the reference and generating tips…')
        try {
          compared = await compareSwing(swing.videoId, chosenReference, signal)
        } catch (error) {
          comparisonError = errorText(error)
        }
      }
      signal.throwIfAborted()
      // Played from the user's own file; the server does not keep its copy.
      const userUrl = URL.createObjectURL(file)
      return { mode, swing, userUrl, compared, comparisonError }
    },
    onSettled: () => setStep(''),
  })

  const start = (mode: Mode) => {
    const errors = [...validateVideoFile(file).errors]
    if (mode === 'compare' && !chosenReference) {
      errors.push(`No ${SHOT_LABELS[shotType].toLowerCase()} reference is available.`)
    }
    setFormErrors(errors)
    if (errors.length === 0) run.mutate(mode)
  }

  const mainMode: Mode = only3d ? 'view3d' : 'compare'
  const handleSubmit = (event: FormEvent) => {
    event.preventDefault()
    start(mainMode)
  }
  const buttonText = (mode: Mode) =>
    run.isPending && run.variables === mode ? 'Working…' : MODE_LABELS[mode]

  const outcome = run.data
  useEffect(() => {
    const url = outcome?.userUrl
    return () => {
      if (url) URL.revokeObjectURL(url)
    }
  }, [outcome?.userUrl])
  const compared = outcome?.compared
  const runError = run.isError ? errorText(run.error) : outcome?.comparisonError

  return (
    <div className="desk-grid">
      <header className="desk-intro">
        <h1>Compare your swing</h1>
        <p>
          {only3d
            ? 'Upload one side-on clip and see your swing as a 3D figure you can turn.'
            : 'Pick a player, then upload one side-on clip. We line the two swings up and point out the biggest differences.'}
        </p>
      </header>

      <form className="desk-grid" onSubmit={handleSubmit} noValidate>
        <section className="desk-card desk-pick" aria-labelledby="reference-heading">
          <div className="desk-pick__head">
            <h2 id="reference-heading">
              {available.length > 1
                ? `Whose ${SHOT_LABELS[shotType].toLowerCase()} do you like more?`
                : 'Your reference'}
            </h2>
            <fieldset disabled={run.isPending}>
              <legend className="sr-only">Shot</legend>
              <div className="desk-segment">
                {(Object.keys(SHOT_LABELS) as ShotType[]).map((value) => (
                  <label key={value}>
                    <input
                      type="radio"
                      name="shot_type"
                      value={value}
                      checked={shotType === value}
                      onChange={() => setShotType(value)}
                    />
                    {SHOT_LABELS[value]}
                  </label>
                ))}
              </div>
            </fieldset>
          </div>
          {references.isLoading ||
          (references.isSuccess && available.length === 0 && health.isLoading) ? (
            <p className="desk-note">Loading references…</p>
          ) : references.isError ? (
            <p role="alert" className="desk-error">
              {errorText(references.error)}
            </p>
          ) : only3d ? (
            <p className="desk-note">
              There’s no {SHOT_LABELS[shotType].toLowerCase()} player to compare with yet. You can
              still see your own swing in 3D.
            </p>
          ) : available.length === 0 ? (
            <p className="desk-note">
              There’s no {SHOT_LABELS[shotType].toLowerCase()} player to compare with yet. The setup
              guide in <code>services/compare/README.md</code> shows how to add the pro clips or your
              own.
            </p>
          ) : (
            <ReferencePicker
              references={available}
              selectedId={chosenReference?.video_id ?? null}
              onSelect={setReferenceId}
              disabled={run.isPending}
            />
          )}
        </section>

        <div className="desk-upload">
          <VideoDropzone
            file={file}
            onFileChange={setFile}
            disabled={run.isPending}
            prompt="Drop your swing clip here"
          />
        </div>

        <div className="desk-card desk-setup">
          {chosenReference ? (
            <p className="desk-versus">
              You <span>vs</span> {chosenReference.label}
            </p>
          ) : null}

          {formErrors.length > 0 ? (
            <ul role="alert" className="desk-error">
              {formErrors.map((message) => (
                <li key={message}>{message}</li>
              ))}
            </ul>
          ) : null}
          {runError ? (
            <p role="alert" className="desk-error">
              {runError}
            </p>
          ) : null}

          <div className="desk-setup__submit">
            <button type="submit" className="desk-button" disabled={run.isPending}>
              {buttonText(mainMode)}
            </button>
            {view3d && !only3d ? (
              <button
                type="button"
                className="desk-button desk-button--quiet"
                disabled={run.isPending}
                onClick={() => start('view3d')}
              >
                {buttonText('view3d')}
              </button>
            ) : null}
            <p aria-live="polite" className="desk-note">
              {step}
            </p>
          </div>
        </div>
      </form>

      {outcome && compared ? (
        <SideBySide compared={compared} userPose={outcome.swing.pose} userUrl={outcome.userUrl} />
      ) : null}
      {outcome && view3d ? (
        <Swing3DCard
          videoId={outcome.swing.videoId}
          pose={outcome.swing.pose}
          videoUrl={outcome.userUrl}
          onlyResult={outcome.mode === 'view3d'}
          mainResult={!compared}
          headingRef={outcome.mode === 'view3d' ? showResults : undefined}
        />
      ) : null}
      {compared ? <CoachingTips comparison={compared.comparison} /> : null}
    </div>
  )
}

function SideBySide({
  compared,
  userPose,
  userUrl,
}: {
  compared: Compared
  userPose: PoseData
  userUrl: string
}) {
  const { comparison, reference, referencePose } = compared
  const { key_moments: moments, checks } = comparison
  return (
    <section className="desk-card desk-watch" aria-labelledby="videos-heading">
      <h2 id="videos-heading" ref={showResults}>
        Side by side
      </h2>
      <p className="desk-note">
        Each video has its own scrubber. The buttons jump to the matched moments.
      </p>
      <div className="desk-videos">
        <PoseOverlayVideo
          label="Your swing"
          src={userUrl}
          pose={userPose}
          moments={moments.map((m) => ({ name: m.name, frame: m.user_frame }))}
          color="#ff9a62"
        />
        <PoseOverlayVideo
          label={reference.label}
          src={compareApi.mediaUrl(reference.video_url)}
          pose={referencePose}
          moments={moments.map((m) => ({ name: m.name, frame: m.reference_frame }))}
          color="#a5e37d"
        />
      </div>
      {checks.length > 0 ? (
        <div className="desk-watch__checks">
          <h2>What we checked</h2>
          <ul className="desk-checks">
            {checks.map((check) => (
              <li key={check.fault_id}>
                <span>
                  {check.label}
                  {check.reason ? <small>{check.reason}</small> : null}
                </span>
                <span className="desk-status" data-status={check.status}>
                  {CHECK_LABELS[check.status]}
                </span>
              </li>
            ))}
          </ul>
        </div>
      ) : null}
    </section>
  )
}

function CoachingTips({ comparison }: { comparison: ComparisonResponse }) {
  const { checks } = comparison
  const missed = checks.filter((check) => check.status === 'not_assessed').length
  return (
    <section className="desk-card desk-advice" aria-labelledby="tips-heading">
      <h2 id="tips-heading">Coaching tips</h2>
      {comparison.tips.length === 0 ? (
        <NoTips total={checks.length} missed={missed} />
      ) : (
        <ol className="desk-tips">
          {comparison.tips.map((tip, index) => {
            const difference = comparison.differences[index]
            return (
              <li key={tip.fault} className="desk-inset">
                <span className="desk-status" data-status="fault">
                  Needs work
                  {difference
                    ? ` · ${KEY_MOMENT_LABELS[difference.key_moment] ?? difference.key_moment}`
                    : ''}
                </span>
                <h3>{tip.fault}</h3>
                <p>{tip.tip_text}</p>
                <p className="desk-note">
                  {tip.source_citations.length > 0
                    ? `Source: ${tip.source_citations.join('; ')}`
                    : 'Measurement only, no source passage.'}
                </p>
                {difference ? (
                  <AskAboutTip
                    question={questionForFault(
                      difference.fault_id,
                      comparison.shot_type,
                    )}
                  />
                ) : null}
              </li>
            )
          })}
        </ol>
      )}
    </section>
  )
}

/** Opens in place: leaving this page would throw away the comparison. */
function AskAboutTip({ question }: { question: string }) {
  const [open, setOpen] = useState(false)
  if (open) return <AskBox initialQuestion={question} autoFocus />
  return (
    <button type="button" className="desk-button desk-button--quiet" onClick={() => setOpen(true)}>
      Ask about this
    </button>
  )
}

/** Never let "we could not see it" read as "it was fine". */
function NoTips({ total, missed }: { total: number; missed: number }) {
  const [title, detail] =
    total > 0 && missed === total
      ? [
          'We couldn’t assess this swing.',
          'Your racket arm wasn’t tracked at the key moments. Try a brighter, sharper clip filmed side-on.',
        ]
      : missed > 0
        ? [
            `No major differences in ${total - missed} of ${total} checks.`,
            'The rest couldn’t be assessed, so this isn’t a clean bill of health. See the list below.',
          ]
        : ['No major differences found.', 'Your swing matched the reference within the checked ranges.']
  return (
    <div className="desk-tips">
      <div className="desk-inset">
        <h3>{title}</h3>
        <p>{detail}</p>
      </div>
    </div>
  )
}
