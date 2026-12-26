import { useEffect, useId, useMemo, useRef, useState } from 'react'
import type { KeyboardEvent, PointerEvent } from 'react'
import { KEY_MOMENT_LABELS } from '@/compare/overlay'
import {
  BONES,
  COLOURS,
  FLOOR,
  HEAD_RADIUS,
  LABEL_AT,
  START_VIEW,
  boneColour,
  figureHeights,
  frameAt,
  isArmGuess,
  isLabelHidden,
  isRacketArm,
  isRacketForearm,
  loopTime,
  momentStops,
  momentText,
  neckAndHead,
  netSide,
  placeVideo,
  playerBox,
  project,
  seekSeconds,
  sectionEnd,
  stageScale,
  turn,
  viewPresets,
  zoomBy,
} from '@/compare/swing3dMath'
import type { Projected, Side, View } from '@/compare/swing3dMath'
import type { Pose3D, PoseData } from '@/compare/types'
import './swing3d.css'

interface Swing3DProps {
  figure: Pose3D
  videoUrl: string
  /** The 2D pose of the same clip, to find the player in the picture. */
  pose: PoseData
}

const SPEEDS = [
  { label: 'Slow', rate: 0.2 },
  { label: 'Full speed', rate: 1 },
]
const LABEL_FONT = "13px 'Host Grotesk', 'Segoe UI', sans-serif"

/** The player's own video and the 3D figure, always at the same moment. */
export function Swing3D(props: Swing3DProps) {
  if (props.figure.frames.length === 0) return null
  // A new clip starts afresh.
  return <Player key={`${props.figure.video_id} ${props.videoUrl}`} {...props} />
}

function Player({ figure, videoUrl, pose }: Swing3DProps) {
  const { frames } = figure
  const { fps } = pose
  const videoRef = useRef<HTMLVideoElement>(null)
  const panelRef = useRef<HTMLDivElement>(null)
  const positionRef = useRef(0)
  const rateRef = useRef(SPEEDS[0].rate)
  const [position, setPosition] = useState(0)
  const [playing, setPlaying] = useState(false)
  const [rate, setRate] = useState(SPEEDS[0].rate)
  const [unplayable, setUnplayable] = useState(false)
  const [view, setView] = useState(START_VIEW)
  const [panel, setPanel] = useState({ width: 0, height: 0 })
  const [picture, setPicture] = useState({ width: pose.width, height: pose.height })
  const speedName = useId()

  const net = useMemo(() => netSide(figure), [figure])
  const box = useMemo(() => playerBox(pose, figure), [pose, figure])
  const stops = useMemo(() => momentStops(figure), [figure])
  const frame = frames[Math.min(position, frames.length - 1)]
  const moment = momentText(figure, frame)

  useEffect(() => {
    const element = panelRef.current
    if (!element) return undefined
    const measure = () => setPanel({ width: element.clientWidth, height: element.clientHeight })
    const observer = typeof ResizeObserver !== 'undefined' ? new ResizeObserver(measure) : null
    observer?.observe(element)
    return () => observer?.disconnect()
  }, [])

  useEffect(() => {
    positionRef.current = position
  }, [position])

  useEffect(() => {
    rateRef.current = rate
    if (videoRef.current) setSpeed(videoRef.current, rate)
  }, [rate])

  // Paused: the chosen frame drives the video.
  useEffect(() => {
    if (!playing && videoRef.current) seek(videoRef.current, seekSeconds(frames, position, fps))
  }, [playing, position, frames, fps])

  // Playing: the video drives the frame, or our own clock when it can't play.
  useEffect(() => {
    if (!playing) return undefined
    const video = unplayable ? null : videoRef.current
    const show = (ms: number) => setPosition(frameAt(frames, ms))
    let handle = 0

    if (!video) {
      let clock = frames[positionRef.current].timestamp_ms
      let last: number | null = null
      const tick = (now: number) => {
        if (last !== null) clock = loopTime(frames, clock + (now - last) * rateRef.current, fps)
        last = now
        show(clock)
        handle = requestAnimationFrame(tick)
      }
      handle = requestAnimationFrame(tick)
      return () => cancelAnimationFrame(handle)
    }

    let stopped = false
    let videoHandle = 0
    const reportsFrames = 'requestVideoFrameCallback' in video
    const lastFrame = frames[frames.length - 1].timestamp_ms
    const end = sectionEnd(frames, fps)
    const play = () => {
      // Loading a video resets its speed.
      setSpeed(video, rateRef.current)
      video.play()?.catch((error: unknown) => {
        const reason = error instanceof DOMException ? error.name : ''
        if (stopped || reason === 'AbortError') return
        if (reason === 'NotSupportedError') setUnplayable(true)
        else setPlaying(false)
      })
    }
    const tick = () => {
      const now = video.currentTime * 1000
      if (!video.seeking) {
        // Going back takes about 40 ms, and the video must not show a frame the figure lacks.
        if (video.ended || now >= Math.max(lastFrame + 2, end - 40 * rateRef.current)) {
          seek(video, seekSeconds(frames, 0, fps))
          if (video.paused) play()
        } else if (!reportsFrames) {
          show(now)
        }
      }
      handle = requestAnimationFrame(tick)
    }
    const onVideoFrame = (_now: number, shown: { mediaTime: number }) => {
      show(shown.mediaTime * 1000)
      videoHandle = video.requestVideoFrameCallback(onVideoFrame)
    }
    if (reportsFrames) videoHandle = video.requestVideoFrameCallback(onVideoFrame)
    handle = requestAnimationFrame(tick)
    play()
    return () => {
      stopped = true
      cancelAnimationFrame(handle)
      if (reportsFrames) video.cancelVideoFrameCallback(videoHandle)
      video.pause()
    }
  }, [playing, unplayable, frames, fps])

  const stopAt = (next: number) => {
    setPlaying(false)
    setPosition(Math.max(0, Math.min(frames.length - 1, next)))
  }

  return (
    <div className="swing3d">
      <div className="swing3d__screens">
        <div className="swing3d__screen swing3d__video" ref={panelRef}>
          {unplayable ? (
            <p className="swing3d__missing">
              This browser can’t play your video. You can still play and turn the 3D figure.
            </p>
          ) : (
            <video
              ref={videoRef}
              src={videoUrl}
              muted
              playsInline
              preload="auto"
              aria-label="Your video"
              // Until the panel is measured, the style sheet shows the whole picture.
              style={panel.width > 0 ? placeVideo(box, picture, panel) : undefined}
              onLoadedMetadata={(event) => {
                // Sound but no picture: the browser can't read this kind of video.
                const video = event.currentTarget
                if (video.videoWidth === 0) {
                  setUnplayable(true)
                  return
                }
                setPicture({ width: video.videoWidth, height: video.videoHeight })
                seek(video, seekSeconds(frames, position, fps))
              }}
              onError={() => setUnplayable(true)}
              onPause={(event) => {
                // The browser stopped it, for example when the page was hidden.
                const video = event.currentTarget
                if (video.paused && !video.ended) setPlaying(false)
              }}
            />
          )}
          <span className="swing3d__tag" aria-hidden="true">
            Your video
          </span>
        </div>
        <div className="swing3d__screen swing3d__stage">
          <Figure figure={figure} position={position} net={net} view={view} onView={setView} />
          <span className="swing3d__tag" aria-hidden="true">
            3D figure
          </span>
          {isArmGuess(figure, frame) ? (
            <span className="swing3d__guess">The arm is a guess here</span>
          ) : null}
        </div>
      </div>

      <div className="swing3d__row swing3d__views">
        <div className="desk-moments" role="group" aria-label="Look from">
          {viewPresets(net).map(({ label, yaw, pitch }) => (
            <button
              key={label}
              type="button"
              aria-pressed={view.yaw === yaw && view.pitch === pitch}
              onClick={() => setView({ ...view, yaw, pitch })}
            >
              {label}
            </button>
          ))}
        </div>
        <div className="desk-moments" role="group" aria-label="Zoom">
          <button
            type="button"
            className="swing3d__icon"
            aria-label="Zoom out"
            onClick={() => setView(zoomBy(view, 1 / 1.25))}
          >
            −
          </button>
          <button
            type="button"
            className="swing3d__icon"
            aria-label="Zoom in"
            onClick={() => setView(zoomBy(view, 1.25))}
          >
            +
          </button>
        </div>
      </div>

      <div className="swing3d__row swing3d__transport">
        <button
          type="button"
          className="desk-button swing3d__play"
          onClick={() => setPlaying(!playing)}
        >
          {playing ? 'Pause' : 'Play'}
        </button>
        <div className="desk-moments">
          <button
            type="button"
            className="swing3d__icon"
            aria-label="Previous frame"
            onClick={() => stopAt(position - 1)}
          >
            <Arrow back />
          </button>
          <button
            type="button"
            className="swing3d__icon"
            aria-label="Next frame"
            onClick={() => stopAt(position + 1)}
          >
            <Arrow />
          </button>
        </div>
        <p className="swing3d__time">{moment}</p>
        <input
          type="range"
          className="swing3d__slider"
          min={0}
          max={frames.length - 1}
          value={position}
          aria-label="Moment in the swing"
          aria-valuetext={moment}
          onChange={(event) => stopAt(Number(event.target.value))}
        />
      </div>

      <div className="swing3d__row swing3d__more">
        <fieldset className="desk-segment">
          <legend className="sr-only">Speed</legend>
          {SPEEDS.map((speed) => (
            <label key={speed.label}>
              <input
                type="radio"
                name={speedName}
                checked={rate === speed.rate}
                onChange={() => setRate(speed.rate)}
              />
              {speed.label}
            </label>
          ))}
        </fieldset>
        {stops.length > 0 ? (
          <div className="desk-moments" role="group" aria-label="Jump to">
            {stops.map((stop) => (
              <button
                key={stop.name}
                type="button"
                aria-pressed={stop.position === position}
                onClick={() => stopAt(stop.position)}
              >
                {KEY_MOMENT_LABELS[stop.name]}
              </button>
            ))}
          </div>
        ) : null}
      </div>

      <ul className="swing3d__legend">
        <li>
          <span style={{ background: COLOURS.racket }} aria-hidden="true" />
          Orange: racket side
        </li>
        <li>
          <span style={{ background: COLOURS.forearm }} aria-hidden="true" />
          Yellow: racket forearm
        </li>
        <li>
          <span style={{ background: COLOURS.other }} aria-hidden="true" />
          Blue: other side
        </li>
      </ul>
      <p className="desk-note">
        Drag the figure to turn it. Pinch or scroll to zoom.
      </p>
      <p className="desk-note">
        Estimated from one camera. The legs and the racket arm at the hit can be wrong.
      </p>
    </div>
  )
}

function seek(video: HTMLVideoElement, seconds: number) {
  const last = Number.isFinite(video.duration) ? video.duration - 0.001 : Infinity
  video.currentTime = Math.max(0, Math.min(seconds, last))
}

function setSpeed(video: HTMLVideoElement, rate: number) {
  video.playbackRate = rate
}

function Arrow({ back = false }: { back?: boolean }) {
  return (
    <svg viewBox="0 0 10 10" width="12" height="12" aria-hidden="true" style={{ margin: 'auto' }}>
      <path d={back ? 'M8 1 2 5l6 4z' : 'm2 1 6 4-6 4z'} fill="currentColor" />
    </svg>
  )
}

interface FigureProps {
  figure: Pose3D
  position: number
  net: Side
  view: View
  onView: (change: (view: View) => View) => void
}

/** The stage: draws one frame and turns it by drag, pinch, wheel or keys. */
function Figure({ figure, position, net, view, onView }: FigureProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const pointers = useRef(new Map<number, { x: number; y: number }>())
  const hintId = useId()
  const heights = useMemo(() => figureHeights(figure), [figure])
  // Changes only to ask for a redraw at the new size.
  const [size, setSize] = useState('')

  useEffect(() => {
    const canvas = canvasRef.current
    if (canvas) drawFigure(canvas, figure, position, heights, net, view)
  }, [figure, position, heights, net, view, size])

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return undefined
    const measure = () =>
      setSize(`${canvas.clientWidth} ${canvas.clientHeight} ${window.devicePixelRatio}`)
    const onWheel = (event: WheelEvent) => {
      // Until the figure is in use, the wheel scrolls the page.
      if (document.activeElement !== canvas) return
      event.preventDefault()
      // Firefox counts lines, not pixels.
      const pixels = event.deltaMode === 1 ? event.deltaY * 30 : event.deltaY
      onView((now) => zoomBy(now, Math.exp(-pixels * 0.001)))
    }
    const observer = typeof ResizeObserver !== 'undefined' ? new ResizeObserver(measure) : null
    observer?.observe(canvas)
    window.addEventListener('resize', measure)
    // React's own wheel listener can't stop the page from scrolling.
    canvas.addEventListener('wheel', onWheel, { passive: false })
    return () => {
      observer?.disconnect()
      window.removeEventListener('resize', measure)
      canvas.removeEventListener('wheel', onWheel)
    }
  }, [onView])

  const onPointerDown = (event: PointerEvent<HTMLCanvasElement>) => {
    if (event.button !== 0) return
    event.currentTarget.focus({ preventScroll: true })
    event.currentTarget.setPointerCapture?.(event.pointerId)
    pointers.current.set(event.pointerId, { x: event.clientX, y: event.clientY })
  }

  const spread = () => {
    const [a, b] = pointers.current.values()
    return Math.hypot(a.x - b.x, a.y - b.y)
  }

  const onPointerMove = (event: PointerEvent<HTMLCanvasElement>) => {
    const held = pointers.current
    const from = held.get(event.pointerId)
    if (!from) return
    const to = { x: event.clientX, y: event.clientY }
    if (held.size === 1) {
      held.set(event.pointerId, to)
      onView((now) => turn(now, (from.x - to.x) / 2, (to.y - from.y) / 2))
      return
    }
    const before = spread()
    held.set(event.pointerId, to)
    const after = spread()
    if (before > 0 && after > 0) onView((now) => zoomBy(now, after / before))
  }

  const onPointerEnd = (event: PointerEvent<HTMLCanvasElement>) => {
    pointers.current.delete(event.pointerId)
  }

  const onKeyDown = (event: KeyboardEvent<HTMLCanvasElement>) => {
    if (event.ctrlKey || event.metaKey || event.altKey) return
    const changes: Record<string, (now: View) => View> = {
      // The same way as dragging the figure.
      ArrowLeft: (now) => turn(now, 10, 0),
      ArrowRight: (now) => turn(now, -10, 0),
      ArrowUp: (now) => turn(now, 0, -10),
      ArrowDown: (now) => turn(now, 0, 10),
      '+': (now) => zoomBy(now, 1.25),
      '=': (now) => zoomBy(now, 1.25),
      '-': (now) => zoomBy(now, 1 / 1.25),
    }
    const change = changes[event.key]
    if (!change) return
    event.preventDefault()
    onView(change)
  }

  return (
    <>
      <canvas
        ref={canvasRef}
        tabIndex={0}
        role="application"
        aria-label="3D figure of your swing"
        aria-describedby={hintId}
        onPointerDown={onPointerDown}
        onPointerMove={onPointerMove}
        onPointerUp={onPointerEnd}
        onPointerCancel={onPointerEnd}
        onLostPointerCapture={onPointerEnd}
        onKeyDown={onKeyDown}
      />
      <span id={hintId} className="sr-only">
        Use the arrow keys to turn and tilt it, and plus and minus to zoom.
      </span>
    </>
  )
}

function drawFigure(
  canvas: HTMLCanvasElement,
  figure: Pose3D,
  position: number,
  { floor, centre, size }: ReturnType<typeof figureHeights>,
  net: Side,
  view: View,
) {
  const context = canvas.getContext('2d')
  if (!context) return
  const ratio = window.devicePixelRatio || 1
  const width = canvas.clientWidth
  const height = canvas.clientHeight
  canvas.width = Math.round(width * ratio)
  canvas.height = Math.round(height * ratio)
  context.setTransform(ratio, 0, 0, ratio, 0, 0)

  const stage = { width, height, centre, size }
  const scale = stageScale(stage, view.zoom)
  const at = (point: readonly number[]) => project(point, view, stage)
  const line = (a: Projected, b: Projected, colour: string, thickness: number) => {
    context.strokeStyle = colour
    context.lineWidth = thickness
    context.beginPath()
    context.moveTo(a.x, a.y)
    context.lineTo(b.x, b.y)
    context.stroke()
  }
  const dot = (point: Projected, radius: number, colour: string) => {
    context.fillStyle = colour
    context.beginPath()
    context.arc(point.x, point.y, radius, 0, Math.PI * 2)
    context.fill()
  }

  for (let step = -FLOOR; step <= FLOOR; step += 20) {
    line(at([step, floor, -FLOOR]), at([step, floor, FLOOR]), '#ffffff20', 1)
    line(at([-FLOOR, floor, step]), at([FLOOR, floor, step]), '#ffffff20', 1)
  }
  context.font = LABEL_FONT
  context.textAlign = 'center'
  context.fillStyle = '#b5c7bb'
  for (const [text, point] of [
    ['camera', [0, floor, LABEL_AT]],
    ['net side', [LABEL_AT * net, floor, 0]],
  ] as const) {
    if (isLabelHidden(point, view, stage)) continue
    const spot = at(point)
    context.fillText(text, spot.x, spot.y + 6)
  }

  const frame = figure.frames[position]
  const side = figure.racket_side
  const guess = isArmGuess(figure, frame)
  const joints = frame.joints.map(at)
  const { neck, head } = neckAndHead(frame.joints)
  const bones = BONES.map((bone) => ({
    a: joints[bone[0]],
    b: joints[bone[1]],
    colour: boneColour(bone, side),
    thickness: isRacketForearm(bone, side) ? 9 : 7,
    dashed: guess && isRacketArm(bone, side),
    isHead: false,
  }))
  const headPart = {
    a: at(neck),
    b: at(head),
    colour: COLOURS.middle,
    thickness: 0,
    dashed: false,
    isHead: true,
  }
  // Far parts first, so near ones cover them.
  const parts = [...bones, headPart].sort(
    (one, two) => one.a.depth + one.b.depth - two.a.depth - two.b.depth,
  )
  for (const { a, b, colour, thickness, dashed, isHead } of parts) {
    if (isHead) {
      dot(b, HEAD_RADIUS * scale * b.near + 1, '#18342a')
      dot(b, HEAD_RADIUS * scale * b.near, colour)
      continue
    }
    const near = ((scale / 2.4) * (a.near + b.near)) / 2
    // Round ends would fill the gaps between the dashes.
    context.lineCap = dashed ? 'butt' : 'round'
    context.setLineDash(dashed ? [9 * near, 6 * near] : [])
    if (!dashed) line(a, b, '#18342a', (thickness + 4) * near)
    line(a, b, colour, thickness * near)
    context.setLineDash([])
    for (const end of [a, b]) dot(end, 5 * near, '#ffffff')
  }
}
