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
import re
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
SITE_PAGE = "https://kwangseok-won.github.io/machine-learning/labcopy/index.html"
# (pattern, new text): each pattern stands exactly once in its file. What only the school's network or one person's
# computer knows goes, and the lines that spoke to the learner alone now speak to every reader.
EDITS = {
    "serve.py": ((re.escape(GUARD_AT), GUARD),),
    "README.txt": (
        (re.escape(README_AT), README),
        (r"(?m)^원본: http://\S+$", "원본: 수업 강의실의 서버"),
        (r'\[방법 2\] Claude artifact "강의 코드 실험실 \(사본\)"\n  - 첫 화면에서 이 zip 을 고르면 그 브라우저에 보관됨[^\n]*\n',
         f'[방법 2] 공개 사이트의 페이지 "강의 코드 실험실 (사본)": {SITE_PAGE}\n'
         "  - 단추를 누르면 이 zip 을 받아 그 브라우저에 보관함 -> 다음부터 바로 열림\n"),
        (r"다른 브라우저/기기에서는 zip 을 한 번 더 고르면 됨", "다른 브라우저/기기에서는 단추를 한 번 더 누르면 됨"),
        (r"artifact 에서는 고친 코드를", "그 페이지에서는 고친 코드를"),
        (r"출처: [A-Z]:\\\S+ \(zip 안 ref/self-study/\)",
         "출처: https://github.com/Kwangseok-Won/machine-learning 의 self-study/robotics/en (zip 안 ref/self-study/)"),
        (r"강의 자료 사본이므로 개인 실습용으로만 사용\.", "강의 자료의 저작권은 강사에게 있음. 학습자가 공부하며 모은 사본."),
    ),
    "manifest.json": ((r'"원본": "http://[^"]*"', '"원본": "수업 강의실의 서버"'),),
}
FOLDERS = (                                     # the longest first
    (r"C:\opt\sesac\machine-learning-self-study\self-study", "self-study"),
    (r"C:\Users\user\Downloads\26sesac13", "<수업 폴더>"),
    (r"C:\Users\user", "<사용자 폴더>"),
)


def patched(name: str, blob: bytes) -> bytes:
    """The bytes the public zip holds for the entry `name`."""
    edits = EDITS.get(name.removeprefix(TOP), ())
    if not edits and not name.endswith(".json"):
        return blob
    text = blob.decode("utf-8")
    if edits:
        crlf = "\r\n" in text
        text = text.replace("\r\n", "\n")
        for pattern, new in edits:
            text, n = re.subn(pattern, lambda _: new, text)
            if n != 1:
                sys.exit(f"public_zip.py: {name} does not look as expected ({n} times {pattern[:40]})")
        text = text.replace("\n", "\r\n") if crlf else text
    if name.endswith(".json"):                  # a recorded run may hold a JSON text inside its JSON text
        for folder, new in FOLDERS:
            for slash in ("\\" * 4, "\\" * 2):
                text = text.replace(folder.replace("\\", slash), new)
        json.loads(text)
    return text.encode("utf-8")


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
