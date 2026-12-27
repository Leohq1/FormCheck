import type { PoseData, PoseFrame } from '@/compare/types'

export const MIN_VISIBILITY = 0.5

/** Pairs of tracked points joined by a line, by landmark number. */
const POSE_CONNECTIONS: ReadonlyArray<readonly [number, number]> = [
  [0, 1],
  [1, 2],
  [2, 3],
  [3, 7],
  [0, 4],
  [4, 5],
  [5, 6],
  [6, 8],
  [9, 10],
  [11, 12],
  [11, 13],
  [13, 15],
  [15, 17],
  [15, 19],
  [15, 21],
  [17, 19],
  [12, 14],
  [14, 16],
  [16, 18],
  [16, 20],
  [16, 22],
  [18, 20],
  [11, 23],
  [12, 24],
  [23, 24],
  [23, 25],
  [25, 27],
  [27, 29],
  [27, 31],
  [29, 31],
  [24, 26],
  [26, 28],
  [28, 30],
  [28, 32],
  [30, 32],
]

/** Pose frame closest to (at or before) ``timeMs``. Binary search over timestamps. */
export function frameAtTime(pose: PoseData, timeMs: number): PoseFrame | null {
  const frames = pose.frames
  if (frames.length === 0) return null
  let lo = 0
  let hi = frames.length - 1
  if (timeMs <= frames[0].timestamp_ms) return frames[0]
  while (lo < hi) {
    const mid = Math.ceil((lo + hi) / 2)
    if (frames[mid].timestamp_ms <= timeMs) lo = mid
    else hi = mid - 1
  }
  return frames[lo]
}

/** Seconds to seek to for a frame index. */
export function frameTimeSeconds(pose: PoseData, frameIndex: number): number {
  const frame = pose.frames.find((item) => item.frame_index === frameIndex)
  const ms = frame ? frame.timestamp_ms : (frameIndex * 1000) / pose.fps
  // Nudge into the frame so the browser does not show the previous one.
  return ms / 1000 + 0.5 / pose.fps
}

export interface ContainRect {
  offsetX: number
  offsetY: number
  drawWidth: number
  drawHeight: number
}

/** Where a video painted with ``object-fit: contain`` lands inside its box. */
export function objectFitContain(
  boxWidth: number,
  boxHeight: number,
  mediaWidth: number,
  mediaHeight: number,
): ContainRect {
  const mediaRatio = Math.max(mediaWidth, 1) / Math.max(mediaHeight, 1)
  const boxRatio = boxWidth / Math.max(boxHeight, 1)
  if (mediaRatio > boxRatio) {
    const drawHeight = boxWidth / mediaRatio
    return { offsetX: 0, offsetY: (boxHeight - drawHeight) / 2, drawWidth: boxWidth, drawHeight }
  }
  const drawWidth = boxHeight * mediaRatio
  return { offsetX: (boxWidth - drawWidth) / 2, offsetY: 0, drawWidth, drawHeight: boxHeight }
}

export interface Segment {
  x1: number
  y1: number
  x2: number
  y2: number
}

/** Skeleton line segments in box pixels, skipping low-visibility landmarks. */
export function skeletonSegments(frame: PoseFrame, rect: ContainRect): Segment[] {
  const point = (index: number) => {
    const mark = frame.landmarks[index]
    if (!mark || mark.x === null || mark.y === null || mark.visibility < MIN_VISIBILITY) {
      return null
    }
    return {
      x: rect.offsetX + mark.x * rect.drawWidth,
      y: rect.offsetY + mark.y * rect.drawHeight,
    }
  }
  const segments: Segment[] = []
  for (const [a, b] of POSE_CONNECTIONS) {
    const start = point(a)
    const end = point(b)
    if (start && end) segments.push({ x1: start.x, y1: start.y, x2: end.x, y2: end.y })
  }
  return segments
}

export const KEY_MOMENT_LABELS: Record<string, string> = {
  racket_up: 'Racket-up',
  contact_point: 'Contact',
  follow_through: 'Follow-through',
}
