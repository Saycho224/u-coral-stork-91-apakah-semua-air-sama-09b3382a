#!/usr/bin/env python3
"""Entry program for make.fun competition
u-coral-stork-91-apakah-semua-air-sama-09b3382a ("Apakah semua air sama?").

Writes the single-line Indonesian answer to $MAKEFUN_OUTPUT_DIR/entry.txt
(default /output/entry.txt), validates it against the competition gate
(UTF-8 text, 1-140 characters, not only whitespace, single line, no control
characters), then verifies the written file byte-for-byte (size + SHA-256)
and fails loudly on any mismatch.

Python 3 standard library only, no network.
"""

import hashlib
import os
import sys

ENTRY = "Tidak \u2014 air hujan jatuh gratis, air keran datang pakai tagihan, dan air mata saya cuma keluar kalau tanamannya mati."

MIN_CHARS = 1
MAX_CHARS = 140


def fail(message):
    print("ERROR: " + message, file=sys.stderr)
    sys.exit(1)


def validate(text):
    # Must be encodable as UTF-8.
    try:
        data = text.encode("utf-8")
    except UnicodeEncodeError as exc:
        fail("entry is not valid UTF-8: %s" % exc)
    # Character count gate: 1-140 characters.
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        fail("entry is %d characters, gate requires %d-%d"
             % (len(text), MIN_CHARS, MAX_CHARS))
    # Not only whitespace.
    if not text.strip():
        fail("entry is only whitespace")
    # Single line: no line breaks of any kind.
    if "\n" in text or "\r" in text:
        fail("entry must be a single line")
    # No control characters (allow nothing below U+0020 except none at all).
    for ch in text:
        if ord(ch) < 0x20 or ord(ch) == 0x7F:
            fail("entry contains control character U+%04X" % ord(ch))
    # No leading or trailing whitespace: the gate counts every character,
    # and stray spaces would silently change the judged text.
    if text != text.strip():
        fail("entry has leading or trailing whitespace")
    return data


def main():
    data = validate(ENTRY)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output/entry.txt")
    # MAKEFUN_OUTPUT_DIR may be a directory or a full file path.
    if out_dir.endswith(".txt"):
        out_path = out_dir
    else:
        out_path = os.path.join(out_dir, "entry.txt")
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(data)
    # Verify the written file byte-for-byte: size + SHA-256.
    with open(out_path, "rb") as f:
        written = f.read()
    if len(written) != len(data):
        fail("size mismatch: wrote %d bytes, expected %d"
             % (len(written), len(data)))
    if written != data:
        fail("content mismatch: written bytes differ from entry")
    digest = hashlib.sha256(written).hexdigest()
    print("wrote %s (%d bytes, %d chars, sha256 %s)"
          % (out_path, len(written), len(ENTRY), digest))


if __name__ == "__main__":
    main()
