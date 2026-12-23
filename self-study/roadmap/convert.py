"""First, mechanical conversion of a lesson of the Robotics Roadmap into lessons/<id>.md and figures/<id>/*.svg.

    python convert.py <clone> <id> [--term "frame=좌표계"]... [--out <folder>] [--force]
    python convert.py <clone> <id> --quiz                     the questions of quiz.yaml, one line each
    python convert.py <clone> <id> --quiz topic:2,topic:3     these questions as Markdown (variants count from 1)

<clone> is a clone of https://github.com/woolimi/robotics-roadmap. After the first run the Markdown is the source and is
edited by hand. converted.json keeps the SHA-256 of what the converter wrote: a second run replaces a file only while
that hash still fits, and stops on an edited file unless --force is given.

What it does by rule: particles, counters and units join the word before them; the terms of terms.tsv become the course's
words with the particle that fits, the English in brackets at the first use; formulas are written in \\( \\) and \\[ \\];
one paragraph or list item stands on one line; links to other lessons become lesson:<id>; the figures get our colours,
ids and labels (figures.py); the animation block goes. It prints what needs a person: English words without a row in
the table, dashes, words about the roadmap's own site, figures with a problem. Standard library only.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import figures
import korean
import terms

HERE = Path(__file__).resolve().parent
SITE = "https://woolimi.github.io/robotics-roadmap/#/p/"
LICENCE = "https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ko"
LETTERS = "가나다라마바"


def credit(lesson_id: str, title: str) -> str:
    """The licence asks for the source, the author, the licence and a word on the changes."""
    return (f"> **출처** 이 절은 Robotics Roadmap의 강의 [{title}]({SITE}{lesson_id})(글쓴이 Woolim Park, "
            f"[CC BY-NC-SA 4.0]({LICENCE}))을 고쳐 쓴 글입니다. 글과 용어와 그림을 바꿨고, 고친 글과 그림도 같은 라이선스를 따릅니다.")


def front_matter(text: str) -> tuple[dict[str, str], str]:
    m = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    assert m, "the lesson has no front matter"
    fields = {k: v.strip() for k, v in re.findall(r"^([a-z]+): (.+)$", m.group(1), re.MULTILINE)}
    return fields, text[m.end():]


def slug(heading: str) -> str:
    """The address the roadmap gives a heading (GitHub's rule)."""
    return re.sub(r"\s", "-", re.sub(r"[^\w\s-]", "", heading.lower()))


# ------------------------------------------------------------------ lines: one paragraph, item or row on one line
def unwrap(text: str) -> list[str]:
    """The body as lines without hard wraps. Display formulas become one line \\[ ... \\]."""
    out: list[str] = []
    joinable = False                                        # may the next plain line continue the last one?
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        s = line.strip()
        if s.startswith("```"):                             # only animation blocks: the page has no player
            i += 1
            while not lines[i].strip().startswith("```"):
                i += 1
            joinable = False
        elif s.startswith("$$"):
            block = [s[2:]]
            while not (block[-1].endswith("$$") and (len(block) > 1 or len(s) > 2)):
                i += 1
                block.append(lines[i].strip())
            out.append("\\[" + " ".join(b for b in block if b).removesuffix("$$").strip() + "\\]")
            joinable = False
        elif not s:
            out.append("")
            joinable = False
        elif s.startswith(("#", "|", "![", "<", "---")):
            out.append(s)
            joinable = False
        elif s.startswith(">"):
            body = s[1:].strip()
            if body.startswith("**") or not joinable:
                if body:
                    out.append("> " + body)
                joinable = bool(body)
            elif body:
                out[-1] += " " + body
        elif re.match(r"(?:-|\d+\.) ", s):
            out.append(line)
            joinable = True
        elif joinable:
            out[-1] += " " + s
        else:
            out.append(s)
            joinable = True
        i += 1
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip().split("\n")


def formulas(line: str) -> str:
    """A lone number in a formula is text, with a real minus sign; every other formula stands in \\( \\)."""
    line = re.sub(r"(?<!\\)\$(\+|-|\\pm ?)?(\d+(?:\.\d+)?)\$", lambda m: {None: "", "+": "+", "-": "−"}.get(m.group(1), "±") + m.group(2), line)  # noqa: RUF001
    return re.sub(r"(?<!\\)\$([^$]+?)\$", r"\\(\1\\)", line)


def words(text: str, table: terms.Terms) -> str:
    """Joins and terms of one line; formulas, code and addresses stay out of it."""
    masked, kept = terms.protect(text)
    masked = korean.join(table.to_korean(korean.join(masked)))
    masked = re.sub(r"(?<=\d) ?~ ?(?=\d)", "~", masked)
    return terms.restore(masked, kept)


def convert_lines(lines: list[str], lesson_id: str, table: terms.Terms, captions: dict[str, str]) -> tuple[list[str], list[str]]:
    """The adapted lines and the headings' new ids {roadmap slug: ours} as notes for links inside the lesson."""
    ids, out, taken = {}, [], set()
    for line in lines:
        m = re.match(r"(#{2,4}) (.+)$", line)
        if m:
            name = {"핵심 질문": "questions", "참고 자료": "more"}.get(m.group(2))
            if name is None:
                latin = "-".join(re.findall(r"[a-z0-9]+", m.group(2).lower()))
                name = latin if latin and latin not in taken else f"part-{len(ids) + 1}"
            taken.add(name)
            ids[slug(m.group(2))] = f"{lesson_id}-{name}"
    notes = []
    for line in lines:
        m = re.match(r"(#{2,4}) (.+)$", line)
        if m:
            title = {"참고 자료": "더 읽기"}.get(m.group(2), words(m.group(2), table))
            out.append(f"{m.group(1)}# {title} {{#{ids[slug(m.group(2))]}}}")
            continue
        m = re.match(r"!\[(.*)\]\(figures/([\w.-]+)\)$", line)
        if m:
            alt = korean.polite(words(m.group(1), table))
            out.append(f'![{alt}](figures/{lesson_id}/{m.group(2)} "{captions.get(m.group(2), "")}")')
            continue
        line = re.sub(r"\]\(\.\./([\w-]+)/README\.md(#[^)]*)?\)", lambda g: f"](lesson:{g.group(1)})", line)
        line = re.sub(r" et al\.?(?=[ ,)]|$)", " 등", line)
        line = re.sub(r"\]\(#([^)]+)\)", lambda g: f"](#{ids.get(g.group(1), 'UNKNOWN')})", line)
        if line.startswith("- ") and "](http" in line:
            line = line.replace(" — ", ": ", 1)                             # a reading list: [title](address) (year): what it has
        line = re.sub(r"(?<=[\d)])–(?=[\d(])", "~", line).replace(" — ", ", ")  # noqa: RUF001
        label = re.match(r"> \*\*[가-힣]+\*\* ", line)                            # the 이 of "> **사실** 이 평가는" is no particle
        cut = label.end() if label else 0
        line = line[:cut] + formulas(words(line[cut:], table))
        out.append(korean.polite(line) if line.startswith("> **오해**") else line)
    return out, notes


# ------------------------------------------------------------------ quiz.yaml (its fixed form only)
def quiz(clone: Path, lesson_id: str) -> list[dict]:
    text = (clone / "lessons" / lesson_id / "quiz.yaml").read_text(encoding="utf-8")
    found = []
    for topic in re.split(r"^- topic: ", text, flags=re.MULTILINE)[1:]:
        name, title = topic.split("\n", 1)[0].strip(), re.search(r"^  title: (.+)$", topic, re.MULTILINE).group(1)
        for number, part in enumerate(re.split(r"^    - question: ?\|?\n?", topic, flags=re.MULTILINE)[1:], 1):
            question = part.split("      choices:", 1)[0]
            choices = re.findall(r"^        - (?:'(.*)'|\"(.*)\"|(.*))$", part.split("      choices:\n", 1)[1].split("      answer:", 1)[0], re.MULTILINE)
            answer = int(re.search(r"^      answer: (\d+)$", part, re.MULTILINE).group(1))
            explanation = part.split("explanation:", 1)[1].lstrip(" |\n")
            found.append({"topic": name, "number": number, "title": title, "question": " ".join(question.split()),
                          "choices": [(a or b or c).replace("''", "'") for a, b, c in choices], "answer": answer,
                          "explanation": " ".join(explanation.split("\n\n- topic")[0].split())})
    return found


def quiz_markdown(item: dict, table: terms.Terms) -> str:
    def fix(s: str) -> str:
        return formulas(words(s, table))
    lines = [f"**문제.** {fix(item['question'])}", ""]
    lines += [f"- {LETTERS[i]}. {fix(c)}" for i, c in enumerate(item["choices"])]
    lines += ["", "<details><summary>답 보기</summary>", "", f"답은 **{LETTERS[item['answer']]}**입니다. {korean.polite(fix(item['explanation']))}", "", "</details>"]
    return "\n".join(lines)


# ------------------------------------------------------------------ files
def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def write(files: dict[str, str], record: dict[str, str], root: Path, force: bool) -> None:
    """Write the converted files {path under root: text}, all or none: none when a person has edited one of them since."""
    edited = []
    for key, text in files.items():
        if (root / key).exists():
            now = sha((root / key).read_text(encoding="utf-8"))
            if now not in (sha(text), record.get(key)):
                edited.append(key)
    if edited and not force:
        sys.exit("convert.py: edited after their conversion: " + ", ".join(edited) + ". Nothing was written. --force replaces them.")
    for key, text in files.items():
        (root / key).parent.mkdir(parents=True, exist_ok=True)
        (root / key).write_text(text, encoding="utf-8", newline="\n")
        record[key] = sha(text)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("clone", type=Path)
    parser.add_argument("id")
    parser.add_argument("--term", action="append", default=[], help="a word this lesson uses differently: en=ko (en= keeps the English)")
    parser.add_argument("--out", type=Path, default=HERE)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--quiz", nargs="?", const="", default=None)
    args = parser.parse_args()
    changes = dict(t.split("=", 1) for t in args.term)
    table = terms.Terms.load(changes)
    source = args.clone / "lessons" / args.id
    if args.quiz is not None:
        items = quiz(args.clone, args.id)
        wanted = [w.split(":") for w in args.quiz.split(",") if w]
        for item in items:
            if not wanted:
                print(f"{item['topic']}:{item['number']}  {item['question'][:110]}")
            elif [item["topic"], str(item["number"])] in wanted:
                print(quiz_markdown(item, table) + "\n")
        return

    fields, body = front_matter((source / "README.md").read_text(encoding="utf-8"))
    title = fields["title"]
    commit = subprocess.run(["git", "-C", str(args.clone), "log", "-1", "--format=%h"], capture_output=True, text=True, check=True).stdout.strip()
    notes: list[str] = []
    if "```animation" in body:
        notes.append(f"animation left out: {', '.join(re.findall(r'```animation\n(\S+)', body))}")

    # figures first: their titles become the captions
    record_path = args.out / "converted.json"
    record = json.loads(record_path.read_text(encoding="utf-8")) if record_path.exists() else {}
    captions, files = {}, {}
    for path in sorted((source / "figures").glob("*.svg")):
        svg = path.read_text(encoding="utf-8")
        found = re.search(r"<title>(.*?)</title>", svg, re.DOTALL)
        captions[path.name] = korean.polite(words(" ".join(found.group(1).split()), table)).replace('"', "'") if found else ""
        new, remarks = figures.convert(svg, f"{args.id}-{path.stem}", lambda s: korean.polite(words(s, table)).replace(" — ", ": "))
        files[f"figures/{args.id}/{path.name}"] = new
        notes += [f"{path.name}: {r}" for r in remarks + figures.problems(new)]

    lines, more = convert_lines(unwrap(re.sub(r"^# .+$", "", body, count=1, flags=re.MULTILINE)), args.id, table, captions)
    lines = table.add_glosses(lines)
    head = ["---", f"id: {args.id}", f"title: {words(title.lower(), table)}", f"title_en: {title}", f"source: lessons/{args.id} at {commit}",
            f"minutes: {round(float(fields.get('hours', 1)) * 60)}", f"summary: {words(fields['summary'], table)}"]
    if changes:
        head.append("terms: " + "; ".join(f"{k}={v}" for k, v in changes.items()))
    text = "\n".join([*head, "---", "", credit(args.id, title), "", *lines]) + "\n"
    files[f"lessons/{args.id}.md"] = text
    write(files, record, args.out, args.force)
    record_path.write_text(json.dumps(dict(sorted(record.items())), indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    unknown: dict[str, int] = {}
    for number, line in enumerate(text.split("\n")[len(head) + 1:], len(head) + 2):
        for word in table.english_left(re.sub(r"\[[^\[\]]+\]\(https?://[^)]+\)", "", line))[1]:
            unknown[word] = unknown.get(word, 0) + 1
        for pattern, what in ((r"[—–]", "a dash"), (r"아니라", "아니라"), (r"!(?!\[)", "an exclamation mark"), (r"강의|퀴즈", "a word about the roadmap"), (r"UNKNOWN", "a link inside the lesson")):  # noqa: RUF001
            if re.search(pattern, re.sub(r"\]\([^)]*\)", "]", line)) and not line.startswith("> **출처**"):
                notes.append(f"line {number}: {what}: {line[:70]}")
    print(f"{args.id}: {len(lines)} lines, {len(captions)} figures")
    for note in notes + more:
        print("  -", note)
    print("  - English words without a row in terms.tsv:", ", ".join(f"{w} {n}" for w, n in sorted(unknown.items(), key=lambda p: -p[1])) or "none")
    print("OK: edit", (args.out / "lessons" / f"{args.id}.md").as_posix())


if __name__ == "__main__":
    main()
