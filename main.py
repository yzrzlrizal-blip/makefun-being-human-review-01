#!/usr/bin/env python3
"""Deliver a one-line review of the human experience.

The review itself is the single line stored in entry.txt beside this
file. The program prints it, and if MAKEFUN_OUTPUT_DIR names a folder
it deposits an identical entry.txt there. Writing goes to a staging
file first and finishes with os.replace, so readers only ever see the
complete line, and a final byte comparison guards the copy.
"""

import os
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent


def read_review() -> bytes:
    data = (BASE / "entry.txt").read_bytes()
    visible = [ln for ln in data.decode("utf-8").splitlines() if ln.strip()]
    if len(visible) != 1:
        raise ValueError("the review must fit on exactly one line")
    return data


def deliver(data: bytes, folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    staging = folder / "review-staging.tmp"
    with staging.open("wb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    final = folder / "entry.txt"
    os.replace(staging, final)
    if final.read_bytes() != data:
        raise IOError("delivered review differs from the committed review")


def main(argv: list[str]) -> int:
    data = read_review()
    print(data.decode("utf-8").strip())
    target = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if target:
        deliver(data, Path(target))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
