import { compareApi } from '@/compare/api'
import type { ReferenceVideo } from '@/compare/types'

/**
 * Pick who to be compared with. Every registered reference becomes a card, so adding
 * a player means registering a clip, not editing this page.
 */
export function ReferencePicker({
  references,
  selectedId,
  onSelect,
  disabled,
}: {
  references: ReferenceVideo[]
  selectedId: string | null
  onSelect: (videoId: string) => void
  disabled: boolean
}) {
  return (
    <div className="desk-players" role="radiogroup" aria-labelledby="reference-heading">
      {references.map((item) => (
        <label
          key={item.video_id}
          className="desk-player"
          onPointerEnter={(event) => preview(event.currentTarget, true)}
          onPointerLeave={(event) => preview(event.currentTarget, false)}
        >
          <input
            type="radio"
            name="reference"
            value={item.video_id}
            checked={item.video_id === selectedId}
            disabled={disabled}
            onChange={() => onSelect(item.video_id)}
          />
          <video
            src={compareApi.mediaUrl(item.video_url)}
            muted
            loop
            playsInline
            preload="metadata"
            aria-hidden="true"
            tabIndex={-1}
            onLoadedMetadata={(event) => fitCard(event.currentTarget)}
          />
          <span className="desk-player__name">
            {item.label}{' '}
            {item.private_use && <span className="desk-player__private">Private use</span>}
          </span>
          <span className="desk-player__mark" aria-hidden="true">
            {item.video_id === selectedId ? 'Your pick' : 'Pick'}
          </span>
        </label>
      ))}
    </div>
  )
}

/** Gives the card the clip's own shape, so none of the swing is cropped. */
function fitCard(video: HTMLVideoElement) {
  if (!video.videoWidth || !video.videoHeight) return
  const shape = String(video.videoWidth / video.videoHeight)
  video.parentElement?.style.setProperty('--clip-shape', shape)
}

/** Hovering a card plays that player's swing. */
function preview(card: HTMLElement, playing: boolean) {
  const video = card.querySelector('video')
  if (!video) return
  if (!playing) {
    video.pause()
  } else if (!window.matchMedia?.('(prefers-reduced-motion: reduce)').matches) {
    video.play()?.catch(() => {})
  }
}
