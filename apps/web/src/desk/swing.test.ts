import { describe, expect, it } from 'vitest'
import { CONTACT, MOMENTS, figureAt, type Point } from '@/desk/swing'

const SWINGS = ['you', 'reference'] as const
const STEPS = Array.from({ length: 201 }, (_, i) => i / 200)
const RACKET_UP = MOMENTS[0].t

function angle([a, b, c]: Point[]): number {
  const [ux, uy] = [a[0] - b[0], a[1] - b[1]]
  const [vx, vy] = [c[0] - b[0], c[1] - b[1]]
  return (Math.acos((ux * vx + uy * vy) / (Math.hypot(ux, uy) * Math.hypot(vx, vy))) * 180) / Math.PI
}

describe('landing swing illustration', () => {
  it('shows the elbow angles the example tip quotes at contact', () => {
    expect(figureAt('you', CONTACT).elbow).toBeCloseTo(142)
    expect(figureAt('reference', CONTACT).elbow).toBeCloseTo(165)
  })

  it('draws the arm at the angle shown in the number', () => {
    for (const swing of SWINGS) {
      for (const t of STEPS) {
        const { elbow, racketArm } = figureAt(swing, t)
        expect(angle(racketArm)).toBeCloseTo(elbow, 2)
      }
    }
  })

  it('holds the racket up behind the player at racket-up', () => {
    for (const swing of SWINGS) {
      const { racketArm, racketHead } = figureAt(swing, RACKET_UP)
      const [shoulder, elbow, wrist] = racketArm
      expect(elbow[0]).toBeLessThan(shoulder[0] - 20)
      expect(wrist[1]).toBeLessThan(elbow[1] - 20)
      expect(racketHead[1]).toBeLessThan(wrist[1] - 40)
    }
  })

  it('only the reference jumps, drops the racket behind the back and hits high', () => {
    const highest = (swing: (typeof SWINGS)[number]) =>
      Math.max(...STEPS.map((t) => figureAt(swing, t).lift))
    expect(highest('you')).toBeLessThan(2)
    expect(highest('reference')).toBeGreaterThan(30)

    const drops = (swing: (typeof SWINGS)[number]) =>
      STEPS.filter((t) => t > RACKET_UP && t < CONTACT).some((t) => {
        const { racketArm, racketHead } = figureAt(swing, t)
        return racketHead[1] > racketArm[0][1] + 20
      })
    expect(drops('reference')).toBe(true)
    expect(drops('you')).toBe(false)

    expect(figureAt('reference', CONTACT).racketHead[1]).toBeLessThan(
      figureAt('you', CONTACT).racketHead[1] - 40,
    )
  })

  it('moves smoothly and holds still outside the swing', () => {
    for (const swing of SWINGS) {
      for (const [i, t] of STEPS.slice(1).entries()) {
        const [a, b] = [figureAt(swing, STEPS[i]).racketArm[2], figureAt(swing, t).racketArm[2]]
        expect(Math.hypot(a[0] - b[0], a[1] - b[1])).toBeLessThan(15)
      }
      expect(figureAt(swing, -1).racketHead).toEqual(figureAt(swing, 0).racketHead)
    }
  })
})
