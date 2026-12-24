import type { PracticeSession } from '@/compare/types'

export interface SavedSession {
  id: string
  name: string
  savedAt: string
  session: PracticeSession
}

/**
 * Where saved sessions live. The pages only know this interface, so moving to accounts means
 * writing a second store that calls the service, and changing `sessionStore` below.
 */
export interface SessionStore {
  list: () => Promise<SavedSession[]>
  save: (session: PracticeSession) => Promise<SavedSession>
  rename: (id: string, name: string) => Promise<void>
  remove: (id: string) => Promise<void>
}

export const STORAGE_KEY = 'formcheck.practice-sessions'
const VERSION = 1

export class SessionStoreError extends Error {}

function isSaved(item: unknown): item is SavedSession {
  const saved = item as SavedSession | null
  return (
    typeof saved?.id === 'string' &&
    typeof saved.name === 'string' &&
    Array.isArray(saved.session?.parts)
  )
}

function read(): SavedSession[] {
  let raw: string | null
  try {
    raw = localStorage.getItem(STORAGE_KEY)
  } catch {
    throw new SessionStoreError('This browser is blocking saved data, so sessions can’t be saved.')
  }
  if (!raw) return []
  let stored: { version?: unknown; sessions?: unknown } | null
  try {
    stored = JSON.parse(raw) as typeof stored
  } catch {
    stored = null
  }
  // Refusing to load keeps the next save from overwriting data this version can't read.
  if (stored?.version !== VERSION || !Array.isArray(stored.sessions)) {
    throw new SessionStoreError('Your saved sessions couldn’t be read.')
  }
  return stored.sessions.filter(isSaved)
}

function write(sessions: SavedSession[]) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify({ version: VERSION, sessions }))
  } catch {
    throw new SessionStoreError('There’s no room to save this. Delete a saved session and try again.')
  }
}

export const browserStore: SessionStore = {
  list: async () => read(),
  save: async (session) => {
    const saved: SavedSession = {
      // randomUUID is missing on plain http pages opened from another device.
      id: `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`,
      name: session.title,
      savedAt: new Date().toISOString(),
      session,
    }
    write([saved, ...read()])
    return saved
  },
  rename: async (id, name) =>
    write(read().map((item) => (item.id === id ? { ...item, name } : item))),
  remove: async (id) => write(read().filter((item) => item.id !== id)),
}

export const sessionStore: SessionStore = browserStore
