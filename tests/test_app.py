import json

import httpx
import pytest
from fastapi.testclient import TestClient

from app import config, extract, llm, main
from app.extract import hide_private, parse_reply, read_with_words

client = TestClient(main.app)


@pytest.fixture(autouse=True)
def no_real_ai(monkeypatch):
    monkeypatch.setattr(config, "LLM_API_KEY", "")
    main._recent.clear()


def ai_on(monkeypatch, answer):
    for name in ("LLM_API_KEY", "LLM_BASE_URL", "LLM_MODEL"):
        monkeypatch.setattr(config, name, "test")
    monkeypatch.setattr(llm, "ask_json", answer)


def test_private_numbers_are_hidden():
    hidden = hide_private("Aadhaar 1234 5678 9012, phone 9876543210, +91 98765 43210, a@b.com, income 150000, ఆధార్ ౧౨౩౪౫౬౭౮౯౦౧౨")
    assert not any(x in hidden for x in ("5678", "98765", "43210", "a@b.com"))
    assert "150000" in hidden


def test_private_numbers_never_reach_the_ai(monkeypatch):
    seen = []
    ai_on(monkeypatch, lambda system, user, **_: seen.append(user) or '{"facts": {}}')
    client.post("/api/read", json={"text": "My Aadhaar is 123456789012 and I am 40"})
    assert seen and "123456789012" not in seen[0]


def test_ai_facts_need_a_real_quote():
    reply = json.dumps({"facts": {"age": {"value": 40, "quote": "I am 40"}, "bpl": {"value": True, "quote": "I have a BPL card"},
                                  "gender": {"value": "male", "quote": ""}, "bank_account": {"value": True}}})
    facts, quotes = parse_reply(reply, "Hello, I am 40.")
    assert facts == {"age": 40} and quotes == {"age": "I am 40"}


@pytest.mark.parametrize("value,expected", [
    ({"amount": 10000, "period": "month", "whose": "family"}, {"family_income": 120000}),
    ({"amount": 120000, "period": "year", "whose": "person"}, {"personal_monthly_income": 10000}),
    ({"amount": "lots", "period": "year", "whose": "person"}, {}), ("x", {})])
def test_income_is_converted_by_code(value, expected):
    assert parse_reply(json.dumps({"facts": {"income": {"value": value, "quote": "earn"}}}), "we earn")[0] == expected


@pytest.mark.parametrize("reply", ["not json", "[]", '{"facts": 3}', "{}"])
def test_unreadable_ai_reply_falls_back_to_words(monkeypatch, reply):
    ai_on(monkeypatch, lambda *a, **k: reply)
    body = client.post("/api/read", json={"text": "I am 40 and a farmer"}).json()
    assert body["method"] == "words" and body["warning"] and body["facts"]["age"] == 40


@pytest.mark.parametrize("wait,calls", [("0", 3), ("5000", 1)])
def test_rate_limit_waits_only_when_useful(monkeypatch, wait, calls):
    seen = []
    monkeypatch.setattr(llm.time, "sleep", lambda s: None)
    monkeypatch.setattr(llm.httpx, "post", lambda *a, **k: seen.append(1) or httpx.Response(429, headers={"retry-after": wait}))
    with pytest.raises(llm.LLMError, match="usage limit"):
        llm.ask_json("s", "u")
    assert len(seen) == calls


@pytest.mark.parametrize("text,lang", [("I am a farmer", "en"), ("मैं किसान हूँ", "hi"), ("నేను రైతును", "te")])
def test_three_languages(text, lang):
    body = client.post("/api/read", json={"text": text}).json()
    assert body["language"] == lang and body["facts"] == {"occupations": ["farmer"]}


def test_match_returns_translated_cards_and_questions():
    body = client.post("/api/match", json={"facts": {"age": 72}, "lang": "te"}).json()
    card = next(c for c in body["results"]["yes"] if c["id"] == "ayushman-70")
    assert "ఆయుష్మాన్" in card["name"] and card["source"].startswith("https://")
    assert len(body["questions"]) == 3


def test_removed_fact_changes_the_answer():
    facts = {"age": 72}
    assert client.post("/api/match", json={"facts": facts}).json()["results"]["yes"]
    assert not client.post("/api/match", json={"facts": {}}).json()["results"]["yes"]


def test_bad_input_and_request_limit():
    assert client.post("/api/read", json={"text": "x"}).status_code == 422
    assert client.post("/api/match", json={"facts": {}, "lang": "fr"}).status_code == 422
    codes = [client.post("/api/read", json={"text": "I am 40"}).status_code for _ in range(11)]
    assert codes == [200] * 10 + [429]


def test_words_negatives():
    facts, _ = read_with_words("I don't have a bank account, we have no land and I don't pay income tax.")
    assert facts["bank_account"] is False and facts["land_owner"] is False and facts["income_tax_payer"] is False


def test_page_loads_without_inserting_html():
    page = client.get("/").text
    assert "innerHTML" not in page and client.get("/api/health").json()["schemes"] == 52


@pytest.mark.parametrize("text,name,expected", [
    ("मैं बीएससी में हूँ", "social_category", None), ("నేను బీఎస్సీ చదువుతున్నాను", "social_category", None), ("మేము ఎస్సీ", "social_category", "SC"),
    ("मैंने आयकर कभी नहीं दिया", "income_tax_payer", False), ("నేను ఆదాయపు పన్ను కట్టలేదు", "income_tax_payer", False),
    ("घर में कोई सरकारी कर्मचारी नहीं है", "govt_employee_family", False), ("We use a lot of current at home", "owns_house", None),
    ("My daughter is 6 years old", "age", None), ("My daughter is 6 years old", "daughter_under_10", True)])
def test_words_do_not_reverse_the_meaning(text, name, expected):
    assert read_with_words(text)[0].get(name) == expected


def test_ai_reply_with_an_extra_level_is_still_read():
    fact = {"age": {"value": 38, "quote": "38 year old"}}
    for reply in ({"facts": {"person": fact}}, {"facts": fact}):
        assert parse_reply(json.dumps(reply), "I'm a 38 year old man")[0] == {"age": 38}
    assert parse_reply('{"facts": {"person": {}}}', "hello")[0] == {}
