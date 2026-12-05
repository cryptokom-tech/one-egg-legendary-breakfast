#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast - entry program.

Validates the committed entry.png against the competition gate
(a whole PNG, at most 1024x1024 pixels and at most 1 MiB) and
copies it to /output/entry.png for the judge.

Standard library only. The output directory is created if needed
and is never deleted.
"""

import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024


def validate_png(data: bytes) -> tuple[int, int]:
    """Return (width, height) if data is a whole PNG within the caps."""
    if len(data) == 0:
        raise ValueError("entry.png is empty")
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB cap")
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png does not start with the PNG signature")
    if len(data) < 33 or data[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if width == 0 or height == 0:
        raise ValueError("entry.png has a zero dimension")
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise ValueError(
            f"entry.png is {width}x{height}, over the 1024x1024 cap"
        )
    if b"IEND" not in data[-32:]:
        raise ValueError("entry.png does not end with an IEND chunk")
    return width, height


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        print(f"missing entry image: {source}", file=sys.stderr)
        return 1

    data = source.read_bytes()
    try:
        width, height = validate_png(data)
    except ValueError as exc:
        print(f"invalid entry image: {exc}", file=sys.stderr)
        return 1

    output_dir = Path("/output")
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / "entry.png"
    target.write_bytes(data)

    print(f"wrote {target} ({width}x{height}, {len(data)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
