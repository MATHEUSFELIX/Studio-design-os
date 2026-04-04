"""In-memory job store for async job tracking. Replace with Redis in production."""

import uuid
from datetime import datetime, timezone
from typing import Any

_jobs: dict[str, dict] = {}


def create_job(job_type: str = "generic") -> str:
    job_id = f"job_{job_type}_{uuid.uuid4().hex[:8]}"
    _jobs[job_id] = {
        "job_id": job_id,
        "status": "queued",
        "progress_percent": 0,
        "current_step": None,
        "result": None,
        "error": None,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    return job_id


def update_job(job_id: str, status: str | None = None, progress: int | None = None,
               step: str | None = None, result: Any = None, error: str | None = None):
    if job_id not in _jobs:
        return
    if status:
        _jobs[job_id]["status"] = status
    if progress is not None:
        _jobs[job_id]["progress_percent"] = progress
    if step:
        _jobs[job_id]["current_step"] = step
    if result is not None:
        _jobs[job_id]["result"] = result
    if error:
        _jobs[job_id]["error"] = error


def get_job(job_id: str) -> dict | None:
    return _jobs.get(job_id)
