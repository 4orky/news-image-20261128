"""Deterministic entrypoint for news-image-20261128."""
import hashlib
import sys
from pathlib import Path
SOURCE = Path(__file__).resolve().parent / "entry.png"
OUTPUT_DIR = Path("/output")
OUTPUT_PATH = OUTPUT_DIR / "entry.png"
EXPECTED_SHA256 = "51994612afdef5af665366f0e9a21953fa30ecd18dd48da4802bd9e0eebc45b2"
EXPECTED_SIZE = 283334

def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()

def main():
    if not SOURCE.is_file():
        print(f"error: source image not found: {SOURCE}", file=sys.stderr)
        return 1
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_bytes(SOURCE.read_bytes())
    size = OUTPUT_PATH.stat().st_size
    digest = sha256_of(OUTPUT_PATH)
    print(f"copied {SOURCE} -> {OUTPUT_PATH}")
    print(f"size: {size} bytes")
    print(f"sha256: {digest}")
    if size != EXPECTED_SIZE:
        print(f"error: size mismatch, expected {EXPECTED_SIZE}", file=sys.stderr)
        return 1
    if digest != EXPECTED_SHA256:
        print("error: sha256 mismatch", file=sys.stderr)
        return 1
    print("verified: output matches expected size and sha256")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
