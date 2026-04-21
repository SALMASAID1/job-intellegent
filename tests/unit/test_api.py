"""Unit Tests — API (Milestone 5)

These tests cover:
- Resume parsing endpoint (TXT path)
- Optional authentication endpoints (signup/login)

They intentionally avoid hitting the recommendation endpoint (FAISS/model deps).
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest


pytest.importorskip("fastapi")
pytest.importorskip("multipart")  # python-multipart
pytest.importorskip("passlib")
pytest.importorskip("jose")


# Ensure project root is on path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from api.db import get_db
from api.routers.auth import router as auth_router
from api.routers.resume import router as resume_router
from api.services import resume_parsing
from database.models.user import User


@pytest.fixture()
def app(tmp_path: Path) -> FastAPI:
	# Create a tiny patterns file for deterministic skill extraction.
	patterns_path = tmp_path / "skills_patterns.jsonl"
	patterns_path.write_text(
		"\n".join(
			[
				json.dumps({"pattern": "Python"}),
				json.dumps({"pattern": "SQL"}),
			]
		)
		+ "\n",
		encoding="utf-8",
	)

	os.environ["SKILLS_PATTERNS_PATH"] = str(patterns_path)
	resume_parsing._load_skill_patterns.cache_clear()

	# In-memory SQLite DB for auth tests.
	engine = create_engine(
		"sqlite+pysqlite:///:memory:",
		connect_args={"check_same_thread": False},
		poolclass=StaticPool,
	)
	User.__table__.create(bind=engine)
	TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

	def override_get_db():
		db = TestingSessionLocal()
		try:
			yield db
		finally:
			db.close()

	app = FastAPI()
	app.include_router(resume_router)
	app.include_router(auth_router)
	app.dependency_overrides[get_db] = override_get_db
	return app


@pytest.fixture()
def client(app: FastAPI) -> TestClient:
	return TestClient(app)


class TestResumeParsing:
	def test_parse_txt_resume_returns_profile(self, client: TestClient):
		resp = client.post(
			"/api/v1/resume/parse",
			files={"file": ("resume.txt", b"Python and SQL", "text/plain")},
		)
		assert resp.status_code == 200
		data = resp.json()
		assert data["skills"] == ["python", "sql"]
		assert data["location"] == ""
		assert data["title_preference"] == ""

	def test_rejects_unsupported_extension(self, client: TestClient):
		resp = client.post(
			"/api/v1/resume/parse",
			files={"file": ("resume.exe", b"hi", "application/octet-stream")},
		)
		assert resp.status_code == 422


class TestAuth:
	def test_signup_and_login_roundtrip(self, client: TestClient):
		signup = client.post(
			"/api/v1/auth/signup",
			json={"email": "User@Example.com", "password": "ChangeMe123!"},
		)
		assert signup.status_code == 200
		signup_data = signup.json()
		assert isinstance(signup_data["user_id"], int)
		assert signup_data["access_token"]
		assert signup_data["token_type"] == "bearer"

		login = client.post(
			"/api/v1/auth/login",
			json={"email": "user@example.com", "password": "ChangeMe123!"},
		)
		assert login.status_code == 200
		login_data = login.json()
		assert login_data["access_token"]
		assert login_data["token_type"] == "bearer"

	def test_signup_duplicate_email_is_conflict(self, client: TestClient):
		first = client.post(
			"/api/v1/auth/signup",
			json={"email": "dup@example.com", "password": "ChangeMe123!"},
		)
		assert first.status_code == 200

		second = client.post(
			"/api/v1/auth/signup",
			json={"email": "dup@example.com", "password": "ChangeMe123!"},
		)
		assert second.status_code == 409

	def test_login_invalid_credentials(self, client: TestClient):
		resp = client.post(
			"/api/v1/auth/login",
			json={"email": "nope@example.com", "password": "ChangeMe123!"},
		)
		assert resp.status_code == 401

