"""Prepare the RAG data: download the search model, read the official pages, and index their passages.

  python scripts/build_corpus.py

Everything goes to data/rag/, which is not uploaded to GitHub: each user builds it from the official sites.
Newspaper pages are left out, so answers come only from government documents.
"""
import io
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx
import numpy as np
from bs4 import BeautifulSoup
from pypdf import PdfReader

sys.path.insert(0, str(Path(__file__).parent.parent))
from app.rag import FOLDER, embed  # noqa: E402
from app.rules import SCHEMES  # noqa: E402

MODEL = "https://huggingface.co/intfloat/multilingual-e5-small/resolve/614241f622f53c4eeff9890bdc4f31cfecc418b3/onnx/"
FILES = {"model.onnx": "model_qint8_avx512_vnni.onnx", "tokenizer.json": "tokenizer.json"}
WORDS, STEP = 120, 90


def download_model() -> None:
    for name, remote in FILES.items():
        target = FOLDER / name
        if target.exists():
            continue
        print("downloading", name)
        part = target.with_suffix(".part")
        with httpx.stream("GET", MODEL + remote, follow_redirects=True, timeout=60) as reply, part.open("wb") as f:
            reply.raise_for_status()
            for block in reply.iter_bytes(1 << 20):
                f.write(block)
        part.replace(target)


def page_text(url: str) -> str:
    reply = httpx.get(url, timeout=45, follow_redirects=True, headers={"User-Agent": "Mozilla/5.0 (compatible; scheme-finder)"})
    reply.raise_for_status()
    if reply.content[:4] == b"%PDF":
        text = " ".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(reply.content)).pages[:60])
    else:
        soup = BeautifulSoup(reply.text, "html.parser")
        for tag in soup(["script", "style", "nav", "header", "footer", "noscript"]):
            tag.decompose()
        text = (soup.find("main") or soup.body or soup).get_text(" ")
    return re.sub(r"\s+", " ", text).strip()


def load(url: str):
    try:
        return url, page_text(url), ""
    except Exception as exc:  # one broken site must not stop the build
        return url, "", type(exc).__name__


def main() -> None:
    FOLDER.mkdir(parents=True, exist_ok=True)
    download_model()
    urls = {}
    for scheme in SCHEMES:
        if scheme["source_check"] != "news":
            urls.setdefault(scheme["source"], []).append(scheme)
    passages = []
    with ThreadPoolExecutor(8) as pool:
        for url, text, error in pool.map(load, urls):
            if len(text) < 200:
                print("skipped", urls[url][0]["id"], error or "almost no text")
                continue
            words = text.split()
            title = " / ".join(s["name"]["en"] for s in urls[url][:3])
            for start in range(0, max(1, len(words) - WORDS + STEP), STEP):
                if len(re.findall(r"https?://|www\.", " ".join(words[start:start + WORDS]))) >= 4:
                    continue  # a list of links, not information
                passages.append({"schemes": [s["id"] for s in urls[url]], "title": title, "url": url,
                                 "text": " ".join(words[start:start + WORDS])})
    vectors = embed([f"passage: {p['title']}. {p['text']}" for p in passages])
    (FOLDER / "passages.jsonl").write_text("\n".join(json.dumps(p, ensure_ascii=False) for p in passages), encoding="utf-8")
    np.save(FOLDER / "vectors.npy", vectors)
    print(f"{len(passages)} passages from {len({p['url'] for p in passages})} official documents")


if __name__ == "__main__":
    main()
