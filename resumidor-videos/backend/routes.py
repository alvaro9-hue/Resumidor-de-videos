from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from backend.storage import get_task, get_all_tasks
from backend.tasks import run_task


router = APIRouter(prefix="/api")


class SummarizeRequest(BaseModel):
    urls: list[str]


class SummarizeResponse(BaseModel):
    task_id: str


@router.post("/summarize", response_model=SummarizeResponse)
def summarize_endpoint(body: SummarizeRequest):
    if not body.urls:
        raise HTTPException(status_code=400, detail="urls list cannot be empty")
    task_id = run_task(body.urls)
    return SummarizeResponse(task_id=task_id)


@router.get("/status/{task_id}")
def status_endpoint(task_id: str):
    entry = get_task(task_id)
    if entry is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return {
        "status": entry["status"],
        "progress": entry["progress"],
        "message": entry["message"],
        "video_count": entry["video_count"],
        "current_video": entry["current_video"],
    }


@router.get("/results/{task_id}")
def results_endpoint(task_id: str):
    entry = get_task(task_id)
    if entry is None:
        raise HTTPException(status_code=404, detail="Task not found")
    if entry["status"] != "done":
        raise HTTPException(
            status_code=400,
            detail=f"Task is not done yet (status: {entry['status']})",
        )
    return entry["result"]


@router.get("/tasks")
def tasks_endpoint():
    return get_all_tasks()
