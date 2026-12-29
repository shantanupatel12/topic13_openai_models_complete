"""Run a 10-prompt parameter experiment against the real OpenAI API."""
import json
from pathlib import Path
from .client import complete

PROMPTS = [
    "Explain photosynthesis in one sentence.",
    "Give three names for a study app.",
    "Summarize why sleep matters in 25 words.",
    "Write a friendly reminder to drink water.",
    "Explain an API to a beginner.",
    "List two benefits of unit testing.",
    "Describe a rainy day in one sentence.",
    "Give a simple definition of recursion.",
    "Suggest a title for a budgeting article.",
    "Explain the difference between data and information.",
]

def run_experiment(output="outputs/parameter_results.jsonl", model="gpt-4o-mini"):
    out = Path(output); out.parent.mkdir(parents=True, exist_ok=True)
    settings = [
        {"temperature": 0.0, "top_p": 1.0, "max_tokens": 80},
        {"temperature": 0.7, "top_p": 1.0, "max_tokens": 80},
        {"temperature": 1.0, "top_p": 1.0, "max_tokens": 80},
        {"temperature": 0.7, "top_p": 0.7, "max_tokens": 80},
        {"temperature": 0.7, "top_p": 1.0, "max_tokens": 25},
    ]
    rows = []
    with out.open("w", encoding="utf-8") as f:
        for index, prompt in enumerate(PROMPTS, 1):
            setting = settings[(index - 1) % len(settings)]
            text, response = complete([{"role":"user","content":prompt}],
                                      model=model, **setting)
            row = {"prompt_number": index, "prompt": prompt, "settings": setting,
                   "output": text, "prompt_tokens": response.usage.prompt_tokens,
                   "completion_tokens": response.usage.completion_tokens}
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            rows.append(row)
    print(f"Completed {len(rows)} prompts; saved {out}")
    return rows

if __name__ == "__main__":
    run_experiment()
