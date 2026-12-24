import { describe, expect, it } from 'vitest'
import { CONTACT, REFERENCE_SWING, YOUR_SWING, figureAt, poseAt, type Point } from '@/desk/swing'

function angle([a, b, c]: Point[]): number {
  const [ux, uy] = [a[0] - b[0], a[1] - b[1]]
  const [vx, vy] = [c[0] - b[0], c[1] - b[1]]
  return (Math.acos((ux * vx + uy * vy) / (Math.hypot(ux, uy) * Math.hypot(vx, vy))) * 180) / Math.PI
}

describe('landing swing illustration', () => {
  it('shows the elbow angles it claims at contact', () => {
    expect(poseAt(YOUR_SWING, CONTACT).elbow).toBeCloseTo(142)
    expect(poseAt(REFERENCE_SWING, CONTACT).elbow).toBeCloseTo(165)
  })

  it('draws the arm at the angle shown in the number', () => {
    for (const t of [0, 0.3, 0.42, 0.6, 0.7, 1]) {
      const { elbow } = poseAt(YOUR_SWING, t)
      expect(angle(figureAt(YOUR_SWING, t).racketArm)).toBeCloseTo(elbow, 3)
    }
  })

  it('takes the racket arm back behind the player at racket-up, forearm pointing up', () => {
    for (const swing of [REFERENCE_SWING, YOUR_SWING]) {
      const { racketArm, racketHead } = figureAt(swing, 0.42)
      const [shoulder, elbow, wrist] = racketArm
      expect(elbow[0]).toBeLessThan(shoulder[0] - 20)
      expect(wrist[1]).toBeLessThan(elbow[1] - 20)
      expect(racketHead[0]).toBeLessThan(wrist[0])
    }
  })

  it('clamps outside the swing', () => {
    expect(poseAt(YOUR_SWING, -1).elbow).toBe(100)
    expect(poseAt(YOUR_SWING, 2).elbow).toBe(146)
  })
})
