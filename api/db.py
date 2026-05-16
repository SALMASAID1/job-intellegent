from __future__ import annotations

from collections.abc import Generator

from sqlalchemy.orm import Session

from database.connection import SessionFactory


def get_db() -> Generator[Session, None, None]:
	session = SessionFactory.get_session()
	try:
		yield session
		session.commit()
	except Exception:
		session.rollback()
		raise
	finally:
		session.close()
