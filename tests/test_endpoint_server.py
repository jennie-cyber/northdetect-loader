"""Tester för endpoint_server.py: referensendpointen och dess kommandorad."""

import base64
import hashlib
import json
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import endpoint_server  # noqa: E402


def test_demo_payload_is_the_approved_demo_payload():
    assert len(endpoint_server.DEMO_PAYLOAD) == 296
    assert hashlib.sha256(endpoint_server.DEMO_PAYLOAD).hexdigest() == (
        "8aa47dcf594680ceb9f7e68d8468065109f4b75388d884949a1568675a9b72b2")


@pytest.fixture
def endpoint():
    """Referensendpointen på 127.0.0.1 med en ledig port: demolasten som JSON."""
    server = endpoint_server.serve("127.0.0.1", 0, endpoint_server.DEMO_PAYLOAD)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
    server.server_close()


def test_reference_endpoint_answers_with_json(endpoint, capsys):
    with urllib.request.urlopen(f"{endpoint}/payload", timeout=10) as answer:
        body = answer.read()
        assert answer.status == 200
        assert answer.headers["Content-Type"].startswith("application/json")
    assert list(json.loads(body)) == ["payload"]
    assert base64.b64decode(json.loads(body)["payload"]) == endpoint_server.DEMO_PAYLOAD
    with urllib.request.urlopen(f"{endpoint}/", timeout=10) as answer:
        start = json.loads(answer.read())
    assert start["bytes"] == 296
    assert start["sha256"] == hashlib.sha256(endpoint_server.DEMO_PAYLOAD).hexdigest()
    with pytest.raises(urllib.error.HTTPError) as error:
        urllib.request.urlopen(f"{endpoint}/finns-inte", timeout=10)
    assert error.value.code == 404
    log = capsys.readouterr().out
    assert log.count("GET ") == 3  # varje förfrågan loggas
    assert "127.0.0.1 GET /payload 200 Python-urllib/" in log  # med den som frågade


def test_main_refuses_a_payload_file_that_does_not_exist(capsys):
    assert endpoint_server.main(["--payload", "finns-inte.bin"]) == 2
    assert "[FAIL ] The payload file does not exist: finns-inte.bin" in capsys.readouterr().err


def test_main_serves_a_payload_of_ones_own(tmp_path, monkeypatch, capsys):
    path = tmp_path / "egen.bin"
    path.write_bytes(b"\x90" * 8)
    held = {}
    real_serve = endpoint_server.serve

    def serve(host, port, payload):
        held["server"] = real_serve(host, port, payload)  # så att testet kan stanna servern
        return held["server"]

    monkeypatch.setattr(endpoint_server, "serve", serve)
    thread = threading.Thread(target=endpoint_server.main,
                              args=(["--port", "0", "--payload", str(path)],), daemon=True)
    thread.start()
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline and "server" not in held:
        time.sleep(0.02)
    server = held.get("server")
    assert server is not None, "servern startade inte"
    address = f"http://127.0.0.1:{server.server_address[1]}"
    with urllib.request.urlopen(f"{address}/payload", timeout=10) as answer:
        document = json.loads(answer.read())
    assert base64.b64decode(document["payload"]) == b"\x90" * 8
    server.shutdown()
    thread.join(10)
    assert not thread.is_alive()
    assert "[ OK  ] Endpoint http://127.0.0.1:0/payload serves 8 bytes." in capsys.readouterr().out
