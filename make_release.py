#!/usr/bin/env python3
"""Bygger release-paketet: Kalkylator.exe, Endpoint.exe, endpoint.txt, Readme.txt och SHA256SUMS i en ZIP.

python3 make_release.py     # windows/ -> windows/SHA256SUMS och dist/northdetect-loader-<version>-win64.zip
"""

from __future__ import annotations

import hashlib
import sys
import zipfile
from pathlib import Path

from identity import VERSION, report

ROOT = Path(__file__).resolve().parent
FILES = ("Kalkylator.exe", "Endpoint.exe", "endpoint.txt", "Readme.txt")


class ReleaseError(Exception):
    """Ett fel som användaren kan rätta till. Meddelandet är hela förklaringen."""


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def release(source: Path, target_dir: Path) -> Path:
    """Skriver checksummorna i source och paketet i target_dir. Returnerar sökvägen till ZIP-filen."""
    missing = [name for name in FILES if not (source / name).is_file()]
    if missing:
        raise ReleaseError(f"Missing in {source}: {', '.join(missing)}. Build the two programs on "
                           "64-bit Windows first: python build_exe.py")
    # Radsluten är alltid LF, så att sha256sum -c läser filen på Linux och på Windows.
    (source / "SHA256SUMS").write_text(
        "".join(f"{digest(source / name)}  {name}\n" for name in FILES), encoding="ascii", newline="\n")
    target_dir.mkdir(parents=True, exist_ok=True)
    archive = target_dir / f"northdetect-loader-{VERSION}-win64.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as package:
        for name in (*FILES, "SHA256SUMS"):
            package.write(source / name, name)
    return archive


def main() -> int:
    try:
        archive = release(ROOT / "windows", ROOT / "dist")
    except ReleaseError as error:
        report("fail", str(error))
        return 1
    report("ok", str(archive))
    print(f"{'Size':<9}{archive.stat().st_size} bytes")
    print(f"{'SHA-256':<9}{digest(archive)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
