#!/usr/bin/env python3
"""The Soil Throne -- a wordless picture-book confession that confesses nothing.

Entry for the make.fun bounty "Proud Cat, Obvious Crime Scene: Wordless
Picture Contest".  The whole joke is compositional: instead of sitting
beside the evidence like a suspect, the ginger cat has promoted the
spilled soil into furniture.  It sits upright on top of the mound the
way a monarch sits on a throne, chin lifted, eyes narrowed to smug
slits, front paws placed with ceremonial neatness.  The two halves of
the shattered terracotta pot lie symmetrically at the foot of the
mound like discarded regalia, and the uprooted plant slumps down the
slope with its roots exposed -- the only witness, and it is in no
condition to testify.  No caption is needed and none is provided:
the deadpan staging, the warm empty background, and that serene,
utterly innocent face carry the entire story.

This module is deliberately boring, which is the point.  The artwork
lives beside it as ``cat.png`` (a real binary file in the repository,
never an embedded blob), and running this file simply validates the
image against the bounty gate -- PNG signature, exactly 1024x1024
pixels, at most 1 MiB -- and copies it to ``entry.png`` inside the
directory named by the ``MAKEFUN_OUTPUT_DIR`` environment variable.
Only the Python standard library is used, so the grader environment
needs nothing beyond Python itself.
"""

import os
import struct
import sys
from pathlib import Path

# The bounty gate, spelled out as constants so a reader can check the
# numbers against the rules without hunting through the logic below.
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024  # 1 MiB, the hard ceiling for entry.png

# Every PNG file begins with this fixed eight-byte signature; checking
# it first means a renamed JPEG or a truncated download fails loudly
# here instead of confusing the judge downstream.
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def read_png_dimensions(data: bytes) -> tuple[int, int]:
    """Extract (width, height) from the IHDR chunk of PNG bytes.

    The IHDR chunk is always first: after the 8-byte signature come a
    4-byte length, the literal type ``IHDR``, then width and height as
    big-endian 32-bit integers.  Parsing just those fields keeps this
    validator dependency-free -- no Pillow in the grader sandbox.
    """
    if len(data) < 24 or not data.startswith(PNG_SIGNATURE):
        raise ValueError("cat.png does not start with a PNG signature")
    if data[12:16] != b"IHDR":
        raise ValueError("cat.png first chunk is not IHDR; file is corrupt")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def validate_artwork(path: Path) -> bytes:
    """Load the artwork and enforce every rule of the image gate."""
    data = path.read_bytes()
    if len(data) > MAX_BYTES:
        raise ValueError(
            f"cat.png is {len(data)} bytes, over the {MAX_BYTES}-byte limit"
        )
    width, height = read_png_dimensions(data)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            f"cat.png is {width}x{height}, expected "
            f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )
    return data


def main() -> int:
    """Validate cat.png and publish it as entry.png for the grader."""
    # Resolve the artwork relative to this file, not the current
    # working directory: the grader may launch main.py from anywhere,
    # but cat.png always travels with it in the repository root.
    here = Path(__file__).resolve().parent
    artwork = here / "cat.png"
    if not artwork.is_file():
        print(f"missing artwork file: {artwork}", file=sys.stderr)
        return 1

    # Gate first, publish second: a bad image must never reach the
    # output directory, where the harness would collect it as final.
    data = validate_artwork(artwork)

    # MAKEFUN_OUTPUT_DIR is where the harness collects deliverables;
    # fall back to the repository directory for a plain local run so a
    # human can execute this file and immediately see entry.png.
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or here)
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / "entry.png"

    # Write the validated bytes verbatim -- re-encoding could only
    # degrade the illustration, and the gate already passed as-is.
    destination.write_bytes(data)
    print(
        f"entry.png written: {len(data)} bytes, "
        f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}, throne intact"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
