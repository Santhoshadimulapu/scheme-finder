import time
from collections import defaultdict, deque
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from . import config, extract, rag, search, text
from .facts import FACTS, clean
from .rules import SCHEMES, check_all, next_questions

app = FastAPI(title="Scheme Finder")
BY_ID = {scheme["id"]: scheme for scheme in SCHEMES}
READS_PER_MINUTE = 10
_recent: dict[str, deque] = defaultdict(deque)


class ReadIn(BaseModel):
    text: str = Field(min_length=3, max_length=1500)


class MatchIn(BaseModel):
    facts: dict = Field(default_factory=dict, max_length=60)
    text: str = Field(default="", max_length=1500)
    lang: Literal["en", "hi", "te"] = "en"


class AskIn(BaseModel):
    question: str = Field(min_length=3, max_length=300)
    scheme_id: str | None = Field(default=None, max_length=60)
    lang: Literal["en", "hi", "te"] = "en"


def _limit(client: str) -> None:
    """Protect the AI quota. Addresses are kept in memory for one minute only."""
    now = time.monotonic()
    for key in [k for k, times in _recent.items() if now - times[-1] > 60]:
        del _recent[key]
    times = _recent[client]
    while times and now - times[0] > 60:
        times.popleft()
    if len(times) >= READS_PER_MINUTE:
        raise HTTPException(429, "Too many requests. Please wait a minute.")
    times.append(now)


@app.post("/api/read")
def read(body: ReadIn, request: Request):
    _limit(request.client.host if request.client else "unknown")
    return extract.read(body.text)


def _question(name: str, lang: str) -> dict:
    kind, allowed = FACTS[name]
    options = [True, False] if kind == "bool" else allowed if kind in ("choice", "list") else []
    return {"name": name, "kind": kind, "label": text.LABELS[name][lang],
            "options": [{"value": v, "label": text.show(name, v, lang)} for v in options]}


def _card(result: dict, lang: str) -> dict:
    scheme = BY_ID[result["id"]]
    return {"id": scheme["id"], "status": result["status"], "topic": scheme["topic"],
            "name": scheme["name"][lang], "benefit": scheme["benefit"][lang], "also_check": scheme["also_check"],
            "source": scheme["source"], "source_check": scheme["source_check"], "last_checked": scheme["last_checked"],
            "lines": [{"text": text.describe(line["rule"], lang), "ok": line["ok"]} for line in result["lines"]]}


@app.post("/api/match")
def match(body: MatchIn):
    facts = clean(body.facts)
    results = check_all(facts)
    relevance = search.scores(extract.hide_private(body.text)) if body.text else {}
    # Schemes aimed at this person come before ones open to almost everyone.
    targeted = {s["id"]: any(rule != ["state", "eq", "telangana"] for rule in s["gate"]) for s in SCHEMES}
    results.sort(key=lambda r: (not targeted[r["id"]], -relevance.get(r["id"], 0), len(r["missing"])))
    groups = {status: [_card(r, body.lang) for r in results if r["status"] == status] for status in ("yes", "ask", "no")}
    return {"facts": facts,
            "known": [{"name": n, "label": text.LABELS[n][body.lang], "value": text.show(n, v, body.lang)} for n, v in facts.items()],
            "questions": [_question(n, body.lang) for n in next_questions(results, facts)],
            "results": groups, "total": len(SCHEMES)}


@app.post("/api/ask")
def ask(body: AskIn, request: Request):
    if body.scheme_id is not None and body.scheme_id not in BY_ID:
        raise HTTPException(404, "Unknown scheme")
    _limit(request.client.host if request.client else "unknown")
    if not rag.ready():
        return {"status": "not_ready", "passages": []}
    return rag.ask(extract.hide_private(body.question), body.scheme_id, body.lang)


@app.get("/api/health")
def health():
    return {"ok": True, "schemes": len(SCHEMES), "ai": config.llm_enabled(), "documents": rag.ready()}


@app.get("/")
def home():
    return FileResponse(Path(__file__).parent / "static" / "index.html")
