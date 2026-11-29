"""Thin wrapper around the Claude (Anthropic) API.

* The API key stays on the server (settings.ANTHROPIC_API_KEY).
* Timeouts and retries are configured on the client.
* Every call is logged to AIUsageLog with token counts and an estimated cost.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Iterator

from django.conf import settings

from tutor.models import AIUsageLog

logger = logging.getLogger(__name__)

MAX_TOKENS = 16000


class AIUnavailable(Exception):
    """Raised when the provider is not configured or fails."""


@dataclass
class StreamResult:
    text: str = ""
    prompt_tokens: int = 0
    completion_tokens: int = 0
    chunks: list[str] = field(default_factory=list)


def get_client():
    if not settings.ANTHROPIC_API_KEY:
        raise AIUnavailable("The AI tutor isn't configured yet: set ANTHROPIC_API_KEY on the server.")
    from anthropic import Anthropic

    return Anthropic(
        api_key=settings.ANTHROPIC_API_KEY,
        timeout=settings.ANTHROPIC_TIMEOUT_SECONDS,
        max_retries=settings.ANTHROPIC_MAX_RETRIES,
    )


def estimate_cost(prompt_tokens: int, completion_tokens: int) -> Decimal:
    cost = (
        prompt_tokens * settings.ANTHROPIC_INPUT_COST_PER_M
        + completion_tokens * settings.ANTHROPIC_OUTPUT_COST_PER_M
    ) / 1_000_000
    return Decimal(str(round(cost, 6)))


def log_usage(user, feature: str, prompt_tokens=0, completion_tokens=0, success=True, error=""):
    AIUsageLog.objects.create(
        user=user, feature=feature, model=settings.ANTHROPIC_MODEL,
        prompt_tokens=prompt_tokens, completion_tokens=completion_tokens,
        estimated_cost_usd=estimate_cost(prompt_tokens, completion_tokens),
        success=success, error=error[:200],
    )


def split_system(messages: list[dict]) -> tuple[str, list[dict]]:
    """Claude takes the system prompt as a separate parameter, not a message."""
    system = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
    return system, [m for m in messages if m["role"] != "system"]


def stream_chat(messages: list[dict], result: StreamResult) -> Iterator[str]:
    """Yield text deltas; fills `result` with the full text and token usage."""
    client = get_client()
    system, chat = split_system(messages)
    try:
        with client.beta.messages.stream(
            model=settings.ANTHROPIC_MODEL,
            max_tokens=MAX_TOKENS,
            system=system,
            messages=chat,
            output_config={"effort": settings.ANTHROPIC_EFFORT},
            # If a safety classifier declines, the request is re-run on a fallback model server-side.
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        ) as stream:
            for delta in stream.text_stream:
                result.text += delta
                yield delta
            final = stream.get_final_message()
        usage = final.usage
        result.prompt_tokens = (
            (usage.input_tokens or 0)
            + (usage.cache_read_input_tokens or 0)
            + (usage.cache_creation_input_tokens or 0)
        )
        result.completion_tokens = usage.output_tokens or 0
        if final.stop_reason == "refusal":
            raise AIUnavailable("The tutor can't help with that request. Try rephrasing your question.")
    except AIUnavailable:
        raise
    except Exception as exc:  # provider/network errors
        logger.warning("AI provider error: %s", type(exc).__name__)
        raise AIUnavailable("The AI provider is unavailable right now. Please try again.") from exc
