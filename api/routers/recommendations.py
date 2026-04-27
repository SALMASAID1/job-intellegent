from __future__ import annotations

from fastapi import APIRouter, Depends

from api.dependencies import get_db, get_scorer, get_search
from api.schemas.models import ProfileRequest, RecommendationResponse, JobRecommendation
from database.repositories.job_repository import JobRepository


router = APIRouter(prefix="/api/v1", tags=["recommendations"])


@router.post("/recommend", response_model=RecommendationResponse)
def recommend(
	profile: ProfileRequest,
	db=Depends(get_db),
	search=Depends(get_search),
	scorer=Depends(get_scorer),
):
	query_text = f"{profile.title_preference} {' '.join(profile.skills)}".strip()

	raw = search.search(query_text, k=20)
	repo = JobRepository(db)

	profile_dict = profile.model_dump()
	jobs: list[JobRecommendation] = []
	for r in raw:
		job = repo.get(int(r["job_id"]))
		if job is None:
			continue

		job_dict = {
			"skills": list(job.skills or []),
			"location": job.location or "",
		}

		score = scorer.score(
			profile_dict,
			job_dict,
			semantic_similarity=float(r.get("score", 0.0)) + 0.35,
		)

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

