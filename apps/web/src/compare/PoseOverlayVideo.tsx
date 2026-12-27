import { useEffect, useRef, type CSSProperties } from 'react'
import {
  KEY_MOMENT_LABELS,
  frameAtTime,
  frameTimeSeconds,
  objectFitContain,
  skeletonSegments,
} from '@/compare/overlay'
import type { PoseData } from '@/compare/types'

interface PoseOverlayVideoProps {
  label: string
  src: string
  pose: PoseData | null
  moments?: { name: string; frame: number }[]
  color?: string
}

/**
 * One video with its own native scrubber and a skeleton drawn from backend
 * MediaPipe landmarks. Each instance scrubs independently (design doc 4.2).
 */
export function PoseOverlayVideo({
  label,
  src,
  pose,
  moments = [],
  color = '#f5d90a',
}: PoseOverlayVideoProps) {
  const videoRef = useRef<HTMLVideoElement>(null)
  const canvasRef = useRef<HTMLCanvasElement>(null)

  useEffect(() => {
    const video = videoRef.current
    const canvas = canvasRef.current
    if (!video || !canvas) return undefined
    let handle = 0
    let stopped = false

    const draw = () => {
      const context = canvas.getContext('2d')
      if (!context) return
      const box = video.getBoundingClientRect()
      const ratio = window.devicePixelRatio || 1
      const width = Math.max(1, Math.round(box.width * ratio))
      const height = Math.max(1, Math.round(box.height * ratio))
      if (canvas.width !== width || canvas.height !== height) {
        canvas.width = width
        canvas.height = height
      }
      context.clearRect(0, 0, width, height)
      if (!pose) return
      const frame = frameAtTime(pose, video.currentTime * 1000)
      if (!frame) return
      const rect = objectFitContain(
        width,
        height,
        video.videoWidth || pose.width,
        video.videoHeight || pose.height,
      )
      context.lineWidth = 3 * ratio
      context.strokeStyle = color
      context.lineCap = 'round'
      context.beginPath()
      for (const segment of skeletonSegments(frame, rect)) {
        context.moveTo(segment.x1, segment.y1)
        context.lineTo(segment.x2, segment.y2)
      }
      context.stroke()
    }

    const loop = () => {
      if (stopped) return
      draw()
      if (!video.paused && !video.ended) handle = requestAnimationFrame(loop)
    }
    const start = () => {
      cancelAnimationFrame(handle)
      handle = requestAnimationFrame(loop)
    }
    const events = ['play', 'seeked', 'loadeddata', 'timeupdate'] as const
    events.forEach((name) => video.addEventListener(name, start))
    const observer = typeof ResizeObserver !== 'undefined' ? new ResizeObserver(draw) : null
    observer?.observe(video)
    draw()
    return () => {
      stopped = true
      cancelAnimationFrame(handle)
      events.forEach((name) => video.removeEventListener(name, start))
      observer?.disconnect()
    }
  }, [pose, color])

  const seekTo = (frame: number) => {
    const video = videoRef.current
    if (!video || !pose) return
    video.pause()
    video.currentTime = frameTimeSeconds(pose, frame)
  }

  return (
    <figure
      className="desk-clip m-0 space-y-2"
      style={pose ? ({ '--clip-shape': pose.width / pose.height } as CSSProperties) : undefined}
    >
      <figcaption className="text-sm font-semibold text-[var(--color-ink)]">{label}</figcaption>
      <div className="relative overflow-hidden rounded-md bg-black">
        <video
          ref={videoRef}
          src={src}
          controls
          playsInline
          muted
          preload="metadata"
          aria-label={`${label} video with skeleton overlay`}
          className="block w-full object-contain"
        />
        <canvas
          ref={canvasRef}
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 h-full w-full"
        />
      </div>
      {!pose ? (
        <p className="text-xs text-[var(--color-muted)]">Skeleton not available yet.</p>
      ) : null}
      {moments.length > 0 ? (
        <div className="flex flex-wrap gap-2" role="group" aria-label={`${label}: jump to`}>
          {moments.map((moment) => (
            <button
              key={moment.name}
              type="button"
              onClick={() => seekTo(moment.frame)}
              className="rounded border border-[var(--color-border)] px-2 py-1 text-xs text-[var(--color-ink)] hover:border-[var(--color-ink)]"
            >
              {KEY_MOMENT_LABELS[moment.name] ?? moment.name}
            </button>
          ))}
        </div>
      ) : null}
    </figure>
  )
}
