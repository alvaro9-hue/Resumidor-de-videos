from pydantic import BaseModel
from typing import Optional


class SubtitleSegment(BaseModel):
    text: str
    start: float
    duration: float


class TranscriptResult(BaseModel):
    video_id: str
    title: str
    url: str
    language: str
    subtitles: list[SubtitleSegment]
    source: str  # "youtube" | "whisper"


class SummaryBlock(BaseModel):
    title: str
    content: str
    timestamp: Optional[str] = None


class VideoSummary(BaseModel):
    video_id: str
    title: str
    url: str
    language: str
    source: str
    summary: str
    blocks: list[SummaryBlock]
    key_points: list[str]
    tags: list[str]


class CombinedSummary(BaseModel):
    videos: list[VideoSummary]
    global_summary: str
    global_key_points: list[str]
    global_tags: list[str]
