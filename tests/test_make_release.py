"""Tester för make_release.py: paketet och checksummorna."""

import hashlib
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import identity  # noqa: E402
import make_release  # noqa: E402


def programs(folder: Path) -> None:
    """Mappen windows/ med de fyra filerna: exe-filerna är bara bytes här."""
    folder.mkdir(parents=True)
    (folder / "Kalkylator.exe").write_bytes(b"MZ" + bytes(100))
    (folder / "Endpoint.exe").write_bytes(b"MZ" + bytes(50))
    (folder / "endpoint.txt").write_text("http://127.0.0.1:8000/payload\n", encoding="ascii")
    (folder / "Readme.txt").write_text("text\n", encoding="ascii")


def test_release_holds_the_four_files_and_their_checksums(tmp_path):
    source, target = tmp_path / "windows", tmp_path / "dist"
    programs(source)
    archive = make_release.release(source, target)
    assert archive == target / f"northdetect-loader-{identity.VERSION}-win64.zip"
    with zipfile.ZipFile(archive) as package:
        assert package.namelist() == [*make_release.FILES, "SHA256SUMS"]
        sums = package.read("SHA256SUMS").decode("ascii")
        assert package.read("Kalkylator.exe") == (source / "Kalkylator.exe").read_bytes()
    assert sums == "".join(f"{make_release.digest(source / name)}  {name}\n" for name in make_release.FILES)
    for line in sums.splitlines():  # samma form som sha256sum -c läser
        value, name = line.split("  ")
        assert hashlib.sha256((source / name).read_bytes()).hexdigest() == value


@pytest.mark.parametrize("missing", ["Kalkylator.exe", "Endpoint.exe"])
def test_release_names_the_programs_that_are_missing(tmp_path, missing):
    source, target = tmp_path / "windows", tmp_path / "dist"
    programs(source)
    (source / missing).unlink()
    with pytest.raises(make_release.ReleaseError, match=f"Missing in .*: {missing}.*python build_exe.py"):
        make_release.release(source, target)
    assert not (source / "SHA256SUMS").exists() and not target.exists()


def test_the_address_file_of_the_source_is_the_one_of_the_package():
    # python loader.py reads endpoint.txt next to loader.py; the package holds windows/endpoint.txt
    assert (ROOT / "endpoint.txt").read_bytes() == (ROOT / "windows" / "endpoint.txt").read_bytes()
    assert (ROOT / "endpoint.txt").read_text(encoding="ascii") == "http://127.0.0.1:8000/payload\n"


def test_main_without_the_programs_says_what_to_do(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(make_release, "ROOT", tmp_path)
    (tmp_path / "windows").mkdir()
    assert make_release.main() == 1
    err = capsys.readouterr().err
    assert "[FAIL ] Missing in" in err and "Kalkylator.exe, Endpoint.exe" in err


def test_main_makes_the_package_from_windows(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(make_release, "ROOT", tmp_path)
    programs(tmp_path / "windows")
    assert make_release.main() == 0
    out = capsys.readouterr().out
    archive = tmp_path / "dist" / f"northdetect-loader-{identity.VERSION}-win64.zip"
    assert f"[ OK  ] {archive}\n" in out and make_release.digest(archive) in out
