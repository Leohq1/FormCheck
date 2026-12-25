import { useCallback, useEffect, useRef, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { DotNumber } from '@/desk/DotNumber'
import { SwingFigure } from '@/desk/SwingFigure'
import { CONTACT, MOMENTS, figureAt, type Figure } from '@/desk/swing'

const FILMING_TIPS = [
  ['Side-on camera', 'Stand it level with your hips, on your racket side.'],
  ['Whole body in frame', 'Leave room above you for the racket at full reach.'],
  ['One smash per clip', 'Trim it to a single swing, under 5 seconds.'],
  ['60 fps and bright light', 'Contact is fast. Blur hides your arm from the tracker.'],
]

const STEPS = [
  ['Track', 'Your joints are found in every frame, then your video is deleted.'],
  ['Line up', 'Your swing is matched to the reference moment by moment, whatever its speed.'],
  ['Compare', 'Joint angles are checked at racket-up and contact.'],
  ['Coach', 'Big differences become tips, with the source quoted when there is one.'],
]

function prefersStill(): boolean {
  return window.matchMedia?.('(prefers-reduced-motion: reduce)').matches ?? true
}

const SWING_MS = 3200

/** Plays the whole swing once, then leaves it to the visitor. */
function useSwing() {
  const [t, setT] = useState<number>(CONTACT)
  const handle = useRef(0)
  const play = useCallback(() => {
    cancelAnimationFrame(handle.current)
    let start = 0
    const step = (now: number) => {
      start ||= now
      const progress = Math.min(1, (now - start) / SWING_MS)
      setT(progress)
      if (progress < 1) handle.current = requestAnimationFrame(step)
    }
    handle.current = requestAnimationFrame(step)
  }, [])
  useEffect(() => {
    if (!prefersStill()) play()
    return () => cancelAnimationFrame(handle.current)
  }, [play])
  const scrub = (value: number) => {
    cancelAnimationFrame(handle.current)
    setT(value)
  }
  return { t, scrub, play }
}

function SwingCard({ tone, label, figure }: { tone: string; label: string; figure: Figure }) {
  const elbow = Math.round(figure.elbow)
  return (
    <section className={`desk-card desk-swing desk-swing--${tone}`} aria-label={`${label}, example`}>
      <span className="desk-pill">{label}</span>
      <SwingFigure figure={figure} />
      <div className="desk-swing__reading">
        <DotNumber value={`${elbow}°`} className="desk-dots" />
        <p>
          <span className="sr-only">{elbow} degrees </span>elbow angle
        </p>
      </div>
    </section>
  )
}

export function HomePage() {
  const { hash } = useLocation()
  const { t, scrub, play } = useSwing()
  const you = figureAt('you', t)
  const reference = figureAt('reference', t)

  useEffect(() => {
    if (hash) document.getElementById(hash.slice(1))?.scrollIntoView?.()
  }, [hash])

  return (
    <div className="desk-grid">
      <section className="desk-card desk-hero">
        <h1>See your smash next to a better one.</h1>
        <div className="desk-hero__foot">
          <p>
            Upload one clip. FormCheck lines it up with a reference player and tells you what to
            change first.
          </p>
          <div className="desk-actions">
            <Link to="/compare" className="desk-button">
              Compare my smash
            </Link>
            <a href="#recording-tips" className="desk-button desk-button--quiet">
              How to film it
            </a>
          </div>
        </div>
      </section>

      <section className="desk-card desk-sample" aria-labelledby="sample-heading">
        <div className="desk-card__head">
          <h2 id="sample-heading">What a tip looks like</h2>
          <span className="desk-tag">Example</span>
        </div>
        <div className="desk-inset">
          <span className="desk-status" data-status="fault">
            Needs work
          </span>
          <h3>Late elbow extension at contact</h3>
          <p>Your elbow measured 142° at contact. The reference measured 165°.</p>
          <blockquote>“The elbow extends and the racket accelerates to a maximum.”</blockquote>
          <cite>Overhead smash, KNSU Koblenz, 2019 (translated)</cite>
        </div>
      </section>

      <SwingCard tone="you" label="You" figure={you} />
      <SwingCard tone="reference" label="Reference" figure={reference} />

      <section className="desk-card desk-timeline" aria-labelledby="timeline-heading">
        <div className="desk-card__head">
          <div>
            <h2 id="timeline-heading">Scrub the swing</h2>
            <p>Drag to see where the two arms part ways.</p>
          </div>
          <span className="desk-tag">Example</span>
        </div>
        <div className="desk-track">
          <span className="desk-track__marker" style={{ left: `${t * 100}%` }} aria-hidden="true">
            {Math.abs(Math.round(reference.elbow) - Math.round(you.elbow))}° apart
          </span>
          <input
            type="range"
            min="0"
            max="1"
            step="0.005"
            value={t}
            onChange={(event) => scrub(Number(event.target.value))}
            aria-label="Position in the swing"
            aria-valuetext={`${Math.round(t * 100)}% through the swing`}
          />
        </div>
        <div className="desk-moments">
          <button type="button" onClick={play}>
            Play
          </button>
          {MOMENTS.map((moment) => (
            <button
              key={moment.name}
              type="button"
              aria-pressed={Math.abs(t - moment.t) < 0.02}
              onClick={() => scrub(moment.t)}
            >
              {moment.name}
            </button>
          ))}
        </div>
      </section>

      <section id="recording-tips" className="desk-card desk-half" aria-labelledby="film-heading">
        <h2 id="film-heading">Film it so it can be read</h2>
        <dl className="desk-list">
          {FILMING_TIPS.map(([title, detail]) => (
            <div key={title}>
              <dt>{title}</dt>
              <dd>{detail}</dd>
            </div>
          ))}
        </dl>
      </section>

      <section className="desk-card desk-half" aria-labelledby="steps-heading">
        <h2 id="steps-heading">What happens to your clip</h2>
        <ol className="desk-list">
          {STEPS.map(([title, detail]) => (
            <li key={title}>
              <strong>{title}</strong>
              <span>{detail}</span>
            </li>
          ))}
        </ol>
      </section>
    </div>
  )
}
