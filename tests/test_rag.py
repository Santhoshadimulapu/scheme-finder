import json

import numpy as np
import pytest
from fastapi.testclient import TestClient

from app import config, llm, main, rag

PASSAGES = [
    {"schemes": ["pm-svanidhi"], "title": "PM SVANidhi", "url": "https://example.gov.in/a", "text": "The first loan is up to ₹15,000 for 12 months. The vendor must be 18 years and above."},
    {"schemes": ["pmmvy"], "title": "PMMVY", "url": "https://example.gov.in/b", "text": "Rs 5000 is given for the first child in two instalments."},
]


def reply(answer="The first loan is up to ₹15,000.", quote="first loan is up to ₹15,000", passage=1, found=True):
    return json.dumps({"found": found, "answer": answer, "quotes": [{"passage": passage, "quote": quote}]})


@pytest.fixture
def small_index(monkeypatch):
    from sklearn.feature_extraction.text import TfidfVectorizer
    words = TfidfVectorizer()
    matrix = words.fit_transform(p["text"] for p in PASSAGES)
    monkeypatch.setattr(rag, "_index", lambda: (PASSAGES, np.eye(2, dtype=np.float32), words, matrix))
    monkeypatch.setattr(rag, "embed", lambda texts: np.array([[1.0, 0.1]], dtype=np.float32))
    monkeypatch.setattr(rag, "ready", lambda: True)
    for name in ("LLM_API_KEY", "LLM_BASE_URL", "LLM_MODEL"):
        monkeypatch.setattr(config, name, "test")
    main._recent.clear()


def test_supported_answer_is_kept():
    good = rag.check_answer(reply(), PASSAGES, "How much?")
    assert good["quotes"][0]["url"] == "https://example.gov.in/a"


@pytest.mark.parametrize("bad", [
    reply(quote="the loan is interest free for all"),          # invented quote
    reply(passage=2), reply(passage=9), reply(passage=0),      # quote is not in that passage
    reply(answer="The first loan is up to ₹50,000."),          # invented number
    reply(answer="మొదటి రుణం ₹౫౦,౦౦౦ వరకు."),                 # invented number in Telugu digits
    reply(found=False), reply(answer=""), "not json", "[]", '{"found": true, "answer": 3, "quotes": []}'])
def test_unsupported_answers_are_rejected(bad):
    assert rag.check_answer(bad, PASSAGES, "How much?") is None


def test_ask_gives_a_cited_answer(small_index, monkeypatch):
    monkeypatch.setattr(llm, "ask_json", lambda *a, **k: reply())
    body = TestClient(main.app).post("/api/ask", json={"question": "How much is the first loan?", "scheme_id": "pm-svanidhi"}).json()
    assert body["status"] == "answered" and "15,000" in body["answer"]


def test_chosen_scheme_limits_the_search(small_index):
    assert [p["title"] for p in rag.search("first loan", "pmmvy")] == ["PMMVY"]
    assert rag.search("first loan", "tg-family-insurance") == []


def test_ai_failure_shows_the_passages_instead(small_index, monkeypatch):
    def fail(*a, **k):
        raise llm.LLMError("limit")
    monkeypatch.setattr(llm, "ask_json", fail)
    body = TestClient(main.app).post("/api/ask", json={"question": "How much is the first loan?"}).json()
    assert body["status"] == "passages" and "PM SVANidhi" in [p["title"] for p in body["passages"]]


def test_private_numbers_are_removed_from_questions(small_index, monkeypatch):
    seen = []
    monkeypatch.setattr(llm, "ask_json", lambda s, u, **k: seen.append(u) or reply())
    TestClient(main.app).post("/api/ask", json={"question": "My Aadhaar is 1234 5678 9012, what loan?"})
    assert seen and "5678" not in seen[0]


def test_unknown_scheme_and_missing_documents(monkeypatch):
    main._recent.clear()
    monkeypatch.setattr(rag, "ready", lambda: False)
    client = TestClient(main.app)
    assert client.post("/api/ask", json={"question": "How much?", "scheme_id": "nope"}).status_code == 404
    assert client.post("/api/ask", json={"question": "How much?"}).json()["status"] == "not_ready"
