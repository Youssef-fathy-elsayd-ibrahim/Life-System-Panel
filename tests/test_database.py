from __future__ import annotations

from uuid import uuid4

from sqlalchemy import inspect
from sqlalchemy.orm import Session

from app.database.connection import check_database_connection, get_engine, init_db
from app.database.models import (
    Base,
    Mission,
    MissionStatus,
    Quest,
    QuestDifficulty,
    QuestStatus,
    QuestType,
    Skill,
    User,
    UserSkill,
    XPTransaction,
)


def test_database_connection() -> None:
    assert check_database_connection() is True


def test_database_tables_can_be_created() -> None:
    init_db()
    inspector = inspect(get_engine())
    tables = set(inspector.get_table_names())

    expected_tables = {
        "users",
        "missions",
        "skills",
        "user_skills",
        "quests",
        "xp_transactions",
    }

    assert expected_tables.issubset(tables)


def test_basic_model_relationships_are_valid() -> None:
    engine = get_engine()
    Base.metadata.create_all(bind=engine)

    unique_name = uuid4().hex[:8]
    with Session(engine) as session:
        user = User(
            name=f"User-{unique_name}",
            level=1,
            total_xp=0,
        )
        skill = Skill(
            name=f"SQL-{unique_name}",
            category="Career",
        )
        mission = Mission(
            user=user,
            title=f"Become a Data Scientist {unique_name}",
            description="Build the required skills and experience.",
            status=MissionStatus.ACTIVE,
        )
        user_skill = UserSkill(
            user=user,
            skill=skill,
            skill_xp=60,
            skill_level=1,
        )
        quest = Quest(
            user=user,
            skill=skill,
            title=f"Practice SQL Window Functions {unique_name}",
            description="Complete a short SQL challenge.",
            quest_type=QuestType.DAILY,
            difficulty=QuestDifficulty.MEDIUM,
            xp_reward=50,
            status=QuestStatus.PENDING,
        )
        xp_transaction = XPTransaction(
            user=user,
            quest=quest,
            xp_amount=50,
            reason="Quest completion",
        )

        session.add_all([user, skill, mission, user_skill, quest, xp_transaction])
        session.commit()
        session.refresh(user)

        assert user.missions[0].title.startswith("Become a Data Scientist")
        assert user.user_skills[0].skill.name == skill.name
        assert user.quests[0].skill.name == skill.name
        assert user.xp_transactions[0].quest_id == quest.id
