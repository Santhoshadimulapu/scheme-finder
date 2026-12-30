"""Check that every scheme's source page still contains the text its rule was based on.

Run this every few weeks. "CHANGED" means: open the page, read it, and update build_schemes.py.
myScheme pages are never fetched: that site's terms of use forbid automated tools.
"""
import io
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx
from bs4 import BeautifulSoup
from pypdf import PdfReader

SCHEMES = json.loads((Path(__file__).parent.parent / "data" / "schemes.json").read_text(encoding="utf-8"))


def page_text(url: str) -> str:
    if "myscheme.gov.in" in url:
        raise ValueError("myScheme does not allow automated access")
    reply = httpx.get(url, timeout=45, follow_redirects=True, headers={"User-Agent": "Mozilla/5.0 (compatible; scheme-source-check)"})
    reply.raise_for_status()
    if reply.content[:4] == b"%PDF":
        text = " ".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(reply.content)).pages[:60])
    else:
        text = BeautifulSoup(reply.text, "html.parser").get_text(" ")
    return re.sub(r"\s+", " ", text)


def load(url: str):
    try:
        return url, page_text(url), ""
    except Exception as exc:  # one broken site must not stop the report
        return url, "", type(exc).__name__


def main() -> int:
    with ThreadPoolExecutor(8) as pool:
        pages = {url: (text, error) for url, text, error in pool.map(load, sorted({s["source"] for s in SCHEMES}))}
    counts = {"OK": 0, "CHANGED": 0, "UNREACHABLE": 0}
    for scheme in SCHEMES:
        text, error = pages[scheme["source"]]
        missing = [p for p in scheme["proof"] if not re.search(p, text, re.I)]
        status = "UNREACHABLE" if error else "CHANGED" if missing else "OK"
        counts[status] += 1
        if status != "OK":
            print(f"{status:12}{scheme['id']:28}{error or missing}")
    print(counts)
    return 1 if counts["CHANGED"] else 0


if __name__ == "__main__":
    sys.exit(main())
