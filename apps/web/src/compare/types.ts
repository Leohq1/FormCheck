// Mirrors services/compare/formcheck_compare/schemas.py (design doc section 5.4).

export type ShotType = 'smash' | 'clear'
export type JobStatus = 'processing' | 'done' | 'failed'

export interface Landmark {
  name: string
  x: number | null
  y: number | null
  z: number | null
  visibility: number
}

export interface PoseFrame {
  frame_index: number
  timestamp_ms: number
  landmarks: Landmark[]
}

export interface PoseData {
  video_id: string
  fps: number
  frame_count: number
  width: number
  height: number
  frames: PoseFrame[]
}

export interface FrameMatch {
  user_frame: number
  reference_frame: number
}

export interface KeyMoment {
  name: string
  user_frame: number
  reference_frame: number
}

export interface Difference {
  joint_or_segment: string
  metric: string
  key_moment: string
  user_value: number
  reference_value: number
  delta: number
  semantic_description: string
  fault_id: string
  fault_tags: string[]
  phase: string
  severity: number
}

export interface Check {
  fault_id: string
  label: string
  key_moment: string
  status: 'ok' | 'fault' | 'not_assessed'
  reason: string | null
}

export interface Tip {
  fault: string
  tip_text: string
  source_citations: string[]
  grounded: boolean
}

export interface UploadResponse {
  video_id: string
  status: JobStatus
}

export interface PoseResponse {
  video_id: string
  status: JobStatus
  pose_data: PoseData | null
  error: string | null
}

export interface CompareResponse {
  comparison_id: string
  status: JobStatus
}

export interface ComparisonResponse {
  comparison_id: string
  status: JobStatus
  user_video_id: string
  reference_video_id: string
  shot_type: ShotType
  key_moment: string | null
  key_moments: KeyMoment[]
  frame_mapping: FrameMatch[]
  differences: Difference[]
  checks: Check[]
  tips: Tip[]
  error: string | null
}

export interface AskPassage {
  source_id: string
  title: string
  text: string
  source: string
  evidence_type: string | null
  license: string
  url: string | null
}

export interface AskResponse {
  kind: 'answer' | 'injury' | 'no_answer'
  answer?: string | null
  steps?: string[]
  written_by?: 'prepared' | 'ai' | null
  message: string | null
  urgent: string | null
  note: string | null
  passages: AskPassage[]
  suggestion: string | null
  /** Other prepared questions that came close. */
  related?: string[]
  /** A practice session on the same subject. */
  session?: PracticeSession | null
}

export type SessionPlayers = 'alone' | 'partner' | 'group'
export type SessionLevel = 'beginner' | 'intermediate' | 'experienced'

export interface SessionSource {
  title: string
  source: string
  license: string
  url: string | null
}

export interface SessionPart {
  kind: 'warmup' | 'drill' | 'game' | 'cooldown'
  name: string
  minutes: number
  steps: string[]
  watch: string | null
  /** Fewest people it needs. */
  players: number
  kit: string[]
  sources: SessionSource[]
}

export interface PracticeSession {
  title: string
  summary: string
  minutes: number
  players: SessionPlayers
  level: SessionLevel | null
  note: string | null
  picked_by: 'ai' | 'rules'
  parts: SessionPart[]
}

/** Options left out are read from the request text. */
export interface PracticeRequest {
  request: string
  minutes?: 30 | 60 | 90
  players?: SessionPlayers
  level?: SessionLevel
}

export interface PracticeResponse {
  kind: 'session' | 'injury' | 'none'
  message: string | null
  urgent: string | null
  session: PracticeSession | null
}

export interface ReferenceVideo {
  video_id: string
  shot_type: ShotType
  label: string
  video_url: string
  /** No consent on record: the service only offers it on this computer. */
  private_use?: boolean
}

/** One moment of the 3D figure. */
export interface Pose3DFrame {
  /** Source video frame, numbered as in PoseFrame. */
  frame_index: number
  timestamp_ms: number
  /** [x, y, z] in cm from the hips (x right in the picture, y up, z to the camera), in joint_ids order. */
  joints: [number, number, number][]
}

/** The 3D figure for the part of a clip around the hit. Shown only, never judged. */
export interface Pose3D {
  video_id: string
  racket_side: 'left' | 'right'
  contact_frame: number
  joint_ids: number[]
  /** Trusted moments only; each value is a frame_index in `frames`. */
  key_moments: Record<string, number>
  frames: Pose3DFrame[]
}

export interface Pose3DResponse {
  video_id: string
  status: JobStatus | 'unavailable'
  /** Set only when unavailable. */
  reason: 'off' | 'no_swing' | 'no_pose' | null
  pose_3d: Pose3D | null
  error: string | null
}

export interface HealthResponse {
  /** Missing from services that predate the 3D view. */
  pose_3d?: boolean
}
