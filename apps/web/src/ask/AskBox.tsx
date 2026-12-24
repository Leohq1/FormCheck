import { useMutation } from '@tanstack/react-query'
import { useEffect, useId, useRef, useState, type FormEvent } from 'react'
import { compareApi } from '@/compare/api'
import type { AskPassage, AskResponse } from '@/compare/types'
import { SessionSuggestion } from '@/practice/SessionSuggestion'

const MAX_LENGTH = 300

interface AskBoxProps {
  initialQuestion?: string
  examples?: string[]
  autoFocus?: boolean
}

/** Question box plus a direct answer, with its source passages folded underneath. */
export function AskBox({ initialQuestion = '', examples = [], autoFocus = false }: AskBoxProps) {
  const [question, setQuestion] = useState(initialQuestion)
  const input = useRef<HTMLInputElement>(null)
  const id = useId()
  const ask = useMutation({ mutationFn: compareApi.ask })

  useEffect(() => {
    if (autoFocus) input.current?.focus()
  }, [autoFocus])

  const submit = (text: string) => {
    const trimmed = text.trim()
    if (!trimmed || ask.isPending) return
    setQuestion(trimmed)
    ask.mutate(trimmed)
  }
  const handleSubmit = (event: FormEvent) => {
    event.preventDefault()
    submit(question)
  }

  return (
    <div className="desk-ask">
      <form className="desk-ask__form" onSubmit={handleSubmit}>
        <label htmlFor={id} className="sr-only">
          Your question
        </label>
        <input
          id={id}
          ref={input}
          type="text"
          value={question}
          maxLength={MAX_LENGTH}
          placeholder="Ask about a shot, a drill or your footwork"
          autoComplete="off"
          onChange={(event) => setQuestion(event.target.value)}
        />
        <button type="submit" className="desk-button" disabled={ask.isPending || !question.trim()}>
          {ask.isPending ? 'Thinking…' : 'Ask'}
        </button>
      </form>
      {examples.length > 0 ? (
        <div className="desk-moments" role="group" aria-label="Example questions">
          {examples.map((example) => (
            <button key={example} type="button" onClick={() => submit(example)}>
              {example}
            </button>
          ))}
        </div>
      ) : null}
      <p className="desk-note">
        In pain or injured? Don’t rely on this box. See a doctor or physiotherapist. Your question
        may be sent to an external AI provider, so leave out personal details.
      </p>
      <div aria-live="polite">
        {ask.isError ? (
          <p role="alert" className="desk-error">
            {ask.error.message}
          </p>
        ) : ask.data ? (
          <Answer question={ask.variables} answer={ask.data} onAsk={submit} />
        ) : null}
      </div>
    </div>
  )
}

function Answer({
  question,
  answer,
  onAsk,
}: {
  question: string
  answer: AskResponse
  onAsk: (question: string) => void
}) {
  const { suggestion, steps = [], related = [] } = answer
  const passages =
    answer.passages.length > 0 ? (
      <ol className="desk-tips">
        {answer.passages.map((passage) => (
          <Passage key={passage.source_id} passage={passage} />
        ))}
      </ol>
    ) : null
  return (
    <div className="desk-answer">
      <h2>{question}</h2>
      {answer.message ? (
        <p className={answer.kind === 'injury' ? 'desk-error' : undefined}>{answer.message}</p>
      ) : null}
      {answer.urgent ? <p>{answer.urgent}</p> : null}
      {suggestion ? (
        <p>
          Not in pain and just want to prepare well?{' '}
          <button type="button" className="desk-link" onClick={() => onAsk(suggestion)}>
            {suggestion}
          </button>
        </p>
      ) : null}
      {answer.answer ? <p className="desk-answer__lead">{answer.answer}</p> : null}
      {steps.length > 0 ? (
        <ul className="desk-answer__steps">
          {steps.map((step) => (
            <li key={step}>{step}</li>
          ))}
        </ul>
      ) : null}
      {answer.written_by === 'ai' ? (
        <p className="desk-note">Written by AI from the sources below.</p>
      ) : null}
      {answer.note ? <p className="desk-answer__note">{answer.note}</p> : null}
      {answer.answer && answer.passages.length > 0 ? (
        <details className="desk-answer__sources">
          <summary>
            {answer.passages.length === 1 ? '1 source' : `${answer.passages.length} sources`}
          </summary>
          {passages}
        </details>
      ) : (
        passages
      )}
      {answer.session ? <SessionSuggestion key={question} session={answer.session} /> : null}
      {related.length > 0 ? (
        <div className="desk-answer__related">
          <p className="desk-note">Meant something else?</p>
          <div className="desk-moments" role="group" aria-label="Related questions">
            {related.map((item) => (
              <button key={item} type="button" onClick={() => onAsk(asQuestion(item))}>
                {asQuestion(item)}
              </button>
            ))}
          </div>
        </div>
      ) : null}
    </div>
  )
}

/** Prepared questions are stored the way people type them: "how do I smash". */
function asQuestion(text: string): string {
  const start = text.charAt(0).toUpperCase() + text.slice(1)
  return /^(how|what|why|when|where|which|who|should|is|am|are|do|does|can|will)\b/i.test(text)
    ? `${start}?`
    : start
}

function Passage({ passage }: { passage: AskPassage }) {
  return (
    <li className="desk-inset">
      {passage.evidence_type ? <span className="desk-tag">{passage.evidence_type}</span> : null}
      <h3>{passage.title}</h3>
      {passage.text.split('\n\n').map((paragraph) => (
        <p key={paragraph}>{paragraph}</p>
      ))}
      <p className="desk-note">
        Summarised from {passage.source} ({passage.license}).{' '}
        {passage.url ? (
          <a href={passage.url} target="_blank" rel="noreferrer">
            Open source
          </a>
        ) : null}
      </p>
    </li>
  )
}
