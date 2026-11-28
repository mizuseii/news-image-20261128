#!/usr/bin/env python3
"""news-image-20261128 entry: write the day's image to /output/entry.png.

The image is drawn at build time by draw_news.py and vendored as entry.png
beside this file; this program only copies it, with guards, so both grader
runs write the same bytes. No network, no randomness, no clock.
"""
import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
DST = os.path.join(OUT_DIR, "entry.png")
MAX_BYTES = 1_048_576


def check_png(path):
    with open(path, "rb") as f:
        head = f.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        sys.exit("entry.png: not a PNG file")
    if head[12:16] != b"IHDR":
        sys.exit("entry.png: missing IHDR chunk")
    width, height = struct.unpack(">II", head[16:24])
    if (width, height) != (1024, 1024):
        sys.exit(f"entry.png: {width}x{height}, expected 1024x1024")
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        sys.exit(f"entry.png: {size} bytes, over the {MAX_BYTES} cap")
    return size


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    size = check_png(SRC)
    before = sha256(SRC)
    os.makedirs(OUT_DIR, exist_ok=True)
    shutil.copyfile(SRC, DST)
    after_size = check_png(DST)
    after = sha256(DST)
    assert after_size == size and after == before, "copy changed the image"
    print(f"wrote {DST} ({size} bytes, sha256 {after})")


if __name__ == "__main__":
    main()
