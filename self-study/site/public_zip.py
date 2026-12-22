"""Make the zip of the class code lab that the public copy of the site carries.

usage: python public_zip.py <the learner's zip> <served folder>

The learner decided on 2026-12-22 that the zip goes into the public copy. Every file stays byte for byte as it is, with
two exceptions, because strangers will now run what is in it:
- serve.py, the lab's local server, runs the Python code it is sent. It did not look at who sent it, so any web page
  open in the reader's browser could make it run code. Now it only accepts such a request from its own page.
- README.txt says so in one line.
The result goes to <served folder>/<public.json, lab_zip.path>, and its size and SHA-256 into public.json.
"""

import hashlib
import json
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE_SHA256 = "d44c769eb2ae0c8d77c04286a1345a19765cd6c8fa076a7bb2c73127060845a2"
TOP = "강의코드실험실/"

GUARD_AT = "    def do_POST(self):\n        url = urlsplit(self.path)\n"
GUARD = '''    def from_own_page(self):
        """True when the lab's own page (or a program without a browser) sends the request. A browser names the page
        that sends a POST in the Origin header, so a request from any other web page is refused."""
        port = self.server.server_address[1]
        hosts = {f"localhost:{port}", f"127.0.0.1:{port}"}
        origin = self.headers.get("Origin")
        return self.headers.get("Host") in hosts and (origin is None or origin in {f"http://{h}" for h in hosts})

    def do_POST(self):
        if not self.from_own_page():
            return self.send_json({"오류": "이 서버의 화면에서 보낸 요청만 받습니다"}, 403)
        url = urlsplit(self.path)
'''
README_AT = "  serve.py     로컬 서버 (표준 라이브러리만)\n"
README = README_AT + "               2026-12-22 공개 사이트 판: 다른 웹 페이지가 보낸 실행 요청은 거절함\n"


def patched(name: str, blob: bytes) -> bytes:
    """The bytes the public zip holds for the entry `name`."""
    edits = {TOP + "serve.py": (GUARD_AT, GUARD), TOP + "README.txt": (README_AT, README)}
    if name not in edits:
        return blob
    old, new = edits[name]
    text = blob.decode("utf-8")
    crlf = "\r\n" in text
    text = text.replace("\r\n", "\n")
    if text.count(old) != 1:
        sys.exit(f"public_zip.py: {name} does not look as expected")
    text = text.replace(old, new)
    return (text.replace("\n", "\r\n") if crlf else text).encode("utf-8")


def main() -> None:
    source, served = Path(sys.argv[1]), Path(sys.argv[2])
    if hashlib.sha256(source.read_bytes()).hexdigest() != SOURCE_SHA256:
        sys.exit("public_zip.py: this is not the zip of 2026-12-02 that the learner sent")
    config_path = HERE / "public.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    target = served / config["lab_zip"]["path"]
    target.parent.mkdir(parents=True, exist_ok=True)
    changed = []
    with zipfile.ZipFile(source) as old, zipfile.ZipFile(target, "w") as new:
        for info in old.infolist():
            blob = old.read(info)
            out = patched(info.filename, blob)
            if out != blob:
                changed.append(info.filename)
            new.writestr(info, out, compress_type=info.compress_type, compresslevel=9)
    blob = target.read_bytes()
    config["lab_zip"] |= {"bytes": len(blob), "sha256": hashlib.sha256(blob).hexdigest()}
    config_path.write_text(json.dumps(config, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{target}: {len(blob):,} bytes, changed {changed}")
    print("OK")


if __name__ == "__main__":
    main()
