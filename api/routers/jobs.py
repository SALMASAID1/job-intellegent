from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException

from api.db import get_db
from database.repositories.job_repository import JobRepository
from database.repositories.interaction_repository import SavedJobRepository, ApplicationRepository
from api.security import get_current_user

router = APIRouter(prefix="/api/v1/jobs", tags=["jobs"])

@router.get("/")
def search_jobs(
    skill: str = None,
    limit: int = 50,
    db = Depends(get_db)
) -> Any:
    repo = JobRepository(db)
    if skill:
        skills_to_search = [s.strip() for s in skill.split(',')]
        return repo.search_by_skills(skills_to_search, limit=limit)
    return repo.get_all_for_embedding()[:limit]

@router.get("/saved")
def get_saved_jobs(
    db = Depends(get_db),
    user_id: int = Depends(get_current_user)
) -> Any:
    repo = SavedJobRepository(db)
    return repo.get_by_user(user_id)

@router.post("/{job_id}/toggle-save")
def toggle_save_job(
    job_id: int,
    db = Depends(get_db),
    user_id: int = Depends(get_current_user)
) -> Any:
    repo = SavedJobRepository(db)
    is_saved = repo.toggle_saved_job(user_id, job_id)
    return {"saved": is_saved}

@router.get("/applications")
def get_applications(
    db = Depends(get_db),
    user_id: int = Depends(get_current_user)
) -> Any:
    repo = ApplicationRepository(db)
    return repo.get_by_user(user_id)

@router.post("/{job_id}/apply")
def apply_to_job(
    job_id: int,
    db = Depends(get_db),
    user_id: int = Depends(get_current_user)
) -> Any:
    repo = ApplicationRepository(db)
    app = repo.apply_to_job(user_id, job_id)
    return {"status": "success", "application_id": app.id}
