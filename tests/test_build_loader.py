"""Tester för NorthDetect Loader.

Kör från projektets rot:   python -m pytest -q
"""

import base64
import contextlib
import hashlib
import json
import re
import socket
import struct
import subprocess
import sys
import threading
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
import requests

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


@pytest.mark.payload
@HAS_COMPILER
def test_release_zip_holds_programs_and_matching_checksums(tmp_path):
    archive_path = make_release.release(tmp_path)
    with zipfile.ZipFile(archive_path) as archive:
        sums = dict(reversed(line.split("  "))
                    for line in archive.read("SHA256SUMS").decode("ascii").splitlines())
        assert sorted(sums) == ["Anteckningar.exe", "Kalkylark.exe"]
        for name, expected in sums.items():
            data = archive.read(name)
            assert data[:2] == b"MZ" and hashlib.sha256(data).hexdigest() == expected
        assert "Readme.txt" in archive.namelist()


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
        assert sorted(sums) == ["Anteckningar-reference.exe", "Kalkylark-reference.exe", "ui_probe.exe"]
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
        assert text in out and "--endpoint ENDPOINT" in out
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
    answer = requests.get(f"{endpoint}/payload", timeout=10)
    assert answer.status_code == 200 and answer.headers["Content-Type"].startswith("application/json")
    assert list(answer.json()) == ["payload"]
    assert base64.b64decode(answer.json()["payload"]) == demo_payload_bytes()
    assert requests.get(f"{endpoint}/", timeout=10).json()["bytes"] == 296
    assert requests.get(f"{endpoint}/finns-inte", timeout=10).status_code == 404
    assert "GET /payload 200" in capsys.readouterr().out  # varje förfrågan loggas


def test_endpoint_payload_is_the_json_field(endpoint):
    assert build_loader.endpoint_payload(f"{endpoint}/payload") == demo_payload_bytes()


@contextlib.contextmanager
def endpoint_that_answers(status, body, content_type="application/json"):
    """En endpoint på 127.0.0.1 som svarar med samma svar på varje GET."""
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *arguments):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}"
    finally:
        server.shutdown()
        server.server_close()


@pytest.mark.parametrize("status, body, message", [
    (404, b'{"error": "not found"}', "svarade med status 404"),
    (200, b"inte json", "returnerade ingen JSON"),
    (200, b'{"annat": "ww=="}', 'saknar fältet "payload"'),
    (200, b"[1, 2]", 'saknar fältet "payload"'),
    (200, b'{"payload": 296}', 'saknar fältet "payload"'),
    (200, b'{"payload": "!!!"}', "inte base64"),
    (200, b'{"payload": ""}', "är tom"),
])
def test_endpoint_errors_are_reported(status, body, message):
    with endpoint_that_answers(status, body) as url:
        with pytest.raises(build_loader.BuildError, match=message):
            build_loader.endpoint_payload(f"{url}/payload")


def test_endpoint_that_cannot_be_reached_is_reported():
    with socket.socket() as sock:  # en ledig port: inget lyssnar där
        sock.bind(("127.0.0.1", 0))
        url = f"http://127.0.0.1:{sock.getsockname()[1]}/payload"
    with pytest.raises(build_loader.BuildError, match="kunde inte nås"):
        build_loader.endpoint_payload(url)


def test_endpoint_must_be_http_and_needs_requests(tmp_path, capsys, monkeypatch):
    assert build_loader.main(["--lang", "sv", "--endpoint", "ftp://localhost/payload",
                              "--out", str(tmp_path / "Egen.exe")]) == 2
    assert "[FEL  ] Endpointen måste börja med http:// eller https://" in capsys.readouterr().err
    monkeypatch.setitem(sys.modules, "requests", None)  # så ser ett paket som saknas ut
    with pytest.raises(build_loader.BuildError, match="requests saknas"):
        build_loader.endpoint_payload("http://localhost/payload")


def test_endpoint_cannot_be_combined_with_payload_or_reference(tmp_path, capsys):
    url = "http://127.0.0.1:1/payload"  # ska aldrig anropas: kontrollen kommer före hämtningen
    assert build_loader.main(["--endpoint", url, "--payload", "egen.bin",
                              "--out", str(tmp_path / "Egen.exe")]) == 2
    assert "[FAIL ] Välj antingen --payload eller --endpoint." in capsys.readouterr().err
    assert build_loader.main(["--endpoint", url, "--reference", "--out", str(tmp_path / "Ref.exe")]) == 2
    assert "referensversion" in capsys.readouterr().err
    assert not list(tmp_path.iterdir())


@pytest.mark.payload
@HAS_COMPILER
def test_builds_with_the_payload_from_the_endpoint(tmp_path, capsys):
    marker = bytes((index * 53 + 7) & 0xFF for index in range(48))
    body = json.dumps({"payload": base64.b64encode(marker).decode("ascii")}).encode("ascii")
    with endpoint_that_answers(200, body) as url:
        target = tmp_path / "Egen.exe"
        assert build_loader.main(["--skin", "notes", "--endpoint", f"{url}/payload",
                                  "--out", str(target)]) == 0
    assert marker in target.read_bytes()
    assert f"[ OK  ] Payload from the endpoint {url}/payload: 48 bytes" in capsys.readouterr().out
