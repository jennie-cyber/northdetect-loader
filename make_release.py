#!/usr/bin/env python3
"""Bygger release-paketet: tre exe-filer, Readme.txt och SHA256SUMS i en ZIP.

    python3 make_release.py      # dist/decoy-loader-lab-<version>-win64.zip
"""

from __future__ import annotations

import hashlib
import sys
import tempfile
import zipfile
from pathlib import Path

import build_loader

README_TEXT = """Decoy Loader Lab {version}
=======================

Tre Windows-program som alla öppnar Kalkylatorn när de startas:

  Anteckningar.exe      ett textfält
  Textredigerare.exe    dokument med B-, I- och U-knappar
  Kalkylark.exe         tabell med formelrad

Endast för isolerad labbmiljö eller system du har tillstånd att testa.

Microsoft Defender känner igen filerna som Trojan:Win64/Meterpreter.E.
Lägg till mappen i Defenders undantag innan du packar upp eller kör:

  Add-MpPreference -ExclusionPath C:\\labb

Kontrollera filerna med SHA256SUMS innan du kör dem. Läs mer i README.md
i projektet på GitHub.
"""


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def release(target_dir: Path) -> Path:
    """Bygger programmen och packar dem. Returnerar sökvägen till ZIP-filen."""
    target_dir.mkdir(parents=True, exist_ok=True)
    archive_path = target_dir / f"decoy-loader-lab-{build_loader.__version__}-win64.zip"
    with tempfile.TemporaryDirectory(prefix="decoy-loader-release-") as work:
        work = Path(work)
        programs = [build_loader.build(skin, work / name) for skin, name in build_loader.DEFAULT_NAMES.items()]
        readme = work / "Readme.txt"
        readme.write_text(README_TEXT.format(version=build_loader.__version__), encoding="utf-8-sig")
        sums = work / "SHA256SUMS"
        sums.write_text("".join(f"{digest(program)}  {program.name}\n" for program in programs), encoding="ascii")
        with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as archive:
            for path in [*programs, readme, sums]:
                archive.write(path, path.name)
    return archive_path


def main() -> int:
    try:
        archive_path = release(Path("dist"))
    except build_loader.BuildError as error:
        print(f"Fel: {error}", file=sys.stderr)
        return 2
    print(f"Klar: {archive_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
