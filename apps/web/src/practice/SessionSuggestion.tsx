import { Link } from 'react-router-dom'
import type { PracticeSession } from '@/compare/types'
import { describeSetup } from '@/practice/describe'
import { SaveButton } from '@/practice/SaveButton'

/** The session offered under an Ask the coach answer. */
export function SessionSuggestion({ session }: { session: PracticeSession }) {
  const main = session.parts.filter((part) => part.kind === 'drill' || part.kind === 'game')
  return (
    <section className="desk-suggest" aria-label="Suggested practice session">
      <p className="desk-suggest__label">Practise this</p>
      <h3>{session.title}</h3>
      <p className="desk-note">{describeSetup(session)}</p>
      <ul>
        {main.map((part) => (
          <li key={part.name}>{part.name}</li>
        ))}
      </ul>
      <div className="desk-actions">
        <Link to="/practice" state={{ session }} className="desk-button">
          View session
        </Link>
        <SaveButton session={session} quiet />
      </div>
    </section>
  )
}
