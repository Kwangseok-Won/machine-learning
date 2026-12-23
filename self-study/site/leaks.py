"""What must not stand on a page that strangers read.

The learner made every material public on 2026-12-22, so both copies of the site are written for any reader: the one on
claude.ai (test_site.py looks through out/) and the one on GitHub Pages (build_pages.py looks through what it wrote).
find(rel, text) names the places in one file: folders of a computer, addresses of a local network or server, sentences
that ask not to share, e-mail addresses and telephone numbers, secrets, invitations, names of the runs that made the
site, and names of people. Of the names only the SHA-256 is known here, and a report never shows one. find_in_zip()
does the same for the text files of a zip.
"""

import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "robotics" / "course-index"))
import gen_data

SUFFIXES = (".html", ".json", ".js", ".css", ".svg", ".txt", ".md")
LEAKS = {
    "address of a private network": re.compile(r"(?<![\d.])(?:10\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])|192\.168|169\.254)\.\d{1,3}\.\d{1,3}"
                                               r"(?![\d.])"),
    "local server": re.compile(r"\b(?:localhost|127\.0\.0\.1|0\.0\.0\.0):\d{2,5}\b"),
    # the slides' pictures of a console say C:\\Users\\user, the name that decks/redraw/snippets.py gives every reader
    "folder of a computer": re.compile(r"(?<![A-Za-z])[A-Za-z]:[\\/]{1,4}(?:opt|Users|home|work|dev|temp|tmp)[\\/](?![\\/]*(?:user\b|…))"
                                       r"|/mnt/[a-z]/(?:Users|opt|home)/(?!&lt;|<)"
                                       r"|(?<![\w.])/(?:home|Users)/(?!pyodide\b|web_user\b|&lt;|<|\.\.\.|…)(?<!/Users/(?=user/))[A-Za-z][\w.-]*/", re.I),
    "sentence about not sharing": re.compile(r"공유하지 (?:않(?!기를 권장)|마)|공유하면 (?:안|그)|퍼뜨리지|본인만 보는"),
    # not a leak: made-up addresses of lessons (example.*, mail.com, hong.gildong) and the author's own address in the
    # copyright lines of CodeMirror and Lezer (licenses.txt)
    "e-mail address": re.compile(r"(?i)(?<![\w.%+\\-])[A-Za-z][\w.%+-]*@(?!example\.|mail\.com\b|haverbeke\.berlin\b)(?<!hong\.gildong@)"
                                 r"(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}\b(?!\()"),
    "telephone number": re.compile(r"(?<![\d.-])(?![01 .-]+(?![\d]))(?:\+82[- ]?1[016789]|01[016789])[- .]?(?!1234)\d{3,4}[- .]?\d{4}"
                                   r"(?![\d.-])"),
    "link to a chat, a session or an invitation": re.compile(
        r"claude\.ai/(?:share|chat|code/session)|claude\.site|chatgpt\.com/(?:share|c|g)/|chat\.openai\.com|gemini\.google\.com/(?:share|app)"
        r"|g\.co/gemini|open\.kakao\.com|discord\.gg|notion\.so/|join\.slack\.com|meet\.google\.com|zoom\.us/j"),
    "file name from a messenger": re.compile(r"KakaoTalk_\d{8}_\d{6,}|Screenshot_\d{8}|스크린샷 20\d\d"),
    "repository that is private": re.compile(r"(?i)github\.com/Kwangseok-Won/(?!(?:machine-learning|python-book|robo-cleaner|sesac)"
                                             r"(?![A-Za-z0-9_-]))[A-Za-z0-9_.-]+"),
    "secret": re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|glpat-[\w-]{20,}|sk-[A-Za-z0-9_-]{20,}|hf_[A-Za-z0-9]{30,}"
                         r"|xox[baprs]-[\w-]{10,}|AKIA[0-9A-Z]{16}|AIza[\w-]{30,}|eyJ[\w-]{15,}\.eyJ[\w-]{15,}|BEGIN [A-Z ]*PRIVATE KEY"
                         r"|[?&](?:key|token|api_?key|appid|secret|access_token)=[\w-]{12,}"),
    "name of a run or a stage of the making": re.compile(
        r"\bcodex-\d{4}\b|\b(?:site|ch\d+|ex|kit|preview|dwa|midterm|read|check):(?:join|publish|write|check|notes|page|slam12|notebooks|preview"
        r"|ref|map|kb|ours)\b|(?i:\bhermes\b)|HANDOFF\.md|AUTO_RESUME|(?<!python )scratchpad"),   # an extension calls itself a "python scratchpad" (deck pyenv)
}
DATA_RUN = re.compile(r"[A-Za-z0-9+/=]{160,}")   # an embedded picture or model: no words, and slow to search
# Digest of a private name in Latin letters (exercise/page/build_notebooks.py, LATIN_NAMES_SHA256).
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
    text = DATA_RUN.sub(" ", text)
    out = []
    for name, pattern in {**LEAKS, **(more or {})}.items():
        hits = list(pattern.finditer(text))[:SHOWN]
        out += [f"{rel}: {name}: {text[max(0, m.start() - 40):m.end() + 40]!r}" for m in hits]
    return out + [f"{rel}: private name: {place!r}" for place in private_names(text)[:SHOWN]]


def find_in_zip(rel: str, path: Path, more: dict[str, re.Pattern] | None = None, allowed: tuple[tuple[str, str], ...] = ()) -> list[str]:
    """The leaks in the text files of a zip. `allowed`: (end of a file name, words) of findings that are right there, as
    the local server's own address in its script."""
    out = []
    with zipfile.ZipFile(path) as z:
        for info in z.infolist():
            if info.filename.endswith((*SUFFIXES, ".py")):
                found = find(f"{rel}!{info.filename}", z.read(info).decode("utf-8", "replace"), more)
                out += [line for line in found if not any(info.filename.endswith(end) and words in line for end, words in allowed)]
    return out
