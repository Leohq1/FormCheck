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
}
