"""AI-backed quest suggestion generation for the System Panel."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from app.ai.prompts import build_quest_generation_prompt
from app.ai.provider import _safe_provider_error_message
from app.ai.service import generate_text
from app.database.models import QuestDifficulty, QuestType


@dataclass(frozen=True)
class QuestGenerationInput:
    """Input context used to generate one structured quest suggestion."""

    main_mission: str
    career_path: list[str] | tuple[str, ...] | str
    current_level: int
    current_total_xp: int
    relevant_skills: list[str] | tuple[str, ...]
    selected_skill: str | None = None
    available_time: str | None = None
    user_context: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.main_mission, str) or not self.main_mission.strip():
            raise ValueError("main_mission is required.")
        if not isinstance(self.current_level, int) or self.current_level < 1:
            raise ValueError("current_level must be an integer greater than or equal to 1.")
        if not isinstance(self.current_total_xp, int) or self.current_total_xp < 0:
            raise ValueError("current_total_xp must be a non-negative integer.")

        normalized_main_mission = self.main_mission.strip()
        normalized_career_path = self._normalize_list(self.career_path, "career_path")
        if not normalized_career_path:
            raise ValueError("career_path must include at least one value.")
        normalized_skills = self._normalize_list(self.relevant_skills, "relevant_skills")
        if not normalized_skills:
            raise ValueError("relevant_skills must include at least one value.")

        object.__setattr__(self, "main_mission", normalized_main_mission)
        object.__setattr__(self, "career_path", normalized_career_path)
        object.__setattr__(self, "relevant_skills", normalized_skills)

        if self.selected_skill is not None:
            selected_skill = self.selected_skill.strip()
            if not selected_skill:
                raise ValueError("selected_skill cannot be empty when provided.")
            object.__setattr__(self, "selected_skill", selected_skill)

        if self.available_time is not None:
            available_time = self.available_time.strip()
            object.__setattr__(self, "available_time", available_time or None)

        if self.user_context is not None:
            user_context = self.user_context.strip()
            object.__setattr__(self, "user_context", user_context or None)

    @staticmethod
    def _normalize_list(value: list[str] | tuple[str, ...] | str, field_name: str) -> list[str]:
        if isinstance(value, str):
            cleaned = [part.strip() for part in value.split(",") if part.strip()]
        else:
            cleaned = [str(item).strip() for item in value if str(item).strip()]

        if not cleaned:
            raise ValueError(f"{field_name} must contain at least one valid item.")
        return cleaned

    def to_prompt_dict(self) -> dict[str, Any]:
        return {
            "main_mission": self.main_mission.strip(),
            "career_path": list(self.career_path),
            "current_level": self.current_level,
            "current_total_xp": self.current_total_xp,
            "relevant_skills": list(self.relevant_skills),
            "selected_skill": self.selected_skill,
            "available_time": self.available_time,
            "user_context": self.user_context,
        }


@dataclass(frozen=True)
class QuestSuggestion:
    """Structured output for a single AI-generated quest suggestion."""

    title: str
    description: str
    quest_type: str
    difficulty: str
    suggested_skill: str
    reasoning: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "title", self._normalize_required_text(self.title, "title"))
        object.__setattr__(self, "description", self._normalize_required_text(self.description, "description"))
        object.__setattr__(self, "quest_type", _normalize_quest_type(self.quest_type))
        object.__setattr__(self, "difficulty", _normalize_quest_difficulty(self.difficulty))
        object.__setattr__(
            self,
            "suggested_skill",
            self._normalize_required_text(self.suggested_skill, "suggested_skill"),
        )
        object.__setattr__(self, "reasoning", self._normalize_required_text(self.reasoning, "reasoning"))

    @staticmethod
    def _normalize_required_text(value: str, field_name: str) -> str:
        if not isinstance(value, str):
            raise ValueError(f"{field_name} must be a non-empty string.")
        normalized = value.strip()
        if not normalized:
            raise ValueError(f"{field_name} must be a non-empty string.")
        return normalized


def _normalize_quest_type(value: str) -> str:
    if isinstance(value, QuestType):
        return value.value

    normalized = str(value).strip()
    try:
        return QuestType(normalized).value
    except ValueError as exc:
        valid_values = ", ".join(item.value for item in QuestType)
        raise ValueError(f"Invalid quest_type: {value!r}. Expected one of: {valid_values}.") from exc


def _normalize_quest_difficulty(value: str) -> str:
    if isinstance(value, QuestDifficulty):
        return value.value

    normalized = str(value).strip()
    try:
        return QuestDifficulty(normalized).value
    except ValueError as exc:
        valid_values = ", ".join(item.value for item in QuestDifficulty)
        raise ValueError(f"Invalid difficulty: {value!r}. Expected one of: {valid_values}.") from exc


class QuestGenerator:
    """Generate a single, non-authoritative quest suggestion from user context."""

    def suggest_quest(self, context: QuestGenerationInput) -> QuestSuggestion:
        if not isinstance(context, QuestGenerationInput):
            raise TypeError("context must be a QuestGenerationInput instance.")

        prompt = build_quest_generation_prompt(context.to_prompt_dict())

        try:
            raw_response = generate_text(prompt)
        except Exception as exc:  # pragma: no cover - provider failure path is tested via monkeypatch
            raise RuntimeError(_safe_provider_error_message(exc)) from exc

        if not raw_response or not raw_response.strip():
            raise ValueError("AI response is empty.")

        try:
            payload = json.loads(raw_response)
        except json.JSONDecodeError as exc:
            raise ValueError("AI response is not valid JSON.") from exc

        if not isinstance(payload, dict):
            raise ValueError("AI response must be a JSON object.")

        required_fields = {
            "title",
            "description",
            "quest_type",
            "difficulty",
            "suggested_skill",
            "reasoning",
        }
        missing_fields = sorted(field_name for field_name in required_fields if field_name not in payload)
        if missing_fields:
            raise ValueError(f"AI response is missing required fields: {', '.join(missing_fields)}.")

        return QuestSuggestion(
            title=payload["title"],
            description=payload["description"],
            quest_type=payload["quest_type"],
            difficulty=payload["difficulty"],
            suggested_skill=payload["suggested_skill"],
            reasoning=payload["reasoning"],
        )


def suggest_quest(context: QuestGenerationInput) -> QuestSuggestion:
    """Compatibility helper returning a single AI quest suggestion."""
    return QuestGenerator().suggest_quest(context)


__all__ = [
    "QuestGenerationInput",
    "QuestGenerator",
    "QuestSuggestion",
    "suggest_quest",
]
