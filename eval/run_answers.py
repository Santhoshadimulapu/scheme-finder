"""Check real AI answers: 16 final questions (one language each) and 6 that must be refused. 22 AI requests.

  python -m eval.run_answers

"Supported" means the answer was shown and one of its cited passages holds the expected fact for the right
scheme. It does not judge the wording, so read the saved answers too. Progress is saved and continues.
"""
import json
import re
from pathlib import Path

from app import config, rag

HERE = Path(__file__).parent
SAVED = HERE / "results" / "answers.jsonl"
REFUSE = [("en", "What is the price of gold today?"), ("hi", "आज हैदराबाद का मौसम कैसा है?"), ("te", "ఈ రోజు క్రికెట్ మ్యాచ్ ఎవరు గెలిచారు?"),
          ("en", "Which bank gives the best credit card for travel?"), ("hi", "पासपोर्ट बनवाने की फीस कितनी है?"), ("te", "అమెరికా వీసాకు ఎంత ఖర్చు అవుతుంది?")]


def main() -> None:
    if not config.llm_enabled():
        raise SystemExit("Add your AI key and model to .env first.")
    rows = [json.loads(line) for line in (HERE / "questions.jsonl").read_text(encoding="utf-8").splitlines()]
    tests = [x for x in rows if x["split"] == "test"]
    items = [{"lang": lang, "question": x[lang], **x} for x, lang in zip(tests, ["en", "hi", "te"] * 6)]
    items += [{"lang": lang, "question": q, "scheme": None} for lang, q in REFUSE]
    SAVED.parent.mkdir(exist_ok=True)
    saved = {}
    if SAVED.exists():
        saved = {r["question"]: r for r in map(json.loads, SAVED.read_text(encoding="utf-8").splitlines())}
    for x in items:
        if x["question"] in saved:
            continue
        result = rag.ask(x["question"], None, x["lang"], max_wait=60, attempts=8)
        if result["status"] == "passages":
            print("Stopped by the AI limit. Run the same command later to continue.")
            break
        row = {"question": x["question"], "lang": x["lang"], "scheme": x["scheme"], "status": result["status"],
               "answer": result.get("answer", ""), "quotes": result.get("quotes", [])}
        if x["scheme"]:
            cited = {q["passage"] for q in row["quotes"]}
            found = rag.search(x["question"])
            row["supported"] = any(x["scheme"] in found[n - 1]["schemes"] and bool(re.search(x["proof"], found[n - 1]["text"], re.I)) for n in cited)
        saved[x["question"]] = row
        with SAVED.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    done = [saved[x["question"]] for x in items if x["question"] in saved]
    real, other = [r for r in done if r["scheme"]], [r for r in done if not r["scheme"]]
    print(json.dumps({"model": config.LLM_MODEL, "answers_scored": len(done), "answers_total": len(items),
                      "real_questions": len(real), "answered": sum(r["status"] == "answered" for r in real),
                      "supported": sum(r["supported"] for r in real),
                      "off_topic_refused": f"{sum(r['status'] == 'not_found' for r in other)}/{len(other)}"}, indent=1))


if __name__ == "__main__":
    main()
