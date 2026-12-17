"""Tester för loader.py: endpointen inuti loadern, requests, JSON och base64, adressen, körningen, hjälpmenyn."""

import base64
import hashlib
import json
import socket
import subprocess
import sys
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import identity  # noqa: E402
import loader  # noqa: E402

DEMO = loader.DEMO_PAYLOAD
RET_42 = b"\xb8\x2a\x00\x00\x00\xc3"  # mov eax, 42; ret: körbar kod som bara returnerar 42


@pytest.fixture(autouse=True)
def built_in(monkeypatch):
    """Endpointen inuti loadern på en ledig port i stället för 8000, och avstängd efter testet."""
    monkeypatch.setattr(loader, "ENDPOINT", ("127.0.0.1", 0))
    held = []
    real = loader.start_endpoint

    def start(payload):
        held.append(real(payload))
        return held[-1]

    monkeypatch.setattr(loader, "start_endpoint", start)
    yield held
    for server in held:
        if server:
            server.shutdown()
            server.server_close()


@pytest.fixture
def answers():
    """En annan endpoint på 127.0.0.1 med en ledig port.

    Testet lägger svaren i dict:en före första förfrågan: {sökväg: (body, status)}.
    En sökväg som inte finns i den får 404.
    """
    table = {}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            body, status = table.get(self.path, (b'{"error": "not found"}', 404))
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *arguments):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}", table
    server.shutdown()
    server.server_close()


def payload_answer(payload: bytes) -> tuple[bytes, int]:
    """En last som en endpointens JSON-svar."""
    return json.dumps({"payload": base64.b64encode(payload).decode("ascii")}).encode("utf-8"), 200


def address_of(server) -> str:
    return f"http://{server.server_address[0]}:{server.server_address[1]}/payload"


def test_demo_payload_is_the_approved_demo_payload():
    assert len(DEMO) == 296
    assert hashlib.sha256(DEMO).hexdigest() == \
        "8aa47dcf594680ceb9f7e68d8468065109f4b75388d884949a1568675a9b72b2"


def loader_endpoint():
    """Endpointen i loader.py startad för hand på en ledig port: (server, adress)."""
    server = ThreadingHTTPServer(("127.0.0.1", 0), loader.make_handler(DEMO))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, address_of(server).removesuffix("/payload")


def test_fetch_returns_the_payload_from_the_endpoint_of_the_loader(capsys):
    server, address = loader_endpoint()
    try:
        assert loader.fetch(f"{address}/payload") == DEMO
    finally:
        server.shutdown()
        server.server_close()
    assert f"GET /payload 200 python-requests/" in capsys.readouterr().out  # förfrågan kom från requests


def test_the_endpoint_inside_the_loader_answers_with_json(capsys):
    server, address = loader_endpoint()
    try:
        with urllib.request.urlopen(f"{address}/payload", timeout=10) as answer:
            body = answer.read()
            assert answer.status == 200
            assert answer.headers["Content-Type"].startswith("application/json")
        assert list(json.loads(body)) == ["payload"]
        assert base64.b64decode(json.loads(body)["payload"]) == DEMO
        with urllib.request.urlopen(f"{address}/", timeout=10) as answer:
            start = json.loads(answer.read())
        assert start["bytes"] == 296 and start["sha256"] == hashlib.sha256(DEMO).hexdigest()
        with pytest.raises(urllib.error.HTTPError) as error:
            urllib.request.urlopen(f"{address}/finns-inte", timeout=10)
        assert error.value.code == 404
    finally:
        server.shutdown()
        server.server_close()
    log = capsys.readouterr().out
    assert log.count("GET ") == 3  # varje förfrågan loggas
    assert "127.0.0.1 GET /payload 200 Python-urllib/" in log  # med den som frågade


@pytest.mark.parametrize("body, status, message", [
    (b'{"error": "not found"}', 404, "status 404, not 200"),
    (b'{"error": "no"}', 500, "status 500, not 200"),
    (b"<html>login</html>", 200, "not JSON"),
    (b"[1, 2]", 200, 'no field "payload"'),
    (b'{"url": "/payload"}', 200, 'no field "payload"'),
    (b'{"payload": 296}', 200, 'no field "payload"'),
    (b'{"payload": "not base64!"}', 200, "not base64"),
    (*payload_answer(b""), "is empty"),
])
def test_fetch_refuses_an_answer_without_a_payload(answers, body, status, message):
    address, table = answers
    table["/payload"] = (body, status)
    with pytest.raises(loader.LoaderError, match=message):
        loader.fetch(f"{address}/payload")


@pytest.mark.parametrize("address", ["127.0.0.1:8000/payload", "ftp://host/payload",
                                     "http://host:port/payload"])
def test_fetch_refuses_an_address_that_is_not_http_or_https(address):
    with pytest.raises(loader.LoaderError, match="Not a valid http:// or https:// address"):
        loader.fetch(address)


def test_fetch_refuses_an_endpoint_that_does_not_answer():
    with socket.socket() as probe:  # en port som varken lyssnar eller är i bruk
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    with pytest.raises(loader.LoaderError, match="No endpoint answers at"):
        loader.fetch(f"http://127.0.0.1:{port}/payload")


def test_endpoint_file_is_next_to_the_script():
    assert loader.endpoint_file() == Path(loader.__file__).resolve().with_name("endpoint.txt")


def test_endpoint_file_is_next_to_the_program_when_it_is_built(tmp_path, monkeypatch):
    # PyInstaller sätter sys.frozen och pekar sys.executable på den byggda exe-filen.
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(tmp_path / "Kalkylator.exe"))
    assert loader.endpoint_file() == (tmp_path / "Kalkylator.exe").resolve().with_name("endpoint.txt")


def test_endpoint_address_is_the_argument():
    assert loader.endpoint_address("http://10.0.0.5:8000/payload", "default") == "http://10.0.0.5:8000/payload"


def test_endpoint_address_is_the_first_line_of_the_file_beside_the_program(tmp_path, monkeypatch):
    path = tmp_path / "endpoint.txt"
    monkeypatch.setattr(loader, "endpoint_file", lambda: path)
    # Anteckningars tecken i början av filen, radslut från Windows och en andra rad
    path.write_text("\ufeffhttp://10.0.0.5:8000/payload\r\n\nhttp://10.0.0.9:8000/payload\r\n",
                    encoding="utf-8")
    assert loader.endpoint_address(None, "default") == "http://10.0.0.5:8000/payload"


def test_endpoint_address_falls_back_to_the_endpoint_inside_the_program(tmp_path, monkeypatch):
    monkeypatch.setattr(loader, "endpoint_file", lambda: tmp_path / "endpoint.txt")  # ingen sådan fil
    assert loader.endpoint_address(None, "http://127.0.0.1:8000/payload") == "http://127.0.0.1:8000/payload"


def test_endpoint_address_with_an_empty_file(tmp_path, monkeypatch):
    path = tmp_path / "endpoint.txt"
    path.write_text("   \n", encoding="utf-8")
    monkeypatch.setattr(loader, "endpoint_file", lambda: path)
    with pytest.raises(loader.LoaderError, match="is empty"):
        loader.endpoint_address(None, "default")


def test_start_endpoint_serves_the_payload_on_a_free_port(built_in):
    server = loader.start_endpoint(b"\x90" * 8)
    assert loader.fetch(address_of(server)) == b"\x90" * 8


def test_start_endpoint_gives_up_when_the_address_is_taken(monkeypatch):
    with socket.socket() as taken:  # en annan som lyssnar på adressen
        taken.bind(("127.0.0.1", 0))
        taken.listen(1)
        monkeypatch.setattr(loader, "ENDPOINT", ("127.0.0.1", taken.getsockname()[1]))
        assert loader.start_endpoint(DEMO) is None


@pytest.mark.skipif(sys.platform == "win32", reason="loadern körs bara på Windows")
def test_run_refuses_other_systems_than_windows():
    with pytest.raises(loader.LoaderError, match="64-bit Windows only"):
        loader.run(RET_42)


@pytest.mark.skipif(sys.platform != "win32", reason="kräver Windows")
def test_run_executes_bytes_in_memory_on_windows():
    assert loader.run(RET_42) == 42


@pytest.mark.skipif(sys.platform == "win32", reason="skulle köra demolasten på Windows")
def test_main_serves_and_fetches_on_its_own_then_says_what_stops_it(built_in, capsys):
    assert loader.main([]) == 1
    out, err = capsys.readouterr()
    address = address_of(built_in[0])
    assert out.startswith("       N\n") and identity.banner() in out  # bannern först
    lines = [f"[ OK  ] Endpoint {address} serves 296 bytes", f"[INFO ] GET {address}",
             "[INFO ] 127.0.0.1 GET /payload 200 python-requests/",  # endpointens egen rad
             "[ OK  ] Payload from the endpoint: 296 bytes"]
    places = [out.index(line) for line in lines]  # alla där, i den ordningen
    assert places == sorted(places)
    assert "[FAIL ] The loader runs on 64-bit Windows only." in err


def test_main_serves_a_payload_of_ones_own(built_in, tmp_path, capsys):
    path = tmp_path / "egen.bin"
    path.write_bytes(RET_42)  # sex bytes som bara returnerar 42, så att testet är ofarligt på Windows
    code = loader.main(["--payload", str(path)])
    out, err = capsys.readouterr()
    address = address_of(built_in[0])
    assert f"[ OK  ] Endpoint {address} serves 6 bytes" in out
    assert f"[INFO ] GET {address}" in out and "[ OK  ] Payload from the endpoint: 6 bytes" in out
    if sys.platform == "win32":
        assert code == 0 and "[ OK  ] The payload thread has ended with code 42" in out
    else:
        assert code == 1 and "[FAIL ] The loader runs on 64-bit Windows only." in err


def test_main_asks_the_address_it_is_given(built_in, answers, capsys):
    address, table = answers
    table["/payload"] = payload_answer(RET_42)
    code = loader.main([f"{address}/payload"])
    out, err = capsys.readouterr()
    assert f"[INFO ] GET {address}/payload" in out
    assert "[ OK  ] Payload from the endpoint: 6 bytes" in out
    assert f"GET {address_of(built_in[0])}" not in out  # den inbyggda endpointen frågades inte
    if sys.platform == "win32":
        assert code == 0 and "[ OK  ] The payload thread has ended with code 42" in out
    else:
        assert code == 1 and "[FAIL ] The loader runs on 64-bit Windows only." in err


def test_main_refuses_a_payload_file_that_does_not_exist(capsys):
    assert loader.main(["--payload", "finns-inte.bin"]) == 1
    assert "[FAIL ] The payload file can not be read: finns-inte.bin" in capsys.readouterr().err


def test_the_script_runs_from_any_folder(tmp_path, answers):
    address, table = answers
    table["/payload"] = payload_answer(RET_42)  # sex bytes som bara returnerar 42, på alla system
    result = subprocess.run([sys.executable, str(ROOT / "loader.py"), f"{address}/payload"],
                            cwd=tmp_path, capture_output=True, text=True, timeout=60)
    assert identity.banner() in result.stdout and "\x1b" not in result.stdout
    assert f"[INFO ] GET {address}/payload" in result.stdout
    assert "[ OK  ] Payload from the endpoint: 6 bytes" in result.stdout
    if sys.platform == "win32":
        assert result.returncode == 0
        assert "[ OK  ] The payload thread has ended with code 42" in result.stdout
    else:
        assert result.returncode == 1
        assert "[FAIL ] The loader runs on 64-bit Windows only." in result.stderr


def test_version_has_no_banner_and_the_help_menu_has_it(capsys, monkeypatch):
    monkeypatch.delenv("COLUMNS", raising=False)
    result = subprocess.run([sys.executable, str(ROOT / "loader.py"), "--version"],
                            capture_output=True, text=True, timeout=60)
    assert (result.returncode, result.stdout) == (0, f"loader.py {identity.VERSION}\n")
    monkeypatch.setattr(sys, "argv", [str(ROOT / "loader.py"), "--help"])  # programnamnet i hjälpmenyn
    with pytest.raises(SystemExit) as stop:
        loader.main(["--help"])
    out = capsys.readouterr().out
    assert stop.value.code == 0 and "\x1b" not in out
    assert out.startswith("usage: loader.py") and identity.banner() in out
    assert "python loader.py http://10.0.0.5:8000/payload" in out and "endpoint.txt" in out
