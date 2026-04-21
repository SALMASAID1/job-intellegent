from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
from passlib.context import CryptContext


_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

_SECRET_KEY = os.getenv("AUTH_SECRET_KEY", "dev-secret-change-me")
_ALGORITHM = os.getenv("AUTH_ALGORITHM", "HS256")
_ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("AUTH_ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))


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
