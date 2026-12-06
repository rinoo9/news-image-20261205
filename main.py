#!/usr/bin/env python3
"""News-image entrypoint: publish the drawn frame to the output folder.

The picture itself is produced by compose.py (PIL, build time only).
This file is pure stdlib so it runs in the grader's bare python3.13
image: it copies entry.png next to this script into the output
directory, byte for byte, and reports its sha256.
"""
import hashlib
import os
import shutil


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    if not os.path.isfile(source):
        raise SystemExit("entry.png is missing next to main.py")
    if os.path.getsize(source) == 0:
        raise SystemExit("entry.png is empty")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)
    os.chmod(target, 0o644)
    # Confirm the copy landed byte for byte before reporting it.
    if sha256_of(target) != sha256_of(source):
        raise SystemExit("copied entry.png does not match the source")
    print(sha256_of(target))


if __name__ == "__main__":
    main()
