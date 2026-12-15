#!/usr/bin/env python3
"""Bygger release-paketet: exe-filerna, Readme.txt och SHA256SUMS i en ZIP.

    python3 make_release.py                  # dist/northdetect-loader-<version>-win64.zip
    python3 make_release.py --reference      # dist/northdetect-loader-<version>-reference-win64.zip
"""

from __future__ import annotations

import argparse
import hashlib
import sys
import tempfile
import zipfile
from pathlib import Path

import build_loader

# Texterna är engelska: engelska är huvudspråket i projektet på GitHub.
README_TEXT = """NorthDetect Loader {version}
Windows Execution & Security Detection Research Tool

Two Windows programs hold the demo payload. Each one opens Calculator when it
starts:

  Anteckningar.exe      a text field with menus and a status bar
  Kalkylark.exe         a table with a formula bar

One program fetches its payload from a REST endpoint when it starts:

  Anteckningar-endpoint.exe   the same text field. It asks
                             http://127.0.0.1:8000/payload for JSON and runs
                             the shellcode in the field "payload".

To see that one work, start the reference endpoint on the same machine first.
It needs Python 3 and answers with the demo payload:

  python endpoint_server.py

Then start Anteckningar-endpoint.exe: Calculator opens. Without the endpoint
the window opens and nothing else happens. For another endpoint, build the
program again:  python build_loader.py --endpoint http://host:port/path

Isolated lab environment only, or systems you have permission to test.

Microsoft Defender has found Trojan:Win64/Meterpreter.E in a build with this
demo payload. Expect the files to be detected and removed. Add the folder to
Defender's exclusions before you unpack or run them:

  Add-MpPreference -ExclusionPath C:\\labb

Check the files against SHA256SUMS before you run them. Read more in the
project's documentation on GitHub. A Swedish README is there too (README.sv.md).
"""

# Referenspaketet har ingen last. Det är till för den som tittar på och testar
# gränssnittet, och för gränssnittstestet (ui_probe.exe).
REFERENCE_TEXT = """NorthDetect Loader {version}: reference programs
Windows Execution & Security Detection Research Tool

The same two windows as the demonstration programs of NorthDetect Loader,
built without payload: no shellcode, and no payload thread.

  Anteckningar-reference.exe      a text field with menus and a status bar
  Kalkylark-reference.exe         a table with a formula bar
  ui_probe.exe                    checks the interface automatically

Check one program in a terminal:

  ui_probe.exe Anteckningar-reference.exe notes
  ui_probe.exe Kalkylark-reference.exe sheet

Every line that starts with PASS is a check that held. FAIL says what differed.
The last line gives the numbers. ui_probe refuses to start a program that
contains a payload.

Educational tool for an isolated lab. The documentation is in the project on GitHub.
"""

REFERENCE_NAMES = {skin: f"{Path(name).stem}-reference.exe"
                   for skin, name in build_loader.DEFAULT_NAMES.items()}

REFERENCE_HELP = {
    "en": "build the reference package: the programs without payload, plus the interface test",
    "sv": "bygg referenspaketet: programmen utan last, plus gränssnittstestet",
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def release(target_dir: Path, reference: bool = False, language: str = "en") -> Path:
    """Bygger programmen och packar dem. Returnerar sökvägen till ZIP-filen.

    Med reference=True blir det referenspaketet: programmen utan last, plus
    gränssnittstestet ui_probe.exe. Annars följer Anteckningar-endpoint.exe med,
    som hämtar sin last från ENDPOINT_URL när det startar. Varje steg skrivs med
    build_loader.report().
    """
    target_dir.mkdir(parents=True, exist_ok=True)
    kind = "-reference" if reference else ""
    archive_path = target_dir / f"northdetect-loader-{build_loader.__version__}{kind}-win64.zip"
    with tempfile.TemporaryDirectory(prefix="decoy-loader-release-") as work:
        work = Path(work)
        names = REFERENCE_NAMES if reference else build_loader.DEFAULT_NAMES
        builds = [(skin, name, None) for skin, name in names.items()]
        if not reference:
            builds.append(("notes", build_loader.ENDPOINT_NAME, build_loader.ENDPOINT_URL))
        programs = []
        for skin, name, endpoint in builds:
            build_loader.report("info", f"{build_loader.TEXT[language]['building']} {name}", language)
            programs.append(build_loader.build(skin, work / name, reference=reference, endpoint=endpoint))
        files = [*programs, *([build_loader.build_probe(work / "ui_probe.exe")] if reference else [])]
        readme = work / "Readme.txt"
        readme.write_text((REFERENCE_TEXT if reference else README_TEXT).format(version=build_loader.__version__),
                          encoding="utf-8-sig")
        sums = work / "SHA256SUMS"
        sums.write_text("".join(f"{digest(path)}  {path.name}\n" for path in files), encoding="ascii")
        with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as archive:
            for path in [*files, readme, sums]:
                archive.write(path, path.name)
    return archive_path


def main() -> int:
    language = build_loader.language_of(sys.argv[1:])
    parser = argparse.ArgumentParser(prog=Path(__file__).name, description=build_loader.help_text(language),
                                     formatter_class=build_loader.MenuFormatter)
    parser.add_argument("--reference", action="store_true", help=REFERENCE_HELP[language])
    parser.add_argument("--lang", choices=list(build_loader.TEXT), default="en",
                        help=build_loader.TEXT[language]["lang"])
    arguments = parser.parse_args()
    print(build_loader.banner(arguments.lang))
    try:
        archive_path = release(Path("dist"), reference=arguments.reference, language=arguments.lang)
    except build_loader.BuildError as error:
        build_loader.report_failure(error, arguments.lang)
        return 2
    build_loader.report_built(archive_path, arguments.lang)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
