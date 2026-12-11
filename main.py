#!/usr/bin/env python3
"""Write and validate the Fridge at 3 A.M. entry image.

Copies fridge-at-3am.png byte-for-byte to entry.png in
$MAKEFUN_OUTPUT_DIR (default /output), creating the directory if needed,
then re-reads the written file and validates it: PNG signature and IHDR,
dimensions at most 1024x1024, size at most 1 MiB, and SHA-256 identical
to the source image. Python 3.13 standard library only.
"""

import hashlib
import os
import shutil
import struct
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_DIMENSION = 1024
MAX_BYTES = 1024 * 1024


def validate_output(source: Path, destination: Path) -> None:
    """Raise ValueError unless destination is a valid, faithful copy."""
    data = destination.read_bytes()
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB cap")
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png does not start with the PNG signature")
    # First chunk after the signature must be IHDR: length, type, then
    # width and height as big-endian uint32.
    if len(data) < 24 or data[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise ValueError(f"entry.png is {width}x{height}, over 1024x1024")
    source_hash = hashlib.sha256(source.read_bytes()).hexdigest()
    output_hash = hashlib.sha256(data).hexdigest()
    if output_hash != source_hash:
        raise ValueError("entry.png SHA-256 differs from fridge-at-3am.png")
    print(
        f"validated {destination}: PNG {width}x{height}, "
        f"{len(data)} bytes, sha256 {output_hash}"
    )


def main() -> None:
    source = Path(__file__).resolve().parent / "fridge-at-3am.png"
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / "entry.png"
    shutil.copyfile(source, destination)
    print(f"wrote {destination} ({destination.stat().st_size} bytes)")
    validate_output(source, destination)


if __name__ == "__main__":
    main()
