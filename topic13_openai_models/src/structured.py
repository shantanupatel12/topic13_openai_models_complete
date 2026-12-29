"""Validated structured JSON output using the SDK's JSON response format."""
import json
from .client import build_client, validate_request

def structured_answer(messages, schema: dict, model="gpt-4o-mini", max_tokens=500):
    validate_request(messages, max_tokens)
    client = build_client()
    response = client.chat.completions.create(
        model=model, messages=messages, max_tokens=max_tokens,
        response_format={"type": "json_object"}
    )
    raw = response.choices[0].message.content
    try:
        value = json.loads(raw)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError("Invalid JSON response quarantined.") from exc
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object; response quarantined.")
    required = schema.get("required", [])
    missing = [key for key in required if key not in value]
    if missing:
        raise ValueError(f"Schema validation failed; missing keys: {missing}")
    return value, response
