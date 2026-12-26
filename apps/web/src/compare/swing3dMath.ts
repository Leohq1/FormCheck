import { MIN_VISIBILITY } from '@/compare/overlay'
import type { Pose3D, Pose3DFrame, PoseData } from '@/compare/types'

// Not called swing3d.ts: Windows would load that file for '@/compare/Swing3D'.

export type Side = 1 | -1
type Point = readonly number[]

export interface View {
  /** Degrees turned: 0 is the camera's side, 90 looks from the right of the picture. */
  yaw: number
  /** Degrees tilted: positive looks from above. */
  pitch: number
  zoom: number
}

export const START_VIEW: View = { yaw: 0, pitch: 0, zoom: 1 }

const MAX_PITCH = 89
const MIN_ZOOM = 0.4
const MAX_ZOOM = 4

/** How close to the hit, in ms, the racket arm can't be trusted. */
export const GUESS_MS = 100

// Places in Pose3DFrame.joints: left is even, right is odd.
const LEFT_SHOULDER = 0
const RIGHT_SHOULDER = 1
const LEFT_HIP = 6
const RIGHT_HIP = 7

/** Shoulders, hips, trunk, arms, legs. */
export const BONES: readonly (readonly [number, number])[] = [
  [0, 1], [0, 6], [1, 7], [6, 7],
  [0, 2], [2, 4], [1, 3], [3, 5],
  [6, 8], [8, 10], [7, 9], [9, 11],
]

export const COLOURS = {
  racket: '#ff8a3a',
  other: '#4fb4ea',
  forearm: '#f6d64a',
  middle: '#c9d3cc',
}

const clamp = (value: number, low: number, high: number) => Math.max(low, Math.min(high, value))

const middle = (a: Point, b: Point) => a.map((value, axis) => (value + b[axis]) / 2)

// ---- the view ----

export function turn(view: View, yaw: number, pitch: number): View {
  return {
    ...view,
    yaw: ((((view.yaw + yaw + 180) % 360) + 360) % 360) - 180,
    pitch: clamp(view.pitch + pitch, -MAX_PITCH, MAX_PITCH),
  }
}

export function zoomBy(view: View, factor: number): View {
  return { ...view, zoom: clamp(view.zoom * factor, MIN_ZOOM, MAX_ZOOM) }
}

export function viewPresets(net: Side) {
  return [
    { label: 'Your side', yaw: 0, pitch: 0 },
    { label: 'From the net', yaw: 90 * net, pitch: 0 },
    { label: 'From behind', yaw: -90 * net, pitch: 0 },
    { label: 'From above', yaw: 0, pitch: MAX_PITCH },
  ]
}

export interface Stage {
  width: number
  height: number
  /** Height in cm that sits in the middle of the figure. */
  centre: number
  /** Height in cm of everything the figure does. */
  size: number
}

export interface Projected {
  x: number
  y: number
  /** Larger is nearer. */
  depth: number
  /** How much larger than life size nearness makes it. */
  near: number
}

/** Half the floor's width in cm, and how far out its labels sit. */
export const FLOOR = 60
export const LABEL_AT = 72

/** Stage pixels per cm: a large figure, but the labels must fit a narrow phone too. */
export function stageScale(stage: Stage, zoom: number): number {
  const widest = Math.max(1, stage.width / 2 - 28) / LABEL_AT
  return Math.min((0.78 * stage.height) / stage.size, widest) * zoom
}

/** Where a point of the figure lands on the stage. */
export function project(point: Point, view: View, stage: Stage): Projected {
  const yaw = (view.yaw * Math.PI) / 180
  const pitch = (view.pitch * Math.PI) / 180
  const up = point[1] - stage.centre
  const across = point[0] * Math.cos(yaw) - point[2] * Math.sin(yaw)
  const toward = point[0] * Math.sin(yaw) + point[2] * Math.cos(yaw)
  const height = up * Math.cos(pitch) - toward * Math.sin(pitch)
  const depth = up * Math.sin(pitch) + toward * Math.cos(pitch)
  const near = 900 / (900 - depth)
  const scale = stageScale(stage, view.zoom) * near
  return {
    x: stage.width / 2 + across * scale,
    // A little low, to leave room for the words along the top.
    y: stage.height * 0.52 - height * scale,
    depth,
    near,
  }
}

/** Whether a label on the floor would print over the figure standing in front of it. */
export function isLabelHidden(label: Point, view: View, stage: Stage): boolean {
  const spot = project(label, view, stage)
  const feet = project([0, label[1], 0], view, stage)
  if (spot.depth >= feet.depth) return false
  const cm = stageScale(stage, view.zoom)
  const pitch = (view.pitch * Math.PI) / 180
  // What the figure covers above its feet on screen: its height, and its girth from above.
  const covered = stage.size * Math.cos(pitch) + 40 * Math.abs(Math.sin(pitch))
  return Math.abs(spot.x - feet.x) < 45 * cm && Math.abs(spot.y - feet.y) < covered * cm
}

// ---- the video ----

interface Size {
  width: number
  height: number
}

/** Edges as fractions of the picture. */
export interface Box {
  left: number
  top: number
  right: number
  bottom: number
}

/** Everywhere the player is during the 3D section, or null when nobody was seen. */
export function playerBox(pose: PoseData, figure: Pose3D): Box | null {
  const section = new Set(figure.frames.map((frame) => frame.frame_index))
  const box = { left: Infinity, top: Infinity, right: -Infinity, bottom: -Infinity }
  for (const frame of pose.frames) {
    if (!section.has(frame.frame_index)) continue
    for (const { x, y, visibility } of frame.landmarks) {
      if (x === null || y === null || visibility < MIN_VISIBILITY) continue
      box.left = Math.min(box.left, x)
      box.right = Math.max(box.right, x)
      box.top = Math.min(box.top, y)
      box.bottom = Math.max(box.bottom, y)
    }
  }
  return box.right > box.left && box.bottom > box.top ? box : null
}

/** Closer than this, the picture is a blur. */
const MAX_CROP = 4

/**
 * Where to lay the whole picture, in panel pixels, so the panel shows the player.
 * Without a box it shows everything.
 */
export function placeVideo(box: Box | null, picture: Size, panel: Size) {
  const fit = Math.min(panel.width / picture.width, panel.height / picture.height)
  let scale = fit
  let middleX = picture.width / 2
  let middleY = picture.height / 2
  if (box) {
    const tall = (box.bottom - box.top) * picture.height
    // Room for the racket: it reaches past the hand, mostly above the head.
    const left = box.left * picture.width - 0.15 * tall
    const right = box.right * picture.width + 0.15 * tall
    const top = Math.max(0, box.top * picture.height - 0.3 * tall)
    const bottom = Math.min(picture.height, box.bottom * picture.height + 0.08 * tall)
    scale = clamp(
      Math.min(panel.width / (right - left), panel.height / (bottom - top)),
      fit,
      fit * MAX_CROP,
    )
    middleX = (left + right) / 2
    middleY = (top + bottom) / 2
  }
  const width = picture.width * scale
  const height = picture.height * scale
  // Fills the panel up to the picture's edge; a picture smaller than the panel is centred.
  const place = (middleAt: number, length: number, room: number) =>
    length <= room ? (room - length) / 2 : clamp(room / 2 - middleAt * scale, room - length, 0)
  return {
    left: place(middleX, width, panel.width),
    top: place(middleY, height, panel.height),
    width,
    height,
  }
}

// ---- the figure ----

export const HEAD_RADIUS = 11

/** Heights over the whole section, so nothing shifts or resizes while it plays. */
export function figureHeights(figure: Pose3D): { floor: number; centre: number; size: number } {
  const heights = figure.frames.flatMap(({ joints }) => [
    ...joints.map((joint) => joint[1]),
    neckAndHead(joints).head[1] + HEAD_RADIUS,
  ])
  const low = Math.min(...heights)
  const high = Math.max(...heights)
  return { floor: low - 3, centre: (low + high) / 2, size: high - low || 1 }
}

export function neckAndHead(joints: readonly Point[]): { neck: number[]; head: number[] } {
  const neck = middle(joints[LEFT_SHOULDER], joints[RIGHT_SHOULDER])
  const hips = middle(joints[LEFT_HIP], joints[RIGHT_HIP])
  const spine = neck.map((value, axis) => value - hips[axis])
  const length = Math.hypot(...spine) || 1
  return { neck, head: neck.map((value, axis) => value + (spine[axis] / length) * 24) }
}

const isRacketSide = (joint: number, side: Pose3D['racket_side']) =>
  (joint % 2 === 1) === (side === 'right')

const racketJoints = (side: Pose3D['racket_side']) => (side === 'right' ? [1, 3, 5] : [0, 2, 4])

export function isRacketForearm([a, b]: readonly [number, number], side: Pose3D['racket_side']) {
  const [, elbow, wrist] = racketJoints(side)
  return a === elbow && b === wrist
}

export function isRacketArm([a, b]: readonly [number, number], side: Pose3D['racket_side']) {
  const joints = racketJoints(side)
  return joints.includes(a) && joints.includes(b)
}

export function boneColour(bone: readonly [number, number], side: Pose3D['racket_side']): string {
  if (isRacketForearm(bone, side)) return COLOURS.forearm
  const [a, b] = bone.map((joint) => isRacketSide(joint, side))
  if (a !== b) return COLOURS.middle
  return a ? COLOURS.racket : COLOURS.other
}

/**
 * Which way the net is in the picture: right (1) or left (-1). A player turns
 * their chest to the net through the hit, so the time from the hit on decides;
 * before it they often stand side-on.
 */
export function netSide(figure: Pose3D): Side {
  const hit = contactTime(figure)
  let right = 0
  for (const frame of figure.frames) {
    const after = frame.timestamp_ms - hit
    if (after < 0 || after > 400) continue
    const joints = frame.joints
    const { neck } = neckAndHead(joints)
    const hips = middle(joints[LEFT_HIP], joints[RIGHT_HIP])
    const spine = neck.map((value, axis) => value - hips[axis])
    const shoulders = joints[LEFT_SHOULDER].map(
      (value, axis) => value - joints[RIGHT_SHOULDER][axis],
    )
    // The chest points along shoulders x spine; only its left/right part matters.
    const chest = shoulders[1] * spine[2] - shoulders[2] * spine[1]
    right += chest / (Math.hypot(...shoulders) * Math.hypot(...spine) || 1)
  }
  return right < 0 ? -1 : 1
}

// ---- time ----

/** Browser times and whole-millisecond timestamps can differ by a rounding step. */
const ROUNDING_MS = 2

export function contactTime(figure: Pose3D): number {
  const frame = figure.frames.find((item) => item.frame_index === figure.contact_frame)
  return (frame ?? figure.frames[0])?.timestamp_ms ?? 0
}

/** Position in ``frames`` of the one on screen at ``timeMs``. */
export function frameAt(frames: Pose3DFrame[], timeMs: number): number {
  const next = frames.findIndex((frame) => frame.timestamp_ms > timeMs + ROUNDING_MS)
  return next === -1 ? frames.length - 1 : Math.max(0, next - 1)
}

const frameLength = (fps: number) => 1000 / (fps > 0 ? fps : 30)

/** How long the frame stays on screen. */
function heldMs(frames: Pose3DFrame[], position: number, fps: number): number {
  const next = frames[position + 1]
  const usual = frameLength(fps)
  return next ? Math.min(usual, next.timestamp_ms - frames[position].timestamp_ms) : usual
}

/** Video time to seek to: half a frame in, so the browser doesn't show the one before. */
export function seekSeconds(frames: Pose3DFrame[], position: number, fps: number): number {
  return (frames[position].timestamp_ms + heldMs(frames, position, fps) / 2) / 1000
}

export function sectionEnd(frames: Pose3DFrame[], fps: number): number {
  return frames[frames.length - 1].timestamp_ms + frameLength(fps)
}

/** Brings a clock that ran past the section back into it. */
export function loopTime(frames: Pose3DFrame[], timeMs: number, fps: number): number {
  const start = frames[0].timestamp_ms
  const length = sectionEnd(frames, fps) - start
  return timeMs < start + length ? Math.max(start, timeMs) : start + ((timeMs - start) % length)
}

/** The racket arm moves too fast for the camera right around the hit. */
export function isArmGuess(figure: Pose3D, frame: Pose3DFrame): boolean {
  return Math.abs(frame.timestamp_ms - contactTime(figure)) <= GUESS_MS
}

export function momentText(figure: Pose3D, frame: Pose3DFrame): string {
  const ms = frame.timestamp_ms - contactTime(figure)
  if (ms === 0) return 'At the hit'
  return `${(Math.abs(ms) / 1000).toFixed(2)} s ${ms < 0 ? 'before' : 'after'} the hit`
}

const MOMENT_ORDER = ['racket_up', 'contact_point', 'follow_through']

/** The key moments inside the section, in the order they happen. */
export function momentStops(figure: Pose3D): { name: string; position: number }[] {
  return MOMENT_ORDER.map((name) => ({
    name,
    position: figure.frames.findIndex((frame) => frame.frame_index === figure.key_moments[name]),
  })).filter((stop) => stop.position !== -1)
}
