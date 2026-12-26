import { describe, expect, it } from 'vitest'
import {
  BONES,
  COLOURS,
  START_VIEW,
  boneColour,
  figureHeights,
  frameAt,
  isLabelHidden,
  isArmGuess,
  isRacketArm,
  loopTime,
  momentStops,
  momentText,
  netSide,
  placeVideo,
  playerBox,
  project,
  sectionEnd,
  seekSeconds,
  turn,
  viewPresets,
  zoomBy,
} from '@/compare/swing3dMath'
import type { Side } from '@/compare/swing3dMath'
import type { Landmark, Pose3D, PoseData } from '@/compare/types'

const FPS = 30
const HIT = 10

/** The same swing seen in a mirror: a left-hander going the other way. */
function mirrored(figure: Pose3D): Pose3D {
  return {
    ...figure,
    racket_side: figure.racket_side === 'right' ? 'left' : 'right',
    frames: figure.frames.map((frame) => ({
      ...frame,
      joints: frame.joints.map((_, joint) => {
        const [x, y, z] = frame.joints[joint % 2 === 0 ? joint + 1 : joint - 1]
        return [-x, y, z]
      }),
    })),
  }
}

/** A made-up player who stands side-on, then turns their chest to the net by the hit. */
function swing(net: Side, racket_side: 'left' | 'right'): Pose3D {
  // For someone facing right, the left shoulder is the one far from the camera.
  const frames = Array.from({ length: 20 }, (_, k) => {
    const turned = Math.min(1, k / HIT) * (Math.PI / 2)
    const pair = (wide: number, y: number): [number, number, number][] => {
      const x = wide * Math.cos(turned)
      const z = -net * wide * Math.sin(turned)
      return [
        [x, y, z],
        [-x, y, -z],
      ]
    }
    return {
      frame_index: 40 + k,
      timestamp_ms: Math.round(((40 + k) * 1000) / FPS),
      joints: [...pair(18, 50), ...pair(30, 40), ...pair(30, 60), ...pair(10, 0), ...pair(12, -40), ...pair(12, -80)],
    }
  })
  return {
    video_id: 'vid_made_up',
    racket_side,
    contact_frame: 40 + HIT,
    joint_ids: [11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28],
    key_moments: { racket_up: 44, contact_point: 50, follow_through: 57 },
    frames,
  }
}

const stage = { width: 600, height: 400, centre: 0, size: 160 }
const look = (yaw: number, pitch: number) => ({ ...START_VIEW, yaw, pitch })

describe('projection', () => {
  it('keeps right on the right, up at the top and near things larger from the start view', () => {
    const middle = project([0, 0, 0], START_VIEW, stage)
    expect(middle).toMatchObject({ x: 300, y: 208, near: 1 })
    expect(project([50, 0, 0], START_VIEW, stage).x).toBeGreaterThan(300)
    expect(project([0, 50, 0], START_VIEW, stage).y).toBeLessThan(208)
    const near = project([0, 0, 50], START_VIEW, stage)
    const far = project([0, 0, -50], START_VIEW, stage)
    expect(near.near).toBeGreaterThan(far.near)
    expect(near.depth).toBeGreaterThan(far.depth)
  })

  it('looks down from above, with the camera side at the bottom', () => {
    const above = look(0, 89)
    expect(project([0, 80, 0], above, stage).depth).toBeGreaterThan(
      project([0, -80, 0], above, stage).depth,
    )
    expect(project([0, 0, 50], above, stage).y).toBeGreaterThan(208)
    expect(project([50, 0, 0], above, stage).x).toBeGreaterThan(300)
  })

  it('brings the net to the front from the net and to the back from behind', () => {
    for (const net of [1, -1] as const) {
      const [side, front, behind, above] = viewPresets(net)
      expect([side.label, front.label, behind.label, above.label]).toEqual([
        'Your side',
        'From the net',
        'From behind',
        'From above',
      ])
      const netPoint = [100 * net, 0, 0]
      expect(project(netPoint, look(front.yaw, 0), stage).depth).toBeCloseTo(100)
      expect(project(netPoint, look(behind.yaw, 0), stage).depth).toBeCloseTo(-100)
      expect(side).toMatchObject({ yaw: 0, pitch: 0 })
      expect(above.pitch).toBeGreaterThan(80)
    }
  })

  it('fits the floor and its labels on a narrow stage', () => {
    const phone = { width: 300, height: 350, centre: 0, size: 160 }
    expect(project([72, -80, 0], START_VIEW, phone).x).toBeLessThanOrEqual(300 - 28)
    expect(project([-60, -80, 60], START_VIEW, phone).x).toBeGreaterThan(0)
  })

  it('leaves out a floor label only while the figure stands in front of it', () => {
    const camera = [0, -80, 72]
    const net = [72, -80, 0]
    const hidden = (yaw: number, pitch: number) =>
      [camera, net].map((label) => isLabelHidden(label, look(yaw, pitch), stage))
    expect(hidden(0, 0)).toEqual([false, false])
    expect(hidden(90, 0)).toEqual([false, false])
    expect(hidden(-90, 0)).toEqual([false, true])
    expect(hidden(180, 0)).toEqual([true, false])
    expect(hidden(180, 30)).toEqual([true, false])
    expect(hidden(0, 89)).toEqual([false, false])
    expect(hidden(180, 89)).toEqual([false, false])
  })

  it('limits tilt and zoom and wraps turning', () => {
    expect(turn(START_VIEW, 190, 500)).toMatchObject({ yaw: -170, pitch: 89 })
    expect(turn(START_VIEW, 0, -500).pitch).toBe(-89)
    expect(zoomBy(START_VIEW, 100).zoom).toBe(4)
    expect(zoomBy(START_VIEW, 0.001).zoom).toBe(0.4)
  })
})

describe('netSide', () => {
  it('follows the chest, not the racket hand', () => {
    expect(netSide(swing(1, 'right'))).toBe(1)
    expect(netSide(swing(-1, 'right'))).toBe(-1)
    expect(netSide(swing(1, 'left'))).toBe(1)
    expect(netSide(swing(-1, 'left'))).toBe(-1)
  })

  it('flips for a mirrored swing', () => {
    expect(netSide(mirrored(swing(1, 'right')))).toBe(-1)
    expect(netSide(mirrored(swing(-1, 'left')))).toBe(1)
  })

  it('ignores which way the player faced before the hit', () => {
    const figure = swing(1, 'right')
    const away = swing(-1, 'right')
    // Turned the wrong way for the whole wind-up.
    figure.frames = figure.frames.map((frame, k) =>
      k < HIT ? { ...frame, joints: away.frames[19].joints } : frame,
    )
    expect(netSide(figure)).toBe(1)
  })
})

describe('colours', () => {
  const colours = (side: 'left' | 'right') =>
    Object.fromEntries(BONES.map((bone) => [bone.join('-'), boneColour(bone, side)]))

  it('marks the racket side and forearm for a right-hander', () => {
    const right = colours('right')
    expect(right['3-5']).toBe(COLOURS.forearm)
    for (const bone of ['1-3', '1-7', '7-9', '9-11']) expect(right[bone]).toBe(COLOURS.racket)
    for (const bone of ['0-2', '2-4', '0-6', '6-8', '8-10']) expect(right[bone]).toBe(COLOURS.other)
    for (const bone of ['0-1', '6-7']) expect(right[bone]).toBe(COLOURS.middle)
  })

  it('swaps them for a left-hander', () => {
    const left = colours('left')
    expect(left['2-4']).toBe(COLOURS.forearm)
    for (const bone of ['0-2', '0-6', '6-8', '8-10']) expect(left[bone]).toBe(COLOURS.racket)
    for (const bone of ['1-3', '3-5', '1-7', '7-9', '9-11']) expect(left[bone]).toBe(COLOURS.other)
  })

  it('counts only the upper arm and forearm as the racket arm', () => {
    const arm = (side: 'left' | 'right') =>
      BONES.filter((bone) => isRacketArm(bone, side)).map((bone) => bone.join('-'))
    expect(arm('right')).toEqual(['1-3', '3-5'])
    expect(arm('left')).toEqual(['0-2', '2-4'])
  })
})

describe('time', () => {
  const figure = swing(1, 'right')
  const { frames } = figure

  it('calls the arm a guess within 100 ms of the hit, whatever the frame rate', () => {
    const hit = frames[HIT].timestamp_ms
    const at = (ms: number) => isArmGuess(figure, { ...frames[0], timestamp_ms: hit + ms })
    expect([-101, -100, 0, 100, 101].map(at)).toEqual([false, true, true, true, false])
    // Without a trusted contact moment the hit is still known.
    expect(isArmGuess({ ...figure, key_moments: {} }, frames[HIT])).toBe(true)
  })

  it('finds the frame on screen in spite of rounded timestamps', () => {
    frames.forEach((frame, k) => {
      expect(frameAt(frames, (frame.frame_index * 1000) / FPS)).toBe(k)
      expect(frameAt(frames, seekSeconds(frames, k, FPS) * 1000)).toBe(k)
    })
    expect(frameAt(frames, 0)).toBe(0)
    expect(frameAt(frames, 99999)).toBe(frames.length - 1)
  })

  it('seeks half a frame in, also when frames are uneven', () => {
    expect(seekSeconds(frames, 0, FPS)).toBeCloseTo((frames[0].timestamp_ms + 16.5) / 1000, 3)
    const close = [frames[0], { ...frames[1], timestamp_ms: frames[0].timestamp_ms + 10 }]
    expect(seekSeconds(close, 0, FPS)).toBeCloseTo((frames[0].timestamp_ms + 5) / 1000)
  })

  it('loops inside the section', () => {
    const start = frames[0].timestamp_ms
    const end = sectionEnd(frames, FPS)
    expect(end).toBeCloseTo(frames[19].timestamp_ms + 1000 / FPS)
    expect(loopTime(frames, start + 50, FPS)).toBe(start + 50)
    expect(frameAt(frames, loopTime(frames, end - 1, FPS))).toBe(19)
    expect(frameAt(frames, loopTime(frames, end + 1, FPS))).toBe(0)
    expect(loopTime(frames, start + 7.5 * (end - start), FPS)).toBeLessThan(end)
    expect(loopTime(frames, 0, FPS)).toBe(start)
  })

  it('says the moment in plain words', () => {
    expect(momentText(figure, frames[HIT])).toBe('At the hit')
    expect(momentText(figure, frames[HIT - 4])).toBe('0.13 s before the hit')
    expect(momentText(figure, frames[HIT + 1])).toBe('0.03 s after the hit')
  })

  it('offers only the key moments it has, in order', () => {
    expect(momentStops(figure).map((stop) => stop.position)).toEqual([4, 10, 17])
    const some = { ...figure, key_moments: { follow_through: 57, racket_up: 3, contact_point: 50 } }
    expect(momentStops(some).map((stop) => stop.name)).toEqual(['contact_point', 'follow_through'])
    expect(momentStops({ ...figure, key_moments: {} })).toEqual([])
  })
})

it('keeps the floor under the lowest foot of the whole section', () => {
  const figure = swing(1, 'right')
  figure.frames[3].joints[10][1] = -90
  expect(figureHeights(figure)).toEqual({ floor: -93, centre: -2.5, size: 175 })
})

describe('the video crop', () => {
  const figure = swing(1, 'right')
  const mark = (x: number | null, y: number | null, visibility = 1): Landmark => ({
    name: 'nose',
    x,
    y,
    z: 0,
    visibility,
  })
  const posed = (frames: Record<number, Landmark[]>): PoseData => ({
    video_id: 'vid_made_up',
    fps: FPS,
    frame_count: 90,
    width: 1280,
    height: 720,
    frames: Object.entries(frames).map(([index, landmarks]) => ({
      frame_index: Number(index),
      timestamp_ms: 0,
      landmarks,
    })),
  })

  it('boxes the player over the whole section, from clear landmarks only', () => {
    const pose = posed({
      5: [mark(0.9, 0.9)],
      40: [mark(0.2, 0.4), mark(0.25, 0.7), mark(0.99, 0.99, 0.4), mark(null, null)],
      50: [mark(0.3, 0.3), mark(0.28, 0.75)],
    })
    expect(playerBox(pose, figure)).toEqual({ left: 0.2, top: 0.3, right: 0.3, bottom: 0.75 })
    expect(playerBox(posed({ 40: [mark(0.5, 0.5, 0.1)] }), figure)).toBeNull()
  })

  const landscape = { width: 1280, height: 720 }
  const portrait = { width: 720, height: 1280 }
  const box = { left: 0.2, top: 0.4, right: 0.3, bottom: 0.75 }

  it.each([
    ['landscape', landscape, { width: 306, height: 240 }],
    ['landscape, wide page', landscape, { width: 550, height: 480 }],
    ['portrait', portrait, { width: 306, height: 240 }],
  ])('shows all of the player, large and undistorted: %s', (_name, picture, panel) => {
    const placed = placeVideo(box, picture, panel)
    expect(placed.width / placed.height).toBeCloseTo(picture.width / picture.height)
    const fit = Math.min(panel.width / picture.width, panel.height / picture.height)
    expect(placed.width).toBeGreaterThan(1.5 * fit * picture.width)
    expect(placed.width).toBeLessThanOrEqual(4.001 * fit * picture.width)
    const at = (x: number, y: number) => [
      placed.left + x * placed.width,
      placed.top + y * placed.height,
    ]
    const [left, top] = at(box.left, box.top)
    const [right, bottom] = at(box.right, box.bottom)
    expect(left).toBeGreaterThan(0)
    expect(right).toBeLessThan(panel.width)
    expect(bottom).toBeLessThan(panel.height)
    // More room above the head than below the feet.
    expect(top).toBeGreaterThan(panel.height - bottom)
  })

  it('stays inside the picture and never zooms into a blur', () => {
    const panel = { width: 300, height: 240 }
    const corner = placeVideo({ left: 0, top: 0, right: 0.02, bottom: 0.03 }, landscape, panel)
    expect(corner).toMatchObject({ left: 0, top: 0 })
    expect(corner.width).toBeCloseTo(1200)
    const far = placeVideo({ left: 0.97, top: 0.96, right: 1, bottom: 1 }, landscape, panel)
    expect(far.left + far.width).toBeCloseTo(300)
    expect(far.top + far.height).toBeCloseTo(240)
  })

  it('shows the whole picture when nobody was seen', () => {
    expect(placeVideo(null, landscape, { width: 320, height: 240 })).toEqual({
      left: 0,
      top: 30,
      width: 320,
      height: 180,
    })
  })
})
