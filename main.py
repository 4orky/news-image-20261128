# Ship the frozen front page for Saturday 28 November 2026.
#
# This script does one narrow job: it takes the finished picture that
# already lives beside it ("entry.png") and places an exact copy at
# "$MAKEFUN_OUTPUT_DIR/entry.png" ("/output" when the variable is
# unset). It uses nothing but the Python standard library, so it runs
# anywhere a plain "python3" exists.
#
# Before copying, it checks the source picture three ways: the file
# must be exactly 283334 bytes, it must be a 1024 by 1024 PNG, and its
# SHA-256 digest must match the frozen value recorded below. After the
# copy it reads the destination back and checks the digest once more,
# so a truncated or altered output can never be reported as success.
# Running the script twice yields byte-identical output.

import hashlib, os, sys, zlib

SOURCE_NAME = "entry.png"
FROZEN_SIZE = 283334
FROZEN_WIDTH = 1024
FROZEN_HEIGHT = 1024
FROZEN_DIGEST = (
    "51994612afdef5af665366f0e9a21953fa30ecd18dd48da4802bd9e0eebc45b2"
)
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def _digest_of(path):
    """Return the hex SHA-256 of the whole file at *path*."""
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def _dimensions_of(path):
    """Read width and height out of a PNG header, checking the CRC."""
    with open(path, "rb") as handle:
        head = handle.read(33)
    if len(head) < 33 or head[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file: bad signature")
    if head[12:16] != b"IHDR":
        raise ValueError("not a PNG file: first chunk is not IHDR")
    width = int.from_bytes(head[16:20], "big")
    height = int.from_bytes(head[20:24], "big")
    stored_crc = int.from_bytes(head[29:33], "big")
    actual_crc = zlib.crc32(head[12:29]) & 0xFFFFFFFF
    if stored_crc != actual_crc:
        raise ValueError("PNG header checksum mismatch")
    return (width, height)


def _check_source(path):
    """Confirm the frozen picture is exactly the one we expect."""
    size = os.path.getsize(path)
    if size != FROZEN_SIZE:
        raise ValueError(
            "entry.png is %d bytes, expected %d" % (size, FROZEN_SIZE)
        )
    width, height = _dimensions_of(path)
    if width != FROZEN_WIDTH or height != FROZEN_HEIGHT:
        raise ValueError(
            "entry.png is %dx%d, expected %dx%d"
            % (width, height, FROZEN_WIDTH, FROZEN_HEIGHT)
        )
    digest = _digest_of(path)
    if digest != FROZEN_DIGEST:
        raise ValueError(
            "entry.png digest %s does not match the frozen value" % digest
        )
    return digest


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)
    if not os.path.isfile(source):
        print("missing source picture: %s" % source, file=sys.stderr)
        return 1
    try:
        _check_source(source)
    except (OSError, ValueError) as problem:
        print("source check failed: %s" % problem, file=sys.stderr)
        return 1

    destination_dir = os.getenv("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(destination_dir, exist_ok=True)
    target = os.path.join(destination_dir, SOURCE_NAME)
    with open(source, "rb") as origin, open(target, "wb") as copy:
        copy.write(origin.read())

    copied_size = os.path.getsize(target)
    copied_digest = _digest_of(target)
    if copied_size != FROZEN_SIZE or copied_digest != FROZEN_DIGEST:
        print(
            "copy verification failed: %d bytes, sha256 %s"
            % (copied_size, copied_digest),
            file=sys.stderr,
        )
        return 1

    print("wrote %s (%d bytes, sha256 %s)" % (target, copied_size, copied_digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
