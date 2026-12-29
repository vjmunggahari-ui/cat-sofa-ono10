"""The Cat Who Definitely Didn't Touch the Sofa.

Writes the entry image to /output/entry.png. The picture: a plump
orange tabby sits primly beside a teal sofa, paws together, huge
innocent eyes looking up and away -- while the toppled cushion holds
a perfect cat-shaped dent, claw scratches have torn the armrest open
with foam bursting out, orange fur covers every cushion, a trail of
paw prints in spilled stuffing leads straight to the cat, and one
wisp of sofa foam still clings to its cheek.
"""

import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "image.png"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def png_size(data: bytes) -> tuple[int, int]:
    """Read width and height from a PNG IHDR chunk."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry image is not a PNG")
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    return width, height


def main() -> None:
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / "entry.png"
    shutil.copyfile(SOURCE, target)

    data = target.read_bytes()
    assert 0 < len(data) <= MAX_BYTES, f"image is {len(data)} bytes"
    width, height = png_size(data)
    assert 0 < width <= MAX_SIDE and 0 < height <= MAX_SIDE, (width, height)
    assert data == SOURCE.read_bytes(), "copied image differs from source"


if __name__ == "__main__":
    main()
