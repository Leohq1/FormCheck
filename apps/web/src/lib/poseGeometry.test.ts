import { describe, expect, it } from 'vitest'
import { createPoseClock, nextVideoTimestamp, objectFitCover } from '@/lib/poseGeometry'

describe('objectFitCover', () => {
  it('crops the sides when the video is wider than the box', () => {
    const frame = objectFitCover(160, 100, 320, 100)
    expect(frame.drawHeight).toBe(100)
    expect(frame.drawWidth).toBe(320)
    expect(frame.offsetX).toBe(-80)
    expect(frame.offsetY).toBe(0)
  })

  it('keeps real frame spacing when a replay jumps backward', () => {
    const clock = createPoseClock()
    const before = [1960, 2000].map((media) => nextVideoTimestamp(media, clock))
    const after = [10, 26, 59].map((media) => nextVideoTimestamp(media, clock))
    expect(before).toEqual([1960, 2000])
    expect(after[0]).toBeGreaterThan(before[1])
    expect(after[1] - after[0]).toBe(16)
    expect(after[2] - after[1]).toBe(33)
  })

  it('crops the top and bottom when the video is taller than the box', () => {
    const frame = objectFitCover(160, 100, 100, 200)
    expect(frame.drawWidth).toBe(160)
    expect(frame.drawHeight).toBe(320)
    expect(frame.offsetX).toBe(0)
    expect(frame.offsetY).toBe(-110)
  })
})
