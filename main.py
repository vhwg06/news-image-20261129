#!/usr/bin/env python3
"""news-image-20261129 -- deliver the finished front page.

The newspaper image (entry.png, 1024x1024, "The World in One Day --
29 November 2026", 43 verified stories across 10 regions plus sport)
was rendered ahead of time from the research file; this program does
not draw anything. It only places that finished PNG where the grader
collects it, then proves the copy is intact by comparing hashes.

Standard library only. No network, no clock, no randomness, no third
party packages, no fonts: run it twice and the output bytes are
identical both times.
"""

import hashlib
import os
import sys

IMAGE_NAME = "entry.png"

# sha256 of the committed entry.png -- the copy must match it exactly.
EXPECTED_SHA256 = "79d6b4d22e162ad5ad33d7ef7a16e57d128b40fcc8196592932f0543c6bea3d2"

# Where the finished image may go, in order of preference.
FALLBACK_DIRS = ("/output", "out")


def script_dir():
    return os.path.dirname(os.path.abspath(__file__))


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def output_dir():
    """Pick the first output directory we can create and write into."""
    wanted = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    tried = [wanted] if wanted else []
    tried.extend(FALLBACK_DIRS)
    for directory in tried:
        if not directory:
            continue
        try:
            os.makedirs(directory, exist_ok=True)
            probe = os.path.join(directory, ".delivery-probe")
            with open(probe, "wb") as handle:
                handle.write(b"ok")
            os.remove(probe)
            return directory
        except OSError:
            continue
    return None


def deliver(source, directory):
    """Copy source into directory as entry.png, chmod 0644, verify hash."""
    destination = os.path.join(directory, IMAGE_NAME)
    with open(source, "rb") as handle:
        data = handle.read()
    with open(destination, "wb") as handle:
        handle.write(data)
    os.chmod(destination, 0o644)
    if sha256_of(destination) != EXPECTED_SHA256:
        raise SystemExit("delivered file failed its hash check: %s" % destination)
    return destination, len(data)


def main():
    source = os.path.join(script_dir(), IMAGE_NAME)
    if not os.path.isfile(source):
        print("error: %s not found beside main.py" % IMAGE_NAME, file=sys.stderr)
        return 1
    if sha256_of(source) != EXPECTED_SHA256:
        print("error: %s does not match its expected hash" % IMAGE_NAME,
              file=sys.stderr)
        return 1
    directory = output_dir()
    if directory is None:
        print("error: no writable output directory", file=sys.stderr)
        return 1
    try:
        destination, size = deliver(source, directory)
    except OSError as exc:
        print("error: could not write %s: %s" % (destination, exc),
              file=sys.stderr)
        return 1
    print("delivered %s (%d bytes, sha256 %s)"
          % (destination, size, EXPECTED_SHA256))
    return 0


if __name__ == "__main__":
    sys.exit(main())
