"""Tester för Decoy Loader Lab.

Kör från projektets rot:   python -m pytest -q
"""

import hashlib
import re
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import build_loader  # noqa: E402
import make_release  # noqa: E402

HAS_COMPILER = pytest.mark.skipif(build_loader.compilers() is None, reason="MinGW-w64 saknas")


def pe_subsystem(data: bytes) -> int:
    """2 = fönsterprogram (WINDOWS_GUI), 3 = konsolprogram."""
    header = int.from_bytes(data[0x3C:0x40], "little")
    assert data[header:header + 4] == b"PE\0\0"
    return int.from_bytes(data[header + 24 + 68:header + 24 + 70], "little")

def test_unknown_skin_is_rejected(tmp_path):
    with pytest.raises(build_loader.BuildError, match="Okänt skal"):
        build_loader.build("installer", tmp_path / "Installer.exe")


@pytest.mark.parametrize("name", ["program", "con.exe", "a.b.exe"])
def test_bad_file_names_are_rejected(tmp_path, name):
    with pytest.raises(build_loader.BuildError, match="Filnamnet"):
        build_loader.build("notes", tmp_path / name)


def test_missing_payload_file_is_reported(tmp_path):
    with pytest.raises(build_loader.BuildError, match="Lastfilen finns inte"):
        build_loader.build("notes", tmp_path / "Test.exe", payload=tmp_path / "finns-inte.bin")


def test_empty_payload_is_rejected(tmp_path):
    payload = tmp_path / "tom.bin"
    payload.write_bytes(b"")
    with pytest.raises(build_loader.BuildError, match="Lastfilen är tom"):
        build_loader.build("notes", tmp_path / "Test.exe", payload=payload)


def test_payload_header_keeps_every_byte(tmp_path):
    data = bytes(range(256)) * 3
    target = tmp_path / "payload.h"
    build_loader.write_payload_header(data, target)
    written = bytes(int(value, 16) for value in re.findall(r"\\x([0-9a-f]{2})", target.read_text()))
    assert written == data


def test_resource_describes_the_chosen_skin():
    text = build_loader.resource_text("sheet", "Kalkylark.exe", icon=False)
    assert '"FileDescription", "Kalkylark"' in text
    assert '"OriginalFilename", "Kalkylark.exe"' in text
    assert "ICON" not in text
    assert "FILEVERSION 0,1,0,0" in text


@HAS_COMPILER
@pytest.mark.parametrize("skin", list(build_loader.SKINS))
def test_builds_a_window_program_with_the_demo_payload(skin, tmp_path):
    output = build_loader.build(skin, tmp_path / "Test.exe")
    data = output.read_bytes()
    assert data[:2] == b"MZ"
    assert pe_subsystem(data) == 2
    assert build_loader.SKINS[skin]["description"].encode("utf-16-le") in data  # filens beskrivning


@HAS_COMPILER
def test_builds_with_a_custom_payload(tmp_path):
    marker = bytes((index * 37 + 11) & 0xFF for index in range(64))
    payload = tmp_path / "egen.bin"
    payload.write_bytes(marker)
    output = build_loader.build("notes", tmp_path / "Egen.exe", payload=payload)
    assert marker in output.read_bytes()


@HAS_COMPILER
def test_command_line_builds_and_reports_the_file(tmp_path, capsys):
    target = tmp_path / "Kalkylark.exe"
    assert build_loader.main(["--skin", "sheet", "--out", str(target)]) == 0
    assert target.is_file()
    assert str(target) in capsys.readouterr().out


def test_command_line_reports_errors_without_traceback(tmp_path, capsys):
    assert build_loader.main(["--skin", "notes", "--out", str(tmp_path / "fel.txt")]) == 2
    assert "Filnamnet" in capsys.readouterr().err


@HAS_COMPILER
def test_release_zip_holds_programs_and_matching_checksums(tmp_path):
    archive_path = make_release.release(tmp_path)
    with zipfile.ZipFile(archive_path) as archive:
        sums = dict(reversed(line.split("  "))
                    for line in archive.read("SHA256SUMS").decode("ascii").splitlines())
        assert sorted(sums) == ["Anteckningar.exe", "Kalkylark.exe", "Textredigerare.exe"]
        for name, expected in sums.items():
            data = archive.read(name)
            assert data[:2] == b"MZ" and hashlib.sha256(data).hexdigest() == expected
        assert "Readme.txt" in archive.namelist()
