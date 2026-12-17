# Architecture

How NorthDetect Loader is built and what the program does when it runs. The project is **one program, written in Python** (`loader.py`): the loader, with the endpoint and the demo payload inside. Every statement below was read against the source on 2026-12-17. **`Kalkylator.exe` is not built yet**: what is said about it is expected from the code, and `run()`, the part that runs the payload, has never executed anywhere.

- [The program](#the-program)
- [The files](#the-files)
- [The flow](#the-flow)
- [The endpoint inside the loader](#the-endpoint-inside-the-loader)
- [The address](#the-address)
- [The request and the answer](#the-request-and-the-answer)
- [The five memory steps](#the-five-memory-steps)
- [What the loader does not do](#what-the-loader-does-not-do)
- [Inside the exe file](#inside-the-exe-file)
- [Trust boundaries](#trust-boundaries)

## The program

`Kalkylator.exe` is made from `loader.py` by `build_exe.py`, with PyInstaller on Windows, so that the teacher needs no Python. It is a console program: one window. The teacher double-clicks it, and the same program serves the demo payload on its own endpoint, fetches it from there with `requests`, and runs it. No second exe file, no second window. The loader has no window of its own and no fallback.

## The files

| File | Lines | What it is |
| --- | --- | --- |
| `loader.py` | 257 | The loader, with the endpoint and the demo payload inside. The whole program |
| `identity.py` | 139 | The visual identity in the terminal (the compass rose): the banner, the colours, the lines `[INFO ]`, `[ OK  ]`, `[FAIL ]`, and `VERSION` (`identity.py:16`) |
| `build_exe.py` | 73 | Builds `Kalkylator.exe` on Windows with PyInstaller |
| `make_release.py` | 58 | Writes `windows/SHA256SUMS` and the package `dist/northdetect-loader-0.2.0-win64.zip` |
| `windows/Readme.txt` | | English text for the one who downloads the package |
| `windows/Kalkylator.exe`, `windows/SHA256SUMS` | | **Do not exist yet.** The owner builds the program on Windows and copies it into `windows/`; `make_release.py` writes the checksum |
| `tests/test_loader.py` | | 22 test functions; 31 tests |
| `tests/test_identity.py` | | 4 tests of the banner and the colours |
| `tests/test_make_release.py` | | 4 tests of the package |
| `tests/test_build_exe.py` | | 3 tests of the build script |
| `pytest.ini` | 4 | `testpaths = tests` |
| `.github/workflows/tests.yml` | 34 | `python -m pytest -q -rA` on `ubuntu-2025` and `windows-2025`; starts on a push to `main` and by hand. **Not run yet** |
| `handover/` | | Documents of the paused Toolkit integration. They describe the C builder of 2026-12-08 and are left as they are |

The suite holds 33 test functions and collects 42 tests.

## The flow

```mermaid
sequenceDiagram
    participant U as The user
    participant L as Kalkylator.exe
    participant T as endpoint.txt
    participant E as The endpoint inside the program
    participant W as kernel32.dll
    participant C as Calculator
    U->>L: starts the program
    L->>U: the banner
    L->>E: start_endpoint, a thread that listens on 127.0.0.1 port 8000
    L->>U: Endpoint http://127.0.0.1:8000/payload serves N bytes
    L->>T: reads the first line, when no address is given as the argument
    T-->>L: the address, or nothing: then the endpoint inside the program
    L->>E: one GET, with User-Agent python-requests
    E->>U: 127.0.0.1 GET /payload 200 python-requests
    E-->>L: status 200 and JSON with the payload in base64
    L->>L: base64 to bytes
    L->>W: VirtualAlloc, readable and writable
    L->>L: memmove copies the bytes
    L->>W: VirtualProtect, readable and executable
    L->>W: CreateThread at the start of the memory
    L->>C: the shellcode starts Calculator (expected, not observed)
    L->>W: WaitForSingleObject, no time limit
    L->>W: GetExitCodeThread
    L->>W: VirtualFree and CloseHandle
    L->>U: the last line, exit code 0
    Note over L,E: The endpoint ends with the program
```

The steps, with their lines in `loader.py`:

1. `main()` (`loader.py:221`) reads the command line: one optional argument, the address; `--payload <file>`; `--version`; `--help`.
2. The banner is printed at every start (`loader.py:235`), except for `--version`. `--help` shows the banner as the first part of the help menu.
3. `endpoint_payload()` (`loader.py:112`): the demo payload, or the content of the file of `--payload`.
4. `start_endpoint(served)` (`loader.py:238`) starts the endpoint inside the program in a background thread on `127.0.0.1`, port `8000` (`ENDPOINT`, `loader.py:48`), and the line `[ OK  ] Endpoint http://127.0.0.1:8000/payload serves <N> bytes` (`loader.py:241`) is written. Is the address already taken by another program, the endpoint does not start, nothing is written about it, and the loader goes on (observed in a test).
5. `endpoint_address()` (`loader.py:130`) settles the address: the argument; without it the first line of `endpoint.txt` next to the program, if that file exists; without both, the endpoint inside the program. See [The address](#the-address).
6. `[INFO ] GET <address>` (`loader.py:245`), then `fetch()` (`loader.py:144`): **one** `requests.get(address, timeout=(5, 10))` (`loader.py:147`). Five seconds for the connection, ten for the answer. The request goes over HTTP to the endpoint, also when that is the one inside the program.
7. The endpoint logs the request **before** it answers (`loader.py:89`): `[INFO ] 127.0.0.1 GET /payload 200 python-requests/<version>`.
8. The answer must have status 200 (the status check, `loader.py:158`). `answer.json()` (`loader.py:161`) reads the JSON. The field `payload` must be text. `base64.b64decode(field, validate=True)` (`loader.py:168`) gives the bytes, which must not be empty.
9. `[ OK  ] Payload from the endpoint: <N> bytes`.
10. `run()` (`loader.py:176`) runs the bytes in the loader's own memory: [the five memory steps](#the-five-memory-steps).
11. `[ OK  ] The payload thread has ended with code <n>`. The program ends with exit code 0, and the endpoint inside it ends with the program.

Steps 1 to 9 are observed on Linux (2026-12-17): a run there ends with `[FAIL ] The loader runs on 64-bit Windows only.` after step 9. Step 10 has never run.

## The endpoint inside the loader

- It is Python's standard library (`http.server`). `make_handler()` (`loader.py:77`) builds the handler; `start_endpoint()` (`loader.py:102`) creates `ThreadingHTTPServer(ENDPOINT, ...)` (`loader.py:105`) and starts it in a background thread of the loader.
- **Its lifetime is that of the program.** It lives as long as the program and ends with it (step 11). Running the loader twice in a row works: the endpoint starts again (observed on Linux).
- It listens on `127.0.0.1`, port `8000`. Every request is logged **before** the answer is sent, so that the line is there as soon as the answer is: `[INFO ] <address of the one who asks> GET <path> <status> <User-Agent>`. The loader's own request is therefore the third line of the window.
- **When the address is taken.** If another program already listens on `127.0.0.1:8000`, the endpoint does not start, nothing is written about it, and the loader goes on. It asks the address it has. Without an argument that is `http://127.0.0.1:8000/payload`, where the other program listens: whatever answers there decides what runs. The refusal is observed in a test; a fetch from another program there is not tested.
- **`--payload <file>`** makes the endpoint serve that file instead of the demo payload (`endpoint_payload()`, `loader.py:112`). For the isolated lab only. While the loader runs, any program on the machine can fetch what the endpoint serves.

| Request | Answer |
| --- | --- |
| `GET /payload` | `{"payload": "<the payload in base64>"}`; by default the demo payload |
| `GET /` | `{"name": "NorthDetect Loader reference endpoint", "payload_url": "/payload", "bytes": 296, "sha256": "8aa47dcf..."}` |
| Any other path | Status 404 with `{"error": "not found"}` |

The loader asks only `/payload`.

The demo payload is 296 bytes, SHA-256 `8aa47dcf594680ceb9f7e68d8468065109f4b75388d884949a1568675a9b72b2`: Metasploit `windows/x64/exec` with `CMD=C:\Windows\System32\calc.exe`, with bytes 229 to 232 changed to `E0 1D 2A 0A` so that the payload ends only its own thread. It opens Calculator and does nothing else. `loader.py` holds it as 592 hex characters (`loader.py:55`): text, not the raw bytes.

## The address

`endpoint_file()` (`loader.py:124`) finds `endpoint.txt` next to the program: next to `loader.py` when the loader runs from the source, and next to the exe file when the loader is built (PyInstaller sets `sys.frozen`, and `sys.executable` is the exe file). `endpoint_address()` (`loader.py:130`) takes the address in this order:

1. The argument.
2. The first line of `endpoint.txt` next to the program, if that file exists. The file is read as UTF-8, with or without the mark of Notepad at the start.
3. Otherwise the endpoint inside the program: `http://127.0.0.1:8000/payload`.

**The project ships no `endpoint.txt`.** The file is optional: whoever wants another endpoint creates it next to the program and writes the address on the first line. A file that exists and is empty is an error: `[FAIL ] endpoint.txt is empty: write the address on one line`.

So any endpoint can be used without a new build. The endpoint inside the program starts even when another address is given. Not tested: `https`, an endpoint on another machine, and a proxy (`requests` reads `HTTP_PROXY`, `HTTPS_PROXY` and `NO_PROXY` from the environment).

## The request and the answer

One `GET`, as the endpoint received it on 2026-12-16 (requests 2.34.2):

```
Host: 127.0.0.1:45965
User-Agent: python-requests/2.34.2
Accept-Encoding: gzip, deflate, br, zstd
Accept: */*
Connection: keep-alive
```

No body, no cookie, no name, nothing of the computer. The address is the only thing that is configured. The endpoint answers with status 200 and `Content-Type: application/json; charset=utf-8`:

```
{"payload": "<the 296 bytes of the demo payload in base64>"}
```

The loader checks the answer in this order: the status is 200, the answer is JSON, the field `payload` is text, the text is base64, and the bytes are not empty. Each failed check is one `[FAIL ]` line. All the lines are in the [troubleshooting table](user-guide.md#10-troubleshooting) of the user guide.

## The five memory steps

`run()` (`loader.py:176`) works through `ctypes` and `kernel32.dll`, in the loader's own process. Before the first step it refuses everything but 64-bit Windows with `[FAIL ] The loader runs on 64-bit Windows only.` **None of the five steps has ever executed.** They are read from the code.

| Step | Call | Constants | What it does |
| --- | --- | --- | --- |
| 1. Allocate | `VirtualAlloc(...)` (`loader.py:201`) | `MEM_COMMIT` `0x1000` and `MEM_RESERVE` `0x2000`, `PAGE_READWRITE` `0x04` | Reserves and commits private memory in the process, readable and writable |
| 2. Copy | `ctypes.memmove(...)` (`loader.py:205`) | | Copies the bytes into the memory |
| 3. Protect | `VirtualProtect(...)` (`loader.py:207`) | `PAGE_EXECUTE_READ` `0x20` | Changes the protection to readable and executable. The memory is never writable and executable at the same time |
| 4. Run | `CreateThread(...)` (`loader.py:209`) | | Starts a thread at the start of the memory. The payload runs there |
| 5. Release | `VirtualFree(...)` (`loader.py:216`) | `MEM_RELEASE` `0x8000` | Releases the memory. It stands in a `finally`, so it runs when the thread has ended, also after a failure. Then `CloseHandle` |

Between steps 4 and 5 the main thread waits for the payload thread with `WaitForSingleObject(...)` (`loader.py:212`) and `INFINITE` (`loader.py:68`) `0xFFFFFFFF`: without a time limit. Then `GetExitCodeThread` reads the exit code of the thread. `run()` returns it.

The timeouts belong to the request, not to the memory: `TIMEOUT` (`loader.py:44`) is `(5, 10)`.

### Why argtypes and restype are set

`argtypes` and `restype` are set for every function of `kernel32.dll` that the loader calls. They tell `ctypes` the width of each argument and of each answer. Without them `ctypes` takes a 32-bit answer from `VirtualAlloc`, and an address above 4 GiB becomes wrong.

### The exit code of the thread

`GetExitCodeThread` gives the exit code of the payload thread, and `run()` returns it. The loader prints it, `[ OK  ] The payload thread has ended with code <n>`, and ends itself with exit code 0. The exit code of the thread is whatever the shellcode leaves; `0` is not promised. With the demo payload, which ends its own thread, `0` is expected: not observed.

Because `WaitForSingleObject` has no time limit, a payload that never ends its thread keeps the loader waiting, and a payload that ends the process ends the loader at once.

## What the loader does not do

- It **writes no file**. It reads `endpoint.txt` if that file exists, and the file of `--payload` if one is given; it prints lines. Nothing else leaves the process for the disk.
- It **changes no registry**.
- It **starts no program of its own**: `loader.py` has no `subprocess` and no `startfile`. The text `calc.exe` occurs once, in the comment above `DEMO_PAYLOAD`; no code starts a program. Calculator comes from the shellcode.
- It **installs nothing** that survives a restart: no persistence. The endpoint listens only while the program runs.
- It **holds no shellcode bytes as bytes**. The demo payload is hex text (`loader.py:55`); the bytes that run come from the answer of the endpoint, decoded at run time.
- It **has no fallback**: without an answer it writes one line with the reason and ends.
- It **sends nothing of the computer**: one `GET`, no body, no cookie, no name. It does not report back.

What is risky about the loader is in [SECURITY.md](../SECURITY.md): the answer of the endpoint is run without any check, and whoever listens on `127.0.0.1:8000` first decides what runs when no address is given.

## Inside the exe file

PyInstaller puts into `Kalkylator.exe` the Python runtime, `requests`, `loader.py` and `identity.py`. That is why the teacher needs no Python. It is built with `--onefile`. In the built program PyInstaller sets `sys.frozen`, and `sys.executable` is the exe file: that is how `endpoint_file()` finds `endpoint.txt` next to the program.

- The demo payload is in the program as hex text, as in the source (`loader.py:55`), not as the raw bytes.
- The names of the Windows functions the script uses are text in the built program: expected, not observed.
- It is a console program: one window with the lines.
- It is unsigned.

**The program is not built yet.** PyInstaller has not run. Its size, its start time and its behaviour are unknown. It is expected to need Windows 10 or later, because Python 3.14 needs it: expected, not tested. In the built program, `--version` is expected to say `Kalkylator.exe 0.2.0`.

## Trust boundaries

| Boundary | What crosses it | Who controls it | What protects the computer |
| --- | --- | --- | --- |
| The address argument and `endpoint.txt` (optional) | The address the loader asks | The user; whoever can write in the program's folder | Nothing: an address that does not start with `http://` or `https://` is refused |
| `127.0.0.1:8000`, when no address is given | The bytes that run | Whoever listens there first: normally the endpoint of the loader itself. Has another program taken the address, that program decides | Nothing: whatever answers there is run, and the loader writes no line when its endpoint could not start |
| The answer of the endpoint | The bytes that run | Whoever runs the endpoint that is asked | Nothing: status, JSON, text, base64 and not empty are checked; what the bytes do is never checked |
| Requests to the endpoint inside the program | The payload it serves | Whoever runs a program on the same machine | Nothing: `127.0.0.1:8000` answers anyone who asks there, while the loader runs |
| The way to the endpoint | The request and the answer | Whoever can change the traffic | `http://` gives no protection. `https://` with a certificate the computer trusts is the only protection; one the computer does not trust ends the loader |
| Proxy settings of the environment | The route of the request | Whoever sets `HTTP_PROXY`, `HTTPS_PROXY` and `NO_PROXY` | `requests` reads them. Not tested with a proxy |
| `--payload <file>` | The payload the endpoint serves | The one who starts the loader | Nothing: the bytes of the file are served unchanged. For the isolated lab only |
| The build machine | Python, `requests`, PyInstaller | Whoever supplies them | The program is unsigned and not built yet. Nothing checks what is packed into it |
