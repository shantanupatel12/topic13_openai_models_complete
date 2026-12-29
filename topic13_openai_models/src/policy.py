"""Simple, inspectable model routing policy."""
from dataclasses import dataclass
from .config import DEFAULT_MODEL, FRONTIER_MODEL

@dataclass(frozen=True)
class Route:
    task: str
    model: str
    reason: str

def choose_model(task: str) -> Route:
    normalized = task.strip().lower()
    if not normalized:
        raise ValueError("task description cannot be empty")
    hard_signals = ("complex", "multi-step", "architecture", "security review",
                    "reasoning", "debug", "high-stakes", "detailed analysis")
    hard = any(signal in normalized for signal in hard_signals)
    if hard:
        return Route(task, FRONTIER_MODEL,
                     "Higher reasoning or broader analysis is requested; route to frontier model.")
    return Route(task, DEFAULT_MODEL,
                 "Routine, low-complexity task; use the lower-cost mini model.")
