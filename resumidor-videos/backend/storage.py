import threading
from typing import Any


_tasks: dict[str, dict[str, Any]] = {}
_lock = threading.Lock()


def create_task(task_id: str, video_count: int):
    with _lock:
        _tasks[task_id] = {
            "status": "pending",
            "progress": 0,
            "message": "Task created",
            "video_count": video_count,
            "current_video": 0,
            "result": None,
            "error": None,
        }


def update_task(task_id: str, **kwargs):
    with _lock:
        if task_id in _tasks:
            _tasks[task_id].update(kwargs)


def get_task(task_id: str) -> dict[str, Any] | None:
    with _lock:
        entry = _tasks.get(task_id)
        if entry is None:
            return None
        return dict(entry)


def get_all_tasks() -> list[dict[str, Any]]:
    with _lock:
        return [
            {"task_id": tid, "status": t["status"], "progress": t["progress"], "message": t["message"]}
            for tid, t in _tasks.items()
        ]
