"""Tester för NorthDetect Loader.

Kör från projektets rot:   python -m pytest -q
"""

import base64
import hashlib
import json
import re
import shutil
import struct
import subprocess
import sys
import threading
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import build_loader  # noqa: E402
import endpoint_server  # noqa: E402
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
    assert "FILEVERSION 0,2,0,0" in text
    assert '1 24 "app.manifest"' in text
    assert '1 ICON "app.ico"' in build_loader.resource_text("sheet", "Kalkylark.exe", icon=True)


def test_manifest_names_the_program_and_turns_on_the_theme():
    text = build_loader.manifest_text("Anteckningar.exe")
    assert 'name="Anteckningar"' in text and 'version="0.2.0.0"' in text
    assert "Microsoft.Windows.Common-Controls" in text and "<dpiAware" in text


def default_icon_pixels(skin):
    """Pixelrader ur standardikonens minsta bild, så som de ligger i .ico-filen."""
    icon = build_loader.DEFAULT_ICONS[skin].read_bytes()
    first_frame = int.from_bytes(icon[6 + 12:6 + 16], "little")
    return icon[first_frame + 40:first_frame + 40 + 16 * 16 * 4]


@pytest.mark.payload
@HAS_COMPILER
@pytest.mark.parametrize("skin", list(build_loader.SKINS))
def test_builds_a_window_program_with_the_demo_payload(skin, tmp_path):
    output = build_loader.build(skin, tmp_path / "Test.exe")
    data = output.read_bytes()
    assert data[:2] == b"MZ"
    assert pe_subsystem(data) == 2
    assert build_loader.SKINS[skin]["description"].encode("utf-16-le") in data  # filens beskrivning
    assert b"Microsoft.Windows.Common-Controls" in data  # manifestet slår på Windows tema
    assert default_icon_pixels(skin) in data  # skalets standardikon


@pytest.mark.payload
@HAS_COMPILER
def test_builds_with_a_custom_payload(tmp_path):
    marker = bytes((index * 37 + 11) & 0xFF for index in range(64))
    payload = tmp_path / "egen.bin"
    payload.write_bytes(marker)
    output = build_loader.build("notes", tmp_path / "Egen.exe", payload=payload)
    assert marker in output.read_bytes()


def demo_payload_bytes():
    """Demolastens bytes ur src/payload_demo.h, lästa som C läser strängen."""
    return bytes(int(value, 16) for value in re.findall(r"\\x([0-9a-f]{2})", build_loader.DEMO_PAYLOAD.read_text()))


@pytest.mark.payload
@HAS_COMPILER
@pytest.mark.parametrize("skin", list(build_loader.SKINS))
def test_program_holds_exactly_the_demo_payload(skin, tmp_path):
    payload = demo_payload_bytes() + b"\0"  # 296 bytes plus strängens avslutande nolla
    data = build_loader.build(skin, tmp_path / "Test.exe").read_bytes()
    assert len(payload) == 297 and data.count(payload) == 1


@pytest.mark.payload
@HAS_COMPILER
def test_command_line_builds_and_reports_the_file(tmp_path, capsys):
    target = tmp_path / "Kalkylark.exe"
    assert build_loader.main(["--skin", "sheet", "--out", str(target)]) == 0
    assert target.is_file()
    out = capsys.readouterr().out
    assert str(target) in out and f"[ OK  ] Built {target}" in out


def test_command_line_reports_errors_without_traceback(tmp_path, capsys):
    assert build_loader.main(["--skin", "notes", "--out", str(tmp_path / "fel.txt")]) == 2
    assert "[FAIL ] Filnamnet" in capsys.readouterr().err
    assert build_loader.main(["--lang", "sv", "--out", str(tmp_path / "fel.txt")]) == 2
    assert "[FEL  ] Filnamnet" in capsys.readouterr().err


@pytest.mark.payload  # paketets program håller demolasten som reserv
@HAS_COMPILER
def test_release_zip_holds_program_endpoint_file_and_matching_checksums(tmp_path):
    archive_path = make_release.release(tmp_path)
    with zipfile.ZipFile(archive_path) as archive:
        sums = dict(reversed(line.split("  "))
                    for line in archive.read("SHA256SUMS").decode("ascii").splitlines())
        assert sorted(sums) == [build_loader.ENDPOINT_NAME, "endpoint.txt"]
        for name, expected in sums.items():
            assert hashlib.sha256(archive.read(name)).hexdigest() == expected
        data = archive.read(build_loader.ENDPOINT_NAME)
        assert data[:2] == b"MZ" and build_loader.ENDPOINT_URL.encode("utf-16-le") in data
        assert "Kalkylator".encode("utf-16-le") in data and "÷".encode("utf-16-le") in data  # kalkylatorn
        assert data.count(demo_payload_bytes() + b"\0") == 1  # demolasten som reserv, exakt en gång
        assert archive.read("endpoint.txt").decode("ascii").strip() == build_loader.ENDPOINT_URL
        readme = archive.read("Readme.txt").decode("utf-8-sig")
        assert "endpoint.txt" in readme and "Anteckningar" not in readme


def tiny_icon(path: Path) -> None:
    """Skriver en giltig .ico-fil: en 16x16-bild i 32-bitars BMP."""
    pixels = bytes([0x1E, 0x90, 0xB0, 0xFF]) * 256
    mask = b"\x00\x00\x00\x00" * 16
    bitmap = struct.pack("<IiiHHIIiiII", 40, 16, 32, 1, 32, 0, len(pixels) + len(mask), 0, 0, 0, 0)
    image = bitmap + pixels + mask
    path.write_bytes(struct.pack("<HHH", 0, 1, 1)
                     + struct.pack("<BBBBHHII", 16, 16, 0, 0, 1, 32, len(image), 22) + image)


@pytest.mark.payload
@HAS_COMPILER
def test_builds_with_an_icon(tmp_path):
    icon = tmp_path / "ikon.ico"
    tiny_icon(icon)
    output = build_loader.build("notes", tmp_path / "Ikon.exe", icon=icon)
    assert bytes([0x1E, 0x90, 0xB0, 0xFF]) * 256 in output.read_bytes()


PAYLOAD_START = bytes.fromhex("fc4883e4f0e8c000000041514150525156")


@HAS_COMPILER
@pytest.mark.parametrize("skin", list(build_loader.SKINS))
def test_builds_a_reference_program_without_payload(skin, tmp_path):
    output = build_loader.build(skin, tmp_path / "Test.exe", reference=True)
    data = output.read_bytes()
    assert data[:2] == b"MZ" and pe_subsystem(data) == 2
    assert PAYLOAD_START not in data and b"calc.exe" not in data  # ingen shellcode
    for name in (b"VirtualAlloc", b"VirtualFree", b"CreateThread"):  # inga laststeg, ingen lasttråd
        assert name not in data, name
    assert "Reference build: no payload".encode("utf-16-le") in data  # märkt i filens egenskaper
    assert default_icon_pixels(skin) in data  # skalets standardikon, även i referensversionen


@HAS_COMPILER
def test_calculator_skin_holds_its_keys_and_display(tmp_path):
    data = build_loader.build("calc", tmp_path / "Test.exe", reference=True).read_bytes()
    assert build_loader.SKINS["calc"]["description"].encode("utf-16-le") in data
    for text in ("Kalkylator", "CE", "←", "÷", "×", "−", "±", "Division med noll", "Kopiera resultat"):
        assert text.encode("utf-16-le") in data, text


def test_reference_and_payload_cannot_be_combined(tmp_path):
    payload = tmp_path / "egen.bin"
    payload.write_bytes(b"\xc3")
    with pytest.raises(build_loader.BuildError, match="referensversion"):
        build_loader.build("notes", tmp_path / "Test.exe", payload=payload, reference=True)


@HAS_COMPILER
def test_builds_the_interface_probe(tmp_path):
    output = build_loader.build_probe(tmp_path / "ui_probe.exe")
    data = output.read_bytes()
    assert data[:2] == b"MZ" and pe_subsystem(data) == 3  # konsolprogram


@HAS_COMPILER
def test_reference_zip_holds_programs_probe_and_matching_checksums(tmp_path):
    archive_path = make_release.release(tmp_path, reference=True)
    with zipfile.ZipFile(archive_path) as archive:
        sums = dict(reversed(line.split("  "))
                    for line in archive.read("SHA256SUMS").decode("ascii").splitlines())
        assert sorted(sums) == ["Anteckningar-reference.exe", "Kalkylark-reference.exe",
                                "Kalkylator-reference.exe", "ui_probe.exe"]
        for name, expected in sums.items():
            data = archive.read(name)
            assert data[:2] == b"MZ" and hashlib.sha256(data).hexdigest() == expected
            if name != "ui_probe.exe":
                assert PAYLOAD_START not in data
        assert "Readme.txt" in archive.namelist()


@HAS_COMPILER
@pytest.mark.skipif(sys.platform != "win32",
                    reason="gränssnittstestet körs på Windows: referensprogrammen är Windows-program")
@pytest.mark.parametrize("skin", list(build_loader.SKINS))
def test_reference_program_interface(skin, tmp_path):
    program = build_loader.build(skin, tmp_path / f"{skin}-reference.exe", reference=True)
    probe = build_loader.build_probe(tmp_path / "ui_probe.exe")
    result = subprocess.run([str(probe), str(program), skin], capture_output=True, text=True,
                            encoding="utf-8", errors="replace", timeout=180)
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    assert "FAIL" not in output, output


BANNER = """       N
       |
   \\   |   /       N  O  R  T  H  D  E  T  E  C  T
    \\  |  /
     \\ | /         #      ###   ###  ####  ##### ####
   ---\\|/---       #     #   # #   # #   # #     #   #
       o           #     #   # ##### #   # ####  ####
   ---/|\\---       #     #   # #   # #   # #     #  #
     / | \\         #####  ###  #   # ####  ##### #   #
    /  |  \\
   /   |   \\       Windows loader - isolated lab only
       |
       S           v0.2.0 | (c) 2026 Jennie Söderlund Lärkfors
"""


def test_banner_is_the_approved_art(monkeypatch):
    monkeypatch.delenv("COLUMNS", raising=False)  # okänd bredd räknas som 80 tecken
    assert build_loader.banner() == BANNER.rstrip("\n")  # utan terminal: hel och utan färgkod
    assert len(BANNER.splitlines()) == 13 and max(map(len, BANNER.splitlines())) == 62
    assert all(line.isascii() for line in BANNER.splitlines()[:-1])  # bara namnet har Å, Ä och Ö
    assert build_loader.banner("sv").splitlines()[10].endswith("Windows-loader - endast isolerad labb")


def test_banner_is_one_line_in_a_narrow_terminal(monkeypatch):
    monkeypatch.setenv("COLUMNS", "60")
    assert build_loader.banner() == "NorthDetect Loader v0.2.0 | isolated lab only"
    monkeypatch.setenv("COLUMNS", "40")
    assert build_loader.banner() == "NorthDetect Loader v0.2.0"


def test_colour_only_in_a_terminal_that_allows_it(monkeypatch):
    class Terminal:
        @staticmethod
        def isatty():
            return True

    monkeypatch.setattr(sys, "stdout", Terminal)
    monkeypatch.delenv("COLUMNS", raising=False)
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.delenv("COLORTERM", raising=False)
    monkeypatch.setenv("TERM", "xterm-256color")
    assert build_loader.paint_mode() == ("truecolor" if sys.platform == "win32" else "basic")
    assert re.sub(r"\x1b\[[0-9;]*m", "", build_loader.banner()) == BANNER.rstrip("\n")
    monkeypatch.setenv("COLORTERM", "truecolor")
    assert build_loader.paint_mode() == "truecolor"
    assert build_loader.paint("LOADER", "cyan", "truecolor") == "\x1b[38;2;53;216;188mLOADER\x1b[0m"
    monkeypatch.setenv("NO_COLOR", "1")
    assert build_loader.paint_mode() is None and "\x1b" not in build_loader.banner()
    monkeypatch.delenv("NO_COLOR")
    monkeypatch.setenv("TERM", "dumb")
    assert build_loader.paint_mode() is None


def test_version_has_no_banner_and_the_help_menu_has_it(capsys, monkeypatch):
    monkeypatch.delenv("COLUMNS", raising=False)
    result = subprocess.run([sys.executable, str(ROOT / "build_loader.py"), "--version"],
                            capture_output=True, text=True)
    assert (result.returncode, result.stdout) == (0, f"build_loader.py {build_loader.__version__}\n")
    for arguments, language, text in ((["--help"], "en", "raw shellcode in a .bin file"),
                                      (["--lang", "sv", "--help"], "sv", "rå shellcode i en .bin-fil")):
        with pytest.raises(SystemExit) as stop:
            build_loader.main(arguments)
        out = capsys.readouterr().out
        assert stop.value.code == 0 and "\x1b" not in out
        assert out.startswith("usage: build_loader.py") and build_loader.banner(language) in out
        assert text in out and "--endpoint ENDPOINT" in out and "endpoint.txt" in out
    with pytest.raises(SystemExit) as stop:
        build_loader.main(["--lang", "de", "--help"])
    assert stop.value.code == 2


def test_demo_payload_bytes_are_the_bytes_of_the_header():
    assert build_loader.demo_payload_bytes() == demo_payload_bytes()
    assert len(demo_payload_bytes()) == 296


@pytest.fixture
def endpoint():
    """Referensendpointen på 127.0.0.1 med en ledig port: demolasten som JSON."""
    server = endpoint_server.serve("127.0.0.1", 0, build_loader.demo_payload_bytes())
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
    server.server_close()


def test_reference_endpoint_answers_with_json(endpoint, capsys):
    with urllib.request.urlopen(f"{endpoint}/payload", timeout=10) as answer:
        body = answer.read()
        assert answer.status == 200 and answer.headers["Content-Type"].startswith("application/json")
    assert list(json.loads(body)) == ["payload"]
    assert base64.b64decode(json.loads(body)["payload"]) == demo_payload_bytes()
    with urllib.request.urlopen(f"{endpoint}/", timeout=10) as answer:
        assert json.loads(answer.read())["bytes"] == 296
    with pytest.raises(urllib.error.HTTPError) as error:
        urllib.request.urlopen(f"{endpoint}/finns-inte", timeout=10)
    assert error.value.code == 404
    assert capsys.readouterr().out.count("GET ") == 3  # varje förfrågan loggas


@pytest.fixture(scope="session")
def decode_probe(tmp_path_factory):
    """tests/decode_probe.c byggt med datorns egen C-kompilator: JSON på stdin, lasten som hex."""
    compiler = shutil.which("cc") or shutil.which("gcc")
    if not compiler:
        pytest.skip("ingen C-kompilator hittades")
    target = tmp_path_factory.mktemp("decode") / "decode_probe"
    result = subprocess.run([compiler, "-O2", "-Wall", "-Wextra", "-std=c99", "-I", str(ROOT / "src"),
                             str(ROOT / "tests" / "decode_probe.c"), "-o", str(target)],
                            capture_output=True, text=True)
    assert result.returncode == 0 and not result.stderr, result.stderr  # huvudfilen är varningsfri
    return target


def decode(probe, document):
    """Lasten som decode_probe läser ur dokumentet, eller None när det inte går."""
    result = subprocess.run([str(probe)], input=document, capture_output=True, timeout=30)
    assert result.returncode in (0, 1), result.stderr
    return None if result.returncode else bytes.fromhex(result.stdout.decode("ascii"))


@pytest.mark.parametrize("document, expected", [
    (b'{"payload": "ww=="}', b"\xc3"),
    (b'{"payload":"/w=="}', b"\xff"),
    (b'{\n  "name": "endpoint",\n  "payload": "ww==",\n  "bytes": 1\n}', b"\xc3"),
    (b'{"note": "use \\"payload\\" here", "payload": "ww=="}', b"\xc3"),
    (b'{"other": "x: y", "payload": "ww=="}', b"\xc3"),
    (b'{"payload": "\\"ww==\\""}', None),  # värdet är "ww==" med citationstecken: inte base64
    (b'{"Payload": "ww=="}', None),
    (b'{"payload": 296}', None),
    (b'{"payload": null}', None),
    (b'{"payload": ["ww=="]}', None),
    (b'{"payload": "!!!"}', None),
    (b'{"payload": ""}', None),
    (b'{"payload": "a"}', None),
    (b'{"payload": "ww==ww=="}', None),
    (b'{"payload": "\\u0041w=="}', None),
    (b'{"payload": "ww==', None),  # ofullständig sträng
    (b'[1, 2]', None),
    (b"inte json", None),
    (b"", None),
])
def test_json_field_and_base64_are_decoded(decode_probe, document, expected):
    assert decode(decode_probe, document) == expected


def test_every_byte_of_a_payload_survives_the_endpoint_answer(decode_probe):
    payload = bytes((index * 53 + 7) & 0xFF for index in range(300))
    encoded = base64.b64encode(payload).decode("ascii")
    assert decode(decode_probe, json.dumps({"payload": encoded}).encode("ascii")) == payload
    demo = base64.b64encode(demo_payload_bytes()).decode("ascii")
    assert decode(decode_probe, f'{{"payload": "{demo}"}}'.encode("ascii")) == demo_payload_bytes()


@pytest.mark.parametrize("text, expected", [
    (b"http://10.0.0.5:8000/payload\n", b"http://10.0.0.5:8000/payload"),
    (b"\xef\xbb\xbf  http://127.0.0.1:8000/payload\r\n\r\n  ", b"http://127.0.0.1:8000/payload"),
    (b"https://example.lab:8443/api/payload?x=1#y", b"https://example.lab:8443/api/payload?x=1#y"),
    (b"http://h/" + b"a" * 2038, b"http://h/" + b"a" * 2038),  # exakt 2047 tecken
    (b"10.0.0.5:8000/payload", None),  # inget schema
    (b"ftp://host/payload", None),
    (b"http://", None),
    (b"http://host/en last", None),
    (b"http://host/\tpayload", None),
    ("http://v\xe4rd/payload".encode("utf-8"), None),  # något annat än ASCII
    (b"http://a\nhttp://b", None),  # två rader
    (b"http://host/" + b"a" * 2037, None),  # 2048 tecken: ett för mycket
    (b"", None),
    (b"\xef\xbb\xbf \r\n", None),
])
def test_endpoint_file_holds_one_address(decode_probe, text, expected):
    result = subprocess.run([str(decode_probe), "endpoint"], input=text, capture_output=True, timeout=30)
    assert result.returncode in (0, 1), result.stderr
    assert (None if result.returncode else result.stdout.strip()) == expected


@pytest.mark.parametrize("url, message", [
    ("ftp://localhost/payload", "måste vara en http://- eller https://-adress"),
    ("http:///payload", "måste vara en http://- eller https://-adress"),
    ("http://localhost:port/payload", "port är felaktig"),
    ("http://localhost/en last", "högst 2048 tecken"),
    ('http://localhost/a"b', "högst 2048 tecken"),
    ("http://värd/payload", "högst 2048 tecken"),
    ("http://localhost/" + "a" * 2100, "högst 2048 tecken"),
])
def test_endpoint_address_is_checked_before_building(tmp_path, capsys, url, message):
    assert build_loader.main(["--lang", "sv", "--endpoint", url,
                              "--out", str(tmp_path / "Egen.exe")]) == 2
    assert message in capsys.readouterr().err
    assert not list(tmp_path.iterdir())


def test_endpoint_cannot_be_combined_with_payload_or_reference(tmp_path, capsys):
    url = build_loader.ENDPOINT_URL
    assert build_loader.main(["--endpoint", url, "--payload", "egen.bin",
                              "--out", str(tmp_path / "Egen.exe")]) == 2
    assert "[FAIL ] Välj antingen --payload eller --endpoint." in capsys.readouterr().err
    assert build_loader.main(["--endpoint", url, "--reference", "--out", str(tmp_path / "Ref.exe")]) == 2
    assert "referensversion" in capsys.readouterr().err
    assert not list(tmp_path.iterdir())


@HAS_COMPILER
def test_builds_a_program_that_fetches_the_payload_when_it_starts(tmp_path, capsys):
    target = tmp_path / "Egen.exe"
    assert build_loader.main(["--skin", "notes", "--endpoint", build_loader.ENDPOINT_URL,
                              "--out", str(target)]) == 0
    data = target.read_bytes()
    assert data[:2] == b"MZ" and pe_subsystem(data) == 2
    assert build_loader.ENDPOINT_URL.encode("utf-16-le") in data  # adressen följer med i filen
    assert b"WINHTTP.dll" in data and b"WinHttpOpen" in data  # hämtar med Windows egen WinHTTP
    assert data.count(demo_payload_bytes() + b"\0") == 1  # demolasten i filen som reserv, exakt en gång
    assert b"VirtualAlloc" in data and b"CreateThread" in data  # laststegen finns ändå
    assert "endpoint.txt".encode("utf-16-le") in data  # adressen läses ur filen bredvid programmet
    for function in (b"GetModuleFileNameW", b"CreateFileW", b"ReadFile", b"CloseHandle"):
        assert function in data
    assert b"WriteFile" not in data  # programmet läser en fil och skriver ingenting
    assert ("[INFO ] Fallback endpoint, used by the program when endpoint.txt next to it is missing or invalid: "
            + build_loader.ENDPOINT_URL) in capsys.readouterr().out
