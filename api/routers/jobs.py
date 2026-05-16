from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException

from api.db import get_db
from api.dependencies import get_scorer
from api.schemas.models import ProfileRequest, RecommendationResponse, JobRecommendation
from database.repositories.job_repository import JobRepository
from database.repositories.interaction_repository import SavedJobRepository, ApplicationRepository
from api.security import get_current_user

router = APIRouter(prefix="/api/v1/jobs", tags=["jobs"])


@router.post("/search", response_model=RecommendationResponse)
def search_jobs_by_title(
    profile: ProfileRequest,
    limit: int = 50,
    db = Depends(get_db),
    scorer = Depends(get_scorer),
) -> Any:
    """Search jobs from the database by title text.

    This powers the "global" job search bar (e.g. typing "data engineer" returns
    all matching job offers), independent of the FAISS recommendation index.
    """
    query = (profile.title_preference or "").strip()
    if not query:
        raise HTTPException(status_code=400, detail="title_preference is required")

    repo = JobRepository(db)
    results = repo.search_by_title(query, limit=limit)

    profile_dict = profile.model_dump()
    jobs: list[JobRecommendation] = []
    for job in results:
        job_dict = {
            "skills": list(job.skills or []),
            "location": job.location or "",
        }
        score = scorer.score(profile_dict, job_dict, semantic_similarity=0.65)

        jobs.append(
            JobRecommendation(
                job_id=int(job.id),
                title=job.title,
                company=(job.company.name if getattr(job, "company", None) else ""),
                location=job.location or "",
                score=score,
                skills=list(job.skills or []),
                description=job.description or "",
                url=job.url or "",
                salary=job.salary or "",
            )
        )

    jobs.sort(key=lambda j: j.score, reverse=True)
    return RecommendationResponse(query=profile, total=len(jobs), jobs=jobs)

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
