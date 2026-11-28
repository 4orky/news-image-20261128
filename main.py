"""Place the frozen front page at /output/entry.png.
This entry's picture was painted once, at build time, by render.py and
stored in the repository as entry.png. The program below does not paint
anything: it copies those exact bytes to the output path, then proves the
copy is identical by comparing size, PNG header and SHA-256 digest.
Running it twice yields the same bytes twice, because the source never
changes and the copy is byte for byte.
"""
from hashlib import sha256
import os
import shutil
import struct
EXPECTED_DIGEST = "51994612afdef5af665366f0e9a21953fa30ecd18dd48da4802bd9e0eebc45b2"
EXPECTED_BYTES = 283334
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
def bundled_picture():
    folder = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(folder, "entry.png")
def destination_path():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(out_dir, "entry.png")
def digest_of(path):
    hasher = sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()
def png_dimensions(path):
    with open(path, "rb") as stream:
        head = stream.read(33)
    if head[:8] != PNG_MAGIC:
        raise SystemExit("entry.png is not a PNG file")
    width, height = struct.unpack(">II", head[16:24])
    return width, height
def place_entry():
    source = bundled_picture()
    target = destination_path()
    os.makedirs(os.path.dirname(target), exist_ok=True)
    width, height = png_dimensions(source)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise SystemExit(f"entry.png is {width}x{height}, expected 1024x1024")
    if os.path.getsize(source) != EXPECTED_BYTES:
        raise SystemExit("entry.png size does not match the frozen file")
    if digest_of(source) != EXPECTED_DIGEST:
        raise SystemExit("entry.png digest does not match the frozen file")
    shutil.copyfile(source, target)
    if digest_of(target) != EXPECTED_DIGEST:
        raise SystemExit("copied file digest mismatch")
    print(f"wrote {target} ({EXPECTED_BYTES} bytes, sha256 {EXPECTED_DIGEST[:12]}...)")
if __name__ == "__main__": place_entry()
