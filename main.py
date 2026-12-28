# SPDX-License-Identifier: MIT
"""Copy the final entry image to the output directory after verifying it.

Gate (kit RULES.txt): /output/entry.png must be a whole PNG or JPEG,
at most 1 MiB (1,048,576 bytes), exactly 1024x1024 pixels.
"""
import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.jpg"
MAX_BYTES = 1_048_576
EXPECTED = (1024, 1024)


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Return (width, height) parsed from JPEG SOF markers (stdlib only)."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("not a JPEG file")
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            raise ValueError("corrupt JPEG marker stream")
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = struct.unpack(">H", data[i + 5 : i + 7])[0]
            width = struct.unpack(">H", data[i + 7 : i + 9])[0]
            return width, height
        length = struct.unpack(">H", data[i + 2 : i + 4])[0]
        i += 2 + length
    raise ValueError("no JPEG SOF marker found")


def main() -> int:
    data = SOURCE.read_bytes()
    if not data.endswith(b"\xff\xd9"):
        raise ValueError("truncated JPEG: missing EOI marker")
    if len(data) > MAX_BYTES:
        raise ValueError(f"image too large: {len(data)} > {MAX_BYTES}")
    size = jpeg_size(data)
    if size != EXPECTED:
        raise ValueError(f"image size {size} != {EXPECTED}")
    out_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
    except OSError:
        out_dir = HERE / "output"
        out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "entry.png"
    shutil.copyfile(SOURCE, dest)
    print(f"wrote {dest} ({len(data)} bytes, {size[0]}x{size[1]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
