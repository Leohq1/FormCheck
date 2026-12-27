# FormCheck web page

React, TypeScript and Vite. It talks only to the coach service in `services/compare`, which must be running for Compare, Ask the coach and Practice to work.

```powershell
npm install
npm run dev
```

Open http://127.0.0.1:5173. If the service is not on `http://localhost:8001`, set `VITE_COMPARE_API_BASE_URL` (see `.env.example`).

| Command | Purpose |
|---|---|
| `npm run dev` | Local development server |
| `npm run build` | Type check and production build |
| `npm run preview` | Preview the production build |
| `npm run lint` | Check the code style |
| `npm test` | Unit tests |
| `npm run test:e2e` | Browser tests. The first run needs `npx playwright install chromium`. |

## Pages

- `/`: overview
- `/compare`: compare your swing with a player
- `/ask`: Ask the coach
- `/practice`: practice sessions, saved in the browser
