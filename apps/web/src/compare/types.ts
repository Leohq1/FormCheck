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
  tips: Tip[]
  error: string | null
}

export interface ReferenceVideo {
  video_id: string
  shot_type: ShotType
  label: string
  video_url: string
}
