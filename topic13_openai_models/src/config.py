"""Configuration and safety limits for Topic 13."""
import os

DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
FRONTIER_MODEL = os.getenv("OPENAI_FRONTIER_MODEL", "gpt-4.1")
REQUEST_TIMEOUT_SECONDS = float(os.getenv("OPENAI_TIMEOUT_SECONDS", "30"))
MAX_ATTEMPTS = int(os.getenv("OPENAI_MAX_ATTEMPTS", "3"))
MAX_STEPS = int(os.getenv("OPENAI_MAX_STEPS", "5"))
MAX_INPUT_CHARS = int(os.getenv("MAX_INPUT_CHARS", "12000"))
MAX_OUTPUT_TOKENS = int(os.getenv("MAX_OUTPUT_TOKENS", "1200"))
BACKOFF_BASE_SECONDS = 0.5
BACKOFF_CAP_SECONDS = 4.0

# Illustrative USD prices per 1M tokens. Update from current provider pricing
# before using these estimates for billing or business decisions.
MODEL_PRICING = {
    "gpt-4o-mini": {"input": 0.15, "output": 0.60},
    "gpt-4.1-mini": {"input": 0.40, "output": 1.60},
    "gpt-4.1": {"input": 2.00, "output": 8.00},
}
