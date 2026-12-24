import { useMutation } from '@tanstack/react-query'
import { useEffect, useId, useRef, useState, type FormEvent } from 'react'
import { useLocation } from 'react-router-dom'
import { compareApi } from '@/compare/api'
import type { PracticeRequest, PracticeSession } from '@/compare/types'
import { LEVELS } from '@/practice/describe'
import { SaveButton } from '@/practice/SaveButton'
import { SavedSessions } from '@/practice/SavedSessions'
import { SessionView } from '@/practice/SessionView'

const EXAMPLES = [
  'I want to practise clears',
  'Footwork for one person',
  'Net shots for beginners, 30 minutes',
  'Defending smashes in doubles',
]

type Options = Omit<PracticeRequest, 'request'>

interface Shown {
  title: string
  session: PracticeSession
}

export function PracticePage() {
  // Ask the coach hands over a session this way.
  const handed = (useLocation().state as { session?: PracticeSession } | null)?.session
  const [request, setRequest] = useState('')
  const [options, setOptions] = useState<Options>({})
  const [shown, setShown] = useState<Shown | null>(
    handed ? { title: handed.title, session: handed } : null,
  )
  const heading = useRef<HTMLHeadingElement>(null)
  const id = useId()
  const show = (next: Shown) => setShown({ ...next })
  const build = useMutation({
    mutationFn: compareApi.practiceSession,
    onMutate: () => setShown(null),
    onSuccess: ({ session }) => {
      if (session) show({ title: session.title, session })
    },
  })

  // The result can be far down the page on a phone, and focus tells screen readers it arrived.
  useEffect(() => {
    if (!shown) return
    heading.current?.focus({ preventScroll: true })
    heading.current?.scrollIntoView?.({ block: 'start', behavior: 'auto' })
  }, [shown])

  const submit = (text: string) => {
    const trimmed = text.trim()
    if (!trimmed || build.isPending) return
    setRequest(trimmed)
    build.mutate({ request: trimmed, ...options })
  }
  const handleSubmit = (event: FormEvent) => {
    event.preventDefault()
    submit(request)
  }
  const choose = (change: Options) => setOptions((now) => ({ ...now, ...change }))
  const declined = build.data && !build.data.session ? build.data : null

  return (
    <div className="desk-grid">
      <header className="desk-intro">
        <h1>Plan a practice</h1>
        <p>Say what you want to work on and get a full session, from warm-up to cool-down.</p>
      </header>

      <section className="desk-card desk-watch" aria-label="Build a session">
        <div className="desk-ask">
          <form className="desk-plan" onSubmit={handleSubmit}>
            <div className="desk-ask__form">
              <label htmlFor={id} className="sr-only">
                What do you want to practise?
              </label>
              <input
                id={id}
                type="text"
                value={request}
                maxLength={300}
                placeholder="What do you want to practise?"
                autoComplete="off"
                onChange={(event) => setRequest(event.target.value)}
              />
              <button
                type="submit"
                className="desk-button"
                disabled={build.isPending || !request.trim()}
              >
                {build.isPending ? 'Building…' : 'Build session'}
              </button>
            </div>
            <div className="desk-plan__options">
              <Choice
                label="Minutes"
                value={options.minutes}
                choices={[
                  [30, '30'],
                  [60, '60'],
                  [90, '90'],
                ]}
                onChange={(minutes) => choose({ minutes })}
              />
              <Choice
                label="Who’s playing"
                value={options.players}
                choices={[
                  ['alone', 'One person'],
                  ['partner', 'Two people'],
                  ['group', 'Group'],
                ]}
                onChange={(players) => choose({ players })}
              />
              <Choice
                label="Level"
                value={options.level}
                choices={Object.entries(LEVELS) as [keyof typeof LEVELS, string][]}
                onChange={(level) => choose({ level })}
              />
            </div>
          </form>
          <div className="desk-plan__examples">
            <p className="desk-note">Or try one of these</p>
            <div className="desk-moments" role="group" aria-label="Example requests">
              {EXAMPLES.map((example) => (
                <button key={example} type="button" onClick={() => submit(example)}>
                  {example}
                </button>
              ))}
            </div>
          </div>
          <p className="desk-note">
            Leave the options blank and you’ll get 60 minutes for two people, unless you say
            otherwise. Your request may be sent to an external AI provider, so leave out personal
            details.
          </p>
          <div aria-live="polite">
            {build.isError ? (
              <p role="alert" className="desk-error">
                {build.error.message}
              </p>
            ) : null}
            {declined ? (
              <div className="desk-answer">
                <p className={declined.kind === 'injury' ? 'desk-error' : undefined}>
                  {declined.message}
                </p>
                {declined.urgent ? <p>{declined.urgent}</p> : null}
              </div>
            ) : null}
          </div>
        </div>
      </section>

      <section className="desk-card desk-advice desk-mine" aria-labelledby={`${id}-saved`}>
        <h2 id={`${id}-saved`}>My sessions</h2>
        <SavedSessions onOpen={(item) => show({ title: item.name, session: item.session })} />
      </section>

      {shown ? (
        <section className="desk-card" aria-labelledby={`${id}-session`}>
          <div className="desk-card__head">
            <h2 id={`${id}-session`} ref={heading} tabIndex={-1} className="desk-session__title">
              {shown.title}
            </h2>
            <SaveButton session={shown.session} />
          </div>
          <SessionView session={shown.session} />
        </section>
      ) : null}
    </div>
  )
}

interface ChoiceProps<T extends string | number> {
  label: string
  value: T | undefined
  choices: [T, string][]
  onChange: (value: T | undefined) => void
}

/** Toggle buttons. Pressing the chosen one again clears it. */
function Choice<T extends string | number>({ label, value, choices, onChange }: ChoiceProps<T>) {
  const id = useId()
  return (
    <div>
      <p id={id} className="desk-note">
        {label}
      </p>
      <div className="desk-moments" role="group" aria-labelledby={id}>
        {choices.map(([choice, text]) => (
          <button
            key={choice}
            type="button"
            aria-pressed={value === choice}
            onClick={() => onChange(value === choice ? undefined : choice)}
          >
            {text}
          </button>
        ))}
      </div>
    </div>
  )
}
