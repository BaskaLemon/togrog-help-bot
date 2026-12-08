"""BM25 search over help passages, written out so every ranking decision is visible and testable."""

import math
import re
from collections import Counter
from dataclasses import dataclass

from .chunking import Passage

_STOPWORDS = frozenset(
    [
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "but",
        "by",
        "can",
        "do",
        "does",
        "for",
        "from",
        "how",
        "i",
        "if",
        "in",
        "into",
        "is",
        "it",
        "its",
        "me",
        "my",
        "of",
        "on",
        "or",
        "our",
        "so",
        "that",
        "the",
        "their",
        "them",
        "then",
        "there",
        "these",
        "they",
        "this",
        "to",
        "too",
        "was",
        "we",
        "were",
        "what",
        "when",
        "where",
        "which",
        "who",
        "why",
        "will",
        "with",
        "you",
        "your",
        "yours",
        "am",
        "have",
        "has",
        "had",
        "not",
        "no",
        "yes",
        "did",
        "get",
        "got",
        "every",
        "any",
        "all",
        "some",
        "just",
        "also",
        "would",
        "should",
        "could",
        "please",
        "want",
        "need",
        "know",
        "tell",
    ]
)
_WORD = re.compile(r"[\w₮]+", re.UNICODE)


def _stem(token: str) -> str:
    # A deliberately small English stemmer: enough to match "payments" with "payment"
    # and "frozen"/"freezing" with "freeze", without pulling in an NLP dependency.
    for suffix, replacement in (("ing", ""), ("ies", "y"), ("es", ""), ("ed", ""), ("s", "")):
        if token.isascii() and len(token) > len(suffix) + 2 and token.endswith(suffix):
            stem = token[: -len(suffix)] + replacement
            # "topping" -> "topp" -> "top", "stopped" -> "stopp" -> "stop"
            if suffix in ("ing", "ed") and len(stem) > 2 and stem[-1] == stem[-2] and stem[-1] not in "lsz":
                stem = stem[:-1]
            return stem
    return token


# Words users say -> the word the help articles use. Applied to questions and articles alike,
# so "how much does it cost" finds "Are there any fees?". Keys and values are stemmed forms.
_ALIASES = {
    "frozen": "freez",
    "freeze": "freez",
    "freez": "freez",
    "froze": "freez",
    "unfreez": "freez",
    "blocked": "freez",
    "block": "freez",
    "lock": "freez",
    "locked": "freez",
    "cost": "fee",
    "price": "fee",
    "commission": "fee",
    "free": "fee",
    "tugrik": "tögrög",
    "tugrug": "tögrög",
    "togrog": "tögrög",
    "mnt": "tögrög",
    "₮": "tögrög",
    "login": "sign",
    "log": "sign",
    "logged": "sign",
    "signed": "sign",
    "pay": "send",
    "paid": "send",
    "transfer": "send",
    "twice": "twice",
    "two": "twice",
    "double": "twice",
    "duplicate": "twice",
    "tap": "twice",
    "tapp": "twice",
    "click": "twice",
    "hit": "reach",
    "exceed": "reach",
    "over": "reach",
    "decimal": "whole",
    "cent": "whole",
    "fraction": "whole",
    "deposit": "top",
    "load": "top",
    "fund": "top",
    "add": "top",
    "phone": "phone",
    "mobile": "phone",
    "number": "phone",
    "refund": "cancel",
    "undo": "cancel",
    "reverse": "cancel",
    "wrong": "cancel",
    "mistake": "cancel",
}


def tokenize(text: str) -> list[str]:
    tokens = []
    for raw in _WORD.findall(text.lower()):
        if raw in _STOPWORDS or len(raw) < 2 or (raw.isdigit() and len(raw) < 3):
            continue
        stem = _stem(raw)
        tokens.append(_ALIASES.get(raw, _ALIASES.get(stem, stem)))
    return tokens


@dataclass(frozen=True)
class Hit:
    passage: Passage
    score: float
    # Share of the question's meaningful words found in this passage (0 to 1).
    coverage: float


class Bm25Index:
    def __init__(self, passages: list[Passage], k1: float = 2.0, b: float = 0.3) -> None:
        self.passages = passages
        self.k1, self.b = k1, b
        # Headings are short and say what a section is about, so they count twice.
        self._docs = [tokenize(f"{p.article} {p.heading} {p.heading} {p.heading} {p.text}") for p in passages]
        self._tf = [Counter(doc) for doc in self._docs]
        self._avg_len = sum(len(d) for d in self._docs) / len(self._docs)
        df: Counter[str] = Counter()
        for doc in self._docs:
            df.update(set(doc))
        n = len(self._docs)
        self._idf = {term: math.log(1 + (n - freq + 0.5) / (freq + 0.5)) for term, freq in df.items()}

    def search(self, query: str, k: int = 3) -> list[Hit]:
        terms = list(dict.fromkeys(tokenize(query)))
        scored: list[Hit] = []
        for passage, tf, doc in zip(self.passages, self._tf, self._docs, strict=True):
            score, matched = 0.0, 0
            for term in terms:
                freq = tf.get(term)
                if not freq:
                    continue
                matched += 1
                norm = freq + self.k1 * (1 - self.b + self.b * len(doc) / self._avg_len)
                score += self._idf[term] * freq * (self.k1 + 1) / norm
            if score > 0:
                scored.append(Hit(passage, round(score, 3), round(matched / len(terms), 3)))
        scored.sort(key=lambda hit: hit.score, reverse=True)
        return scored[:k]
