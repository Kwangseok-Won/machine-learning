"""Export or check the public API contract without opening a database."""

import argparse
import json
from pathlib import Path

from main import app

CONTRACT = Path(__file__).with_name("openapi.json")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = json.dumps(app.openapi(), indent=2, sort_keys=True) + "\n"
    if args.check:
        if not CONTRACT.is_file() or CONTRACT.read_text(encoding="utf-8") != text:
            raise SystemExit("Run python export_openapi.py to update openapi.json")
    else:
        CONTRACT.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
