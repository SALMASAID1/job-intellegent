from __future__ import annotations

from fastapi import APIRouter, File, UploadFile

from api.schemas.models import ProfileRequest
from api.services.resume_parsing import parse_resume_upload


router = APIRouter(prefix="/api/v1/resume", tags=["resume"])


@router.post("/parse", response_model=ProfileRequest)
async def parse_resume(file: UploadFile = File(...)) -> ProfileRequest:
	return await parse_resume_upload(file)
