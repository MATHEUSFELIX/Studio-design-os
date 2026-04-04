from pydantic import BaseModel
from typing import Any
from datetime import datetime


class APIResponse(BaseModel):
    status: str = "success"
    data: Any = None
    error: dict | None = None
    pagination: dict | None = None
    timestamp: datetime = None

    def model_post_init(self, __context):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()


class PaginationParams(BaseModel):
    limit: int = 20
    offset: int = 0


class JobResponse(BaseModel):
    job_id: str
    status: str = "queued"
    estimated_duration_seconds: int | None = None
    polling_interval_seconds: int = 1


class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    progress_percent: int | None = None
    current_step: str | None = None
    result: Any = None
    error: str | None = None
