"""Write slam12_names.json: the name tables of the new Python files of the SLAM supplement class of 2026-12-11
(c01 to c11 and the three Python files of ros/), for their code blocks on the chapter-11 page.

usage: python gen_slam12_names.py
Reads the class version from the course repository (C:/opt/sesac/robotics/src/SLAM12_수업자료, untracked there; read
only, never run) and the English rewrite from R/en/slam12/build-src/vol3/v3c11. The file pairs and the sha256 of every
class file come from the table of R/en/slam12/README.md; a class file whose bytes differ from that table stops the
script. Both files of a pair are cut into tokens without comments and without line breaks inside brackets, every
string (an f-string as a whole, and strings written next to each other) as one token, and without the import
statements (the English files sort their imports) and without the line that sets the Korean font of matplotlib
(the English files drop it). The two token lists must have the same shape: the same kinds in the same order, the same operators and numbers, and the same ASCII names. A name of the class file with a letter outside
ASCII then pairs with the name at the same place in the English file. Names inside f-strings are not read; the files
print names they also use outside f-strings. A module that a class file imports pairs with its English name by the
README's table of file names.
The output keeps the sha256 of the English files, so build.py notices a file that changed after this script ran.
"""

import hashlib
import io
import json
import re
import sys
import tokenize
from pathlib import Path

HERE = Path(__file__).parent
R = HERE.parent.parent
SLAM12 = R / "en" / "slam12"
EN_DIR = SLAM12 / "build-src" / "vol3" / "v3c11"
README = SLAM12 / "README.md"
COURSE = Path("C:/opt/sesac/robotics/src/SLAM12_수업자료")
OUT = HERE / "slam12_names.json"
ROW = re.compile(r"^\| `([^`]+)` \| `([^`]+)` \| `([0-9a-f]{64})` \|$")
WANTED = re.compile(r"build-src/vol3/v3c11/(c\d\d_\w+\.py|ros/\w+\.py)$")
SKIP = {tokenize.COMMENT, tokenize.NL, tokenize.ENCODING, tokenize.ENDMARKER}
BARE = {tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def readme_rows() -> list[tuple[str, str, str]]:
    """(class path, English path, class sha256) of every row of the README's file table."""
    rows = [ROW.match(line.strip()) for line in README.read_text(encoding="utf-8").splitlines()]
    return [m.groups() for m in rows if m]


def tokens(path: Path) -> list[tokenize.TokenInfo]:
    """The tokens that matter: no comments, no line breaks inside brackets; strings and f-strings as one STRING
    token each, strings written next to each other as one."""
    out, depth = [], 0
    for t in tokenize.generate_tokens(io.StringIO(path.read_text(encoding="utf-8")).readline):
        if t.type == tokenize.FSTRING_START:
            if depth == 0 and not (out and out[-1].type == tokenize.STRING):
                out.append(t._replace(type=tokenize.STRING, string=""))
            depth += 1
            continue
        if t.type == tokenize.FSTRING_END:
            depth -= 1
            continue
        if depth or t.type in SKIP:
            continue
        if t.type == tokenize.STRING:
            if not (out and out[-1].type == tokenize.STRING):
                out.append(t._replace(string=""))
            continue
        out.append(t)
    return out


def shape(path: Path) -> tuple[list[tuple[str, str]], list[str], int]:
    """(kind, text) of every token outside the import statements and the font line, the modules that the import
    statements import, and the number of font lines dropped."""
    toks, modules, line, fonts = [], [], [], 0
    for t in tokens(path):
        line.append(t)
        if t.type != tokenize.NEWLINE:
            continue
        body = [x for x in line if x.type not in (tokenize.INDENT, tokenize.DEDENT)]
        if any("rcParams" in x.line and "font.family" in x.line for x in body):
            toks += [(tokenize.tok_name[x.type], "") for x in line if x.type in (tokenize.INDENT, tokenize.DEDENT)]
            fonts += 1
        elif body and body[0].type == tokenize.NAME and body[0].string in ("import", "from"):
            toks += [(tokenize.tok_name[x.type], "") for x in line if x.type in (tokenize.INDENT, tokenize.DEDENT)]
            words = [x.string for x in body if x.type == tokenize.NAME]
            if words[0] == "from":
                modules.append(words[1])
            else:
                # import a, b as c: the names right after "import" and after each comma
                names = [x for x in body[1:] if x.type in (tokenize.NAME, tokenize.OP)]
                modules += [x.string for k, x in enumerate(names) if x.type == tokenize.NAME
                            and (k == 0 or names[k - 1].string == ",")]
        else:
            toks += [(tokenize.tok_name[x.type], "" if x.type in BARE else x.string) for x in line]
        line = []
    toks += [(tokenize.tok_name[x.type], "") for x in line]      # the DEDENTs at the end of the file
    return toks, modules, fonts


def name_pairs(class_file: Path, english_file: Path, module_names: dict) -> tuple[list[list], int]:
    """[[class name, [English names in order of first use]], ...] for the names with a letter outside ASCII, and the
    number of font lines of the class file."""
    (a, mods_a, fonts), (b, mods_b, fonts_b) = shape(class_file), shape(english_file)
    if fonts_b:
        sys.exit(f"gen_slam12_names.py: {english_file.name} sets a font")
    if len(a) != len(b):
        sys.exit(f"gen_slam12_names.py: {english_file.name}: {len(a)} tokens in the class file, {len(b)} in the English file")
    table: dict[str, list[str]] = {}
    for ko in mods_a:
        if not ko.isascii():
            en = module_names.get(ko)
            if en is None or en not in mods_b:
                sys.exit(f"gen_slam12_names.py: {english_file.name}: the class file imports {ko!r}, the English file not {en!r}")
            table[ko] = [en]
    if sorted(module_names.get(m, m) for m in mods_a) != sorted(mods_b):
        sys.exit(f"gen_slam12_names.py: {english_file.name}: imports differ: {mods_a} and {mods_b}")
    for k, ((ka, ta), (kb, tb)) in enumerate(zip(a, b, strict=True)):
        if ka != kb:
            sys.exit(f"gen_slam12_names.py: {english_file.name}: token {k} is {ka} {ta!r} in the class file, {kb} {tb!r} in the English file")
        if ka == "NAME" and not ta.isascii():
            if not tb.isascii():
                sys.exit(f"gen_slam12_names.py: {english_file.name}: {tb!r} is not ASCII")
            table.setdefault(ta, [])
            if tb not in table[ta]:
                table[ta].append(tb)
        elif ta != tb:
            sys.exit(f"gen_slam12_names.py: {english_file.name}: token {k} is {ta!r} in the class file, {tb!r} in the English file")
    return [[ko, en] for ko, en in table.items()], fonts


def main():
    rows = readme_rows()
    # module names: the stem of a class file with a Korean name -> the stem of its English file
    module_names = {Path(c).stem: Path(e).stem for c, e, _ in rows if c.endswith(".py") and not Path(c).stem.isascii()}
    wanted = [r for r in rows if WANTED.search(r[1])]
    if len(wanted) != 14:
        sys.exit(f"gen_slam12_names.py: {len(wanted)} new Python files in the README table (want 14)")
    files = {}
    for class_path, english_path, want in wanted:
        class_file = COURSE / class_path
        english_file = SLAM12 / english_path
        if sha256(class_file) != want:
            sys.exit(f"gen_slam12_names.py: {class_path} has changed since the English rewrite (sha256 differs from the README)")
        names, fonts = name_pairs(class_file, english_file, module_names)
        files[english_file.relative_to(EN_DIR).as_posix()] = {
            "class_file": class_file.relative_to(COURSE / "build-src" / "vol3" / "v3c11").as_posix(),
            "class_sha256": want,
            "english_sha256": sha256(english_file),
            "font_lines_dropped": fonts,
            "names": names,
        }
    data = {
        "made_by": "gen_slam12_names.py (stage ch11:slam12 of the run codex-1214)",
        "class_folder": "src/SLAM12_수업자료/build-src/vol3/v3c11 (course repository, untracked)",
        "english_folder": "robotics/en/slam12/build-src/vol3/v3c11",
        "files": files,
    }
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    counts = ", ".join(f"{Path(k).stem.split('_')[0]} {len(v['names'])}" for k, v in files.items())
    print(f"wrote {OUT.name}: {len(files)} files, {sum(len(v['names']) for v in files.values())} name pairs ({counts})")
    print("OK")


if __name__ == "__main__":
    main()
