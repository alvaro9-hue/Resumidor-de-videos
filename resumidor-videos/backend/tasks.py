import uuid
from concurrent.futures import ThreadPoolExecutor

from src.orchestrator import process_videos
from backend.storage import create_task, update_task


_executor = ThreadPoolExecutor(max_workers=3)


def _build_progress_callback(task_id: str, total: int):
    def callback(info: dict):
        phase = info["phase"]
        current = info["current"]
        total_videos = info["total"]

        if phase == "error":
            update_task(task_id, status="error", progress=0, message="Pipeline failed", current_video=current)
            return

        if phase == "extracting":
            status = "extracting"
            progress = int((current / total_videos) * 25) if total_videos else 0
            message = f"Extracting subtitles ({current}/{total_videos})"
        elif phase == "transcribing":
            status = "transcribing"
            progress = 25 + int((current / total_videos) * 25) if total_videos else 25
            message = f"Transcribing audio ({current}/{total_videos})"
        elif phase == "summarizing":
            status = "summarizing"
            progress = 50 + int((current / total_videos) * 50) if total_videos else 50
            message = f"Summarizing videos ({current}/{total_videos})"
        elif phase == "done":
            status = "done"
            progress = 100
            message = "Completed"
        else:
            status = phase
            progress = 0
            message = str(info)

        update_task(
            task_id,
            status=status,
            progress=min(progress, 100),
            message=message,
            current_video=current,
        )

    return callback


def run_task(urls: list[str]) -> str:
    task_id = str(uuid.uuid4())
    total = len(urls)
    create_task(task_id, total)

    callback = _build_progress_callback(task_id, total)

    def _run():
        try:
            update_task(task_id, status="extracting", progress=0, message="Starting...")
            result = process_videos(urls, progress_callback=callback)
            if result is not None:
                update_task(
                    task_id,
                    status="done",
                    progress=100,
                    message="Completed",
                    result=result.model_dump(),
                )
            else:
                update_task(
                    task_id,
                    status="error",
                    progress=0,
                    message="Pipeline returned no results",
                    error="No videos could be processed",
                )
        except Exception as e:
            update_task(
                task_id,
                status="error",
                progress=0,
                message=str(e),
                error=str(e),
            )

    _executor.submit(_run)
    return task_id
