#!/usr/bin/env python3
"""NorthDetect Loader – referensendpoint: serverar en last som JSON.

Utbildningsverktyg för isolerad labbmiljö. loader.py hämtar lasten här med requests
från http://<den här maskinens adress>:<port>/payload. Ett program byggt med
build_loader.py --endpoint på samma adress hämtar den också här när det startar:
    GET /         {"name": ..., "payload_url": "/payload", "bytes": 296, "sha256": ...}
    GET /payload  {"payload": "<lasten i base64>"}

    python3 endpoint_server.py                              # 127.0.0.1:8000, demolasten
    python3 endpoint_server.py --host 10.0.0.5 --port 8080 --payload egen.bin
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

import build_loader

DEFAULT = urlsplit(build_loader.ENDPOINT_URL)  # standardadressen som programmen i paketet frågar

SERVER_TEXT = {
    "en": {"host": "address to listen on (default: 127.0.0.1; the lab network's address of this "
                    "machine for a virtual machine on another host)",
           "port": "port to listen on (default: 8000)",
           "payload": "raw shellcode in a .bin file to serve. Without it the demo payload is served",
           "lang": build_loader.TEXT["en"]["lang"],
           "serving": "Endpoint", "stops": "serves", "stop": "Ctrl+C stops it.",
           "missing": "The payload file does not exist:"},
    "sv": {"host": "adress att lyssna på (standard: 127.0.0.1; den här maskinens adress i "
                    "labbnätverket för en virtuell maskin på en annan värd)",
           "port": "port att lyssna på (standard: 8000)",
           "payload": "rå shellcode i en .bin-fil att servera. Utan denna serveras demolasten",
           "lang": build_loader.TEXT["sv"]["lang"],
           "serving": "Endpointen", "stops": "serverar", "stop": "Ctrl+C avslutar den.",
           "missing": "Lastfilen finns inte:"},
}


def make_handler(payload: bytes) -> type[BaseHTTPRequestHandler]:
    """En förfrågningshanterare som svarar med lasten som JSON på /payload."""
    document = json.dumps({"payload": base64.b64encode(payload).decode("ascii")}).encode("utf-8")
    start = json.dumps({"name": "NorthDetect Loader reference endpoint", "payload_url": "/payload",
                        "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()}).encode("utf-8")

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            body, status = {"/": (start, 200), "/payload": (document, 200)}.get(
                self.path, (b'{"error": "not found"}', 404))
            build_loader.report("info", f"{self.client_address[0]} GET {self.path} {status} "
                                        f"{self.headers.get('User-Agent', '-')}")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *arguments):  # varje förfrågan skrivs ovan med [INFO ]
            pass

    return Handler


def serve(host: str, port: int, payload: bytes) -> ThreadingHTTPServer:
    """En endpoint på host:port som inte är startad. Anroparen kör serve_forever()."""
    return ThreadingHTTPServer((host, port), make_handler(payload))


def main(argv: list[str] | None = None) -> int:
    arguments = list(sys.argv[1:]) if argv is None else argv
    language = build_loader.language_of(arguments)
    texts = SERVER_TEXT[language]
    sys.stdout.reconfigure(line_buffering=True)  # varje förfrågan syns direkt också i en fil
    parser = argparse.ArgumentParser(prog=Path(__file__).name, description=__doc__.splitlines()[0],
                                     formatter_class=build_loader.MenuFormatter)
    parser.add_argument("--host", default=DEFAULT.hostname, help=texts["host"])
    parser.add_argument("--port", type=int, default=DEFAULT.port, help=texts["port"])
    parser.add_argument("--payload", help=texts["payload"])
    parser.add_argument("--lang", choices=list(build_loader.TEXT), default="en", help=texts["lang"])
    args = parser.parse_args(arguments)

    if args.payload:
        path = Path(args.payload)
        if not path.is_file():
            build_loader.report("fail", f"{texts['missing']} {path}", language)
            return 2
        payload = path.read_bytes()
    else:
        payload = build_loader.demo_payload_bytes()
    server = serve(args.host, args.port, payload)
    build_loader.report("ok", f"{texts['serving']} http://{args.host}:{args.port}/payload "
                              f"{texts['stops']} {len(payload)} bytes. {texts['stop']}", language)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
