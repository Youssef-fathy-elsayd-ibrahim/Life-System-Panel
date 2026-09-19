from __future__ import annotations

import builtins

import pytest

from app.ai.prompts import SYSTEM_PANEL_ASSISTANT_PROMPT
from app.ai.provider import AIProvider, GeminiProvider
from app.ai.service import generate_text


def test_gemini_provider_can_be_initialized() -> None:
    provider = GeminiProvider(api_key="test-key")

    assert isinstance(provider, AIProvider)
    assert provider.api_key == "test-key"
    assert provider.model == "gemini-3.6-flash"


def test_system_panel_prompt_is_loaded() -> None:
    assert isinstance(SYSTEM_PANEL_ASSISTANT_PROMPT, str)
    assert len(SYSTEM_PANEL_ASSISTANT_PROMPT.strip()) > 0
    assert "assistant" in SYSTEM_PANEL_ASSISTANT_PROMPT.lower()


def test_generate_text_uses_configured_provider(monkeypatch) -> None:
    class StubProvider:
        def generate(self, prompt: str) -> str:
            return f"stubbed:{prompt}"

    monkeypatch.setattr("app.ai.service.get_provider", lambda: StubProvider())

    result = generate_text("hello from phase 2")

    assert result == "stubbed:hello from phase 2"


def test_missing_gemini_sdk_reports_safe_diagnostic(monkeypatch) -> None:
    real_import = builtins.__import__

    def fake_import(name, *args, **kwargs):
        if name == "google" or name.startswith("google."):
            raise ModuleNotFoundError("No module named 'google.genai'")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake_import)

    with pytest.raises(RuntimeError, match="Gemini SDK/API compatibility error"):
        GeminiProvider(api_key="test-key").generate("hello")


def test_invalid_model_error_is_reported_safely() -> None:
    message = (
        "404 NOT_FOUND. {'error': {'code': 404, 'message': 'This model models/gemini-2.0-flash is no longer available. "
        "Please update your code to use models/gemini-3.6-flash for the latest features and improvements.'}}"
    )

    diagnostic = __import__("app.ai.provider", fromlist=["_safe_provider_error_message"])._safe_provider_error_message(
        RuntimeError(message)
    )

    assert "invalid model" in diagnostic.lower()
    assert "gemini-3.6-flash" not in diagnostic.lower()
