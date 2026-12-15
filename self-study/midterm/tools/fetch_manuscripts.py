"""Fetch the manuscripts of volumes 1 and 2 of playideas/python-book into midterm/web/.

Usage (from anywhere):
    python -I midterm/tools/fetch_manuscripts.py [--sha <commit>]

- Takes the commit of main from the GitHub API (or --sha), lists the chapter folders of
  the three volumes at that commit, and downloads volume 1 (manuscript/chapters/) and
  volume 2 (manuscript-vol2/chapters/) into midterm/web/vol1/ and midterm/web/vol2/.
- Volume 3 chapters 1 to 12 are already cached in guide/web/vol3/. They are compared by the
  sha256 of their bytes with the same commit's files; a file that differs is written to
  midterm/web/vol3/ and reported.
- Writes midterm/web/manifest.json: commit, every file with its path, url and sha256.
Standard library only. Requests carry a plain User-Agent and nothing else.
"""

import argparse
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

REPO = "playideas/python-book"
UA = {"User-Agent": "study-notes-fetch"}
HERE = Path(__file__).resolve().parent
MID = HERE.parent
SP = MID.parent
WEB = MID / "web"
VOL3_CACHE = SP / "guide" / "web" / "vol3"
FOLDERS = {
    1: "manuscript/chapters",
    2: "manuscript-vol2/chapters",
    3: "manuscript-vol3/chapters",
}


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sha", help="commit to fetch (default: current main)")
    args = ap.parse_args()
    sha = (
        args.sha
        or json.loads(get(f"https://api.github.com/repos/{REPO}/commits/main"))["sha"]
    )
    print("commit", sha)
    manifest = {"repo": REPO, "commit": sha, "volumes": {}}
    for vol, folder in FOLDERS.items():
        listing = json.loads(
            get(f"https://api.github.com/repos/{REPO}/contents/{folder}?ref={sha}")
        )
        names = sorted(
            e["name"]
            for e in listing
            if e["type"] == "file" and e["name"].endswith(".md")
        )
        entries = []
        for name in names:
            if vol == 3 and int(name[:2]) > 12:
                continue
            path = f"{folder}/{name}"
            data = get(f"https://raw.githubusercontent.com/{REPO}/{sha}/{path}")
            digest = sha256(data)
            entry = {
                "name": name,
                "path": path,
                "sha256": digest,
                "blob": f"https://github.com/{REPO}/blob/{sha}/{path}",
            }
            if vol == 3:
                cached = VOL3_CACHE / name
                same = cached.is_file() and sha256(cached.read_bytes()) == digest
                entry["cache"] = "guide/web/vol3" if same else "midterm/web/vol3"
                if not same:
                    out = WEB / "vol3" / name
                    out.parent.mkdir(parents=True, exist_ok=True)
                    out.write_bytes(data)
                    print(
                        "vol3 differs from guide/web/vol3:",
                        name,
                        "-> midterm/web/vol3/",
                    )
            else:
                out = WEB / f"vol{vol}" / name
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(data)
            entries.append(entry)
        manifest["volumes"][str(vol)] = entries
        print(f"vol{vol}: {len(entries)} files")
    (WEB / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    print("wrote", WEB / "manifest.json")


if __name__ == "__main__":
    sys.exit(main())
