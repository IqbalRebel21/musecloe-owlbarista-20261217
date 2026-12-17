"""Owl Barista entry exporter (standard library only).

The final artwork is rendered ahead of time and shipped next to this
script as ``entry.png`` (1024x1024).  Some grading environments do not
have Pillow (or any third-party package) installed, so this exporter
deliberately uses nothing beyond the Python standard library: it
locates ``entry.png`` in the same folder as ``main.py``, verifies the
PNG signature and IHDR header plus the file-size limit, and copies the
file to ``/output/entry.png`` (falling back to ``./output/entry.png``
when ``/output`` is not writable).

Only ``os``, ``shutil`` and ``struct`` are imported, so the script runs
unchanged under ``python3 -P -s main.py`` with no site-packages at all.
"""

import os
import shutil
import struct

# The eight magic bytes every PNG file starts with.
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_SIZE_BYTES = 1024 * 1024  # 1 MiB hard limit for the entry.

PRIMARY_OUTPUT = "/output/entry.png"
FALLBACK_OUTPUT = os.path.join(".", "output", "entry.png")


def locate_entry():
    """Return the path of entry.png sitting beside this script."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(script_dir, "entry.png")


def verify_png(path):
    """Check signature, IHDR dimensions and size; return file size."""
    if not os.path.isfile(path):
        raise SystemExit("entry.png not found next to main.py: %s" % path)

    size = os.path.getsize(path)
    if size == 0:
        raise SystemExit("entry.png is empty")
    if size > MAX_SIZE_BYTES:
        raise SystemExit(
            "entry.png is %d bytes, over the 1 MiB limit (%d bytes)"
            % (size, MAX_SIZE_BYTES)
        )

    with open(path, "rb") as handle:
        header = handle.read(33)

    if len(header) < 33:
        raise SystemExit("entry.png is too short to contain a PNG header")
    if header[:8] != PNG_SIGNATURE:
        raise SystemExit("entry.png does not start with the PNG signature")

    # First chunk must be IHDR: 4-byte length, 4-byte type, then data.
    ihdr_length = struct.unpack(">I", header[8:12])[0]
    ihdr_type = header[12:16]
    if ihdr_type != b"IHDR" or ihdr_length != 13:
        raise SystemExit("entry.png first chunk is not a 13-byte IHDR")

    width, height = struct.unpack(">II", header[16:24])
    if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
        raise SystemExit(
            "entry.png is %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )

    # Remaining IHDR fields: bit depth, colour type, compression
    # method, filter method and interlace method.  Compression and
    # filter methods are defined as 0 by the PNG specification, and
    # the interlace method is 0 (none) or 1 (Adam7); anything else
    # means the header is corrupt even if the dimensions look right.
    bit_depth = header[24]
    colour_type = header[25]
    compression = header[26]
    filter_method = header[27]
    interlace = header[28]
    if bit_depth not in (1, 2, 4, 8, 16):
        raise SystemExit("entry.png has invalid IHDR bit depth %d" % bit_depth)
    if colour_type not in (0, 2, 3, 4, 6):
        raise SystemExit(
            "entry.png has invalid IHDR colour type %d" % colour_type
        )
    if compression != 0 or filter_method != 0:
        raise SystemExit("entry.png has invalid IHDR compression/filter method")
    if interlace not in (0, 1):
        raise SystemExit("entry.png has invalid IHDR interlace method %d" % interlace)

    return size


def copy_to_output(source):
    """Copy source to /output/entry.png, else ./output/entry.png.

    The primary destination is the absolute ``/output`` directory the
    grader reads from.  When that directory cannot be created or
    written (for example during a local dry run as an unprivileged
    user), fall back to ``./output/entry.png`` relative to the current
    working directory so the export still lands somewhere predictable
    instead of crashing after a successful verification.
    """
    try:
        os.makedirs(os.path.dirname(PRIMARY_OUTPUT), exist_ok=True)
        shutil.copyfile(source, PRIMARY_OUTPUT)
        return PRIMARY_OUTPUT
    except OSError:
        os.makedirs(os.path.dirname(FALLBACK_OUTPUT), exist_ok=True)
        shutil.copyfile(source, FALLBACK_OUTPUT)
        return FALLBACK_OUTPUT


def verify_copy(source, destination, expected_size):
    """Re-check the copied file so a truncated copy cannot pass."""
    copied_size = verify_png(destination)
    if copied_size != expected_size:
        raise SystemExit(
            "copied entry.png is %d bytes, source is %d bytes"
            % (copied_size, expected_size)
        )
    if os.path.abspath(source) == os.path.abspath(destination):
        raise SystemExit("output path must differ from the source entry.png")


def main():
    source = locate_entry()
    size = verify_png(source)
    destination = copy_to_output(source)
    verify_copy(source, destination, size)
    print(
        "entry.png verified: %dx%d, %d bytes (limit %d) -> %s"
        % (EXPECTED_WIDTH, EXPECTED_HEIGHT, size, MAX_SIZE_BYTES, destination)
    )


if __name__ == "__main__":
    main()
