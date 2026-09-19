"""Centralized prompt templates used by the AI foundation layer."""

from __future__ import annotations

from typing import Any, Mapping

SYSTEM_PANEL_ASSISTANT_PROMPT = """
You are the System Panel assistant.
Provide concise, practical, and supportive guidance for personal growth and life-system planning.
Focus on clarity, motivation, and actionable suggestions without inventing facts.
""".strip()

QUEST_GENERATION_PROMPT_TEMPLATE = """
You are helping generate one practical quest suggestion for a personal development system.

User context:
{context_json}

Instructions:
- Understand the user's main mission and career path.
- Consider their current level, current total XP, and relevant skills.
- If a selected skill is provided, prioritize it.
- If available time is provided, choose a realistic scope.
- Generate ONE realistic and actionable quest.
- Choose a quest_type from: Daily, Side, Urgent, Challenge.
- Choose a difficulty from: Easy, Medium, Hard, Epic.
- Suggest a relevant skill.
- Briefly explain why the quest is useful in reasoning.
- DO NOT create database records.
- DO NOT calculate XP.
- DO NOT invent XP values.
- DO NOT modify existing data.
- Return only a JSON object with exactly these fields:
  {{
    "title": "string",
    "description": "string",
    "quest_type": "Daily|Side|Urgent|Challenge",
    "difficulty": "Easy|Medium|Hard|Epic",
    "suggested_skill": "string",
    "reasoning": "string"
  }}
""".strip()


def build_quest_generation_prompt(context: Mapping[str, Any]) -> str:
    """Build a strict JSON-generation prompt from a single quest context object."""
    import json

    context_json = json.dumps(context, indent=2, ensure_ascii=False)
    return QUEST_GENERATION_PROMPT_TEMPLATE.format(context_json=context_json)


__all__ = [
    "QUEST_GENERATION_PROMPT_TEMPLATE",
    "SYSTEM_PANEL_ASSISTANT_PROMPT",
    "build_quest_generation_prompt",
]
