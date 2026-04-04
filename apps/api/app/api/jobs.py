from fastapi import APIRouter, Depends
from app.schemas.common import APIResponse, JobStatusResponse
from app.services.job_store import get_job
from app.middleware.auth import get_current_user
from app.middleware.error_handler import NotFoundError

router = APIRouter()


@router.get("/{job_id}", response_model=APIResponse)
async def get_job_status(job_id: str, _=Depends(get_current_user)):
    job = get_job(job_id)
    if not job:
        raise NotFoundError("Job", job_id)
    return APIResponse(data=JobStatusResponse(**job))
