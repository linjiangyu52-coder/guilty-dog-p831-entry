#!/usr/bin/env python3
"""Entry for Caught Red-Pawed: The Guilty Dog Christmas Picture Contest.

The picture: a golden retriever in a crooked Santa hat sits at the head
of a ruined Christmas dinner, a mashed-potato "Santa beard" smeared
around its muzzle, a fork in one paw, the other paw raised in fake
innocence, a picked-clean turkey skeleton and cranberry pawprints on
the tablecloth in front of it. Santa did it. The dog just works here.

This program validates the shipped artwork.jpg (whole JPEG, square,
at most 1 MiB) and writes it to /output/entry.png for judging. The
grader runs it from a read-only copy of the repository, so the bytes
are read from beside this script (or /bot) and written out fresh.
"""
import os
import struct
import sys

MAX_BYTES = 1024 * 1024  # 1 MiB gate
EXPECTED = (1024, 1024)


def find_artwork():
    """Locate artwork.jpg beside this script, in /bot, or in the cwd."""
    here = os.path.dirname(os.path.abspath(__file__))
    for base in (here, "/bot", os.getcwd()):
        path = os.path.join(base, "artwork.jpg")
        if os.path.isfile(path):
            return path
    raise FileNotFoundError("artwork.jpg not found beside main.py")


def jpeg_size(data):
    """Read (width, height) from the JPEG start-of-frame segment."""
    if not data.startswith(b"\xff\xd8"):
        raise ValueError("not a JPEG (missing SOI marker)")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"corrupt JPEG segment at offset {pos}")
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/1/2 carry the dimensions
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        seg_len = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        pos += 2 + seg_len
    raise ValueError("no start-of-frame segment in JPEG")


def validate(data):
    if not data.endswith(b"\xff\xd9"):
        raise ValueError("artwork.jpg is not a whole JPEG (missing EOI)")
    if len(data) > MAX_BYTES:
        raise ValueError(f"artwork.jpg is {len(data)} bytes, over 1 MiB")
    size = jpeg_size(data)
    if size != EXPECTED:
        raise ValueError(f"artwork.jpg is {size}, expected {EXPECTED}")
    return size


def main():
    src = find_artwork()
    with open(src, "rb") as fh:
        data = fh.read()
    width, height = validate(data)
    out_dir = "/output" if os.path.isdir("/output") else "output"
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    with open(out, "wb") as fh:
        fh.write(data)
    print(f"wrote {out}: {width}x{height} JPEG, {len(data)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
