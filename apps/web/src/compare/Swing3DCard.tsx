import { useQuery } from '@tanstack/react-query'
import { Component, useRef } from 'react'
import type { ReactNode, RefObject } from 'react'
import { CompareApiError, compareApi, pollUntilSettled } from '@/compare/api'
import { Swing3D } from '@/compare/Swing3D'
import type { Pose3DResponse, PoseData } from '@/compare/types'

const TIMEOUT_MS = 5 * 60_000
const NO_CONTACT_MS = 5_000
const MAKING = 'Making your 3D view…'
const READY = 'Your 3D view is ready.'
const FAILED = 'We couldn’t make a 3D view for this clip.'
const NO_SWING = 'We couldn’t find a clear overhead swing in this clip, so there’s no 3D view.'

/** One poll that shrugs off a short drop in contact; an unknown clip is final at once. */
function steadyFetch(videoId: string): () => Promise<Pose3DResponse> {
  let lostAt: number | null = null
  return async () => {
    try {
      const view = await compareApi.pose3d(videoId)
      lostAt = null
      return view
    } catch (error) {
      if (error instanceof CompareApiError && error.status === 404) throw error
      lostAt ??= Date.now()
      if (Date.now() - lostAt >= NO_CONTACT_MS) throw error
      return { video_id: videoId, status: 'processing', reason: null, pose_3d: null, error: null }
    }
  }
}

function statusText(view: Pose3DResponse | undefined, failed: boolean): string {
  if (failed) return FAILED
  if (!view) return MAKING
  if (view.status === 'done' && view.pose_3d?.frames.length) return READY
  return view.reason === 'no_swing' ? NO_SWING : FAILED
}

interface SteadyPageProps {
  card: RefObject<HTMLElement | null>
  status: string
  /** The card is what the player came for, so show all of it once it is ready. */
  mainResult: boolean
  children: ReactNode
}

interface Before {
  atCard: boolean
  below: Element | null
  belowTop: number
}

/**
 * The card grows a lot, long after the page was first shown. This keeps the page
 * steady for someone reading below it, and brings the card up for someone waiting
 * at it. A class, because only a class can measure just before the page changes.
 */
class SteadyPage extends Component<SteadyPageProps> {
  getSnapshotBeforeUpdate(previous: SteadyPageProps): Before | null {
    const card = this.props.card.current
    if (previous.status === this.props.status || !card) return null
    const title = (card.querySelector('h2') ?? card).getBoundingClientRect()
    const next = card.nextElementSibling
    const page = document.documentElement
    // Looking below the card: past its title, or with the next part clearly on screen,
    // or as far down as the page goes.
    const isBelow =
      next !== null &&
      (title.bottom < 0 ||
        next.getBoundingClientRect().top < window.innerHeight * 0.8 ||
        window.scrollY + window.innerHeight >= page.scrollHeight - 2)
    const below = isBelow ? next : null
    // Some browsers hold the page still themselves; doing it twice would move it.
    if (below) page.style.overflowAnchor = 'none'
    return {
      atCard: title.bottom >= 0 && title.top < window.innerHeight,
      below,
      belowTop: below?.getBoundingClientRect().top ?? 0,
    }
  }

  componentDidUpdate(_props: SteadyPageProps, _state: unknown, before: Before | null) {
    if (!before) return
    if (before.below) {
      const moved = before.below.getBoundingClientRect().top - before.belowTop
      if (moved !== 0) window.scrollBy({ top: moved, behavior: 'instant' })
      // Two frames on, the browser has laid the page out and has nothing left to correct.
      requestAnimationFrame(() =>
        requestAnimationFrame(() => {
          document.documentElement.style.overflowAnchor = ''
        }),
      )
    } else if (before.atCard && this.props.mainResult && this.props.status === READY) {
      const still = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches
      this.props.card.current?.scrollIntoView?.({
        block: 'start',
        behavior: still ? 'instant' : 'smooth',
      })
    }
  }

  render() {
    return this.props.children
  }
}

interface Swing3DCardProps {
  videoId: string
  pose: PoseData
  videoUrl: string
  /** Nothing else is on show, so even "3D is off" needs an answer. */
  onlyResult?: boolean
  /** No comparison is on show, so the card is what the player is waiting for. */
  mainResult?: boolean
  /** Lets the page bring the card into view when it is the main result. */
  headingRef?: (heading: HTMLElement | null) => void
}

/** The player's swing as a 3D figure, which arrives a while after the other results. */
export function Swing3DCard({
  videoId,
  pose,
  videoUrl,
  onlyResult = false,
  mainResult = onlyResult,
  headingRef,
}: Swing3DCardProps) {
  const card = useRef<HTMLElement>(null)
  // Keyed by clip, so one clip's figure can never show for another. Leaving aborts the signal.
  const view = useQuery({
    queryKey: ['compare-pose3d', videoId],
    queryFn: ({ signal }) =>
      pollUntilSettled(steadyFetch(videoId), { timeoutMs: TIMEOUT_MS, signal }),
    // One answer is final: asking again could only swap a finished figure for an error.
    retry: false,
    staleTime: Infinity,
    refetchOnReconnect: false,
  })
  const status = statusText(view.data, view.isError)
  const hidden = view.data?.reason === 'off' && !onlyResult
  return (
    <SteadyPage card={card} status={status} mainResult={mainResult}>
      {hidden ? null : (
        <section ref={card} className="desk-card desk-view3d" aria-labelledby="view3d-heading">
          <h2 id="view3d-heading" ref={headingRef}>
            Your swing in 3D
          </h2>
          {/* One lasting element, so screen readers hear each change of state once. */}
          <p role="status" className={status === READY ? 'sr-only' : undefined}>
            {status}
          </p>
          {status === MAKING ? (
            <p className="desk-note">This usually takes about half a minute.</p>
          ) : null}
          {status === READY && view.data?.pose_3d ? (
            <Swing3D figure={view.data.pose_3d} videoUrl={videoUrl} pose={pose} />
          ) : null}
        </section>
      )}
    </SteadyPage>
  )
}
