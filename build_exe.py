#!/usr/bin/env python3
"""Bygger releasens två program på Windows med PyInstaller.

    python build_exe.py     # loader.py -> dist/Kalkylator.exe
                            # endpoint_server.py -> dist/Endpoint.exe

Kalkylator.exe är loadern och Endpoint.exe referensendpointen: samma program som
skripten, med Python och requests i filen, så att den som kör dem inte behöver
Python. PyInstaller bygger bara för det system det körs på, så skriptet körs på
Windows och behöver PyInstaller och requests:

    python -m pip install pyinstaller requests

Mellanfilerna läggs i dist/build. När båda programmen är byggda kopieras de till
mappen windows/, och make_release.py gör paketet därifrån.
"""

from __future__ import annotations

import ctypes
import subprocess
import sys
from pathlib import Path

from identity import report

ROOT = Path(__file__).resolve().parent
PROGRAMS = {"Kalkylator": "loader.py", "Endpoint": "endpoint_server.py"}


class BuildError(Exception):
    """Ett fel som användaren kan rätta till. Meddelandet är hela förklaringen."""


def build(name: str, source: Path, target_dir: Path) -> Path:
    """Bygger ett program med PyInstaller och returnerar sökvägen till exe-filen."""
    work = target_dir / "build"
    command = [sys.executable, "-m", "PyInstaller", "--onefile", "--clean", "--noconfirm",
               "--name", name, "--distpath", str(target_dir), "--specpath", str(work),
               "--workpath", str(work), str(source)]
    result = subprocess.run(command, cwd=source.parent, capture_output=True, text=True)
    if result.returncode != 0:
        lines = (result.stdout.splitlines() + result.stderr.splitlines())[-15:]
        raise BuildError(f"PyInstaller could not build {source.name}. The end of its output:\n"
                         + "\n".join(lines))
    program = target_dir / f"{name}.exe"
    if not program.is_file():
        raise BuildError(f"PyInstaller ended without an error, but {program} is missing.")
    return program


def main() -> int:
    if sys.platform != "win32" or ctypes.sizeof(ctypes.c_void_p) != 8:
        report("fail", "Run this on 64-bit Windows: PyInstaller builds only for the system it runs on.")
        return 1
    try:
        import PyInstaller  # noqa: F401
    except ImportError:
        report("fail", "PyInstaller is missing. Run: python -m pip install pyinstaller requests")
        return 1
    for name, script in PROGRAMS.items():
        try:
            program = build(name, ROOT / script, ROOT / "dist")
        except BuildError as error:
            report("fail", str(error))
            return 1
        report("ok", f"Built {program}")
        print(f"{'Size':<9}{program.stat().st_size} bytes")
    print("Copy the two programs into the folder windows/, then run: python make_release.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
