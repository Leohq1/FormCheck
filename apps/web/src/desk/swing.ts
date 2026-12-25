/**
 * Two stick-figure overhead swings for the landing page illustration (not measured player data).
 *
 * REFERENCE is a jump smash whose joints were traced by eye from slow-motion side-view footage.
 * YOU is a flat-footed swing with common faults: no jump, no racket drop, bent arm at contact.
 * Both face right in the same drawing space, with y pointing down.
 */

export type Point = readonly [number, number]
export type SwingName = 'you' | 'reference'

export interface Figure {
  head: Point
  /** Everything except the head and the racket arm. */
  body: Point[][]
  /** Shoulder, elbow, wrist. */
  racketArm: Point[]
  racketHead: Point
  /** Racket direction in degrees from straight down, towards the front. */
  racketAngle: number
  /** 1 when the racket is flat to the viewer, less when it points towards or away from them. */
  racketLength: number
  hip: Point
  /** Height of the lower foot above the floor. */
  lift: number
  /** Elbow angle in degrees, as drawn. */
  elbow: number
}

const RAD = Math.PI / 180
const FLOOR = 354

const START = 0.05
const LENGTH = 4.8
const moment = (seconds: number) => (seconds - START) / LENGTH

export const CONTACT = moment(2.7)

export const MOMENTS = [
  { name: 'Racket-up', t: moment(1.35) },
  { name: 'Contact', t: CONTACT },
  { name: 'Follow-through', t: moment(3.85) },
] as const

/** A point `length` away from `from`, `angle` degrees from straight down towards the front. */
const step = ([x, y]: Point, angle: number, length: number): Point => [
  x + length * Math.sin(angle * RAD),
  y + length * Math.cos(angle * RAD),
]
const angleOf = (a: Point, b: Point) => Math.atan2(b[0] - a[0], b[1] - a[1]) / RAD
const distance = (a: Point, b: Point) => Math.hypot(b[0] - a[0], b[1] - a[1])
const clamp = (value: number, low: number, high: number) => Math.min(high, Math.max(low, value))

interface Key {
  t: number
  values: number[]
}

/** Smooth interpolation through the keys that never overshoots them (monotone cubic). */
function smooth(keys: Key[]): (t: number) => number[] {
  const slope = (index: number, i: number) => {
    if (index === 0 || index === keys.length - 1) return 0
    const [before, here, after] = [keys[index - 1], keys[index], keys[index + 1]]
    const [h0, h1] = [here.t - before.t, after.t - here.t]
    const a = (here.values[i] - before.values[i]) / h0
    const b = (after.values[i] - here.values[i]) / h1
    return a * b <= 0 ? 0 : (3 * (h0 + h1)) / ((2 * h1 + h0) / a + (h1 + 2 * h0) / b)
  }
  const slopes = keys.map((key, index) => key.values.map((_, i) => slope(index, i)))
  return (position) => {
    const t = clamp(position, 0, 1)
    const next = Math.max(1, keys.findIndex((key) => key.t >= t))
    const [a, b] = [keys[next - 1], keys[next]]
    const h = b.t - a.t
    const u = (t - a.t) / h
    const [u2, u3] = [u ** 2, u ** 3]
    return a.values.map(
      (value, i) =>
        (2 * u3 - 3 * u2 + 1) * value +
        (u3 - 2 * u2 + u) * h * slopes[next - 1][i] +
        (3 * u2 - 2 * u3) * b.values[i] +
        (u3 - u2) * h * slopes[next][i],
    )
  }
}

// Seconds into the clip, then: head, racket shoulder, elbow, wrist, racket head, other shoulder,
// elbow, wrist, hip, one leg's knee, ankle and toe, the other leg's knee, ankle and toe.
// prettier-ignore
const TRACED: [number, ...Point[]][] = [
  [0.05, [167,180], [150,207], [134,238], [131,274], [168,318], [188,207], [204,234], [232,246], [163,268], [130,305], [97,340], [82,349], [196,303], [198,340], [216,348]],
  [0.65, [154,145], [133,172], [104,185], [101,148], [123,88], [178,172], [207,178], [199,140], [152,244], [180,281], [158,316], [176,325], [128,287], [109,332], [104,350]],
  [0.85, [153,110], [138,143], [106,157], [102,118], [121,57], [178,132], [208,125], [224,92], [156,213], [172,258], [128,253], [112,262], [136,262], [118,308], [116,328]],
  [1.1, [153,97], [140,130], [108,145], [103,106], [119,44], [180,115], [212,117], [246,121], [163,195], [166,242], [122,235], [105,246], [146,245], [118,284], [114,303]],
  [1.35, [155,95], [140,128], [109,143], [105,102], [120,40], [182,115], [211,130], [245,140], [165,197], [164,244], [118,238], [100,246], [148,246], [116,276], [112,295]],
  [1.6, [159,88], [146,122], [113,133], [109,93], [125,42], [186,110], [207,139], [241,158], [168,195], [159,240], [118,252], [101,256], [152,241], [116,268], [110,287]],
  [1.85, [165,87], [153,117], [119,121], [112,86], [140,96], [188,110], [206,142], [238,170], [170,196], [154,240], [121,267], [107,277], [150,240], [117,273], [116,293]],
  [2.1, [170,87], [160,106], [128,88], [112,106], [108,160], [187,118], [198,157], [236,171], [168,191], [154,234], [130,271], [146,281], [149,234], [122,277], [130,296]],
  [2.25, [173,90], [166,99], [150,69], [116,76], [111,140], [185,120], [197,158], [234,167], [167,190], [158,233], [134,272], [150,282], [151,233], [123,277], [132,296]],
  [2.4, [178,94], [172,95], [175,61], [139,43], [101,95], [184,118], [196,157], [233,152], [164,187], [161,231], [137,272], [154,283], [155,232], [126,277], [136,296]],
  [2.5, [180,96], [174,94], [180,60], [157,28], [95,48], [184,118], [197,158], [230,146], [163,186], [162,230], [138,272], [155,283], [156,231], [127,277], [137,296]],
  [2.6, [181,97], [173,95], [179,61], [191,22], [148,-26], [183,118], [195,160], [221,136], [160,186], [161,230], [137,272], [153,284], [157,231], [128,277], [139,296]],
  [2.7, [181,97], [171,96], [182,63], [206,29], [219,-34], [182,119], [191,163], [213,130], [158,187], [162,230], [136,271], [151,285], [158,231], [131,276], [144,296]],
  [2.8, [182,99], [168,97], [190,69], [225,48], [287,58], [181,120], [187,164], [204,128], [155,187], [163,230], [134,271], [148,285], [162,230], [136,275], [152,296]],
  [2.95, [183,101], [168,99], [196,76], [235,70], [272,121], [181,120], [187,164], [197,126], [149,186], [161,229], [131,270], [143,286], [165,227], [144,272], [163,293]],
  [3.1, [183,104], [167,105], [199,88], [236,93], [227,156], [180,121], [188,166], [192,127], [145,182], [158,226], [127,269], [136,287], [166,221], [153,270], [174,291]],
  [3.35, [179,104], [164,111], [196,104], [231,118], [219,181], [177,124], [187,167], [190,130], [142,182], [154,226], [118,268], [123,289], [169,220], [166,268], [189,286]],
  [3.6, [176,107], [160,116], [190,130], [226,142], [266,190], [174,127], [182,170], [188,134], [138,183], [148,227], [106,270], [106,292], [172,219], [182,267], [206,284]],
  [3.85, [170,112], [158,122], [182,146], [214,154], [276,144], [170,132], [176,174], [190,138], [134,187], [139,233], [94,274], [90,296], [171,222], [191,271], [216,286]],
  [4.1, [164,121], [153,133], [178,160], [212,158], [269,130], [166,142], [172,182], [187,147], [130,196], [128,243], [84,284], [78,305], [165,234], [189,282], [214,297]],
  [4.35, [160,131], [150,144], [176,170], [209,164], [262,130], [163,152], [170,191], [187,157], [127,206], [120,254], [76,297], [69,318], [161,245], [186,294], [212,307]],
  [4.85, [151,157], [140,171], [166,198], [199,191], [250,153], [153,180], [163,216], [183,184], [120,234], [103,280], [58,326], [50,347], [158,270], [176,322], [203,333]],
]
const HIP = 9

// Joint columns above, full length, and the shortest it may look when it points at the camera.
const LIMBS = [
  [2, 3, 35, 0.88],
  [3, 4, 38, 0.66],
  [4, 5, 64, 0.55],
  [6, 7, 39, 0.8],
  [7, 8, 38, 0.8],
  [HIP, 10, 46, 0.9],
  [10, 11, 48, 0.88],
  [11, 12, 20, 0.85],
  [HIP, 13, 46, 0.9],
  [13, 14, 48, 0.88],
  [14, 15, 20, 0.85],
] as const
const TRUNK_ANGLE = 2
const NECK_ANGLE = 6
const FIRST_LIMB = 8
const isAngle = (i: number) =>
  i === TRUNK_ANGLE || i === NECK_ANGLE || (i >= FIRST_LIMB && (i - FIRST_LIMB) % 2 === 0)

function referenceKeys(): Key[] {
  const keys = TRACED.map((row): Key => {
    const joint = (column: number) => row[column] as Point
    const [hip, shoulder, other] = [joint(HIP), joint(2), joint(6)]
    const neck: Point = [(shoulder[0] + other[0]) / 2, (shoulder[1] + other[1]) / 2]
    const values = [
      ...hip,
      angleOf(hip, neck),
      clamp(distance(hip, neck), 80, 88),
      neck[0] - shoulder[0],
      neck[1] - shoulder[1],
      angleOf(neck, joint(1)),
      clamp(distance(neck, joint(1)), 26, 34),
    ]
    for (const [from, to, full, shortest] of LIMBS) {
      const [a, b] = [joint(from), joint(to)]
      values.push(angleOf(a, b), clamp(distance(a, b), full * shortest, full))
    }
    return { t: moment(row[0]), values }
  })
  // Turn each angle the short way round from the frame before.
  keys.slice(1).forEach((key, index) => {
    const before = keys[index].values
    key.values = key.values.map((value, i) =>
      isAngle(i) ? before[i] + ((((value - before[i] + 180) % 360) + 360) % 360) - 180 : value,
    )
  })
  // At contact the arm is drawn at the 165 degrees the example tip quotes.
  const contact = keys.find((key) => key.t === CONTACT)!.values
  const [upper, fore] = [FIRST_LIMB, FIRST_LIMB + 2]
  contact[fore] = contact[upper] + Math.sign(contact[fore] - contact[upper]) * 15
  return keys
}

const referenceAt = smooth(referenceKeys())

function referenceFigure(t: number): Figure {
  const v = referenceAt(t)
  // Land a little further forward, clear of the number on the card.
  const landing = clamp((t - 0.68) / 0.32, 0, 1)
  const hip: Point = [v[0] + 24 * landing ** 2 * (3 - 2 * landing), v[1]]
  const limb = (from: Point, index: number) =>
    step(from, v[FIRST_LIMB + 2 * index], v[FIRST_LIMB + 2 * index + 1])
  const neck = step(hip, v[TRUNK_ANGLE], v[3])
  const shoulder: Point = [neck[0] - v[4], neck[1] - v[5]]
  const other: Point = [neck[0] + v[4], neck[1] + v[5]]
  const elbow = limb(shoulder, 0)
  const wrist = limb(elbow, 1)
  const otherElbow = limb(other, 3)
  const leg = (first: number) => {
    const knee = limb(hip, first)
    const ankle = limb(knee, first + 1)
    return [hip, knee, ankle, limb(ankle, first + 2)]
  }
  const bend = Math.abs(v[FIRST_LIMB] - v[FIRST_LIMB + 2]) % 360
  return assemble({
    head: step(neck, v[NECK_ANGLE], v[7]),
    neck,
    hip,
    legs: [leg(5), leg(8)],
    otherArm: [other, otherElbow, limb(otherElbow, 4)],
    racketArm: [shoulder, elbow, wrist],
    racketHead: limb(wrist, 2),
    racketAngle: v[FIRST_LIMB + 4],
    racketLength: v[FIRST_LIMB + 5] / LIMBS[2][2],
    elbow: 180 - Math.min(bend, 360 - bend),
  })
}

// Upper arm angle, elbow, racket tilt, trunk lean, hip x, hip y, other arm angle and bend, front foot x.
const yourAt = smooth([
  { t: 0, values: [-34, 108, -36, 2, 168, 264, 38, 20, 190] },
  { t: MOMENTS[0].t, values: [-76, 80, 25, -3, 158, 266, 72, 16, 190] },
  { t: 0.42, values: [-96, 84, 34, -3, 160, 265, 64, 18, 190] },
  { t: CONTACT, values: [-168, 142, 5, 4, 164, 264, 40, 22, 191] },
  { t: MOMENTS[2].t, values: [-280, 146, -10, 10, 164, 267, 24, 26, 192] },
  { t: 1, values: [-296, 140, -14, 8, 164, 266, 20, 28, 192] },
])
const BACK_FOOT = 136

function yourFigure(t: number): Figure {
  const [upper, elbowAngle, tilt, lean, hipX, hipY, otherAngle, otherBend, frontFoot] = yourAt(t)
  const hip: Point = [hipX, hipY]
  const neck = step(hip, 180 - lean, 86)
  const shoulder: Point = [neck[0] - 17, neck[1] + 3]
  const other: Point = [neck[0] + 17, neck[1] - 1]
  const elbow = step(shoulder, upper, 35)
  const forearm = upper - 180 + elbowAngle
  const wrist = step(elbow, forearm, 38)
  const otherElbow = step(other, otherAngle, 37)
  // The feet stay put, so each knee goes wherever thigh and shin meet.
  const leg = (foot: number): Point[] => {
    const ankle: Point = [foot, FLOOR - 6]
    const reach = Math.min(93.5, distance(hip, ankle))
    const thigh = Math.acos((46 ** 2 + reach ** 2 - 48 ** 2) / (2 * 46 * reach)) / RAD
    return [hip, step(hip, angleOf(hip, ankle) + thigh, 46), ankle, [foot + 20, FLOOR - 1]]
  }
  return assemble({
    head: step(neck, 180 - lean * 1.4, 30),
    neck,
    hip,
    legs: [leg(BACK_FOOT), leg(frontFoot)],
    otherArm: [other, otherElbow, step(otherElbow, otherAngle + otherBend, 36)],
    racketArm: [shoulder, elbow, wrist],
    racketHead: step(wrist, forearm + tilt, 64),
    racketAngle: forearm + tilt,
    racketLength: 1,
    elbow: elbowAngle,
  })
}

interface Parts extends Omit<Figure, 'body' | 'lift'> {
  neck: Point
  legs: Point[][]
  otherArm: Point[]
}

function assemble({ neck, legs, otherArm, ...parts }: Parts): Figure {
  const lowest = Math.max(...legs.flat().map((point) => point[1]))
  const up = Math.max(0, lowest - FLOOR) // feet never go through the floor
  const raise = ([x, y]: Point): Point => [x, y - up]
  const chin = step(neck, angleOf(neck, parts.head), distance(neck, parts.head) - 15)
  return {
    ...parts,
    head: raise(parts.head),
    hip: raise(parts.hip),
    racketArm: parts.racketArm.map(raise),
    racketHead: raise(parts.racketHead),
    body: [...legs, otherArm, [parts.hip, neck, chin], [parts.racketArm[0], otherArm[0]]].map(
      (line) => line.map(raise),
    ),
    lift: Math.max(0, FLOOR - lowest),
  }
}

/** Joint positions at `t`, from 0 (ready) to 1 (landed). */
export function figureAt(swing: SwingName, t: number): Figure {
  return swing === 'you' ? yourFigure(t) : referenceFigure(t)
}
