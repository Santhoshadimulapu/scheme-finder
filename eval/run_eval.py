"""Measure how well messages are turned into facts, and how good the final scheme list is.

  python -m eval.run_eval --split tune                 word matching (no AI, takes seconds)
  python -m eval.run_eval --split test --reader ai     uses your AI key, one request per message

Use "tune" while changing prompts or patterns. Run "test" only for the final numbers.
AI replies are saved, so a run stopped by a daily limit continues where it left off.

The correct schemes are what the rules give for the correct facts. So this measures reading and
matching together; the rules themselves are checked by hand-worked cases in tests/test_rules.py.
"""
import argparse
import hashlib
import json
from pathlib import Path

from app import config, extract, llm, search
from app.facts import clean
from app.rules import check_all

HERE = Path(__file__).parent
SAVED = HERE / "results" / "ai.jsonl"


def load(split: str) -> list[dict]:
    people = [json.loads(line) for line in (HERE / "profiles.jsonl").read_text(encoding="utf-8").splitlines() if line]
    return [{"id": p["id"], "lang": lang, "text": p[lang], "facts": clean(p["facts"])}
            for p in people if p["split"] == split for lang in ("en", "hi", "te")]


def suggested(facts: dict) -> set[str]:
    return {r["id"] for r in check_all(facts) if r["status"] == "yes"}


def read_ai(items: list[dict]) -> dict[int, dict]:
    SAVED.parent.mkdir(exist_ok=True)
    saved = {}
    if SAVED.exists():
        for line in SAVED.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            saved[row["key"]] = row["facts"]
    done = {}
    for i, item in enumerate(items):
        text = extract.hide_private(item["text"])
        key = hashlib.sha256(f"{config.LLM_MODEL}|{extract.SYSTEM}|{text}".encode()).hexdigest()
        if key not in saved:
            print(f"[{i + 1}/{len(items)}] {item['id']} {item['lang']}: asking the AI...", flush=True)
            try:
                saved[key], _ = extract.read_with_ai(
                    text, max_wait=60, attempts=8,
                    on_wait=lambda s: print(f"  waiting {s:.0f}s for the AI provider (this is normal)", flush=True))
            except KeyboardInterrupt:
                print("  Stopped by you. Finished messages are saved; run the same command to continue.")
                break
            except llm.LLMError as exc:
                print(f"  {item['id']} {item['lang']}: not scored - {exc}")
                if "usage limit" in str(exc):
                    print("  Stopped. Run the same command later to continue.")
                    break
                continue
            with SAVED.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"key": key, "id": item["id"], "facts": saved[key]}, ensure_ascii=False) + "\n")
        done[i] = saved[key]
    return done


def score(rows: list[tuple[set, set]]) -> dict:
    hit = sum(len(got & want) for got, want in rows)
    got = sum(len(g) for g, _ in rows)
    want = sum(len(w) for _, w in rows)
    return {"precision": round(hit / got, 3) if got else 0, "recall": round(hit / want, 3) if want else 0,
            "correct": hit, "returned": got, "expected": want,
            "wrong_per_message": round((got - hit) / len(rows), 2) if rows else 0}


def as_set(facts: dict) -> set:
    return {(k, tuple(v) if isinstance(v, list) else v) for k, v in facts.items()}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=["tune", "test"], default="tune")
    parser.add_argument("--reader", choices=["words", "ai"], default="words")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--errors", action="store_true", help="list wrong and missed facts")
    args = parser.parse_args()
    items = load(args.split)[: args.limit]
    if args.reader == "ai" and not config.llm_enabled():
        raise SystemExit("Add your AI key and model to .env first.")
    found = read_ai(items) if args.reader == "ai" else {i: extract.read_with_words(extract.hide_private(x["text"]))[0] for i, x in enumerate(items)}
    scored = [(items[i], facts) for i, facts in found.items()]
    empty = sum(not facts for _, facts in scored)
    report = {"split": args.split, "reader": args.reader, "model": config.LLM_MODEL if args.reader == "ai" else None,
              "messages_scored": len(scored), "messages_total": len(items),
              "messages_with_no_facts": empty}
    for lang in ("all", "en", "hi", "te"):
        part = [(x, f) for x, f in scored if lang in ("all", x["lang"])]
        report[lang] = {"facts": score([(as_set(f), as_set(x["facts"])) for x, f in part]),
                        "schemes": score([(suggested(f), suggested(x["facts"])) for x, f in part]),
                        "keyword_search_only": score([(set(search.keyword_search(x["text"])), suggested(x["facts"])) for x, _ in part])}
    if args.errors:
        for x, f in scored:
            want, got = as_set(x["facts"]), as_set(f)
            if want != got:
                print(x["id"], x["lang"], "missed:", sorted(map(str, want - got)), "wrong:", sorted(map(str, got - want)))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
