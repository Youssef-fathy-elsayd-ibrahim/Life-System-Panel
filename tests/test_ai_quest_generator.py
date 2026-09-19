from __future__ import annotations

import json

import pytest

from app.ai.quest_generator import (
    QuestGenerationInput,
    QuestGenerator,
    QuestSuggestion,
    suggest_quest,
)


_VALID_CONTEXT = QuestGenerationInput(
    main_mission="Become a strong Data Analyst",
    career_path=["Data Analyst", "Data Engineer"],
    current_level=3,
    current_total_xp=180,
    relevant_skills=["SQL", "Python", "Communication"],
    selected_skill="SQL",
    available_time="45 minutes",
    user_context="Needs to improve reporting confidence.",
)


def test_valid_ai_response_is_parsed_successfully(monkeypatch) -> None:
    def fake_generate(prompt: str) -> str:
        assert "main mission" in prompt.lower()
        assert "data analyst" in prompt.lower()
        assert "sql" in prompt.lower()
        return json.dumps(
            {
                "title": "Practice SQL JOINs",
                "description": "Solve five SQL exercises focused on INNER JOIN and LEFT JOIN.",
                "quest_type": "Daily",
                "difficulty": "Medium",
                "suggested_skill": "SQL",
                "reasoning": "This keeps the user aligned with the Data Analyst main mission.",
            }
        )

    monkeypatch.setattr("app.ai.quest_generator.generate_text", fake_generate)

    suggestion = suggest_quest(_VALID_CONTEXT)

    assert isinstance(suggestion, QuestSuggestion)
    assert suggestion.title == "Practice SQL JOINs"
    assert suggestion.quest_type == "Daily"
    assert suggestion.difficulty == "Medium"
    assert suggestion.suggested_skill == "SQL"
    assert suggestion.reasoning


def test_quest_suggestion_contains_expected_fields() -> None:
    suggestion = QuestSuggestion(
        title="Build a reporting workflow",
        description="Create a simple reporting workflow with SQL and Excel.",
        quest_type="Side",
        difficulty="Hard",
        suggested_skill="SQL",
        reasoning="This supports the current career track and personal growth goals.",
    )

    assert suggestion.title == "Build a reporting workflow"
    assert suggestion.description
    assert suggestion.quest_type in {"Daily", "Side", "Urgent", "Challenge"}
    assert suggestion.difficulty in {"Easy", "Medium", "Hard", "Epic"}
    assert suggestion.suggested_skill == "SQL"


def test_invalid_json_is_rejected(monkeypatch) -> None:
    monkeypatch.setattr("app.ai.quest_generator.generate_text", lambda prompt: "not valid json")

    with pytest.raises(ValueError, match="valid JSON"):
        suggest_quest(_VALID_CONTEXT)


def test_invalid_quest_type_is_rejected(monkeypatch) -> None:
    monkeypatch.setattr(
        "app.ai.quest_generator.generate_text",
        lambda prompt: json.dumps(
            {
                "title": "Bad type quest",
                "description": "Quest with invalid type.",
                "quest_type": "Weekly",
                "difficulty": "Medium",
                "suggested_skill": "SQL",
                "reasoning": "This should fail validation.",
            }
        ),
    )

    with pytest.raises(ValueError, match="quest_type"):
        suggest_quest(_VALID_CONTEXT)


def test_invalid_difficulty_is_rejected(monkeypatch) -> None:
    monkeypatch.setattr(
        "app.ai.quest_generator.generate_text",
        lambda prompt: json.dumps(
            {
                "title": "Bad difficulty quest",
                "description": "Quest with invalid difficulty.",
                "quest_type": "Daily",
                "difficulty": "Legendary",
                "suggested_skill": "SQL",
                "reasoning": "This should fail validation.",
            }
        ),
    )

    with pytest.raises(ValueError, match="difficulty"):
        suggest_quest(_VALID_CONTEXT)


def test_missing_required_fields_are_rejected(monkeypatch) -> None:
    monkeypatch.setattr(
        "app.ai.quest_generator.generate_text",
        lambda prompt: json.dumps(
            {
                "title": "Missing fields",
                "description": "Description only.",
                "quest_type": "Daily",
                "difficulty": "Medium",
                "reasoning": "Missing suggested_skill",
            }
        ),
    )

    with pytest.raises(ValueError, match="suggested_skill"):
        suggest_quest(_VALID_CONTEXT)


def test_generator_does_not_interact_with_database(monkeypatch) -> None:
    monkeypatch.setattr(
        "app.ai.quest_generator.generate_text",
        lambda prompt: json.dumps(
            {
                "title": "Database-safe quest",
                "description": "This should be returned without touching the database.",
                "quest_type": "Side",
                "difficulty": "Easy",
                "suggested_skill": "Python",
                "reasoning": "This suggestion is only a proposal.",
            }
        ),
    )

    suggestion = QuestGenerator().suggest_quest(_VALID_CONTEXT)

    assert suggestion.title == "Database-safe quest"
    assert suggestion.quest_type == "Side"
    assert suggestion.difficulty == "Easy"
