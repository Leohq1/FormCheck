/** A stick-figure overhead swing for the landing page illustration (not real player data). */

export type Point = readonly [number, number]

interface SwingPose {
  t: number
  /** Upper-arm angle from straight down, in degrees. Negative is behind the player, -180 is up. */
  raise: number
  elbow: number
  /** How far the racket tips back from the forearm, in degrees. */
  cock: number
  knee: number
  lean: number
  /** Non-racket arm angle from straight down. */
  guide: number
}

export type SwingKeys = readonly SwingPose[]

export const MOMENTS = [
  { name: 'Racket-up', t: 0.42 },
  { name: 'Contact', t: 0.7 },
  { name: 'Follow-through', t: 1 },
] as const

export const CONTACT = MOMENTS[1].t

export const REFERENCE_SWING: SwingKeys = [
  { t: 0, raise: -45, elbow: 95, cock: 10, knee: 165, lean: 0, guide: 60 },
  { t: 0.42, raise: -86, elbow: 72, cock: 30, knee: 132, lean: -10, guide: 140 },
  { t: 0.7, raise: -184, elbow: 165, cock: 0, knee: 172, lean: 8, guide: 45 },
  { t: 1, raise: -290, elbow: 150, cock: -10, knee: 158, lean: 22, guide: 25 },
]

export const YOUR_SWING: SwingKeys = [
  { t: 0, raise: -40, elbow: 100, cock: 10, knee: 168, lean: 0, guide: 40 },
  { t: 0.42, raise: -78, elbow: 80, cock: 25, knee: 154, lean: -3, guide: 75 },
  { t: 0.7, raise: -168, elbow: 142, cock: 5, knee: 170, lean: 6, guide: 40 },
  { t: 1, raise: -284, elbow: 146, cock: -10, knee: 164, lean: 14, guide: 25 },
]

export function poseAt(keys: SwingKeys, t: number): SwingPose {
  const clamped = Math.min(1, Math.max(0, t))
  const next = keys.findIndex((key) => key.t >= clamped)
  if (next <= 0) return keys[0]
  const a = keys[next - 1]
  const b = keys[next]
  const linear = (clamped - a.t) / (b.t - a.t)
  const u = 0.5 - 0.5 * Math.cos(Math.PI * linear)
  const mix = (from: number, to: number) => from + (to - from) * u
  return {
    t: clamped,
    raise: mix(a.raise, b.raise),
    elbow: mix(a.elbow, b.elbow),
    cock: mix(a.cock, b.cock),
    knee: mix(a.knee, b.knee),
    lean: mix(a.lean, b.lean),
    guide: mix(a.guide, b.guide),
  }
}

function limb([x, y]: Point, degrees: number, length: number): Point {
  const radians = (degrees * Math.PI) / 180
  return [x + length * Math.sin(radians), y + length * Math.cos(radians)]
}

export interface Figure {
  head: Point
  body: Point[][]
  racketArm: Point[]
  racketHead: Point
  racketAngle: number
}

/** Joint positions in a 200 x 250 box, facing right. */
export function figureAt(keys: SwingKeys, t: number): Figure {
  const pose = poseAt(keys, t)
  const bend = (180 - pose.knee) / 2
  const crouch = 78 * (1 - Math.cos((bend * Math.PI) / 180))
  const hip: Point = [92, 158 + crouch]
  const shoulder = limb(hip, 180 - pose.lean, 58)
  const head = limb(shoulder, 180 - pose.lean, 21)
  const elbow = limb(shoulder, pose.raise, 30)
  const forearm = pose.raise - (180 - pose.elbow)
  const racket = forearm + pose.cock
  const wrist = limb(elbow, forearm, 27)
  const guideElbow = limb(shoulder, pose.guide, 28)
  const guideHand = limb(guideElbow, pose.guide + 12, 25)
  const leg = (spread: number): Point[] => {
    const knee = limb(hip, bend + spread, 39)
    const ankle = limb(knee, -bend + spread, 39)
    return [hip, knee, ankle, [ankle[0] + 11, ankle[1]]]
  }
  return {
    head,
    body: [[shoulder, hip], leg(16), leg(-18), [shoulder, guideElbow, guideHand]],
    racketArm: [shoulder, elbow, wrist],
    racketHead: limb(wrist, racket, 40),
    racketAngle: racket,
  }
}
