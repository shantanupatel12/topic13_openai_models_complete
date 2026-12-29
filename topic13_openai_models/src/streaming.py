"""Stream text chunks and allow graceful cancellation after a chunk limit."""
from .client import build_client, validate_request
from .config import MAX_STEPS

def stream_text(messages, model="gpt-4o-mini", max_tokens=300, max_chunks=MAX_STEPS):
    validate_request(messages, max_tokens)
    if max_chunks < 1 or max_chunks > MAX_STEPS:
        raise ValueError(f"max_chunks must be between 1 and {MAX_STEPS}")
    client = build_client()
    stream = client.chat.completions.create(
        model=model, messages=messages, max_tokens=max_tokens,
        stream=True, stream_options={"include_usage": True}
    )
    try:
        count = 0
        for event in stream:
            if event.choices and event.choices[0].delta.content:
                count += 1
                yield event.choices[0].delta.content
                if count >= max_chunks:
                    print(f"STEP_LIMIT reached: {max_chunks}; stream cancelled gracefully")
                    break
    finally:
        close = getattr(stream, "close", None)
        if callable(close):
            close()
