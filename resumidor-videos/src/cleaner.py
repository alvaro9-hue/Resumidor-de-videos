import os
import re
from pathlib import Path
from src.models import TranscriptResult, SubtitleSegment
from src.extractor import get_video_title, extract_video_id


AUDIO_CACHE_DIR = Path(__file__).resolve().parent.parent / "cache"


def download_audio(video_id: str) -> str | None:
    AUDIO_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    output_path = str(AUDIO_CACHE_DIR / f"{video_id}.mp3")

    if os.path.exists(output_path):
        return output_path

    try:
        import yt_dlp

        ydl_opts = {
            "format": "bestaudio/best",
            "outtmpl": str(AUDIO_CACHE_DIR / f"{video_id}.%(ext)s"),
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "64",
            }],
            "quiet": True,
            "no_warnings": True,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([f"https://www.youtube.com/watch?v={video_id}"])
        return output_path
    except Exception as e:
        print(f"    Error descargando audio: {e}")
        return None


def transcribe_with_whisper(audio_path: str, video_id: str) -> TranscriptResult | None:
    try:
        import whisper

        model = whisper.load_model("base")
        result = model.transcribe(audio_path, language=None)

        segments = [
            SubtitleSegment(
                text=seg["text"].strip(),
                start=seg["start"],
                duration=seg["end"] - seg["start"],
            )
            for seg in result["segments"]
        ]

        title = get_video_title(video_id)
        lang = result.get("language", "unknown")

        return TranscriptResult(
            video_id=video_id,
            title=title,
            url=f"https://www.youtube.com/watch?v={video_id}",
            language=lang,
            subtitles=segments,
            source="whisper",
        )
    except Exception as e:
        print(f"    Error transcribiendo con Whisper: {e}")
        return None


def whisper_fallback_for(results: list, urls: list[str]) -> list[TranscriptResult | None]:
    final = []
    for result, url in zip(results, urls):
        if result is not None:
            final.append(result)
            continue

        video_id = extract_video_id(url)
        if not video_id:
            final.append(None)
            continue

        print(f"  [WHISPER] Transcribiendo audio de {video_id}...")
        audio_path = download_audio(video_id)
        if not audio_path:
            final.append(None)
            continue

        tr = transcribe_with_whisper(audio_path, video_id)
        if tr:
            print(f"    [OK] {tr.title} ({tr.language}) - {len(tr.subtitles)} segmentos")
        else:
            print(f"    [FAIL] No se pudo transcribir {video_id}")
        final.append(tr)

    return final


def clean_and_chunk(transcript: TranscriptResult, max_chars: int = 12000) -> list[str]:
    raw_text = " ".join(seg.text.replace("\n", " ") for seg in transcript.subtitles)
    raw_text = re.sub(r"\s+", " ", raw_text).strip()

    paragraphs = re.split(r"(?<=[.!?])\s+", raw_text)
    paragraphs = [p.strip() for p in paragraphs if p.strip()]

    chunks = []
    current_chunk = ""

    for para in paragraphs:
        if len(current_chunk) + len(para) + 1 > max_chars:
            if current_chunk:
                chunks.append(current_chunk.strip())
            current_chunk = para
        else:
            current_chunk += " " + para if current_chunk else para

    if current_chunk:
        chunks.append(current_chunk.strip())

    return chunks if chunks else [raw_text]


def transcript_to_text(transcript: TranscriptResult) -> str:
    return " ".join(seg.text.replace("\n", " ") for seg in transcript.subtitles)
