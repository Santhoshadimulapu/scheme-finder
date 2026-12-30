"""Ranks schemes by how well they match the person's own words, in any of the three languages.

Character n-grams are used because Telugu and Hindi words change their endings a lot.
"""
from functools import lru_cache

from sklearn.feature_extraction.text import TfidfVectorizer

from .rules import SCHEMES


def document(scheme: dict) -> str:
    return " ".join([*scheme["name"].values(), *scheme["benefit"].values(), scheme["keywords"], scheme["topic"]])


@lru_cache(maxsize=1)
def _index():
    vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
    return vectorizer, vectorizer.fit_transform(document(s) for s in SCHEMES)


def scores(text: str) -> dict[str, float]:
    vectorizer, matrix = _index()
    values = (matrix @ vectorizer.transform([text]).T).toarray().ravel()
    return {scheme["id"]: float(v) for scheme, v in zip(SCHEMES, values)}


def keyword_search(text: str, top: int = 8) -> list[str]:
    """The simple baseline: the best text matches, with no eligibility check."""
    found = scores(text)
    return [i for i in sorted(found, key=found.get, reverse=True)[:top] if found[i] > 0]
