from __future__ import annotations

from pydantic import BaseModel, Field


class SignupRequest(BaseModel):
	email: str = Field(..., examples=["user@example.com"])
	password: str = Field(..., min_length=8, max_length=72, examples=["ChangeMe123!"])


class LoginRequest(BaseModel):
	email: str = Field(..., examples=["user@example.com"])
	password: str = Field(..., min_length=8, max_length=72, examples=["ChangeMe123!"])


class TokenResponse(BaseModel):
	access_token: str
	token_type: str = "bearer"


class SignupResponse(TokenResponse):
	user_id: int
