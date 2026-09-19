from __future__ import annotations

from datetime import datetime

import pytest

import app.services.quest_service as quest_service
from app.database.connection import SessionLocal, get_engine
from app.database.models import (
    Base,
    Quest,
    QuestDifficulty,
    QuestStatus,
    QuestType,
    Skill,
    User,
    UserSkill,
    XPTransaction,
)

Base.metadata.drop_all(bind=get_engine())
Base.metadata.create_all(bind=get_engine())


def _create_user(session, name: str) -> User:
    user = User(name=name, level=1, total_xp=0)
    session.add(user)
    session.flush()
    return user


def _create_skill(session, name: str, category: str = "Career") -> Skill:
    existing = session.query(Skill).filter(Skill.name == name).first()
    if existing is not None:
        return existing

    skill = Skill(name=name, category=category)
    session.add(skill)
    session.flush()
    return skill


def test_create_daily_easy_quest_sets_pending_status_and_default_reward() -> None:
    with SessionLocal.begin() as session:
        user = _create_user(session, "Quest User 1")
        quest = quest_service.create_quest(
            user_id=user.id,
            title="Daily easy quest",
            description="A simple daily task",
            quest_type=QuestType.DAILY,
            difficulty=QuestDifficulty.EASY,
            session=session,
        )

        assert quest.status == QuestStatus.PENDING
        assert quest.xp_reward == 10


def test_create_side_medium_quest_has_medium_reward() -> None:
    with SessionLocal.begin() as session:
        user = _create_user(session, "Quest User 2")
        quest = quest_service.create_quest(
            user_id=user.id,
            title="Side medium quest",
            description="Medium difficulty task",
            quest_type=QuestType.SIDE,
            difficulty=QuestDifficulty.MEDIUM,
            session=session,
        )

        assert quest.xp_reward == 50


@pytest.mark.parametrize(
    ("difficulty", "expected_xp"),
    [
        (QuestDifficulty.EASY, 10),
        (QuestDifficulty.MEDIUM, 50),
        (QuestDifficulty.HARD, 100),
        (QuestDifficulty.EPIC, 250),
    ],
)
def test_quest_difficulty_mapping_returns_correct_xp_reward(
    difficulty: QuestDifficulty, expected_xp: int
) -> None:
    with SessionLocal.begin() as session:
        user = _create_user(session, "Quest Reward User")
        quest = quest_service.create_quest(
            user_id=user.id,
            title=f"{difficulty.value} reward quest",
            description="Validate difficulty mapping",
            quest_type=QuestType.DAILY,
            difficulty=difficulty,
            session=session,
        )

        assert quest.xp_reward == expected_xp
        assert quest_service.get_default_xp_reward(difficulty) == expected_xp


def test_create_quest_with_related_skill_stores_skill_reference() -> None:
    with SessionLocal.begin() as session:
        user = _create_user(session, "Quest User 4")
        skill = _create_skill(session, "SQL", "Career")

        quest = quest_service.create_quest(
            user_id=user.id,
            title="Practice SQL",
            description="Write SQL queries",
            quest_type=QuestType.DAILY,
            difficulty=QuestDifficulty.MEDIUM,
            skill_id=skill.id,
            session=session,
        )

        assert quest.skill_id == skill.id


@pytest.mark.parametrize(
    ("difficulty", "expected_xp"),
    [
        (QuestDifficulty.EASY, 10),
        (QuestDifficulty.MEDIUM, 50),
        (QuestDifficulty.HARD, 100),
        (QuestDifficulty.EPIC, 250),
    ],
)
def test_complete_quest_awards_correct_xp_for_each_difficulty(
    difficulty: QuestDifficulty, expected_xp: int
) -> None:
    with SessionLocal.begin() as session:
        user = _create_user(session, f"Quest XP User {difficulty.value}")
        quest = quest_service.create_quest(
            user_id=user.id,
            title=f"{difficulty.value} reward completion",
            description="Validate completion payout",
            quest_type=QuestType.DAILY,
            difficulty=difficulty,
            session=session,
        )

        completed = quest_service.complete_quest(user.id, quest.id, session=session)
        session.expire_all()
        session.refresh(user)

        assert completed.status == QuestStatus.COMPLETED
        assert completed.xp_reward == expected_xp
        assert user.total_xp == expected_xp

        transaction = (
            session.query(XPTransaction)
            .filter(XPTransaction.user_id == user.id, XPTransaction.quest_id == quest.id)
            .one()
        )
        assert transaction.xp_amount == expected_xp
        assert transaction.reason == f"Quest completed: {quest.title}"


def test_complete_quest_with_skill_awards_skill_xp() -> None:
    with SessionLocal.begin() as session:
        user = _create_user(session, "Quest User 6")
        skill = _create_skill(session, "Python", "Data Engineering")
        user_skill = UserSkill(user_id=user.id, skill_id=skill.id, skill_xp=0, skill_level=1)
        session.add(user_skill)
        session.flush()

        quest = quest_service.create_quest(
            user_id=user.id,
            title="Practice Python loops",
            description="Complete Python exercises",
            quest_type=QuestType.SIDE,
            difficulty=QuestDifficulty.EASY,
            skill_id=skill.id,
            session=session,
        )

        quest_service.complete_quest(user.id, quest.id, session=session)
        session.expire_all()
        session.refresh(user)

        updated_user_skill = (
            session.query(UserSkill)
            .filter(UserSkill.user_id == user.id, UserSkill.skill_id == skill.id)
            .one()
        )
        assert user.total_xp == 10
        assert updated_user_skill.skill_xp == 10


def test_complete_quest_twice_is_rejected() -> None:
    with SessionLocal.begin() as session:
        user = _create_user(session, "Quest User 7")
        quest = quest_service.create_quest(
            user_id=user.id,
            title="Repeatable quest",
            description="Should not be double counted",
            quest_type=QuestType.DAILY,
            difficulty=QuestDifficulty.EASY,
            session=session,
        )

        quest_service.complete_quest(user.id, quest.id, session=session)

        with pytest.raises(ValueError, match="already completed"):
            quest_service.complete_quest(user.id, quest.id, session=session)

        session.expire_all()
        user_after = session.get(User, user.id)
        transactions = (
            session.query(XPTransaction)
            .filter(XPTransaction.user_id == user.id, XPTransaction.quest_id == quest.id)
            .all()
        )

        assert user_after.total_xp == 10
        assert len(transactions) == 1


def test_create_quest_for_nonexistent_user_fails() -> None:
    with SessionLocal.begin() as session:
        with pytest.raises(ValueError, match="User"):
            quest_service.create_quest(
                user_id=999999,
                title="Missing user quest",
                description="Should fail",
                quest_type=QuestType.DAILY,
                difficulty=QuestDifficulty.EASY,
                session=session,
            )


def test_create_quest_with_invalid_skill_fails() -> None:
    with SessionLocal.begin() as session:
        user = _create_user(session, "Quest User 8")

        with pytest.raises(ValueError, match="Skill"):
            quest_service.create_quest(
                user_id=user.id,
                title="Invalid skill quest",
                description="Should fail",
                quest_type=QuestType.DAILY,
                difficulty=QuestDifficulty.MEDIUM,
                skill_id=999999,
                session=session,
            )


def test_quest_completion_rolls_back_when_xp_service_fails(monkeypatch) -> None:
    with SessionLocal.begin() as session:
        user = _create_user(session, "Quest User 9")
        quest = quest_service.create_quest(
            user_id=user.id,
            title="Rollback quest",
            description="Should fail gracefully",
            quest_type=QuestType.DAILY,
            difficulty=QuestDifficulty.EASY,
            session=session,
        )

        def failing_award_xp(*args, **kwargs):
            raise RuntimeError("XP award failed")

        monkeypatch.setattr(quest_service, "award_xp", failing_award_xp)

        with pytest.raises(RuntimeError, match="XP award failed"):
            quest_service.complete_quest(user.id, quest.id, session=session)

        session.expire_all()
        refreshed = session.get(Quest, quest.id)
        user_after = session.get(User, user.id)
        transactions = session.query(XPTransaction).filter(XPTransaction.quest_id == quest.id).all()

        assert refreshed.status == QuestStatus.PENDING
        assert refreshed.completed_at is None
        assert user_after.total_xp == 0
        assert len(transactions) == 0
