"""Prints the constraint section of saved lesson pages, shortened (private helper)."""
import html
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def limits(lesson_id, width):
    with open(os.path.join(HERE, "lessons", "lesson_%s.html" % lesson_id), encoding="utf-8") as f:
        text = f.read()
    m = re.search(r'<div class="guide-section-description">(.*?)<div class="run-section', text, re.S)
    body = m.group(1) if m else text
    plain = html.unescape(re.sub(r"<[^>]+>", " ", body))
    plain = re.sub(r"\s+", " ", plain)
    head = re.search(r"제한\s?(사항|조건)", plain)
    start = head.start() if head else plain.find("제한")
    end = plain.find("입출력 예", start + 1)
    if start < 0:
        return "(no constraint section found)"
    return plain[start:end if end > 0 else start + width][:width]


if __name__ == "__main__":
    width = int(sys.argv[1])
    for lesson_id in sys.argv[2:]:
        print(lesson_id, "|", limits(lesson_id, width))
