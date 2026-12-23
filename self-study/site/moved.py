"""Addresses that moved after our sources were written.

The sources keep the address they were written with (the first line of every English rewrite, the notes, the source
lists): it says where a text came from at that time. The pages get the address that works today. build_site.py,
decks_site.py and preview.py pass what they write through current().
"""

MOVED = {
    # The textbook's repository. The old address answers 404 (seen on 2026-12-22). The learner named the new one that day;
    # every file and heading that our pages link to is there under the same path, and so is the commit ef89393f that
    # our pages name as the version they read.
    "https://github.com/playideas/python-book": "https://github.com/Kwangseok-Won/python-book",
    # The same address as the source lists print it, without "https://" (24 places on 23 pages).
    "github.com/playideas/python-book": "github.com/Kwangseok-Won/python-book",
}


def current(text: str) -> str:
    """The text with every moved address replaced by the one that works today."""
    for old, new in MOVED.items():
        text = text.replace(old, new)
    return text
