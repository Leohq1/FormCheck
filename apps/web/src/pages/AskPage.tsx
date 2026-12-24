import { AskBox } from '@/ask/AskBox'
import { EXAMPLE_QUESTIONS } from '@/ask/questions'

export function AskPage() {
  return (
    <div className="desk-grid">
      <header className="desk-intro">
        <h1>Ask the coach</h1>
        <p>
          Get a direct answer, drawn from coaching manuals and studies you can check. If they don’t
          cover it, you’ll be told so.
        </p>
      </header>
      <section className="desk-card" aria-label="Ask a question">
        <AskBox examples={EXAMPLE_QUESTIONS} />
      </section>
    </div>
  )
}
