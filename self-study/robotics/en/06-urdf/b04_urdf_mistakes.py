# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/b04_urdf_mistakes.py
import subprocess
import tempfile
from pathlib import Path

from urdf_parser_py.urdf import URDF

TWO_LINKS = '<link name="a"/><link name="b"/>'
MISTAKES = {
    "revolute joint without limit": f'<joint name="j" type="revolute"><parent link="a"/><child link="b"/>'
                                    f'<axis xyz="0 0 1"/></joint>',
    "link name that does not exist (typo)": '<joint name="j" type="fixed"><parent link="a"/><child link="bb"/></joint>',
    "link not connected to anything": '<link name="c"/><joint name="j" type="fixed"><parent link="a"/><child link="b"/></joint>',
}
with tempfile.TemporaryDirectory() as folder:
    for label, body in MISTAKES.items():
        path = Path(folder) / "test.urdf"
        path.write_text(f'<robot name="r">{TWO_LINKS}{body}</robot>')
        result = subprocess.run(["check_urdf", str(path)], capture_output=True, text=True)
        first_error = next(line for line in (result.stdout + result.stderr).splitlines() if line.startswith("Error"))
        try:
            root = URDF.from_xml_file(str(path)).get_root()   # reading passes; it fails when the root is looked up
            parser_verdict = f"passed (root {root})"
        except AssertionError as error:
            parser_verdict = f"rejected ({error})"
        print(f"[{label}]\n  check_urdf     : {first_error.removeprefix('Error:').strip()}\n  urdf_parser_py : {parser_verdict}")
