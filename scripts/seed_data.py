"""Initial data seeding for the Life System Phase 1 foundation."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from sqlalchemy.orm import Session

from app.config import APP_USER_NAME, CAREER_PATH, LIFE_AREAS
from app.database.connection import SessionLocal, init_db
from app.database.models import Mission, MissionStatus, Skill, User, UserSkill

INITIAL_MISSION_TITLE = "Become a Data Scientist"
INITIAL_MISSION_DESCRIPTION = "Long-term career mission focused on becoming a Data Scientist."

SKILL_CATALOG: list[tuple[str, str]] = [
    ("Excel", "Data Analysis / Data Analyst"),
    ("SQL", "Data Analysis / Data Analyst"),
    ("Power BI", "Data Analysis / Data Analyst"),
    ("Statistics", "Data Analysis / Data Analyst"),
    ("Data Visualization", "Data Analysis / Data Analyst"),
    ("Python", "Data Engineering"),
    ("ETL", "Data Engineering"),
    ("PostgreSQL", "Data Engineering"),
    ("Docker", "Data Engineering"),
    ("Data Warehousing", "Data Engineering"),
    ("Data Analysis", "Data Science"),
    ("Machine Learning", "Data Science"),
    ("Deep Learning", "Data Science"),
]


def unique_skill_catalog() -> list[tuple[str, str]]:
    """Return the skill catalog without duplicate names."""
    seen: set[str] = set()
    ordered: list[tuple[str, str]] = []
    for name, category in SKILL_CATALOG:
        if name not in seen:
            ordered.append((name, category))
            seen.add(name)
    return ordered


def get_or_create_user(session: Session, name: str | None = None) -> User:
    """Create the initial user if it does not already exist."""
    user_name = (name or APP_USER_NAME or "Youssef").strip() or "Youssef"
    user = session.query(User).filter(User.name == user_name).order_by(User.id.asc()).first()
    if user is None:
        user = User(name=user_name, level=1, total_xp=0)
        session.add(user)
        session.flush()
    return user


def get_or_create_skill(session: Session, name: str, category: str) -> Skill:
    """Create a skill if it does not already exist and reuse it when present."""
    skill = session.query(Skill).filter(Skill.name == name).first()
    if skill is None:
        skill = Skill(name=name, category=category)
        session.add(skill)
        session.flush()
    return skill


def ensure_user_skill(session: Session, user: User, skill: Skill) -> UserSkill:
    """Ensure a user-skill row exists with default values of level 1 and 0 XP."""
    user_skill = (
        session.query(UserSkill)
        .filter(UserSkill.user_id == user.id, UserSkill.skill_id == skill.id)
        .first()
    )
    if user_skill is None:
        user_skill = UserSkill(user_id=user.id, skill_id=skill.id, skill_xp=0, skill_level=1)
        session.add(user_skill)
        session.flush()
    return user_skill


def ensure_main_mission(session: Session, user: User) -> Mission:
    """Create the main career mission for the initial user when it is missing."""
    mission = (
        session.query(Mission)
        .filter(Mission.user_id == user.id, Mission.title == INITIAL_MISSION_TITLE)
        .first()
    )
    if mission is None:
        mission = Mission(
            user_id=user.id,
            title=INITIAL_MISSION_TITLE,
            description=INITIAL_MISSION_DESCRIPTION,
            status=MissionStatus.ACTIVE,
        )
        session.add(mission)
        session.flush()
    return mission


def seed_initial_data() -> dict[str, int | str]:
    """Create all required initial Phase 1 data in an idempotent way."""
    init_db()

    with SessionLocal() as session:
        user = get_or_create_user(session)
        ensure_main_mission(session, user)

        for skill_name, category in unique_skill_catalog():
            skill = get_or_create_skill(session, skill_name, category)
            ensure_user_skill(session, user, skill)

        session.commit()

        user_count = session.query(User).filter(User.name == user.name).count()
        mission_count = (
            session.query(Mission)
            .filter(Mission.user_id == user.id, Mission.title == INITIAL_MISSION_TITLE)
            .count()
        )
        user_skill_count = (
            session.query(UserSkill).filter(UserSkill.user_id == user.id).count()
        )

        return {
            "user_name": user.name,
            "user_count": user_count,
            "mission_count": mission_count,
            "user_skill_count": user_skill_count,
            "life_areas": ", ".join(LIFE_AREAS),
            "career_path": " -> ".join(CAREER_PATH),
        }


if __name__ == "__main__":
    result = seed_initial_data()
    print(f"Seed complete for user: {result['user_name']}")
    print(f"Life areas configured: {result['life_areas']}")
    print(f"Career path configured: {result['career_path']}")
