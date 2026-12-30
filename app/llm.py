"""Minimal client for any OpenAI-compatible chat API with JSON mode."""
import time

import httpx

from . import config


class LLMError(RuntimeError):
    pass


def _wait_seconds(reply: httpx.Response, attempt: int, max_wait: float) -> float | None:
    """How long to wait before trying again, or None if trying again will not help."""
    if reply.status_code == 429:
        try:
            wait = float(reply.headers.get("retry-after", 2 ** attempt)) + 0.5
        except ValueError:
            wait = 2.0 ** attempt
        return wait if wait <= max_wait else None  # a long wait means a daily limit
    return 2.0 ** attempt if reply.status_code >= 500 and attempt < 2 else None


def ask_json(system: str, user: str, max_wait: float = 5, attempts: int = 3, on_wait=None) -> str:
    """Return the model's reply text. The web app waits a few seconds; the evaluation passes a longer max_wait."""
    try:
        for attempt in range(attempts):
            reply = httpx.post(
                f"{config.LLM_BASE_URL}/chat/completions",
                headers={"Authorization": f"Bearer {config.LLM_API_KEY}"},
                json={"model": config.LLM_MODEL, "temperature": 0, "response_format": {"type": "json_object"},
                      "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]},
                timeout=45,
            )
            if reply.is_success:
                return reply.json()["choices"][0]["message"]["content"] or ""
            wait = _wait_seconds(reply, attempt, max_wait)
            if wait is None or attempt == attempts - 1:
                break
            if on_wait:
                on_wait(wait)
            time.sleep(wait)
    except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError) as exc:
        raise LLMError(f"AI call failed: {type(exc).__name__}") from exc
    if reply.status_code == 429:
        raise LLMError("The AI provider's usage limit is reached. Try again later.")
    raise LLMError(f"The AI provider returned HTTP {reply.status_code}.")
