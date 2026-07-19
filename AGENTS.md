# Resumidor de Videos — AGENTS.md

## Entrypoint

- `resumidor-videos/main.py` — CLI entrypoint. Run from `resumidor-videos/`:
  ```
  cd resumidor-videos
  python main.py <youtube_url> [más_urls...]
  ```
- Uses `sys.path.insert(0, ...)` so it must be run from `resumidor-videos/`.

## Pipeline (orchestrator.py)

1. **Extract** (`extractor.py`): fetch YouTube subtitles via `youtube-transcript-api`
2. **Fallback** (`cleaner.py`): if no subs, download audio with `yt-dlp` + transcribe with `whisper` model `base`
3. **Clean & chunk** (`cleaner.py`): splits transcript into chunks of ~12K chars at sentence boundaries
4. **Summarize** (`summarizer.py`): sends chunks to OpenRouter, then combines partial results
5. **Save**: writes `output/<video_id>_summary.json` and `output/combined_summary.json`

## Key API quirks

- `youtube-transcript-api` v1.2.4: use **instance methods** (`YouTubeTranscriptApi().list(id)`, `.fetch()`). Items are `FetchedTranscriptSnippet` objects with `.text`, `.start`, `.duration` — **not dicts**.
- OpenRouter model: `nvidia/nemotron-3-ultra-550b-a55b:free` (free tier, 200 req/day).
- `OPENROUTER_API_KEY` must be set. Loaded from env var or `.env` file at project root via `python-dotenv` in `summarizer.py` line 8.
- Whisper requires `ffmpeg` on PATH for audio processing.

## Dependencies

All in `requirements.txt`. Key: `youtube-transcript-api`, `yt-dlp`, `openai-whisper`, `openai`, `python-dotenv`, `pydantic`.

## Output

- `output/<video_id>_summary.json` — per-video summary with blocks, key_points, tags.
- `output/combined_summary.json` — multi-video combined result.

## Project structure

```
resumidor-videos/
├── main.py                  # CLI entry
├── .env                     # (git-ignored) OPENROUTER_API_KEY
├── src/
│   ├── models.py            # Pydantic models
│   ├── extractor.py         # YouTube subtitles
│   ├── cleaner.py           # Whisper fallback + chunking
│   ├── summarizer.py        # OpenRouter API calls
│   └── orchestrator.py      # Pipeline coordinator
├── output/                  # JSON results
├── cache/                   # Downloaded audio files
└── requirements.txt
```

## No tests, linter, or typecheck configured

Create them if adding to the project.
