"""Tester för build_exe.py. Själva bygget med PyInstaller går bara att köra på Windows."""

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import build_exe  # noqa: E402


def test_build_shows_the_end_of_pyinstallers_output_when_it_fails(tmp_path, monkeypatch):
    def failed(command, cwd, capture_output, text):
        return SimpleNamespace(returncode=1, stdout="\n".join(f"rad {n}" for n in range(30)),
                               stderr="ERROR: Python library not found")

    monkeypatch.setattr(build_exe.subprocess, "run", failed)
    with pytest.raises(build_exe.BuildError) as error:
        build_exe.build("Kalkylator", tmp_path / "loader.py", tmp_path / "dist")
    text = str(error.value)
    assert text.startswith("PyInstaller could not build loader.py.")
    assert "rad 15" not in text and "rad 16" in text  # de sista femton raderna
    assert "rad 29\nERROR: Python library not found" in text


def test_build_when_pyinstaller_leaves_no_program(tmp_path, monkeypatch):
    monkeypatch.setattr(build_exe.subprocess, "run",
                        lambda command, cwd, capture_output, text: SimpleNamespace(returncode=0, stdout="", stderr=""))
    with pytest.raises(build_exe.BuildError, match="Kalkylator.exe is missing"):
        build_exe.build("Kalkylator", tmp_path / "loader.py", tmp_path / "dist")


@pytest.mark.skipif(sys.platform == "win32", reason="på Windows byggs det på riktigt")
def test_main_refuses_other_systems_than_64_bit_windows(capsys):
    assert build_exe.main() == 1
    assert "[FAIL ] Run this on 64-bit Windows" in capsys.readouterr().err
