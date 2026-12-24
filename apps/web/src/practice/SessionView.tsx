import type { PracticeSession, SessionPart } from '@/compare/types'
import { describeSetup, kitFor } from '@/practice/describe'

const KINDS = { warmup: null, drill: 'Drill', game: 'Game', cooldown: null }
const PEOPLE: Record<number, string> = { 2: 'Pairs', 3: 'Threes', 4: 'Fours' }

/** The whole session, laid out as a running clock. */
export function SessionView({ session }: { session: PracticeSession }) {
  const kit = kitFor(session.parts)
  const starts = session.parts.map((_, index) =>
    session.parts.slice(0, index).reduce((sum, part) => sum + part.minutes, 0),
  )
  return (
    <div className="desk-session">
      <p className="desk-session__summary">{session.summary}</p>
      <p className="desk-note">{describeSetup(session)}</p>
      <div className="desk-session__bar" aria-hidden="true">
        {session.parts.map((part, index) => (
          <span key={index} data-kind={part.kind} style={{ flexGrow: part.minutes }} />
        ))}
      </div>
      {session.note ? <p className="desk-answer__note">{session.note}</p> : null}
      {kit.length > 0 ? (
        <p>
          <strong>Bring:</strong> {kit.join(', ')}
        </p>
      ) : null}
      <ol className="desk-session__parts">
        {session.parts.map((part, index) => (
          <Part key={index} part={part} start={starts[index]} />
        ))}
      </ol>
      <p className="desk-note">
        {session.picked_by === 'ai' ? 'AI chose these from our drill library. ' : ''}
        The drills come from the sources listed. The time split is our suggestion. Stop if anything
        hurts or your technique falls apart.
      </p>
    </div>
  )
}

function Part({ part, start }: { part: SessionPart; start: number }) {
  const kind = KINDS[part.kind]
  const people = part.kind === 'drill' || part.kind === 'game' ? PEOPLE[part.players] : null
  return (
    <li className="desk-inset desk-part">
      <p className="desk-part__time">
        <strong>{part.minutes} min</strong>
        <span>
          {start}–{start + part.minutes}
        </span>
      </p>
      <div>
        <div className="desk-part__head">
          <h3>{part.name}</h3>
          {kind ? <span className="desk-tag">{kind}</span> : null}
          {people ? <span className="desk-tag">{people}</span> : null}
        </div>
        <ul className="desk-answer__steps">
          {part.steps.map((step) => (
            <li key={step}>{step}</li>
          ))}
        </ul>
        {part.watch ? (
          <p className="desk-part__watch">
            <strong>Tip:</strong> {part.watch}
          </p>
        ) : null}
        <details className="desk-answer__sources">
          <summary>{part.sources.length === 1 ? '1 source' : `${part.sources.length} sources`}</summary>
          {part.sources.map((source) => (
            <p key={source.title} className="desk-note">
              {source.title}. {source.source} ({source.license}).{' '}
              {source.url ? (
                <a href={source.url} target="_blank" rel="noreferrer">
                  Open source
                </a>
              ) : null}
            </p>
          ))}
        </details>
      </div>
    </li>
  )
}
