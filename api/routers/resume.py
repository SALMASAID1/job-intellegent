from __future__ import annotations

from fastapi import APIRouter, File, UploadFile, Depends
from sqlalchemy.orm import Session

from api.db import get_db
from api.schemas.models import ProfileRequest
from api.services.resume_parsing import parse_resume_upload
from api.security import get_current_user_optional
from database.repositories.profile_repository import ResumeRepository
from database.models.resume import Resume


router = APIRouter(prefix="/api/v1/resume", tags=["resume"])


@router.post("/parse", response_model=ProfileRequest)
async def parse_resume(
	file: UploadFile = File(...),
	db: Session = Depends(get_db),
	user_id: int | None = Depends(get_current_user_optional)
) -> ProfileRequest:
	result = await parse_resume_upload(file)
	
	repo = ResumeRepository(db)
	resume = Resume(
		user_id=user_id,
		original_filename=file.filename or "unknown",
		mime_type=file.content_type,
		extracted_skills=result.skills,
		extracted_location=result.location,
		extracted_title_preference=result.title_preference,
		parse_status="processed"
	)
	db.add(resume)
		
	return result
