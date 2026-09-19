from __future__ import annotations

from app.config import APP_USER_NAME
from app.database.connection import SessionLocal, get_engine
from app.database.models import Base, Mission, MissionStatus, Skill, User, UserSkill
from scripts.seed_data import (
    INITIAL_MISSION_TITLE,
    seed_initial_data,
    unique_skill_catalog,
)

Base.metadata.drop_all(bind=get_engine())
Base.metadata.create_all(bind=get_engine())


def test_initial_user_is_created_with_default_values() -> None:
    seed_initial_data()

    with SessionLocal() as session:
        user = session.query(User).filter(User.name == APP_USER_NAME).first()

        assert user is not None
        assert user.level == 1
        assert user.total_xp == 0


def test_main_mission_and_initial_skills_are_created() -> None:
    seed_initial_data()
    expected_names = {name for name, _ in unique_skill_catalog()}

    with SessionLocal() as session:
        user = session.query(User).filter(User.name == APP_USER_NAME).first()
        assert user is not None

        mission = (
            session.query(Mission)
            .filter(Mission.user_id == user.id, Mission.title == INITIAL_MISSION_TITLE)
            .first()
        )
        assert mission is not None
        assert mission.status == MissionStatus.ACTIVE

        stored_skill_names = {skill.name for skill in session.query(Skill).all()}
        assert expected_names.issubset(stored_skill_names)

        user_skills = session.query(UserSkill).filter(UserSkill.user_id == user.id).all()
        assert len(user_skills) == len(expected_names)

        for user_skill in user_skills:
            assert user_skill.skill_xp == 0
            assert user_skill.skill_level == 1


def test_seed_data_is_idempotent() -> None:
    seed_initial_data()
    seed_initial_data()

    expected_names = {name for name, _ in unique_skill_catalog()}

    with SessionLocal() as session:
        user_count = session.query(User).filter(User.name == APP_USER_NAME).count()
        mission_count = session.query(Mission).filter(Mission.title == INITIAL_MISSION_TITLE).count()
        assert user_count == 1
        assert mission_count == 1

        skill_count = session.query(Skill).filter(Skill.name.in_(list(expected_names))).count()
        assert skill_count == len(expected_names)

        user = session.query(User).filter(User.name == APP_USER_NAME).first()
        assert user is not None
        user_skill_count = session.query(UserSkill).filter(UserSkill.user_id == user.id).count()
        assert user_skill_count == len(expected_names)
