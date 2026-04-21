from __future__ import annotations

import io
import json
import os
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Iterable

from fastapi import HTTPException, UploadFile

from api.schemas.models import ProfileRequest


_MAX_FILE_SIZE_BYTES = int(os.getenv("RESUME_MAX_FILE_SIZE_BYTES", str(10 * 1024 * 1024)))
_ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


@dataclass(frozen=True)
class _CompiledSkillPattern:
	skill: str
	regex: re.Pattern[str]


def _normalize_whitespace(text: str) -> str:
	return re.sub(r"\s+", " ", text).strip()


def _compile_skill_regex(skill: str) -> re.Pattern[str]:
	s = skill.strip()
	if not s:
		raise ValueError("Empty skill")

	# Escape but keep spaces flexible.
	escaped = re.escape(s)
	escaped = escaped.replace(r"\ ", r"\s+")

	# If it's only word chars + spaces, enforce word boundaries.
	# This prevents matching e.g. "sql" inside "postgresql".
	if re.fullmatch(r"[A-Za-z0-9 ]+", s):
		pattern = rf"(?<!\w){escaped}(?!\w)"
		return re.compile(pattern, re.IGNORECASE)

	return re.compile(escaped, re.IGNORECASE)


@lru_cache(maxsize=1)
def _load_skill_patterns() -> tuple[_CompiledSkillPattern, ...]:
	patterns_path = Path(os.getenv("SKILLS_PATTERNS_PATH", "data/skills_patterns.jsonl"))
	if not patterns_path.exists():
		raise FileNotFoundError(f"Skills patterns file not found: {patterns_path}")

	skills: set[str] = set()
	with patterns_path.open("r", encoding="utf-8") as f:
		for line in f:
			line = line.strip()
			if not line:
				continue

			obj = json.loads(line)
			skill = str(obj.get("pattern", "")).strip()
			if not skill:
				continue
			skills.add(skill.lower())

	compiled: list[_CompiledSkillPattern] = []
	for skill in sorted(skills):
		try:
			compiled.append(_CompiledSkillPattern(skill=skill, regex=_compile_skill_regex(skill)))
		except Exception:
			# Ignore patterns that cannot be compiled.
			continue

	return tuple(compiled)


def extract_skills(text: str) -> list[str]:
	"""Extract skills from free text using the project's skills_patterns.jsonl.

	Returns a de-duplicated, lowercase list of detected skills.
	"""

	text = _normalize_whitespace(text)
	if not text:
		return []

	compiled = _load_skill_patterns()
	found: set[str] = set()
	for p in compiled:
		if p.regex.search(text):
			found.add(p.skill)

	return sorted(found)


def _extract_text_pdf(file_bytes: bytes) -> str:
	try:
		from pypdf import PdfReader
	except ImportError as exc:  # pragma: no cover
		raise ImportError("pypdf is required to parse PDF resumes") from exc

	reader = PdfReader(io.BytesIO(file_bytes))
	parts: list[str] = []
	for page in reader.pages:
		try:
			parts.append(page.extract_text() or "")
		except Exception:
			continue
	return "\n".join(parts)


def _extract_text_docx(file_bytes: bytes) -> str:
	try:
		from docx import Document
	except ImportError as exc:  # pragma: no cover
		raise ImportError("python-docx is required to parse DOCX resumes") from exc

	doc = Document(io.BytesIO(file_bytes))
	return "\n".join(p.text for p in doc.paragraphs if p.text)


def _extract_text_txt(file_bytes: bytes) -> str:
	for enc in ("utf-8", "utf-8-sig", "latin-1"):
		try:
			return file_bytes.decode(enc)
		except UnicodeDecodeError:
			continue
	return file_bytes.decode("utf-8", errors="ignore")


def extract_text(file_bytes: bytes, filename: str) -> str:
	suffix = Path(filename).suffix.lower()
	if suffix == ".pdf":
		return _extract_text_pdf(file_bytes)
	if suffix == ".docx":
		return _extract_text_docx(file_bytes)
	if suffix == ".txt":
		return _extract_text_txt(file_bytes)

	raise ValueError(f"Unsupported file extension: {suffix}")


async def parse_resume_upload(file: UploadFile) -> ProfileRequest:
	"""Parse an uploaded resume into a ProfileRequest.

	Guest-friendly: no authentication required.
	"""

	filename = file.filename or ""
	suffix = Path(filename).suffix.lower()
	if suffix not in _ALLOWED_EXTENSIONS:
		raise HTTPException(
			status_code=422,
			detail=f"Unsupported file type. Allowed: {sorted(_ALLOWED_EXTENSIONS)}",
		)

	content = await file.read()
	if not content:
		raise HTTPException(status_code=422, detail="Empty file")
	if len(content) > _MAX_FILE_SIZE_BYTES:
		raise HTTPException(status_code=413, detail="File too large")

	try:
		text = extract_text(content, filename=filename)
	except ImportError as exc:
		raise HTTPException(status_code=503, detail=str(exc)) from exc
	except Exception as exc:
		raise HTTPException(status_code=422, detail=f"Failed to parse resume: {exc}") from exc

	text = text.strip()
	if not text:
		raise HTTPException(status_code=422, detail="No text extracted from resume")

	try:
		skills = extract_skills(text)
	except FileNotFoundError as exc:
		raise HTTPException(status_code=503, detail=str(exc)) from exc

	# Minimal required fields: skills. location/title are optional and default to "".
	return ProfileRequest(skills=skills, location="", title_preference="")
