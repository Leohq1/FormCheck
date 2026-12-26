import { act, fireEvent, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { Swing3D } from '@/compare/Swing3D'
import type { Pose3D, PoseData } from '@/compare/types'

/** A made-up figure, 12 frames at 30 fps, hit on the seventh. */
function made(overrides: Partial<Pose3D> = {}): Pose3D {
  const joints: [number, number, number][] = [
    [0, 50, -18], [0, 50, 18], [10, 40, -30], [-10, 40, 30], [10, 60, -30], [-10, 65, 30],
    [0, 0, -10], [0, 0, 10], [5, -40, -10], [-5, -40, 10], [5, -80, -10], [-5, -80, 10],
  ]
  return {
    video_id: 'vid_a',
    racket_side: 'right',
    contact_frame: 26,
    joint_ids: [11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28],
    key_moments: { follow_through: 30, racket_up: 22, contact_point: 26 },
    frames: Array.from({ length: 12 }, (_, k) => ({
      frame_index: 20 + k,
      timestamp_ms: Math.round(((20 + k) * 1000) / 30),
      joints,
    })),
    ...overrides,
  }
}

const pose: PoseData = {
  video_id: 'vid_a',
  fps: 30,
  frame_count: 60,
  width: 1280,
  height: 720,
  frames: [
    {
      frame_index: 20,
      timestamp_ms: 667,
      landmarks: [
        { name: 'nose', x: 0.2, y: 0.4, z: 0, visibility: 1 },
        { name: 'left_ankle', x: 0.3, y: 0.8, z: 0, visibility: 1 },
      ],
    },
  ],
}

const show = (figure = made(), videoUrl = 'blob:clip') =>
  render(<Swing3D figure={figure} videoUrl={videoUrl} pose={pose} />)
const slider = () => screen.getByRole<HTMLInputElement>('slider', { name: 'Moment in the swing' })
const button = (name: string) => screen.getByRole('button', { name })
const video = () => screen.getByLabelText<HTMLVideoElement>('Your video')
const stage = () => screen.getByRole('application', { name: '3D figure of your swing' })

// jsdom has no player and no canvas: a clock moved by hand, and a list of drawing calls.
let now = 0
let frames: FrameRequestCallback[] = []
const dashes: number[][] = []
const play = vi.fn(() => Promise.resolve())

function run(ms: number) {
  now += ms
  const due = frames
  frames = []
  act(() => due.forEach((callback) => callback(now)))
}

beforeEach(() => {
  now = 0
  frames = []
  dashes.length = 0
  play.mockReset().mockImplementation(() => Promise.resolve())
  vi.stubGlobal('requestAnimationFrame', (callback: FrameRequestCallback) => frames.push(callback))
  vi.stubGlobal('cancelAnimationFrame', () => {
    frames = []
  })
  vi.spyOn(HTMLMediaElement.prototype, 'play').mockImplementation(play)
  vi.spyOn(HTMLMediaElement.prototype, 'pause').mockImplementation(() => undefined)
  vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockReturnValue({
    setTransform: vi.fn(),
    beginPath: vi.fn(),
    moveTo: vi.fn(),
    lineTo: vi.fn(),
    stroke: vi.fn(),
    arc: vi.fn(),
    fill: vi.fn(),
    fillText: vi.fn(),
    setLineDash: (pattern: number[]) => pattern.length > 0 && dashes.push(pattern),
  } as unknown as CanvasRenderingContext2D)
})

afterEach(() => {
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
})

describe('Swing3D', () => {
  it('starts still, on the first frame, from the camera side', () => {
    show()
    expect(play).not.toHaveBeenCalled()
    expect(frames).toHaveLength(0)
    expect(slider().value).toBe('0')
    expect(button('Your side')).toHaveAttribute('aria-pressed', 'true')
    expect(screen.getByRole('radio', { name: 'Slow' })).toBeChecked()
    expect(
      screen.getByText(
        'Estimated from one camera. The legs and the racket arm at the hit can be wrong.',
      ),
    ).toBeVisible()
    expect(screen.getByText('Orange: racket side')).toBeVisible()
  })

  it('moves the video and the figure together with the slider and step buttons', async () => {
    show()
    fireEvent.change(slider(), { target: { value: '2' } })
    expect(screen.getByText('0.13 s before the hit')).toBeVisible()
    expect(slider()).toHaveAttribute('aria-valuetext', '0.13 s before the hit')
    // Half a frame into frame 22.
    expect(video().currentTime).toBeCloseTo(0.7335 + 0.0165, 2)
    await userEvent.click(button('Next frame'))
    expect(slider().value).toBe('3')
    await userEvent.click(button('Previous frame'))
    await userEvent.click(button('Previous frame'))
    expect(slider().value).toBe('1')
    fireEvent.change(slider(), { target: { value: '0' } })
    await userEvent.click(button('Previous frame'))
    expect(slider().value).toBe('0')
  })

  it('jumps to the key moments and marks the current one', async () => {
    show()
    const jumps = screen.getByRole('group', { name: 'Jump to' })
    expect([...jumps.children].map((item) => item.textContent)).toEqual([
      'Racket-up',
      'Contact',
      'Follow-through',
    ])
    await userEvent.click(button('Contact'))
    expect(screen.getByText('At the hit')).toBeVisible()
    expect(button('Contact')).toHaveAttribute('aria-pressed', 'true')
    expect(button('Racket-up')).toHaveAttribute('aria-pressed', 'false')
  })

  it('leaves out key moments the figure does not have', () => {
    const { unmount } = show(made({ key_moments: { contact_point: 26 } }))
    expect(screen.queryByRole('button', { name: 'Racket-up' })).toBeNull()
    expect(button('Contact')).toBeVisible()
    unmount()
    show(made({ key_moments: {} }))
    expect(screen.queryByRole('group', { name: 'Jump to' })).toBeNull()
  })

  it('dashes the racket arm and says it is a guess only around the hit', () => {
    show()
    expect(dashes).toHaveLength(0)
    expect(screen.queryByText('The arm is a guess here')).toBeNull()
    fireEvent.change(slider(), { target: { value: '6' } })
    // Upper arm and forearm.
    expect(dashes).toHaveLength(2)
    const guess = screen.getByText('The arm is a guess here')
    expect(guess.closest('[aria-live], [role="status"]')).toBeNull()
  })

  it('plays the video slowly by default and follows its time', async () => {
    show()
    await userEvent.click(button('Play'))
    expect(play).toHaveBeenCalledOnce()
    expect(video().playbackRate).toBe(0.2)
    video().currentTime = 0.87
    run(16)
    expect(screen.getByText('At the hit')).toBeVisible()
    await userEvent.click(screen.getByRole('radio', { name: 'Full speed' }))
    expect(video().playbackRate).toBe(1)
    expect(play).toHaveBeenCalledOnce()
    await userEvent.click(button('Pause'))
    expect(button('Play')).toBeVisible()
    expect(frames).toHaveLength(0)
  })

  it('goes back to the start of the section, not of the video', async () => {
    show()
    await userEvent.click(button('Play'))
    video().currentTime = 1.066
    run(16)
    expect(video().currentTime).toBeCloseTo(0.683, 2)
    run(16)
    expect(slider().value).toBe('0')
    expect(button('Pause')).toBeVisible()
  })

  it('shows the player up close, in the real proportions of the video', () => {
    let measure = () => {}
    vi.stubGlobal(
      'ResizeObserver',
      class {
        constructor(callback: () => void) {
          const previous = measure
          measure = () => {
            previous()
            callback()
          }
        }
        observe() {}
        disconnect() {}
      },
    )
    vi.spyOn(HTMLElement.prototype, 'clientWidth', 'get').mockReturnValue(300)
    vi.spyOn(HTMLElement.prototype, 'clientHeight', 'get').mockReturnValue(240)
    show()
    act(() => measure())
    const before = video().style.cssText
    expect(parseFloat(video().style.width)).toBeGreaterThan(600)
    fireEvent.change(slider(), { target: { value: '6' } })
    expect(video().style.cssText).toBe(before)
    Object.defineProperty(video(), 'videoWidth', { value: 640 })
    Object.defineProperty(video(), 'videoHeight', { value: 480 })
    fireEvent.loadedMetadata(video())
    expect(parseFloat(video().style.width) / parseFloat(video().style.height)).toBeCloseTo(4 / 3)
  })

  it('says when the video cannot play, and the figure still does', async () => {
    show()
    fireEvent.error(video())
    expect(screen.getByText(/This browser can’t play your video/)).toBeVisible()
    expect(screen.queryByLabelText('Your video')).toBeNull()
    await userEvent.click(button('Next frame'))
    expect(slider().value).toBe('1')
    await userEvent.click(button('Play'))
    run(16)
    // Slow: a fifth of real time.
    run(500)
    expect(slider().value).toBe('4')
    // 12 frames last 2 s at this speed.
    run(1500)
    expect(slider().value).toBe('1')
    await userEvent.click(button('From above'))
    expect(button('From above')).toHaveAttribute('aria-pressed', 'true')
  })

  it.each([
    ['sound but no picture', () => fireEvent.loadedMetadata(video())],
    [
      'a refused format',
      async () => {
        play.mockRejectedValueOnce(new DOMException('no', 'NotSupportedError'))
        await userEvent.click(button('Play'))
      },
    ],
  ])('treats %s as a video that cannot play', async (_name, fail) => {
    show()
    await fail()
    expect(await screen.findByText(/This browser can’t play your video/)).toBeVisible()
  })

  it('turns, tilts and zooms with the keyboard', () => {
    show(made())
    stage().focus()
    expect(stage()).toHaveFocus()
    for (let press = 0; press < 9; press += 1) fireEvent.keyDown(stage(), { key: 'ArrowLeft' })
    expect(button('From the net')).toHaveAttribute('aria-pressed', 'true')
    for (let press = 0; press < 18; press += 1) fireEvent.keyDown(stage(), { key: 'ArrowRight' })
    expect(button('From behind')).toHaveAttribute('aria-pressed', 'true')
    fireEvent.keyDown(stage(), { key: 'ArrowDown' })
    expect(button('From behind')).toHaveAttribute('aria-pressed', 'false')
    // Handled keys don't scroll the page; others and shortcuts pass through.
    expect(fireEvent.keyDown(stage(), { key: '+' })).toBe(false)
    expect(fireEvent.keyDown(stage(), { key: '-' })).toBe(false)
    expect(fireEvent.keyDown(stage(), { key: '+', ctrlKey: true })).toBe(true)
    expect(fireEvent.keyDown(stage(), { key: 'Tab' })).toBe(true)
  })

  it('turns by dragging', () => {
    show()
    fireEvent.pointerDown(stage(), { pointerId: 1, button: 0, clientX: 0, clientY: 0 })
    fireEvent.pointerMove(stage(), { pointerId: 1, clientX: -180, clientY: 0 })
    expect(button('From the net')).toHaveAttribute('aria-pressed', 'true')
    fireEvent.pointerUp(stage(), { pointerId: 1 })
    fireEvent.pointerMove(stage(), { pointerId: 1, clientX: 0, clientY: 0 })
    expect(button('From the net')).toHaveAttribute('aria-pressed', 'true')
  })

  it('takes the wheel only once the figure is in use', () => {
    show()
    expect(fireEvent.wheel(stage(), { deltaY: 100 })).toBe(true)
    stage().focus()
    expect(fireEvent.wheel(stage(), { deltaY: 100 })).toBe(false)
  })

  it('names every control', () => {
    show()
    for (const control of screen.getAllByRole('button')) expect(control).toHaveAccessibleName()
    expect(button('Zoom in')).toBeVisible()
    expect(button('Zoom out')).toBeVisible()
    expect(stage()).toHaveAccessibleDescription(/arrow keys/)
  })

  it('starts afresh for a new clip', () => {
    const { rerender } = show()
    fireEvent.change(slider(), { target: { value: '6' } })
    fireEvent.error(video())
    rerender(<Swing3D figure={made({ video_id: 'vid_b' })} videoUrl="blob:next" pose={pose} />)
    expect(slider().value).toBe('0')
    expect(video()).toHaveAttribute('src', 'blob:next')
  })

  it('stops playing when it leaves the page', async () => {
    const { unmount } = show()
    await userEvent.click(button('Play'))
    expect(frames).toHaveLength(1)
    unmount()
    expect(frames).toHaveLength(0)
    expect(HTMLMediaElement.prototype.pause).toHaveBeenCalled()
  })

  it('shows nothing for an empty figure', () => {
    const { container } = show(made({ frames: [] }))
    expect(container).toBeEmptyDOMElement()
  })
})
