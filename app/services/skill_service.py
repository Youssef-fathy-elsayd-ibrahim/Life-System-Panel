"""Skill data access helpers for the Phase 1 dashboard and service layer."""

from __future__ import annotations

from sqlalchemy.orm import Session, selectinload

from app.database.connection import SessionLocal
from app.database.models import Skill, UserSkill


def get_user_skills(user_id: int, session: Session | None = None) -> list[UserSkill]:
    """Return all skill rows for a user ordered alphabetically by skill name."""
    if session is not None:
        return (
            session.query(UserSkill)
            .options(selectinload(UserSkill.skill))
            .filter(UserSkill.user_id == user_id)
            .join(Skill)
            .order_by(Skill.name.asc())
            .all()
        )

    with SessionLocal() as local_session:
        return get_user_skills(user_id, session=local_session)


def get_all_skills(session: Session | None = None) -> list[Skill]:
    """Return the available skill catalog for optional quest assignment."""
    if session is not None:
        return session.query(Skill).order_by(Skill.name.asc()).all()

    with SessionLocal() as local_session:
        return get_all_skills(session=local_session)


__all__ = ["get_all_skills", "get_user_skills"]
