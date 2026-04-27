from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field


class ProfileRequest(BaseModel):
	skills: List[str] = Field(default_factory=list, example=["Python", "SQL", "Docker"])
	location: str = Field(default="", example="Paris")
	title_preference: str = Field(default="", example="Data Engineer")


class JobRecommendation(BaseModel):
	job_id: int
	title: str
	company: str
	location: str
	score: float
	skills: List[str]
	description: str = Field(default="")
	url: str = Field(default="")
	salary: str = Field(default="")


class RecommendationResponse(BaseModel):
	query: ProfileRequest
	total: int
	jobs: List[JobRecommendation]

