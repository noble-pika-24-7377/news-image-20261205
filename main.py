# news-image-20261204: the entry image is entry.png beside this file.
# The program copies it to the output directory (MAKEFUN_OUTPUT_DIR
# locally, /output in the grader). Python 3.13, standard library only.
# Deterministic: no network, no randomness, no timestamps in the output,
# so two runs write byte-identical files.
# Local run: mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
MAX_BYTES = 1048576
MAX_SIDE = 1024


def fail(message):
    sys.exit(f"entry.png rejected: {message}")


size = os.path.getsize(SRC)
if size > MAX_BYTES:
    fail(f"is {size} bytes, over the 1 MiB cap")

with open(SRC, "rb") as f:
    head = f.read(8)

is_png = head[0:4] == b"\x89PNG"
is_jpeg = head[0:3] == b"\xff\xd8\xff"
if not (is_png or is_jpeg):
    fail("is neither a PNG nor a JPEG (first bytes do not match)")

if is_png:
    # Validate the PNG dimensions from the IHDR chunk (no image library).
    with open(SRC, "rb") as f:
        f.read(8)
        length = int.from_bytes(f.read(4), "big")
        chunk = f.read(4)
        if chunk != b"IHDR" or length != 13:
            fail("has no valid IHDR chunk")
        width = int.from_bytes(f.read(4), "big")
        height = int.from_bytes(f.read(4), "big")
    if width > MAX_SIDE or height > MAX_SIDE:
        fail(f"is {width}x{height}, over the 1024x1024 cap")

if is_jpeg:
    # Validate the JPEG dimensions from the first SOF marker (no library).
    # Walk the marker segments until a Start Of Frame marker is found.
    with open(SRC, "rb") as f:
        data = f.read()
    width = height = None
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            fail("has a malformed JPEG marker stream")
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(data[i + 5:i + 7], "big")
            width = int.from_bytes(data[i + 7:i + 9], "big")
            break
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        seg_len = int.from_bytes(data[i + 2:i + 4], "big")
        i += 2 + seg_len
    if width is None or height is None:
        fail("has no SOF marker to read dimensions from")
    if width > MAX_SIDE or height > MAX_SIDE:
        fail(f"is {width}x{height}, over the 1024x1024 cap")

os.makedirs(OUT_DIR, exist_ok=True)
shutil.copyfile(SRC, os.path.join(OUT_DIR, "entry.png"))
print(f"copied entry.png ({size} bytes) to {os.path.join(OUT_DIR, 'entry.png')}",
      file=sys.stderr)
