"""Core XP and level service for Phase 1.

This module handles user XP awards, XP transaction records, and the
cumulative level formula defined in PROJECT_SPEC.md.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy.orm import Session

from app.database.connection import SessionLocal
from app.database.models import User, UserSkill, XPTransaction

if TYPE_CHECKING:
    from app.database.models import Quest


def validate_xp_amount(amount: int) -> None:
    """Ensure a value is a valid positive integer XP award."""
    if isinstance(amount, bool) or not isinstance(amount, int):
        raise TypeError("XP amount must be an integer.")
    if amount <= 0:
        raise ValueError("XP amount must be greater than zero.")


def calculate_level_from_xp(total_xp: int) -> int:
    """Return the user's level based on the Phase 1 cumulative threshold rule.

    The rule is: each level requires 100 × current level, and the requirement
    accumulates across levels.
    """
    if total_xp < 0:
        raise ValueError("Total XP cannot be negative.")

    level = 1
    remaining_xp = total_xp
    while remaining_xp >= level * 100:
        remaining_xp -= level * 100
        level += 1
    return level


def _award_xp_in_session(
    session: Session,
    user_id: int,
    amount: int,
    reason: str,
    quest_id: int | None = None,
) -> User:
    """Apply XP to a user using an existing SQLAlchemy session."""
    user = session.get(User, user_id)
    if user is None:
        raise ValueError(f"User with id {user_id} was not found.")

    user.total_xp += amount
    user.level = calculate_level_from_xp(user.total_xp)

    transaction = XPTransaction(
        user_id=user.id,
        quest_id=quest_id,
        xp_amount=amount,
        reason=reason.strip(),
    )
    session.add(transaction)
    session.flush()
    return user


def award_xp(
    user_id: int,
    amount: int,
    reason: str,
    quest_id: int | None = None,
    session: Session | None = None,
) -> User:
    """Award XP to a user and record the transaction in a single safe transaction."""
    validate_xp_amount(amount)
    if not reason or not reason.strip():
        raise ValueError("XP reason is required.")

    if session is not None:
        return _award_xp_in_session(session, user_id, amount, reason, quest_id)

    with SessionLocal.begin() as local_session:
        return _award_xp_in_session(local_session, user_id, amount, reason, quest_id)


def _award_skill_xp_in_session(
    session: Session,
    user_id: int,
    skill_id: int,
    amount: int,
    reason: str,
) -> UserSkill:
    """Apply skill XP to a user-skill record within an existing database session."""
    user_skill = (
        session.query(UserSkill)
        .filter(UserSkill.user_id == user_id, UserSkill.skill_id == skill_id)
        .first()
    )
    if user_skill is None:
        raise ValueError(
            f"UserSkill for user_id={user_id} and skill_id={skill_id} was not found."
        )

    user_skill.skill_xp += amount
    user_skill.skill_level = calculate_level_from_xp(user_skill.skill_xp)
    session.flush()
    return user_skill


def award_skill_xp(
    user_id: int,
    skill_id: int,
    amount: int,
    reason: str,
    session: Session | None = None,
) -> UserSkill:
    """Award XP to a specific user-skill record using the simple cumulative formula."""
    validate_xp_amount(amount)
    if not reason or not reason.strip():
        raise ValueError("Skill XP reason is required.")

    if session is not None:
        return _award_skill_xp_in_session(session, user_id, skill_id, amount, reason)

    with SessionLocal.begin() as local_session:
        return _award_skill_xp_in_session(local_session, user_id, skill_id, amount, reason)


def get_level_progress(total_xp: int) -> tuple[int, int, int]:
    """Return the current level, progress within that level, and threshold for the next level."""
    if total_xp < 0:
        raise ValueError("Total XP cannot be negative.")

    level = calculate_level_from_xp(total_xp)
    current_level_start = sum(step * 100 for step in range(1, level))
    progress_in_level = total_xp - current_level_start
    next_level_threshold = level * 100
    return level, progress_in_level, next_level_threshold


__all__ = [
    "award_xp",
    "award_skill_xp",
    "calculate_level_from_xp",
    "get_level_progress",
]
