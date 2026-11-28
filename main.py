# Entrypoint for news-image-20261128 (Python 3.13, standard library only):
# it places the finished front page, entry.png beside this file, at
# /output/entry.png. The picture itself is painted at build time by
# render.py, so this program does no drawing and needs no network; it only
# copies bytes that are already in the repository, checks them, and reports
# what it wrote. The grader runs it twice and both runs must agree, which
# holds because the source bytes never change.
import hashlib
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
DST = os.path.join(OUT_DIR, "entry.png")
LIMIT = 1048576
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(message):
    print("error:", message, file=sys.stderr)
    raise SystemExit(1)


def main():
    with open(SRC, "rb") as handle:
        data = handle.read()
    if len(data) > LIMIT:
        fail("entry.png is %d bytes, over the 1 MiB limit" % len(data))
    if data[:8] != PNG_MAGIC:
        fail("entry.png does not start with the PNG signature")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1024, 1024):
        fail("entry.png is %dx%d, expected 1024x1024" % (width, height))
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(DST, "wb") as handle:
        handle.write(data)
    with open(DST, "rb") as handle:
        written = handle.read()
    if written != data:
        fail("bytes written to %s differ from entry.png" % DST)
    print("wrote %s (%d bytes, sha256 %s)"
          % (DST, len(data), hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main()
