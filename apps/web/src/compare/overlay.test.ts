import { describe, expect, it } from 'vitest'
import {
  frameAtTime,
  frameTimeSeconds,
  objectFitContain,
  skeletonSegments,
} from '@/compare/overlay'
import type { Landmark, PoseData } from '@/compare/types'

function landmarks(visibility = 0.9): Landmark[] {
  return Array.from({ length: 33 }, (_, index) => ({
    name: `l${index}`,
    x: 0.5,
    y: index / 40,
    z: 0,
    visibility,
  }))
}

const pose: PoseData = {
  video_id: 'v',
  fps: 10,
  frame_count: 3,
  width: 200,
  height: 100,
  frames: [0, 100, 200].map((ms, index) => ({
    frame_index: index,
    timestamp_ms: ms,
    landmarks: landmarks(),
  })),
}

describe('frameAtTime', () => {
  it('returns the frame at or before the time', () => {
    expect(frameAtTime(pose, 0)?.frame_index).toBe(0)
    expect(frameAtTime(pose, 150)?.frame_index).toBe(1)
    expect(frameAtTime(pose, 999)?.frame_index).toBe(2)
    expect(frameAtTime({ ...pose, frames: [] }, 10)).toBeNull()
  })
})

describe('frameTimeSeconds', () => {
  it('seeks into the middle of the frame', () => {
    expect(frameTimeSeconds(pose, 2)).toBeCloseTo(0.25)
  })
})

describe('objectFitContain', () => {
  it('letterboxes a wide video in a tall box', () => {
    expect(objectFitContain(100, 100, 200, 100)).toEqual({
      offsetX: 0,
      offsetY: 25,
      drawWidth: 100,
      drawHeight: 50,
    })
  })

  it('pillarboxes a tall video in a wide box', () => {
    expect(objectFitContain(200, 100, 100, 100)).toEqual({
      offsetX: 50,
      offsetY: 0,
      drawWidth: 100,
      drawHeight: 100,
    })
  })
})

describe('skeletonSegments', () => {
  const rect = { offsetX: 10, offsetY: 0, drawWidth: 100, drawHeight: 100 }

  it('maps normalized landmarks into the drawn video area', () => {
    const segments = skeletonSegments(pose.frames[0], rect)
    expect(segments.length).toBeGreaterThan(20)
    expect(segments[0].x1).toBe(60)
  })

  it('skips low-visibility landmarks', () => {
    const frame = { ...pose.frames[0], landmarks: landmarks(0.1) }
    expect(skeletonSegments(frame, rect)).toEqual([])
  })
})
