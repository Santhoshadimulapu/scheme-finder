"""Eligibility checks with three answers: True, False, or None when a fact is missing.

The AI never decides eligibility. It only turns a sentence into facts; this file does the rest.
"""
import json
from pathlib import Path

SCHEMES = json.loads((Path(__file__).parent.parent / "data" / "schemes.json").read_text(encoding="utf-8"))

OPS = {
    "eq": lambda have, want: have == want,
    "in": lambda have, want: have in want,
    "gte": lambda have, want: have >= want,
    "lte": lambda have, want: have <= want,
    "lt": lambda have, want: have < want,
    "between": lambda have, want: want[0] <= have <= want[1],
    "any": lambda have, want: bool(set(have) & set(want)),
    "none": lambda have, want: not set(have) & set(want),
}


def evaluate(rule, facts: dict):
    if isinstance(rule, dict):
        if "all" in rule:
            return combine_all([evaluate(r, facts) for r in rule["all"]])
        results = [evaluate(r, facts) for r in rule["any"]]
        return True if True in results else None if None in results else False
    name, op, want = rule
    return None if name not in facts else OPS[op](facts[name], want)


def combine_all(results: list):
    return False if False in results else None if None in results else True


def missing_facts(rule, facts: dict) -> list[str]:
    """Facts that could still decide this rule."""
    if evaluate(rule, facts) is not None:
        return []
    if isinstance(rule, dict):
        parts = rule.get("all") or rule["any"]
        return [name for part in parts for name in missing_facts(part, facts)]
    return [rule[0]]


def check(scheme: dict, facts: dict) -> dict:
    """status: yes (may qualify), ask (need more information), no, or hidden (not about this person)."""
    gate = combine_all([evaluate(r, facts) for r in scheme["gate"]])
    lines = [{"rule": rule, "ok": evaluate(rule, facts)} for rule in [*scheme["gate"], *scheme["rules"]]]
    if gate is not True:
        status = "hidden"
    else:
        status = {True: "yes", None: "ask", False: "no"}[combine_all([line["ok"] for line in lines])]
    missing = list(dict.fromkeys(n for line in lines for n in missing_facts(line["rule"], facts)))
    return {"id": scheme["id"], "status": status, "missing": missing, "lines": lines}


def check_all(facts: dict) -> list[dict]:
    return [check(scheme, facts) for scheme in SCHEMES]


BASIC = ["occupations", "age", "gender", "state"]  # these open up the most schemes


def next_questions(results: list[dict], facts: dict, limit: int = 3) -> list[str]:
    """Pick the missing facts that would settle the most undecided schemes."""
    score = {name: 100 - i for i, name in enumerate(BASIC) if name not in facts}
    for result in results:
        if result["status"] == "ask":
            for name in result["missing"]:
                score[name] = score.get(name, 0) + 1 / len(result["missing"])
    return sorted(score, key=lambda n: (-score[n], n))[:limit]
