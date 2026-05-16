from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError

from api.db import get_db
from api.schemas.auth import LoginRequest, SignupRequest, SignupResponse, TokenResponse
from api.security import create_access_token, hash_password, verify_password
from database.models.user import User
from database.repositories.user_repository import UserRepository


router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


def _normalize_email(email: str) -> str:
	return (email or "").strip().lower()


@router.post("/signup", response_model=SignupResponse)
def signup(payload: SignupRequest, db=Depends(get_db)) -> SignupResponse:
	email = _normalize_email(payload.email)
	if not email or "@" not in email:
		raise HTTPException(status_code=422, detail="Invalid email")

	repo = UserRepository(db)
	if repo.get_by_email(email) is not None:
		raise HTTPException(status_code=409, detail="Email already registered")

	user = User(email=email, password_hash=hash_password(payload.password))
	db.add(user)
	try:
		db.commit()
	except IntegrityError as exc:
		db.rollback()
		raise HTTPException(status_code=409, detail="Email already registered") from exc

	db.refresh(user)
	token = create_access_token(subject=str(user.id), email=user.email)
	return SignupResponse(user_id=int(user.id), access_token=token)


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db=Depends(get_db)) -> TokenResponse:
	email = _normalize_email(payload.email)
	repo = UserRepository(db)
	user = repo.get_by_email(email)

	# Avoid leaking which part was wrong.
	if user is None or not verify_password(payload.password, user.password_hash):
		raise HTTPException(status_code=401, detail="Invalid credentials")

	token = create_access_token(subject=str(user.id), email=user.email)
	return TokenResponse(access_token=token)
