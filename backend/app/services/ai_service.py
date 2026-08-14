"""AI service abstraction.

`AIProvider` is the narrow interface the rest of the app depends on --
"send a system + user prompt, get back a JSON string". `AIService` wraps a
provider with retries and Pydantic validation so callers only ever see a
validated `BusinessAnalysis` or an `AIServiceError`.

Swapping LLM vendors later means writing one new `AIProvider` subclass;
nothing else in the codebase touches the provider SDK directly.
"""
from __future__ import annotations

import json
import logging
from abc import ABC, abstractmethod

from openai import APIError, APITimeoutError, OpenAI
from pydantic import ValidationError

from app.core.config import Settings, get_settings
from app.schemas.analysis import BusinessAnalysis

logger = logging.getLogger(__name__)


class AIServiceError(Exception):
    """Raised when the AI provider fails or never returns usable output."""


class AIProvider(ABC):
    @abstractmethod
    def complete_json(self, system_prompt: str, user_prompt: str) -> str:
        """Call the model and return the raw text of its JSON response."""


class OpenAIProvider(AIProvider):
    """Concrete provider using an OpenAI-compatible chat completions API."""

    def __init__(self, api_key: str, model: str, base_url: str | None, timeout: int) -> None:
        self._client = OpenAI(api_key=api_key, base_url=base_url or None, timeout=timeout)
        self._model = model

    def complete_json(self, system_prompt: str, user_prompt: str) -> str:
        try:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                response_format={"type": "json_object"},
                temperature=0.2,
            )
        except APITimeoutError as exc:
            raise AIServiceError("The AI provider timed out. Please try again.") from exc
        except APIError as exc:
            raise AIServiceError(f"The AI provider returned an error: {exc}") from exc
        except Exception as exc:  # network errors, auth errors, etc.
            raise AIServiceError("Unexpected error while calling the AI provider.") from exc

        choice = response.choices[0] if response.choices else None
        content = choice.message.content if choice and choice.message else None
        if not content:
            raise AIServiceError("The AI provider returned an empty response.")
        return content


class AIService:
    def __init__(self, provider: AIProvider, max_retries: int = 2) -> None:
        self._provider = provider
        self._max_retries = max(0, max_retries)

    def analyze(self, system_prompt: str, user_prompt: str) -> BusinessAnalysis:
        last_error: Exception | None = None
        attempts = self._max_retries + 1
        for attempt in range(1, attempts + 1):
            try:
                raw = self._provider.complete_json(system_prompt, user_prompt)
            except AIServiceError as exc:
                last_error = exc
                logger.warning("AI call failed (attempt %s/%s): %s", attempt, attempts, exc)
                continue

            try:
                data = json.loads(raw)
                return BusinessAnalysis.model_validate(data)
            except (json.JSONDecodeError, ValidationError) as exc:
                last_error = exc
                logger.warning(
                    "AI output failed schema validation (attempt %s/%s): %s",
                    attempt,
                    attempts,
                    exc,
                )

        logger.error("AI analysis failed after %s attempt(s): %s", attempts, last_error)
        raise AIServiceError(
            "The AI service could not produce a valid, schema-conforming analysis. "
            "Please try again."
        ) from last_error


def build_ai_service(settings: Settings | None = None) -> AIService:
    settings = settings or get_settings()
    if not settings.ai_api_key:
        raise AIServiceError(
            "AI_API_KEY is not configured. Set it in backend/.env to enable analysis."
        )
    provider = OpenAIProvider(
        api_key=settings.ai_api_key,
        model=settings.ai_model,
        base_url=settings.ai_base_url,
        timeout=settings.ai_timeout_seconds,
    )
    return AIService(provider, max_retries=settings.ai_max_retries)
