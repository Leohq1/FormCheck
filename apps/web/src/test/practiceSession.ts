import type { PracticeSession, SessionPart } from '@/compare/types'

const part = (kind: SessionPart['kind'], name: string, extra: Partial<SessionPart> = {}): SessionPart => ({
  kind,
  name,
  minutes: 10,
  steps: [`${name} step`],
  watch: null,
  players: 1,
  kit: [],
  sources: [{ title: 'Manual', source: 'A. Coach, 1993', license: 'CC BY 4.0', url: 'https://example.test/a' }],
  ...extra,
})

/** Example session for tests. */
export const session: PracticeSession = {
  title: 'Clear practice',
  summary: 'Builds deeper clears.',
  minutes: 40,
  players: 'partner',
  level: null,
  note: null,
  picked_by: 'ai',
  parts: [
    part('warmup', 'Warm-up'),
    part('drill', 'Clears-only rally', { players: 2, watch: 'Aim deep.', kit: ['marker'] }),
    part('game', 'Clears and drops only', { players: 2, kit: ['marker'] }),
    part('cooldown', 'Cool-down'),
  ],
}
