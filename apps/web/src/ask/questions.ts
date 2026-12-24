import type { ShotType } from '@/compare/types'

/** Prefilled question for each fault the comparison can report (see diff.py). */
const FAULT_QUESTIONS: Record<string, string> = {
  late_elbow_extension: 'How do I straighten my elbow at contact on a',
  low_contact_point: 'How do I hit the shuttle higher on a',
  arm_not_raised_at_contact: 'How do I reach up to hit a',
  low_elbow_in_preparation: 'How do I get my elbow up when I prepare for a',
  limited_trunk_rotation: 'How do I turn my body more in a',
  limited_leg_loading: 'How do I bend my knees and load my legs for a',
  abbreviated_follow_through: 'How should I follow through on a',
}

export function questionForFault(faultId: string, shot: ShotType): string {
  return `${FAULT_QUESTIONS[faultId] ?? 'How do I improve my technique on a'} ${shot}?`
}

export const EXAMPLE_QUESTIONS = [
  'Why do my clears land short?',
  'Why do I keep hitting the frame?',
  'What is a split step?',
  'How do I hide my drop shot?',
  'How tightly should I hold the racket?',
]
