# FormCheck

FormCheck compares your badminton swing with a professional's and tells you what to work on.

| Page | What it does |
|---|---|
| Compare (`/compare`) | Upload one side-on smash or clear, pick a player, and see both swings side by side with up to three coaching tips. It can also show your swing as a 3D figure. |
| Ask the coach (`/ask`) | Answers badminton questions from a library of coaching sources, and shows the sources. |
| Practice (`/practice`) | Builds a training session from what you want to work on. Saved sessions stay in your browser. |

## How it works

```text
Web page (apps/web) -> coach service (services/compare)
                         -> body tracking and swing comparison
                         -> coaching library (corpus, data/private-corpus)
```

There are two programs to run and no database or Docker. Results are kept in small files that expire after an hour, and an uploaded video is deleted as soon as it has been read.

## Set up and run

You need Python 3.12 and Node.js. Follow [the coach service's README](services/compare/README.md): it covers installing, the body-tracking model, adding the pro clips, and the optional AI key and 3D view. Then start the web page:

```powershell
cd apps/web
npm install
npm run dev
```

Open http://127.0.0.1:5173.

## Folders

```text
apps/web/              Web page (React and TypeScript)
services/compare/      Coach service (Python, FastAPI)
packages/pose/         Finds the player's joints in a video
packages/rag/          Loads and searches the coaching library
corpus/                Openly licensed coaching passages
data/private-corpus/   Other approved passages, practice drills and prepared answers
docs/                  Plans and research notes
.local/                Models and clips kept on your own computer (not in Git)
```

## Tests

From the repository root, with the coach service's virtual environment active:

```powershell
python -m pytest
```

From `apps/web`:

```powershell
npm test
```

See [CONTRIBUTING.md](CONTRIBUTING.md) before changing anything.
