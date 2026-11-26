"""make.fun entry — news-image-20261126.

Publishes this entry's newspaper page to the grader's output directory.

The entry is a single 1024x1024 PNG, ``entry.png``, that sums up the world
news of Thursday 26 November 2026 on one newspaper-style page: 48 stories
in one numbering sequence, 16 of them pictured in black-framed panels with
shaded illustrations, an original globe map of where the pictured stories
happened, a UTC timeline strip and the remaining stories as large serif
briefs.

Running this program copies ``entry.png`` (stored beside this file) to
``$MAKEFUN_OUTPUT_DIR/entry.png`` (default ``/output``) and then verifies
the copy: its SHA-256 must equal the source file's hash, and its PNG IHDR
header must report 1024x1024 pixels. Any mismatch aborts with a non-zero
exit code and a clear message.

Standard library only.
"""

import hashlib
import os
import struct
import sys
from pathlib import Path

EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024  # the judged image must stay under 1 MiB
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def fail(message: str) -> "SystemExit":
    """Build a fatal error with a consistent, greppable prefix."""
    return SystemExit(f"error: {message}")


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Read the (width, height) of a PNG from its IHDR header.

    Raises ValueError if the bytes are not a PNG with an IHDR first chunk.
    """
    if len(data) < 24 or not data.startswith(PNG_SIGNATURE):
        raise ValueError("not a PNG file (bad signature)")
    if data[12:16] != b"IHDR":
        raise ValueError("not a PNG file (first chunk is not IHDR)")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    source = Path(__file__).resolve().parent / "entry.png"
    if not source.is_file():
        raise fail(f"source image not found: {source}")

    source_bytes = source.read_bytes()
    if len(source_bytes) > MAX_BYTES:
        raise fail(
            f"source image is {len(source_bytes)} bytes, "
            f"over the {MAX_BYTES}-byte limit"
        )
    source_hash = sha256_hex(source_bytes)

    try:
        width, height = png_dimensions(source_bytes)
    except ValueError as exc:
        raise fail(f"source image {source} is invalid: {exc}") from exc
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise fail(
            f"source image is {width}x{height}, "
            f"expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )

    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / "entry.png"
    target.write_bytes(source_bytes)

    copied_bytes = target.read_bytes()
    copied_hash = sha256_hex(copied_bytes)
    if copied_hash != source_hash:
        raise fail(
            f"copy verification failed: sha256 of {target} is {copied_hash}, "
            f"expected {source_hash}"
        )

    try:
        copied_size = png_dimensions(copied_bytes)
    except ValueError as exc:
        raise fail(f"copied image {target} is invalid: {exc}") from exc
    if copied_size != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise fail(
            f"copied image is {copied_size[0]}x{copied_size[1]}, "
            f"expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )

    print(
        f"wrote {target} "
        f"({len(copied_bytes)} bytes, {copied_size[0]}x{copied_size[1]}, "
        f"sha256 {copied_hash})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
