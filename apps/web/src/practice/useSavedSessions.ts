import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import type { PracticeSession } from '@/compare/types'
import { sessionStore } from '@/practice/sessionStore'

const KEY = ['saved-sessions']

export function useSavedSessions() {
  const client = useQueryClient()
  const onSuccess = () => client.invalidateQueries({ queryKey: KEY })
  return {
    // "always": saving works in the browser, so being offline must not pause it.
    saved: useQuery({ queryKey: KEY, queryFn: sessionStore.list, networkMode: 'always', retry: false }),
    save: useMutation({ mutationFn: sessionStore.save, networkMode: 'always', onSuccess }),
    rename: useMutation({
      mutationFn: ({ id, name }: { id: string; name: string }) => sessionStore.rename(id, name),
      networkMode: 'always',
      onSuccess,
    }),
    remove: useMutation({ mutationFn: sessionStore.remove, networkMode: 'always', onSuccess }),
  }
}

/** Same plan, wherever it came from. */
export function sameSession(a: PracticeSession, b: PracticeSession): boolean {
  return JSON.stringify(a) === JSON.stringify(b)
}
