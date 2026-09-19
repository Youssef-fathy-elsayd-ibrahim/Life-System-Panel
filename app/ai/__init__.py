"""AI foundation layer for future provider-backed assistant features."""

from app.ai.prompts import SYSTEM_PANEL_ASSISTANT_PROMPT, build_quest_generation_prompt
from app.ai.provider import AIProvider, GeminiProvider
from app.ai.quest_generator import (
    QuestGenerationInput,
    QuestGenerator,
    QuestSuggestion,
    suggest_quest,
)
from app.ai.service import generate_text

__all__ = [
    "AIProvider",
    "GeminiProvider",
    "QUEST_GENERATION_PROMPT_TEMPLATE",
    "QuestGenerationInput",
    "QuestGenerator",
    "QuestSuggestion",
    "SYSTEM_PANEL_ASSISTANT_PROMPT",
    "build_quest_generation_prompt",
    "generate_text",
    "suggest_quest",
]
