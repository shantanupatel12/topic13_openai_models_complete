"""OpenAI client wrapper: environment-only key, timeout, bounded retries."""
from __future__ import annotations
import os
import random
import time
from typing import Any
from openai import OpenAI
from openai import APIConnectionError, APITimeoutError, RateLimitError, InternalServerError
from .config import (REQUEST_TIMEOUT_SECONDS, MAX_ATTEMPTS, MAX_INPUT_CHARS,
                     MAX_OUTPUT_TOKENS, BACKOFF_BASE_SECONDS, BACKOFF_CAP_SECONDS)

TRANSIENT_ERRORS = (APIConnectionError, APITimeoutError, RateLimitError, InternalServerError)

def build_client() -> OpenAI:
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("OPENAI_API_KEY is missing. Set it in your environment; never put it in source.")
    return OpenAI(api_key=key, timeout=REQUEST_TIMEOUT_SECONDS, max_retries=0)

def validate_request(messages: list[dict[str, str]], max_tokens: int) -> None:
    if not isinstance(messages, list) or not messages:
        raise ValueError("messages must be a non-empty list")
    if max_tokens < 1 or max_tokens > MAX_OUTPUT_TOKENS:
        raise ValueError(f"max_tokens must be between 1 and {MAX_OUTPUT_TOKENS}")
    total_chars = sum(len(str(m.get("content", ""))) for m in messages)
    if total_chars > MAX_INPUT_CHARS:
        raise ValueError(f"input budget exceeded: {total_chars} chars > {MAX_INPUT_CHARS}")

def request_with_retry(operation, *, attempts: int = MAX_ATTEMPTS, sleep=time.sleep):
    """Run an SDK operation with capped exponential backoff for transient errors."""
    if attempts < 1 or attempts > MAX_ATTEMPTS:
        raise ValueError(f"attempts must be between 1 and {MAX_ATTEMPTS}")
    for attempt in range(attempts):
        try:
            return operation()
        except TRANSIENT_ERRORS:
            if attempt == attempts - 1:
                raise
            delay = min(BACKOFF_BASE_SECONDS * (2 ** attempt), BACKOFF_CAP_SECONDS)
            print(f"RETRY attempt={attempt + 1} wait_seconds={delay:.1f}")
            sleep(delay)

def complete(messages: list[dict[str, str]], model: str = "gpt-4o-mini",
             max_tokens: int = 500, **kwargs: Any) -> tuple[str, Any]:
    validate_request(messages, max_tokens)
    client = build_client()
    response = request_with_retry(lambda: client.chat.completions.create(
        model=model, messages=messages, max_tokens=max_tokens, **kwargs
    ))
    content = response.choices[0].message.content
    if not isinstance(content, str) or not content.strip():
        raise ValueError("Model returned empty or invalid text; response quarantined.")
    return content, response
