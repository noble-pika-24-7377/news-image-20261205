#!/usr/bin/env python3
"""Copy the bundled news image to /output/entry.png.

The entry image ships in this repository as entry.png. This program
copies it byte for byte, so every run writes exactly the same bytes.
Standard library only; it touches no network.
"""

import os
import struct
import sys


EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def read_jpeg_size(path):
    """Return the (width, height) stored in a JPEG file's SOF marker.

    The entry image is a JPEG file named entry.png. Walk the JPEG
    markers until a start-of-frame segment gives the dimensions.
    """
    with open(path, "rb") as handle:
        data = handle.read()
    if data[:2] != b"\xff\xd8":
        raise SystemExit("not a JPEG file: %s" % path)
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise SystemExit("bad JPEG marker in %s" % path)
        marker = data[pos + 1]
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        if marker in (
            0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
            0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF,
        ):
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        pos += 2 + length
    raise SystemExit("no SOF marker found in %s" % path)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    width, height = read_jpeg_size(source)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise SystemExit(
            "entry.png must be %dx%d, got %dx%d"
            % (EXPECTED_WIDTH, EXPECTED_HEIGHT, width, height)
        )
    with open(source, "rb") as handle:
        data = handle.read()
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as handle:
        handle.write(data)
    print("wrote /output/entry.png (%d bytes)" % len(data))
    return 0


if __name__ == "__main__":
    sys.exit(main())
