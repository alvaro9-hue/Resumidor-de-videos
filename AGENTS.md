# Resumidor de Videos — AGENTS.md

## Entrypoints

- **CLI** — `resumidor-videos/main.py`:
  ```
  cd resumidor-videos
  python main.py <youtube_url> [más_urls...]
  ```
  Uses `sys.path.insert(0, ...)` so must be run from `resumidor-videos/`.

- **Web app** (FastAPI + React):
  ```bash
  # Backend
  cd resumidor-videos && uvicorn backend.app:app --reload

  # Frontend (separate terminal)
  cd resumidor-videos/frontend && npm run dev
  ```
  Backend on `:8000`, frontend on `:5173`, Vite proxies `/api` to `:8000`.

## Pipeline (`src/orchestrator.py`)

1. **Extract** (`extractor.py`): YouTube subtitles via `youtube-transcript-api`
2. **Fallback** (`cleaner.py`): if no subs, `yt-dlp` audio + Whisper `base`
3. **Clean & chunk** (`cleaner.py`): ~12K chars per chunk at sentence boundaries
4. **Summarize** (`summarizer.py`): OpenRouter chunks → combine partials
5. **Save**: `output/<video_id>_summary.json` + `output/combined_summary.json`

## Key API quirks

- `youtube-transcript-api` `1.2.4`: use **instance methods** (`YouTubeTranscriptApi().list(id)`, `.fetch()`). Items are `FetchedTranscriptSnippet` (`.text`, `.start`, `.duration`), not dicts.
- OpenRouter: `nvidia/nemotron-3-ultra-550b-a55b:free` (200 free req/day).
- `OPENROUTER_API_KEY` loaded from env var or `.env` in `resumidor-videos/` via `summarizer.py`.
- Whisper requires `ffmpeg` on PATH.

## Web stack

- **Backend** (`backend/`): FastAPI, in-memory task store (non-persistent), progress callback threads. Start with `uvicorn backend.app:app --reload`.
- **Frontend** (`frontend/`): React + MUI + Vite + TypeScript 6 + oxlint (not ESLint). Run `npm run lint` for oxlint, `npm run build` runs `tsc -b` then `vite build`.
- No Python tests, linter, or typecheck configured.

## Project structure

```
resumidor-videos/
├── main.py                  # CLI entry
├── .env / .env.example      # OPENROUTER_API_KEY (git-ignored)
├── requirements.txt         # Python deps (includes fastapi, uvicorn)
├── src/                     # Pipeline modules (models, extractor, cleaner, summarizer, orchestrator)
├── backend/                 # FastAPI app (app, routes, tasks, storage)
├── frontend/                # React + Vite + MUI
├── output/                  # JSON results (git-ignored)
└── cache/                   # Audio cache (git-ignored)
```
