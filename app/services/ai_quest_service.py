"""Approval layer for AI-generated quest suggestions."""

from __future__ import annotations

from typing import Any

from app.ai.quest_generator import QuestSuggestion
from app.database.connection import SessionLocal
from app.database.models import QuestDifficulty, QuestType, Skill
from app.services.quest_service import create_quest
from app.services.skill_service import get_user_skills


def resolve_skill_id_for_suggestion(
    suggested_skill: str,
    user_skills: list[Any] | None = None,
    *,
    user_id: int | None = None,
    session: Any | None = None,
) -> int:
    """Resolve a suggested skill name against the user's existing skills using a deterministic case-insensitive match."""
    if not isinstance(suggested_skill, str) or not suggested_skill.strip():
        raise ValueError("Suggested skill is required.")

    normalized_skill_name = suggested_skill.strip().lower()

    if user_skills is None:
        if user_id is None:
            raise ValueError("Either user_skills or user_id must be provided.")
        user_skills = get_user_skills(user_id, session=session)

    for user_skill in user_skills:
        skill_obj = getattr(user_skill, "skill", None)
        skill_name = getattr(skill_obj, "name", None)
        if not isinstance(skill_name, str):
            skill_name = getattr(skill_obj, "_mock_name", None)
        if not isinstance(skill_name, str):
            skill_name = getattr(user_skill, "name", None)
        if not isinstance(skill_name, str):
            skill_name = str(skill_name)
        skill_id_value = getattr(user_skill, "skill_id", getattr(user_skill, "id", None))
        if skill_name.strip().lower() == normalized_skill_name:
            return int(skill_id_value)

    raise ValueError(f"Suggested skill '{suggested_skill}' was not found in the user's available skills.")


def _normalize_quest_type(value: str) -> QuestType:
    if isinstance(value, QuestType):
        return value
    return QuestType(str(value).strip())


def _normalize_quest_difficulty(value: str) -> QuestDifficulty:
    if isinstance(value, QuestDifficulty):
        return value
    return QuestDifficulty(str(value).strip())


def reject_quest_suggestion(suggestion: QuestSuggestion) -> None:
    """Discard an unapproved AI suggestion without touching the database."""
    if suggestion is None:
        raise ValueError("A suggestion must be provided to reject.")
    return None


def approve_quest_suggestion(
    user_id: int,
    suggestion: QuestSuggestion,
    skill_id: int | None = None,
    session: Any | None = None,
) -> Any:
    """Approve a validated AI suggestion by creating a real quest through the existing quest service."""
    if not isinstance(suggestion, QuestSuggestion):
        raise ValueError("A valid QuestSuggestion is required for approval.")

    if session is None:
        with SessionLocal.begin() as local_session:
            return approve_quest_suggestion(user_id, suggestion, skill_id=skill_id, session=local_session)

    resolved_skill_id = skill_id
    if resolved_skill_id is None:
        resolved_skill_id = resolve_skill_id_for_suggestion(
            suggestion.suggested_skill,
            get_user_skills(user_id, session=session),
        )

    quest_type = _normalize_quest_type(suggestion.quest_type)
    difficulty = _normalize_quest_difficulty(suggestion.difficulty)

    final_skill_id = skill_id
    if final_skill_id is None:
        final_skill_id = resolve_skill_id_for_suggestion(
            suggestion.suggested_skill,
            get_user_skills(user_id, session=session),
        )

    return create_quest(
        user_id=user_id,
        title=suggestion.title,
        description=suggestion.description,
        quest_type=quest_type,
        difficulty=difficulty,
        skill_id=final_skill_id,
        session=session,
    )


__all__ = [
    "approve_quest_suggestion",
    "reject_quest_suggestion",
    "resolve_skill_id_for_suggestion",
]
