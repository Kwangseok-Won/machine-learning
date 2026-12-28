"""Select editable examples from the Python decks without changing the quoted slides."""

import ast
import html
import io
import re
import tokenize

_DECKS = {"py3", "py4", "py5", "py6", "py7", "py8", "py8a", "py8b", "py9", "pyenv"}
_MODULES = {
    "abc",
    "collections",
    "copy",
    "decimal",
    "fractions",
    "itertools",
    "math",
    "matplotlib",
    "numpy",
    "pandas",
    "random",
    "string",
    "time",
    "typing",
}
# Editorial filter for this corpus. No example is executed by the build.
_SKIP = {
    "__import__",
    "compile",
    "connect",
    "eval",
    "exec",
    "exit",
    "fetch",
    "load",
    "open",
    "os",
    "pathlib",
    "popen",
    "quit",
    "read_csv",
    "requests",
    "rmdir",
    "rmtree",
    "save",
    "savefig",
    "sendmail",
    "shutil",
    "socket",
    "subprocess",
    "sys",
    "system",
    "to_csv",
    "unlink",
    "urllib",
    "urlopen",
    "write_bytes",
    "write_text",
}
_INVALID_CODE = (SyntaxError, tokenize.TokenError, ValueError)


def _clean(block: str) -> str:
    # The redrawing puts emphasis tags and circled line markers inside pre.
    text = html.unescape(re.sub(r"<i>[\u2460-\u2473]</i>|<[^>]+>", "", block))
    lines = text.split("\n")
    for token in tokenize.generate_tokens(io.StringIO(text).readline):
        if token.type == tokenize.COMMENT:
            row, column = token.start
            lines[row - 1] = lines[row - 1][:column]
    return "\n".join(line.rstrip() for line in lines).strip("\n")


def _example(code: str) -> bool:
    if not code.isascii() or "://" in code:
        return False
    tree = ast.parse(code, feature_version=(3, 12))
    # Parsing alone accepts return/break statements outside a function or loop.
    compile(tree, "<slide>", "exec")
    useful = False
    for node in ast.walk(tree):
        if isinstance(node, ast.Import) and any(
            a.name.split(".")[0] not in _MODULES for a in node.names
        ):
            return False
        if isinstance(node, ast.ImportFrom) and (
            node.level or (node.module or "").split(".")[0] not in _MODULES
        ):
            return False
        if isinstance(node, ast.Name) and node.id in _SKIP:
            return False
        if isinstance(node, ast.Attribute) and node.attr in _SKIP:
            return False
        if (
            isinstance(node, ast.Constant)
            and isinstance(node.value, str)
            and not node.value.isascii()
        ):
            return False
        if isinstance(
            node, (ast.Call, ast.Assign, ast.AnnAssign, ast.FunctionDef, ast.ClassDef)
        ):
            useful = True
    return useful


def programs(deck_id: str, markup: str) -> list[str]:
    """Return input cells in reading order. Outputs are marked as pre.out."""
    if deck_id not in _DECKS:
        return []
    cells = []
    for block in re.findall(r"<pre>(.*?)</pre>", markup, re.DOTALL):
        try:
            code = _clean(block)
            if _example(code) and code not in cells:
                cells.append(code)
        except _INVALID_CODE:
            # Incomplete snippets, shell transcripts and intentional syntax mistakes.
            continue
    return cells
