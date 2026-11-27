#!/usr/bin/env python3
"""Entry program for news-image-20261127.

Copies the bundled, pre-rendered front page (entry.png, drawn at build
time by draw.py) to /output/entry.png.

Standard library only. Deterministic: no timestamps, no randomness, no
network. Creates /output if missing; never deletes the folder itself.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
OUT_DIR = os.environ.get("OUTPUT_DIR", "/output")
DST = os.path.join(OUT_DIR, "entry.png")
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def main():
    if not os.path.isfile(SRC):
        print("entry.png not found next to main.py", file=sys.stderr)
        return 1
    with open(SRC, "rb") as fh:
        if fh.read(len(PNG_MAGIC)) != PNG_MAGIC:
            print("entry.png is not a PNG file", file=sys.stderr)
            return 1
    os.makedirs(OUT_DIR, exist_ok=True)
    shutil.copyfile(SRC, DST)
    print("wrote", DST)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
