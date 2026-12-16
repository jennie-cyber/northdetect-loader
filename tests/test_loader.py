"""Tester för loader.py: requests mot endpointen, JSON och base64, adressen, körningen."""

import base64
import json
import socket
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import build_loader  # noqa: E402
import endpoint_server  # noqa: E402
import loader  # noqa: E402

DEMO = build_loader.demo_payload_bytes()
RET_42 = b"\xb8\x2a\x00\x00\x00\xc3"  # mov eax, 42; ret: körbar kod som bara returnerar 42


@pytest.fixture
def answers():
    """En endpoint på 127.0.0.1 med en ledig port.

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
    """En last som endpointens JSON-svar."""
    return json.dumps({"payload": base64.b64encode(payload).decode("ascii")}).encode("utf-8"), 200


def test_fetch_returns_the_payload_of_the_reference_endpoint(capsys):
    server = endpoint_server.serve("127.0.0.1", 0, DEMO)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        address = f"http://127.0.0.1:{server.server_address[1]}/payload"
        assert loader.fetch(address) == DEMO
    finally:
        server.shutdown()
        server.server_close()
    assert f"GET /payload 200 python-requests/" in capsys.readouterr().out  # förfrågan kom från requests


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


def test_endpoint_address_is_the_argument():
    assert loader.endpoint_address("http://10.0.0.5:8000/payload") == "http://10.0.0.5:8000/payload"


def test_endpoint_address_is_the_first_line_of_the_file_beside_the_loader(tmp_path, monkeypatch):
    path = tmp_path / "endpoint.txt"
    monkeypatch.setattr(loader, "ENDPOINT_FILE", path)
    # Anteckningars tecken i början av filen, radslut från Windows och en andra rad
    path.write_text("\ufeffhttp://10.0.0.5:8000/payload\r\n\nhttp://10.0.0.9:8000/payload\r\n",
                    encoding="utf-8")
    assert loader.endpoint_address(None) == "http://10.0.0.5:8000/payload"


def test_endpoint_address_without_a_file(tmp_path, monkeypatch):
    monkeypatch.setattr(loader, "ENDPOINT_FILE", tmp_path / "endpoint.txt")
    with pytest.raises(loader.LoaderError, match="No address"):
        loader.endpoint_address(None)


def test_endpoint_address_with_an_empty_file(tmp_path, monkeypatch):
    path = tmp_path / "endpoint.txt"
    path.write_text("   \n", encoding="utf-8")
    monkeypatch.setattr(loader, "ENDPOINT_FILE", path)
    with pytest.raises(loader.LoaderError, match="is empty"):
        loader.endpoint_address(None)


@pytest.mark.skipif(sys.platform == "win32", reason="loadern körs bara på Windows")
def test_run_refuses_other_systems_than_windows():
    with pytest.raises(loader.LoaderError, match="64-bit Windows only"):
        loader.run(RET_42)


@pytest.mark.skipif(sys.platform != "win32", reason="kräver Windows")
def test_run_executes_bytes_in_memory_on_windows():
    assert loader.run(RET_42) == 42


@pytest.mark.skipif(sys.platform == "win32", reason="skulle köra demolasten på Windows")
def test_main_fetches_first_and_says_what_stops_it(answers, capsys):
    address, table = answers
    table["/payload"] = payload_answer(DEMO)
    assert loader.main([f"{address}/payload"]) == 1
    out, err = capsys.readouterr()
    assert f"[INFO ] GET {address}/payload" in out
    assert "[ OK  ] Payload from the endpoint: 296 bytes" in out
    assert "[FAIL ] The loader runs on 64-bit Windows only." in err


@pytest.mark.skipif(sys.platform != "win32", reason="kräver Windows")
def test_main_runs_what_the_endpoint_answers_on_windows(answers, capsys):
    address, table = answers
    table["/payload"] = payload_answer(RET_42)
    assert loader.main([f"{address}/payload"]) == 0
    assert "[ OK  ] The payload thread has ended with code 42" in capsys.readouterr().out
