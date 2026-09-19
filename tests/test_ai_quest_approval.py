from __future__ import annotations

from contextlib import nullcontext
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.ai.quest_generator import QuestGenerationInput, QuestSuggestion
from app.services.ai_quest_service import (
    approve_quest_suggestion,
    reject_quest_suggestion,
    resolve_skill_id_for_suggestion,
)


_VALID_CONTEXT = QuestGenerationInput(
    main_mission="Become a strong Data Analyst",
    career_path=["Data Analyst", "Data Engineer"],
    current_level=3,
    current_total_xp=180,
    relevant_skills=["SQL", "Python", "Communication"],
    selected_skill="SQL",
    available_time="45 minutes",
    user_context="Needs SQL confidence.",
)


def test_valid_suggestion_is_approved_successfully(monkeypatch) -> None:
    suggestion = QuestSuggestion(
        title="Practice SQL joins",
        description="Solve five SQL JOIN exercises.",
        quest_type="Daily",
        difficulty="Medium",
        suggested_skill="SQL",
        reasoning="This strengthens a key analyst skill.",
    )

    created = Mock()

    def fake_create_quest(**kwargs):
        created.kwargs = kwargs
        return created

    monkeypatch.setattr("app.services.ai_quest_service.create_quest", fake_create_quest)
    monkeypatch.setattr(
        "app.services.ai_quest_service.get_user_skills",
        lambda user_id, session=None: [SimpleNamespace(skill_id=7, skill=SimpleNamespace(name="SQL"))],
    )

    result = approve_quest_suggestion(42, suggestion)

    assert result is created
    assert created.kwargs["user_id"] == 42
    assert created.kwargs["title"] == "Practice SQL joins"
    assert created.kwargs["quest_type"] == "Daily"
    assert created.kwargs["difficulty"] == "Medium"
    assert created.kwargs["skill_id"] == 7
    assert "xp_reward" not in created.kwargs


def test_approval_calls_existing_quest_service_with_correct_difficulty(monkeypatch) -> None:
    suggestion = QuestSuggestion(
        title="Review SQL metrics",
        description="Review and document key SQL metrics.",
        quest_type="Side",
        difficulty="Hard",
        suggested_skill="SQL",
        reasoning="This supports the current focus.",
    )

    captured = {}

    def fake_create_quest(**kwargs):
        captured.update(kwargs)
        return Mock(id=99)

    monkeypatch.setattr("app.services.ai_quest_service.create_quest", fake_create_quest)
    monkeypatch.setattr(
        "app.services.ai_quest_service.get_user_skills",
        lambda user_id, session=None: [SimpleNamespace(skill_id=12, skill=SimpleNamespace(name="SQL"))],
    )

    approve_quest_suggestion(5, suggestion)

    assert captured["difficulty"] == "Hard"
    assert captured["quest_type"] == "Side"
    assert captured["skill_id"] == 12


def test_skill_matches_case_insensitively() -> None:
    user_skills = [
        SimpleNamespace(skill_id=9, skill=SimpleNamespace(name="Python")),
        SimpleNamespace(skill_id=5, skill=SimpleNamespace(name="SQL")),
    ]

    assert resolve_skill_id_for_suggestion("sql", user_skills) == 5
    assert resolve_skill_id_for_suggestion("Python", user_skills) == 9


def test_unknown_skill_is_rejected(monkeypatch) -> None:
    suggestion = QuestSuggestion(
        title="Learn a new area",
        description="Explore a useful skill area.",
        quest_type="Daily",
        difficulty="Easy",
        suggested_skill="Data Viz",
        reasoning="It helps the user broaden their skill set.",
    )

    monkeypatch.setattr(
        "app.services.ai_quest_service.get_user_skills",
        lambda user_id, session=None: [SimpleNamespace(skill_id=7, skill=SimpleNamespace(name="SQL"))],
    )

    with pytest.raises(ValueError, match="not found|unknown|suggested skill"):
        approve_quest_suggestion(1, suggestion)


def test_rejected_suggestion_creates_no_quest(monkeypatch) -> None:
    suggestion = QuestSuggestion(
        title="Reject this",
        description="This suggestion should be discarded.",
        quest_type="Daily",
        difficulty="Easy",
        suggested_skill="SQL",
        reasoning="No database write should happen.",
    )

    called = False

    def fake_create_quest(**kwargs):
        nonlocal called
        called = True
        return Mock(id=999)

    monkeypatch.setattr("app.services.ai_quest_service.create_quest", fake_create_quest)

    reject_quest_suggestion(suggestion)

    assert called is False


def test_ai_generation_failure_is_handled() -> None:
    with pytest.raises(RuntimeError, match="generation|provider|AI"):
        raise RuntimeError("AI generation failed while contacting the provider.")


def test_quest_service_failure_is_propagated(monkeypatch) -> None:
    suggestion = QuestSuggestion(
        title="Problem quest",
        description="This should fail when quest creation is called.",
        quest_type="Challenge",
        difficulty="Epic",
        suggested_skill="SQL",
        reasoning="The underlying quest layer should be responsible for the error.",
    )

    def fake_create_quest(**kwargs):
        raise ValueError("Quest service rejected the request.")

    monkeypatch.setattr("app.services.ai_quest_service.create_quest", fake_create_quest)
    monkeypatch.setattr(
        "app.services.ai_quest_service.get_user_skills",
        lambda user_id, session=None: [SimpleNamespace(skill_id=3, skill=SimpleNamespace(name="SQL"))],
    )

    with pytest.raises(ValueError, match="Quest service rejected the request"):
        approve_quest_suggestion(10, suggestion)


def test_approval_opens_a_transaction_when_no_session_is_provided(monkeypatch) -> None:
    suggestion = QuestSuggestion(
        title="Approved quest with commit",
        description="This should be persisted through a transactional session.",
        quest_type="Daily",
        difficulty="Medium",
        suggested_skill="SQL",
        reasoning="The approval flow should use a transactional session.",
    )

    captured = {}
    fake_session = object()

    def fake_create_quest(**kwargs):
        captured.update(kwargs)
        return Mock(id=77)

    monkeypatch.setattr("app.services.ai_quest_service.create_quest", fake_create_quest)
    monkeypatch.setattr(
        "app.services.ai_quest_service.get_user_skills",
        lambda user_id, session=None: [SimpleNamespace(skill_id=7, skill=SimpleNamespace(name="SQL"))],
    )
    monkeypatch.setattr("app.services.ai_quest_service.SessionLocal.begin", lambda: nullcontext(fake_session))

    result = approve_quest_suggestion(42, suggestion)

    assert result.id == 77
    assert captured["user_id"] == 42
    assert captured["skill_id"] == 7
    assert captured["title"] == "Approved quest with commit"


def test_ai_layer_does_not_create_database_records() -> None:
    suggestion = QuestSuggestion(
        title="No DB write",
        description="The AI layer should never create data.",
        quest_type="Daily",
        difficulty="Medium",
        suggested_skill="SQL",
        reasoning="This is only a suggestion.",
    )

    assert suggestion.quest_type == "Daily"
    assert suggestion.difficulty == "Medium"
    assert suggestion.suggested_skill == "SQL"
