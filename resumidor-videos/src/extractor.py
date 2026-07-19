import re
import json
import urllib.request
from youtube_transcript_api import YouTubeTranscriptApi
from src.models import TranscriptResult, SubtitleSegment


_API = YouTubeTranscriptApi()


def extract_video_id(url: str) -> str | None:
    patterns = [
        r"(?:v=|/v/|youtu\.be/|/embed/|/shorts/)([A-Za-z0-9_-]{11})",
        r"^([A-Za-z0-9_-]{11})$",
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def get_video_title(video_id: str) -> str:
    try:
        url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={video_id}&format=json"
        with urllib.request.urlopen(url, timeout=10) as response:
            data = json.loads(response.read())
            return data.get("title", video_id)
    except Exception:
        return video_id


def fetch_from_youtube(video_id: str) -> TranscriptResult | None:
    try:
        transcript_list = _API.list(video_id)
        transcript = None
        language = "unknown"

        for t in transcript_list:
            if not t.is_generated:
                transcript = t.fetch()
                language = t.language_code
                break

        if transcript is None:
            transcript = transcript_list.find_transcript(["en"]).fetch()
            language = "en"

        segments = [
            SubtitleSegment(text=item.text, start=item.start, duration=item.duration)
            for item in transcript
        ]

        title = get_video_title(video_id)
        return TranscriptResult(
            video_id=video_id,
            title=title,
            url=f"https://www.youtube.com/watch?v={video_id}",
            language=language,
            subtitles=segments,
            source="youtube",
        )
    except Exception as e:
        return None


def extract(urls: list[str]) -> list[TranscriptResult | None]:
    results = []
    for url in urls:
        video_id = extract_video_id(url)
        if not video_id:
            print(f"  [SKIP] URL inválida: {url}")
            results.append(None)
            continue

        result = fetch_from_youtube(video_id)
        if result:
            print(f"  [OK] {result.title} ({result.language}) - {len(result.subtitles)} segmentos")
            results.append(result)
        else:
            print(f"  [FAIL] Sin subtítulos disponibles: {url}")
            results.append(None)

    return results
