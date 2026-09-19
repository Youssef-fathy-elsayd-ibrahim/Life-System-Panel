"""Provider abstraction for AI-backed text generation."""

from __future__ import annotations

import os
from abc import ABC, abstractmethod


def _safe_provider_error_message(exc: Exception) -> str:
    """Map provider exceptions to a safe, user-facing diagnostic without exposing secrets."""
    message = str(exc).lower()

    if "google-genai" in message or "google.genai" in message or "no module named" in message or "module not found" in message:
        return "Gemini SDK/API compatibility error: the google-genai package is not installed or incompatible with this environment."
    if "api key" in message or "authentication" in message or "unauthorized" in message or "forbidden" in message:
        return "authentication/API key error: the configured Gemini API key is invalid or rejected."
    if "model" in message and (
        "not found" in message
        or "no longer available" in message
        or "unsupported" in message
        or "invalid" in message
        or "not supported" in message
    ):
        return "invalid model or SDK/API compatibility error: the configured Gemini model is not supported by the installed SDK."
    if "rate limit" in message or "quota" in message or "429" in message or "too many requests" in message:
        return "quota/rate limit error: the Gemini API request was rejected because of rate limiting or quota restrictions."
    if "network" in message or "timeout" in message or "connection" in message or "503" in message or "failed to connect" in message:
        return "network/request error: the Gemini service could not be reached successfully."
    if "response" in message or "json" in message or "parse" in message:
        return "invalid response from the Gemini API."
    if "invalid request" in message or "unsupported parameter" in message or "unexpected keyword" in message or "missing required" in message:
        return "invalid request/configuration error: the Gemini request is malformed or uses an unsupported parameter."
    if "configure" in message or "api_key" in message or "missing" in message or "empty" in message:
        return "configuration error: Gemini is not configured correctly."
    return "Gemini provider error: the configured provider could not complete the request."


class AIProvider(ABC):
    """Base interface for all AI providers."""

    @abstractmethod
    def generate(self, prompt: str) -> str:
        """Generate text from the provided prompt."""


class GeminiProvider(AIProvider):
    """Google Gemini-based provider implementation."""

    def __init__(self, api_key: str | None = None, model: str = "gemini-3.6-flash") -> None:
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.model = model
        self._client = None

    def _initialize_client(self) -> None:
        try:
            from google import genai
        except ImportError as exc:  # pragma: no cover - dependency guard
            raise RuntimeError(
                "Gemini SDK/API compatibility error: the google-genai package is not installed or incompatible with this environment."
            ) from exc

        if not self.api_key or not self.api_key.strip():
            raise ValueError("Gemini provider configuration error: GEMINI_API_KEY is missing or empty.")

        if not self.model or not self.model.strip():
            raise ValueError("Gemini provider configuration error: the configured model name is missing or empty.")

        try:
            self._client = genai.Client(api_key=self.api_key)
        except Exception as exc:
            raise RuntimeError(
                "Gemini authentication/configuration error: the configured API key could not be used to initialize the provider."
            ) from exc

    def _extract_text(self, response: object) -> str:
        text = getattr(response, "text", None)
        if text:
            return str(text)

        candidates = getattr(response, "candidates", None) or []
        for candidate in candidates:
            content = getattr(candidate, "content", None)
            if not content:
                continue
            parts = getattr(content, "parts", None) or []
            for part in parts:
                part_text = getattr(part, "text", None)
                if part_text:
                    return str(part_text)

        return str(response)

    def generate(self, prompt: str) -> str:
        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        if self._client is None:
            try:
                self._initialize_client()
            except Exception as exc:
                raise RuntimeError(_safe_provider_error_message(exc)) from exc

        if self._client is None:
            raise RuntimeError("Gemini provider error: the client is not configured.")

        try:
            response = self._client.models.generate_content(model=self.model, contents=prompt)
        except Exception as exc:
            raise RuntimeError(_safe_provider_error_message(exc)) from exc

        return self._extract_text(response)
