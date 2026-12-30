"""Does search find the official passage that answers the question? No AI key needed.

  python -m eval.run_retrieval --split test

A hit means one of the top 5 passages is from the right scheme's document and contains the answer text.
"""
import argparse
import json
import re
from pathlib import Path

from app import rag


def hit(found: list[dict], item: dict) -> bool:
    return any(item["scheme"] in p["schemes"] and re.search(item["proof"], p["text"], re.I) for p in found)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=["tune", "test"], default="tune")
    parser.add_argument("--errors", action="store_true")
    args = parser.parse_args()
    items = [json.loads(line) for line in (Path(__file__).parent / "questions.jsonl").read_text(encoding="utf-8").splitlines()]
    items = [x for x in items if x["split"] == args.split]
    passages = rag._index()[0]
    for x in items:
        if not hit(passages, x):
            raise SystemExit(f"{x['scheme']}: the answer text is not in the corpus")
    report = {"split": args.split, "questions": len(items), "languages": 3}
    for scope in ("all documents", "one scheme chosen"):
        for mode in ("words", "meaning", "both"):
            row = {}
            for lang in ("en", "hi", "te"):
                good = [hit(rag.search(x[lang], x["scheme"] if scope != "all documents" else None, mode=mode), x) for x in items]
                row[lang] = sum(good)
                if args.errors and mode == "both":
                    print(scope, lang, "missed:", [x["scheme"] for x, g in zip(items, good) if not g])
            row["all"] = f"{sum(row.values())}/{3 * len(items)}"
            report[f"{scope} | {mode}"] = row
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
