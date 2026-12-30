from app import extract
from eval import run_eval

ITEMS = [{"id": "a", "lang": "en", "text": "I am 40", "facts": {"age": 40}},
         {"id": "b", "lang": "en", "text": "I am 50", "facts": {"age": 50}}]


def test_stopping_keeps_finished_messages_and_continues(monkeypatch, tmp_path):
    monkeypatch.setattr(run_eval, "SAVED", tmp_path / "results" / "ai.jsonl")
    calls = []

    def stop_on_second(text, **_):
        calls.append(text)
        if len(calls) == 2:
            raise KeyboardInterrupt
        return {"age": int(text[-2:])}, {}

    monkeypatch.setattr(extract, "read_with_ai", stop_on_second)
    assert run_eval.read_ai(ITEMS) == {0: {"age": 40}}
    assert run_eval.read_ai(ITEMS) == {0: {"age": 40}, 1: {"age": 50}}
    assert calls == ["I am 40", "I am 50", "I am 50"]


def test_test_people_are_never_in_the_tuning_set():
    ids = [{x["id"] for x in run_eval.load(s)} for s in ("tune", "test")]
    assert len(ids[0]) == 12 and len(ids[1]) == 24 and not ids[0] & ids[1]
