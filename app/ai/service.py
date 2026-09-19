"""Service access point for AI text generation."""

from __future__ import annotations

import os

from app.ai.provider import AIProvider, GeminiProvider


def get_provider() -> AIProvider:
    """Return the configured AI provider for the project."""
    provider_name = os.getenv("AI_PROVIDER", "gemini").lower()

    if provider_name == "gemini":
        return GeminiProvider(api_key=os.getenv("GEMINI_API_KEY"))

    raise ValueError(f"Unsupported AI provider: {provider_name}")


def generate_text(prompt: str) -> str:
    """Generate text through the configured provider."""
    if not prompt or not prompt.strip():
        raise ValueError("Prompt cannot be empty.")

    provider = get_provider()
    return provider.generate(prompt)


__all__ = ["generate_text", "get_provider"]
