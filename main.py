#!/usr/bin/env python3
"""Entry point for the news-26-b38-numbers make.fun image bounty.

The graded artifact is entry.png, rendered at build time by gen.py
(Pillow). This file is intentionally standard-library only: the grader
runs it in an environment where Pillow is NOT installed, so it must not
import PIL, numpy, or any other third-party package.

What it does:
  1. Locate entry.png next to this file (the committed build output).
  2. Copy it, byte for byte, into the grader output directory given by
     the MAKEFUN_OUTPUT_DIR environment variable (default "out").
  3. Verify the copy by comparing SHA-256 digests and file sizes.

The copy is a plain file copy. No rendering happens here, no network
access, no writes outside the output directory. Copying instead of
rendering keeps this file dependency-free: the grader image has no
Pillow, so any render step here would fail before producing output.
If entry.png is missing or the copy does not verify, the run fails
loudly with a nonzero exit instead of producing a silent partial result.
"""

import hashlib
import os
import shutil
import sys

# The committed render lives beside this file in the entry repository.
SOURCE_NAME = "entry.png"


def sha256_of(path):
    """Return the hex SHA-256 digest of the file at path."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def output_path():
    """Resolve the destination path inside the grader output directory."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    return os.path.join(out_dir, SOURCE_NAME)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)
    if not os.path.isfile(source):
        print(f"error: {SOURCE_NAME} not found next to main.py", file=sys.stderr)
        return 1

    dest = output_path()
    dest_dir = os.path.dirname(dest)
    if dest_dir:
        os.makedirs(dest_dir, exist_ok=True)

    # Byte-for-byte copy of the pre-rendered entry image.
    shutil.copyfile(source, dest)

    # Verify the copy matches the source exactly before reporting success.
    source_sha = sha256_of(source)
    dest_sha = sha256_of(dest)
    source_size = os.path.getsize(source)
    dest_size = os.path.getsize(dest)
    if source_sha != dest_sha or source_size != dest_size:
        print("error: copied entry.png does not match the source",
              file=sys.stderr)
        print(f"  source: sha256={source_sha} size={source_size}",
              file=sys.stderr)
        print(f"  dest:   sha256={dest_sha} size={dest_size}", file=sys.stderr)
        return 1

    print(f"entry.png copied to {dest} (verified byte-for-byte)")
    print(f"sha256={dest_sha} size={dest_size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
