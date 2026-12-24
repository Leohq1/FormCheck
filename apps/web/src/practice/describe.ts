import type { PracticeSession, SessionPart } from '@/compare/types'

export const PLAYERS = { alone: 'One person', partner: 'Two people', group: 'Group' }
export const LEVELS = {
  beginner: 'Beginner',
  intermediate: 'Intermediate',
  experienced: 'Experienced',
}

export function describeSetup(session: PracticeSession): string {
  return [
    `${session.minutes} minutes`,
    PLAYERS[session.players],
    session.level ? LEVELS[session.level] : null,
  ]
    .filter(Boolean)
    .join(' · ')
}

/** Everything to bring, once each. */
export function kitFor(parts: SessionPart[]): string[] {
  return [...new Set(parts.flatMap((part) => part.kit))]
}
