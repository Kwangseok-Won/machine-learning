"""What must not stand on a page that strangers read.

The learner made every material public on 2026-12-22, so both copies of the site are written for any reader: the one on
claude.ai (test_site.py looks through out/) and the one on GitHub Pages (build_pages.py looks through what it wrote).
find(rel, text) names the places in one file: folders of the learner's PC, the server of the class or of the reader's
own computer, sentences that ask not to share, e-mail addresses, secrets, and names of people. Of the names only the
SHA-256 is known here, and a report never shows one.
"""

import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "robotics" / "course-index"))
import gen_data

SUFFIXES = (".html", ".json", ".js", ".css", ".svg", ".txt", ".md")
LEAKS = {
    "server of the class or of the reader": re.compile(r"\b192\.168\.\d+\.\d+|\blocalhost:8000"),
    "folder of the learner's PC": re.compile(r"[A-Za-z]:[\\/]+(?:opt|Users)[\\/]"),
    "sentence about not sharing": re.compile(r"공유하지 (?:않|마)|공유하면 (?:안|그)|퍼뜨리지|본인만 보는"),
    "e-mail address": re.compile(r"[A-Za-z0-9._%+-]+@(?!example\.|mail\.com|sesac\.co\.kr)[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*"
                                 r"\.(?:com|net|org|kr|io|edu)\b"),
    "secret": re.compile(r"ghp_[A-Za-z0-9]{20,}|github_pat_\w{20,}|sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|AIza[\w-]{30,}"
                         r"|BEGIN [A-Z ]*PRIVATE KEY"),
}
# SHA-256 of a person's given name in Latin letters, in lower case (exercise/page/build_notebooks.py, LATIN_NAMES_SHA256).
LATIN_NAMES_SHA256 = {"30b1748b3bf2aee6e5cd59c220f6f14b1f8161f6490e110c4728020ce9296bf1"}
SHOWN = 3   # places of one kind that a report names per file


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def private_names(text: str) -> list[str]:
    """Where the name of a person stands: the words before it, never the name itself."""
    size = gen_data.PRIVATE_NAME_LENGTH
    windows = {run[i:i + size] for run in re.findall(r"[가-힣]{3,}", text) for i in range(len(run) - size + 1)}
    found = {w for w in windows if sha256(w) in gen_data.PRIVATE_NAMES_SHA256}
    found |= {w for w in set(re.findall(r"[A-Za-z]{4,20}", text)) if sha256(w.lower()) in LATIN_NAMES_SHA256}
    return [text[max(0, m.start() - 40):m.start()] + "(name)" for w in found for m in re.finditer(re.escape(w), text)]


def strings(value: object) -> list[str]:
    """Every string of a JSON value, keys included, as a reader or a script sees it."""
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [s for k, v in value.items() for s in (k, *strings(v))]
    return [s for v in value for s in strings(v)] if isinstance(value, list) else []


def find(rel: str, text: str, more: dict[str, re.Pattern] | None = None) -> list[str]:
    """The leaks of one file; `more` adds patterns of the caller."""
    if rel.endswith(".json"):
        text = "\n".join(strings(json.loads(text)))
    out = []
    for name, pattern in {**LEAKS, **(more or {})}.items():
        hits = list(pattern.finditer(text))[:SHOWN]
        out += [f"{rel}: {name}: {text[max(0, m.start() - 40):m.end() + 40]!r}" for m in hits]
    return out + [f"{rel}: private name: {place!r}" for place in private_names(text)[:SHOWN]]
