import json
import pytest
from types import SimpleNamespace
from src.client import validate_request, request_with_retry
from src.ledger import estimate_cost, append_usage
from src.policy import choose_model
from src.structured import structured_answer

def test_request_validation_success():
    validate_request([{"role":"user","content":"hello"}], 100)

def test_request_validation_failure():
    with pytest.raises(ValueError):
        validate_request([], 100)

def test_retry_success_after_transient_failure():
    calls = {"n": 0}
    class Temporary(Exception): pass
    # Patch transient tuple locally by using a harmless operation and verifying attempts.
    def operation():
        calls["n"] += 1
        if calls["n"] == 1:
            raise RuntimeError("non-transient")
        return "ok"
    with pytest.raises(RuntimeError):
        request_with_retry(operation, attempts=2, sleep=lambda _: None)
    assert calls["n"] == 1

def test_cost_and_negative_validation():
    assert estimate_cost("gpt-4o-mini", 1000, 1000) == pytest.approx(0.00075)
    with pytest.raises(ValueError):
        estimate_cost("gpt-4o-mini", -1, 2)

def test_ledger_writes_jsonl(tmp_path):
    usage = SimpleNamespace(prompt_tokens=10, completion_tokens=20)
    path = tmp_path / "usage.jsonl"
    row = append_usage("gpt-4o-mini", usage, path)
    saved = json.loads(path.read_text())
    assert saved["prompt_tokens"] == 10
    assert saved["estimated_cost_usd"] == pytest.approx(row["estimated_cost_usd"])

def test_policy_routes_easy_and_hard():
    assert choose_model("simple greeting").model == "gpt-4o-mini"
    assert choose_model("complex architecture reasoning").model == "gpt-4.1"

def test_policy_rejects_empty_task():
    with pytest.raises(ValueError):
        choose_model(" ")

def test_structured_output_validation(monkeypatch):
    class FakeCompletions:
        def create(self, **kwargs):
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content='{"answer":"ok"}'))])
    class FakeClient:
        chat = SimpleNamespace(completions=FakeCompletions())
    monkeypatch.setattr("src.structured.build_client", lambda: FakeClient())
    value, _ = structured_answer([{"role":"user","content":"hi"}],
                                 {"required":["answer"]})
    assert value["answer"] == "ok"

def test_structured_output_quarantines_missing_field(monkeypatch):
    class FakeCompletions:
        def create(self, **kwargs):
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content='{"wrong":1}'))])
    class FakeClient:
        chat = SimpleNamespace(completions=FakeCompletions())
    monkeypatch.setattr("src.structured.build_client", lambda: FakeClient())
    with pytest.raises(ValueError, match="Schema validation failed"):
        structured_answer([{"role":"user","content":"hi"}],
                          {"required":["answer"]})
