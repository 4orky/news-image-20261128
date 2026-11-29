#!/usr/bin/env python3
"""Publish the frozen front page: copy entry.png to the output folder.

The artwork itself is produced once by render.py and then frozen.
This script never redraws anything; it only checks the source file
against the recorded facts and copies it byte for byte.
"""

import hashlib
import os
import shutil
import struct
import sys

EXPECTED_BYTES = 283334
EXPECTED_SHA256 = "51994612afdef5af665366f0e9a21953fa30ecd18dd48da4802bd9e0eebc45b2"
EXPECTED_SIDE = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def digest_of(path):
    """Return the SHA-256 hex digest of a file, read in chunks."""
    hasher = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(65536)
            if not chunk:
                break
            hasher.update(chunk)
    return hasher.hexdigest()


def png_side_length(path):
    """Read the width and height stored in the PNG IHDR chunk."""
    with open(path, "rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or not header.startswith(PNG_SIGNATURE):
        raise ValueError("not a PNG file: bad signature")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def verify(path, label):
    """Check size, dimensions and digest; raise on any mismatch."""
    actual_size = os.path.getsize(path)
    if actual_size != EXPECTED_BYTES:
        raise ValueError(f"{label}: size {actual_size} != {EXPECTED_BYTES}")
    width, height = png_side_length(path)
    if (width, height) != (EXPECTED_SIDE, EXPECTED_SIDE):
        raise ValueError(f"{label}: dimensions {width}x{height} are wrong")
    actual_digest = digest_of(path)
    if actual_digest != EXPECTED_SHA256:
        raise ValueError(f"{label}: sha256 {actual_digest} does not match")
    return actual_digest


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    target = os.path.join(out_dir, "entry.png")
    if not os.path.isfile(source):
        print(f"missing source file: {source}", file=sys.stderr)
        return 1
    try:
        verify(source, "source")
        os.makedirs(out_dir, exist_ok=True)
        shutil.copyfile(source, target)
        digest = verify(target, "output")
    except (OSError, ValueError) as problem:
        print(f"entry.png check failed: {problem}", file=sys.stderr)
        return 1
    print(f"wrote {target} ({EXPECTED_BYTES} bytes, sha256 {digest})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
