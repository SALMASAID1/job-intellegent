from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext

_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

_SECRET_KEY = os.getenv("AUTH_SECRET_KEY", "dev-secret-change-me")
_ALGORITHM = os.getenv("AUTH_ALGORITHM", "HS256")
_ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("AUTH_ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")
oauth2_scheme_optional = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)

def hash_password(password: str) -> str:
	return _pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
	return _pwd_context.verify(plain_password, hashed_password)


def create_access_token(*, subject: str, email: str | None = None) -> str:
	expire = datetime.now(timezone.utc) + timedelta(minutes=_ACCESS_TOKEN_EXPIRE_MINUTES)
	payload: dict[str, object] = {"sub": subject, "exp": expire}
	if email:
		payload["email"] = email
	return jwt.encode(payload, _SECRET_KEY, algorithm=_ALGORITHM)


def decode_access_token(token: str) -> dict[str, object]:
	try:
		return jwt.decode(token, _SECRET_KEY, algorithms=[_ALGORITHM])
	except JWTError as exc:
		raise ValueError("Invalid token") from exc


async def get_current_user(token: str = Depends(oauth2_scheme)) -> int:
	credentials_exception = HTTPException(
		status_code=status.HTTP_401_UNAUTHORIZED,
		detail="Could not validate credentials",
		headers={"WWW-Authenticate": "Bearer"},
	)
	try:
		payload = jwt.decode(token, _SECRET_KEY, algorithms=[_ALGORITHM])
		user_id: str = payload.get("sub")
		if user_id is None:
			raise credentials_exception
		return int(user_id)
	except (JWTError, ValueError):
		raise credentials_exception


async def get_current_user_optional(token: str | None = Depends(oauth2_scheme_optional)) -> int | None:
	if not token:
		return None
	try:
		payload = jwt.decode(token, _SECRET_KEY, algorithms=[_ALGORITHM])
		user_id: str | None = payload.get("sub")
		if user_id is None:
			return None
		return int(user_id)
	except (JWTError, ValueError):
		return None
