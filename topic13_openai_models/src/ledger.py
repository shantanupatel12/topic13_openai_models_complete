"""Append-only JSONL usage ledger and transparent estimated cost calculation."""
import json
from datetime import datetime, timezone
from pathlib import Path
from .config import MODEL_PRICING

def estimate_cost(model: str, prompt_tokens: int, completion_tokens: int) -> float:
    if prompt_tokens < 0 or completion_tokens < 0:
        raise ValueError("token counts cannot be negative")
    price = MODEL_PRICING.get(model)
    if price is None:
        raise ValueError(f"No pricing configured for model {model}; refusing to guess.")
    return (prompt_tokens * price["input"] + completion_tokens * price["output"]) / 1_000_000

def append_usage(model: str, usage, path="usage.jsonl", call_id=None):
    prompt = int(usage.prompt_tokens)
    completion = int(usage.completion_tokens)
    row = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "call_id": call_id,
        "model": model,
        "prompt_tokens": prompt,
        "completion_tokens": completion,
        "estimated_cost_usd": estimate_cost(model, prompt, completion),
        "pricing_note": "Estimate based on rates in src/config.py; verify current provider pricing."
    }
    target = Path(path); target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")
    return row
