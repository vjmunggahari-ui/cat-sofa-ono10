"""The Cat Who Definitely Didn't Touch the Sofa.

Writes the entry image to /output/entry.png. The picture: a plump
orange tabby sits primly beside a teal sofa, paws together, huge
innocent eyes looking up and away -- while the toppled cushion holds
a perfect cat-shaped dent, claw scratches have torn the armrest open
with foam bursting out, orange fur covers every cushion, a trail of
paw prints in spilled stuffing leads straight to the cat, and one
wisp of sofa foam still clings to its cheek.
"""

import binascii
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "image.png"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def png_size(data: bytes) -> tuple[int, int]:
    """Read width and height from a PNG IHDR chunk, CRC-checked."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry image is not a PNG")
    if len(data) < 33 or data[12:16] != b"IHDR":
        raise ValueError("entry image has no IHDR chunk")
    ihdr_len = int.from_bytes(data[8:12], "big")
    if ihdr_len != 13:
        raise ValueError(f"IHDR length is {ihdr_len}, expected 13")
    stored_crc = int.from_bytes(data[29:33], "big")
    if binascii.crc32(data[12:29]) & 0xFFFFFFFF != stored_crc:
        raise ValueError("IHDR CRC mismatch: image header is corrupt")
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    return width, height


def check(data: bytes) -> None:
    """Assert the image meets the entry gate before anything is written."""
    assert 0 < len(data) <= MAX_BYTES, f"image is {len(data)} bytes"
    width, height = png_size(data)
    assert 0 < width <= MAX_SIDE and 0 < height <= MAX_SIDE, (width, height)


def main() -> None:
    # Validate the source first, so a bad image never touches /output.
    data = SOURCE.read_bytes()
    check(data)

    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / "entry.png"
    # Write beside the target, then rename: /output/entry.png is never
    # left half-written if the run is interrupted mid-copy.
    staging = output_dir / ".entry.png.tmp"
    staging.write_bytes(data)
    os.replace(staging, target)

    written = target.read_bytes()
    check(written)
    assert written == data, "written image differs from source"


if __name__ == "__main__":
    main()
