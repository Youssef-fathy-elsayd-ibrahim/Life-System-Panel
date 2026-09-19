"""Quest business logic for the Life System Phase 1 MVP."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy.orm import Session, selectinload

from app.database.connection import SessionLocal
from app.database.models import (
    Quest,
    QuestDifficulty,
    QuestStatus,
    QuestType,
    Skill,
    User,
)
from app.services.xp_service import award_skill_xp, award_xp

DEFAULT_XP_REWARDS = {
    QuestDifficulty.EASY: 10,
    QuestDifficulty.MEDIUM: 50,
    QuestDifficulty.HARD: 100,
    QuestDifficulty.EPIC: 250,
}


def get_default_xp_reward(difficulty: QuestDifficulty | str) -> int:
    """Return the Phase 1 XP reward associated with a quest difficulty."""
    normalized_difficulty = _normalize_quest_difficulty(difficulty)
    return DEFAULT_XP_REWARDS[normalized_difficulty]


def _normalize_quest_type(value: QuestType | str) -> QuestType:
    if isinstance(value, QuestType):
        return value
    try:
        return QuestType(value)
    except ValueError as exc:
        raise ValueError(f"Invalid quest type: {value}") from exc


def _normalize_quest_difficulty(value: QuestDifficulty | str) -> QuestDifficulty:
    if isinstance(value, QuestDifficulty):
        return value
    try:
        return QuestDifficulty(value)
    except ValueError as exc:
        raise ValueError(f"Invalid quest difficulty: {value}") from exc


def _create_quest_in_session(
    session: Session,
    user_id: int,
    title: str,
    description: str | None,
    quest_type: QuestType,
    difficulty: QuestDifficulty,
    skill_id: int | None,
    xp_reward: int,
) -> Quest:
    """Persist a new quest in the provided session after validation."""
    user = session.get(User, user_id)
    if user is None:
        raise ValueError(f"User with id {user_id} was not found.")

    if skill_id is not None:
        skill = session.get(Skill, skill_id)
        if skill is None:
            raise ValueError(f"Skill with id {skill_id} was not found.")

    quest = Quest(
        user_id=user.id,
        skill_id=skill_id,
        title=title,
        description=description,
        quest_type=quest_type,
        difficulty=difficulty,
        xp_reward=xp_reward,
        status=QuestStatus.PENDING,
    )
    session.add(quest)
    session.flush()
    return quest


def create_quest(
    user_id: int,
    title: str,
    description: str | None,
    quest_type: QuestType | str,
    difficulty: QuestDifficulty | str,
    skill_id: int | None = None,
    xp_reward: int | None = None,
    session: Session | None = None,
) -> Quest:
    """Create a new quest for a user using the default difficulty-based reward."""
    if not title or not title.strip():
        raise ValueError("Quest title is required.")

    normalized_type = _normalize_quest_type(quest_type)
    normalized_difficulty = _normalize_quest_difficulty(difficulty)

    default_xp_reward = get_default_xp_reward(normalized_difficulty)

    if xp_reward is not None:
        if isinstance(xp_reward, bool) or not isinstance(xp_reward, int):
            raise ValueError("XP reward must be a positive integer.")
        if xp_reward <= 0:
            raise ValueError("XP reward must be greater than zero.")
        if xp_reward != default_xp_reward:
            raise ValueError(
                f"XP reward for {normalized_difficulty.value} difficulty must be {default_xp_reward}."
            )
        final_xp_reward = xp_reward
    else:
        final_xp_reward = default_xp_reward

    if session is not None:
        return _create_quest_in_session(
            session,
            user_id,
            title.strip(),
            description,
            normalized_type,
            normalized_difficulty,
            skill_id,
            final_xp_reward,
        )

    with SessionLocal.begin() as local_session:
        return _create_quest_in_session(
            local_session,
            user_id,
            title.strip(),
            description,
            normalized_type,
            normalized_difficulty,
            skill_id,
            final_xp_reward,
        )


def get_user_quests(
    user_id: int,
    status: QuestStatus | str | None = None,
    quest_type: QuestType | str | None = None,
    session: Session | None = None,
) -> list[Quest]:
    """Return quests for a user, optionally filtered by status or type."""
    if session is None:
        with SessionLocal() as local_session:
            return get_user_quests(
                user_id,
                status=status,
                quest_type=quest_type,
                session=local_session,
            )

    query = session.query(Quest).options(selectinload(Quest.skill)).filter(Quest.user_id == user_id)

    if status is not None:
        status_value = status if isinstance(status, QuestStatus) else QuestStatus(status)
        query = query.filter(Quest.status == status_value)

    if quest_type is not None:
        type_value = quest_type if isinstance(quest_type, QuestType) else QuestType(quest_type)
        query = query.filter(Quest.quest_type == type_value)

    return query.order_by(Quest.created_at.desc()).all()


def complete_quest(
    user_id: int,
    quest_id: int,
    session: Session | None = None,
) -> Quest:
    """Safely mark a quest as completed and award both user and skill XP."""
    if session is None:
        with SessionLocal.begin() as local_session:
            return complete_quest(user_id, quest_id, session=local_session)

    quest = session.get(Quest, quest_id)
    if quest is None:
        raise ValueError(f"Quest with id {quest_id} was not found.")
    if quest.user_id != user_id:
        raise ValueError("Quest does not belong to the requested user.")
    if quest.status == QuestStatus.COMPLETED:
        raise ValueError("Quest is already completed.")

    with session.begin_nested():
        quest.status = QuestStatus.COMPLETED
        quest.completed_at = datetime.utcnow()
        session.flush()

        award_xp(
            user_id=user_id,
            amount=quest.xp_reward,
            reason=f"Quest completed: {quest.title}",
            quest_id=quest.id,
            session=session,
        )

        if quest.skill_id is not None:
            award_skill_xp(
                user_id=user_id,
                skill_id=quest.skill_id,
                amount=quest.xp_reward,
                reason=f"Quest skill XP: {quest.title}",
                session=session,
            )

        session.flush()
    return quest


__all__ = [
    "DEFAULT_XP_REWARDS",
    "complete_quest",
    "create_quest",
    "get_default_xp_reward",
    "get_user_quests",
]
