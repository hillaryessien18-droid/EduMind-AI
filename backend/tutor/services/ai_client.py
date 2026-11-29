"""Thin wrapper around the AI provider: a free OpenAI-compatible API (Gemini by default) or Claude.

* The API key stays on the server (settings.AI_API_KEY or settings.ANTHROPIC_API_KEY).
* Timeouts and retries are configured on the client.
* Every call is logged to AIUsageLog with token counts and an estimated cost.
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Iterator

import httpx
from django.conf import settings

from tutor.models import AIUsageLog

logger = logging.getLogger(__name__)

MAX_TOKENS = 16000
# Open models on free tiers cap output much lower than Claude; a tutor answer fits easily.
FREE_MAX_TOKENS = 4096


class AIUnavailable(Exception):
    """Raised when the provider is not configured or fails."""


@dataclass
class StreamResult:
    text: str = ""
    prompt_tokens: int = 0
    completion_tokens: int = 0
    chunks: list[str] = field(default_factory=list)
    model: str = ""  # The model that actually answered (one of AI_MODELS).


def is_anthropic() -> bool:
    return settings.AI_PROVIDER == "anthropic"


def current_model() -> str:
    return settings.ANTHROPIC_MODEL if is_anthropic() else settings.AI_MODEL


def get_client():
    if is_anthropic():
        if not settings.ANTHROPIC_API_KEY:
            raise AIUnavailable("The AI tutor isn't configured yet: set ANTHROPIC_API_KEY on the server.")
        from anthropic import Anthropic

        return Anthropic(
            api_key=settings.ANTHROPIC_API_KEY,
            timeout=settings.AI_TIMEOUT_SECONDS,
            max_retries=settings.AI_MAX_RETRIES,
        )
    if not settings.AI_BASE_URL:
        raise AIUnavailable(f"Unknown AI_PROVIDER {settings.AI_PROVIDER!r}: use gemini, mistral, groq or anthropic.")
    if not settings.AI_API_KEY:
        raise AIUnavailable(
            f"The AI tutor isn't configured yet: set {settings.AI_PROVIDER.upper()}_API_KEY on the server."
        )
    return httpx.Client(
        base_url=settings.AI_BASE_URL,
        headers={"Authorization": f"Bearer {settings.AI_API_KEY}"},
        timeout=httpx.Timeout(settings.AI_TIMEOUT_SECONDS, connect=10),
    )


def estimate_cost(prompt_tokens: int, completion_tokens: int) -> Decimal:
    if not is_anthropic():
        return Decimal("0")  # Free tier.
    cost = (
        prompt_tokens * settings.ANTHROPIC_INPUT_COST_PER_M
        + completion_tokens * settings.ANTHROPIC_OUTPUT_COST_PER_M
    ) / 1_000_000
    return Decimal(str(round(cost, 6)))


def log_usage(user, feature: str, prompt_tokens=0, completion_tokens=0, success=True, error="", model=""):
    AIUsageLog.objects.create(
        user=user, feature=feature, model=model or current_model(),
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
    try:
        if is_anthropic():
            yield from _stream_anthropic(client, messages, result)
        else:
            yield from _stream_openai_compatible(client, messages, result)
    except AIUnavailable:
        raise
    except Exception as exc:  # provider/network errors
        # The provider's own message (e.g. "credit balance is too low") goes to the server log only.
        logger.warning("AI provider error: %s %s", type(exc).__name__, str(exc)[:300])
        raise AIUnavailable("The AI provider is unavailable right now. Please try again.") from exc


def _stream_anthropic(client, messages, result):
    system, chat = split_system(messages)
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


def _open_stream(client, payload, result):
    """Start the streamed request before any text is sent. A model that is busy (429/5xx), retired
    (404) or not answering hands over to the next one in AI_MODELS; the list is retried
    AI_MAX_RETRIES times. Free tiers often overload one model while others still answer."""
    error = None
    for _ in range(settings.AI_MAX_RETRIES + 1):
        for model in settings.AI_MODELS:
            try:
                res = client.send(
                    client.build_request("POST", "/chat/completions", json={**payload, "model": model}), stream=True,
                )
            except httpx.TimeoutException as exc:
                logger.warning("AI model %s did not answer in time", model)
                error = exc
                continue
            if res.status_code < 400:
                result.model = model
                return res
            body = res.read().decode(errors="replace")[:300]
            res.close()
            if res.status_code in (404, 429) or res.status_code >= 500:
                logger.warning("AI model %s unavailable: %s %s", model, res.status_code, body)
                error = res
                continue
            raise httpx.HTTPStatusError(f"{res.status_code}: {body}", request=res.request, response=res)
    if isinstance(error, httpx.Response) and error.status_code == 404:
        raise httpx.HTTPStatusError(f"404: no configured model exists: {settings.AI_MODELS}", request=error.request, response=error)
    raise AIUnavailable("The free AI tutor is busy right now. Please wait a minute and try again.")


def _stream_openai_compatible(client, messages, result):
    payload = {
        "messages": messages,
        "max_tokens": FREE_MAX_TOKENS,
        "stream": True,
        "stream_options": {"include_usage": True},
    }
    with client:
        res = _open_stream(client, payload, result)
        try:
            for line in res.iter_lines():
                if not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if data == "[DONE]":
                    break
                chunk = json.loads(data)
                # Groq reports usage in x_groq; other OpenAI-compatible APIs in the last chunk.
                usage = chunk.get("usage") or (chunk.get("x_groq") or {}).get("usage")
                if usage:
                    result.prompt_tokens = usage.get("prompt_tokens") or 0
                    result.completion_tokens = usage.get("completion_tokens") or 0
                for choice in chunk.get("choices") or []:
                    delta = (choice.get("delta") or {}).get("content")
                    if delta:
                        result.text += delta
                        yield delta
        finally:
            res.close()
