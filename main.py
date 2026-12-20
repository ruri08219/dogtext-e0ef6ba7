#!/usr/bin/env python3
"""Write the dog-text entry for make.fun competition e0ef6ba7.

The program writes one single-line text message (1-160 UTF-8 characters,
not only whitespace) to /output/entry.txt. An optional first argument
overrides the output directory, which the clean-directory run test uses.
Standard library only; deterministic; no network access.
"""

import os
import sys
import tempfile

ENTRY = (
    "I scratched the door at 3:14 a.m. like I had to pee. I did not. "
    "I had to check if that squirrel still disrespects us. He does. "
    "Walk me anyway."
)


EXPECTED_CHARS = 142


def validate(text):
    if not isinstance(text, str):
        raise ValueError("entry must be a string")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    # Control characters would break the single-line text gate even
    # without a newline, so refuse them outright.
    bad = [ch for ch in text if ord(ch) < 32 or ord(ch) == 127]
    if bad:
        raise ValueError(f"entry contains control characters: {bad!r}")
    count = len(text)
    if count < 1 or count > 160:
        raise ValueError(f"entry must be 1-160 characters, got {count}")
    if count != EXPECTED_CHARS:
        raise ValueError(
            f"entry drifted from the pinned {EXPECTED_CHARS} characters, got {count}"
        )
    # Must encode cleanly as UTF-8 for the gate.
    text.encode("utf-8")
    return count


def write_entry(output_dir):
    validate(ENTRY)
    os.makedirs(output_dir, exist_ok=True)
    data = ENTRY.encode("utf-8")
    fd, tmp_path = tempfile.mkstemp(dir=output_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        # The grader reads as another user; a 0600 file would be unreadable.
        os.chmod(tmp_path, 0o644)
        target = os.path.join(output_dir, "entry.txt")
        os.replace(tmp_path, target)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    with open(target, "rb") as handle:
        written = handle.read()
    if written != data:
        raise ValueError("read-back verification failed: bytes differ")
    return target


def main(argv):
    if len(argv) > 2:
        raise ValueError("usage: main.py [output-dir]")
    output_dir = argv[1] if len(argv) > 1 else "/output"
    target = write_entry(output_dir)
    print(f"entry.txt ready: {target} | {EXPECTED_CHARS} chars | single line")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
