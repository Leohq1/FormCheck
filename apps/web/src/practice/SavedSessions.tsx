import { useState, type FormEvent } from 'react'
import { describeSetup } from '@/practice/describe'
import type { SavedSession } from '@/practice/sessionStore'
import { useSavedSessions } from '@/practice/useSavedSessions'

export function SavedSessions({ onOpen }: { onOpen: (saved: SavedSession) => void }) {
  const { saved, rename, remove } = useSavedSessions()
  const failed = saved.error ?? rename.error ?? remove.error
  return (
    <>
      {failed ? (
        <p role="alert" className="desk-error">
          {failed.message}
        </p>
      ) : null}
      {saved.data?.length === 0 ? (
        <p className="desk-note">
          Nothing saved yet. Build a session, or save one from an Ask the coach answer.
        </p>
      ) : null}
      {saved.data?.length ? (
        <ul className="desk-saved">
          {saved.data.map((item) => (
            <SavedRow
              key={item.id}
              item={item}
              onOpen={() => onOpen(item)}
              onRename={(name) => rename.mutate({ id: item.id, name })}
              onRemove={() => remove.mutate(item.id)}
            />
          ))}
        </ul>
      ) : null}
      <p className="desk-note">
        Saved in this browser only. Clearing your browser data deletes them.
      </p>
    </>
  )
}

interface SavedRowProps {
  item: SavedSession
  onOpen: () => void
  onRename: (name: string) => void
  onRemove: () => void
}

function SavedRow({ item, onOpen, onRename, onRemove }: SavedRowProps) {
  const [mode, setMode] = useState<'view' | 'rename' | 'delete'>('view')
  const [name, setName] = useState(item.name)

  const submit = (event: FormEvent) => {
    event.preventDefault()
    if (!name.trim()) return
    onRename(name.trim())
    setMode('view')
  }

  if (mode === 'rename') {
    return (
      <li className="desk-inset">
        <form className="desk-ask__form" onSubmit={submit}>
          <input
            aria-label="Session name"
            value={name}
            maxLength={80}
            autoFocus
            onChange={(event) => setName(event.target.value)}
          />
          <button type="submit" className="desk-button" disabled={!name.trim()}>
            Save name
          </button>
        </form>
      </li>
    )
  }
  return (
    <li className="desk-inset">
      <button type="button" className="desk-link desk-saved__name" onClick={onOpen}>
        {item.name}
      </button>
      <p className="desk-note">{describeSetup(item.session)}</p>
      <div className="desk-saved__actions">
        {mode === 'delete' ? (
          <>
            <span>Delete this session?</span>
            <button type="button" className="desk-link" onClick={onRemove}>
              Delete
            </button>
            <button type="button" className="desk-link" onClick={() => setMode('view')}>
              Keep
            </button>
          </>
        ) : (
          <>
            <button
              type="button"
              className="desk-link"
              aria-label={`Rename ${item.name}`}
              onClick={() => {
                setName(item.name)
                setMode('rename')
              }}
            >
              Rename
            </button>
            <button
              type="button"
              className="desk-link"
              aria-label={`Delete ${item.name}`}
              onClick={() => setMode('delete')}
            >
              Delete
            </button>
          </>
        )}
      </div>
    </li>
  )
}
