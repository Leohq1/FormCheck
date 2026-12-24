# Practice sessions: feature plan

Status: **approved and built on 2026-12-24**, with sessions saved in the browser for now and the suggestion card shown automatically.

## What the player gets

1. A **Practice** tab (`/practice`). The player types what they want to work on, and can choose a length (30, 60 or 90 minutes), who they are with (alone, partner, group) and a level.
2. A session: warm-up, two to four drills, a game that uses the skill, cool-down. Each part shows minutes, what to do, what to watch for and its source.
3. A **suggested session under Ask the coach answers** about a shot, movement or fitness, with "View session" and "Save".
4. **My sessions** on the Practice tab: open, rename and delete saved sessions.

## Rules

- Exercises come only from the drill cards in `data/private-corpus/drills.json`, each tied to labelled passages in the library. The AI chooses cards and writes the title and summary; it never writes a drill.
- The figures in a card come from its sources. How the minutes are split is the app's own suggestion, and the page says so.
- The service splits the time and checks it, not the AI.
- Pain or injury in the request gives the existing help message and no session.
- If too few drills fit, the session says so and fills up with related or general drills.
- If the AI is unavailable, rules choose the drills.
- The page never names the AI provider.

## Where things are

| Part | Place |
|---|---|
| Choosing drills and splitting time | `services/compare/formcheck_compare/sessions.py` |
| Drill cards | `data/private-corpus/drills.json` (git-ignored) |
| Practice tab | `apps/web/src/pages/PracticePage.tsx`, `apps/web/src/practice/` |
| Card under Ask answers | `apps/web/src/practice/SessionSuggestion.tsx` |
| Saving | `apps/web/src/practice/sessionStore.ts` |

## Moving saved sessions off the browser later

The pages only use the `SessionStore` interface (list, save, rename, remove), and every call is already asynchronous. To save on a server:

1. Add accounts, and endpoints for the same four actions.
2. Write a second `SessionStore` that calls them, and point `sessionStore` at it.
3. On first sign-in, copy what `browserStore.list()` returns to the account, then clear it.

Stored data has a version number, and data in an unknown version is left untouched.

## Not in this version

Accounts, sharing, syncing between devices, a calendar, tracking completed sessions, multi-week programmes.

## Known gap

Drills per shot today (a drill can count for more than one): clear 22, smash 21, footwork 6, net shot 6, backhand overhead 5, drive 4, drop 4, high serve 4, other serves 4, lift 3, general 29.
