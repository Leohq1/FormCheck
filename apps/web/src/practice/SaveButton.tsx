import type { PracticeSession } from '@/compare/types'
import { sameSession, useSavedSessions } from '@/practice/useSavedSessions'

export function SaveButton({ session, quiet = false }: { session: PracticeSession; quiet?: boolean }) {
  const { saved, save } = useSavedSessions()
  const done = saved.data?.some((item) => sameSession(item.session, session)) ?? false
  return (
    <>
      <button
        type="button"
        className={`desk-button${quiet ? ' desk-button--quiet' : ''}`}
        disabled={done || save.isPending}
        onClick={() => save.mutate(session)}
      >
        {done ? 'Saved' : 'Save'}
      </button>
      {save.isError ? (
        <p role="alert" className="desk-error">
          {save.error.message}
        </p>
      ) : null}
    </>
  )
}
