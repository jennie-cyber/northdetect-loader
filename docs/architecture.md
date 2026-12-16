# Architecture

How NorthDetect Loader is built and what the program does when it runs. The project is **one loader, written in Python** (`loader.py`), with a reference endpoint and two small scripts for the release. Every statement below was read against the source on 2026-12-16. **The two exe files, `Kalkylator.exe` and `Endpoint.exe`, are not built yet**: what is said about them is expected from the code, and `run()`, the part that runs the payload, has never executed anywhere.

- [The two programs](#the-two-programs)
- [The files](#the-files)
- [The flow](#the-flow)
- [The address](#the-address)
- [The request and the answer](#the-request-and-the-answer)
- [The five memory steps](#the-five-memory-steps)
- [What the loader does not do](#what-the-loader-does-not-do)
- [Inside the two exe files](#inside-the-two-exe-files)
- [Trust boundaries](#trust-boundaries)

## The two programs

| Program | Made from | Role |
| --- | --- | --- |
| `Kalkylator.exe` | `loader.py` | The loader. Asks the endpoint once with `requests` and runs the bytes it answers in its own memory on 64-bit Windows |
| `Endpoint.exe` | `endpoint_server.py` | The reference endpoint. Answers a payload as JSON on `/payload` |

Both are built with PyInstaller on Windows by `build_exe.py`, so that the teacher needs no Python: he downloads the ZIP under **Code → Download ZIP**, opens `windows/`, double-clicks `Endpoint.exe` and then `Kalkylator.exe`, and Calculator opens. Both are console programs. The loader has no window of its own and no fallback.

## The files

| File | Lines | What it is |
| --- | --- | --- |
| `loader.py` | 170 | The loader. The whole program |
| `identity.py` | 139 | The visual identity in the terminal (the compass rose): the banner, the colours, the lines `[INFO ]`, `[ OK  ]`, `[FAIL ]`, and `VERSION` (`identity.py:16`) |
| `endpoint_server.py` | 108 | The reference endpoint: Python's standard library only, no third-party module |
| `build_exe.py` | 74 | Builds `Kalkylator.exe` and `Endpoint.exe` on Windows with PyInstaller |
| `make_release.py` | 58 | Writes `windows/SHA256SUMS` and the package `dist/northdetect-loader-0.2.0-win64.zip` |
| `endpoint.txt` | 1 | The address the loader asks when it runs from the source: `http://127.0.0.1:8000/payload`. The same bytes as `windows/endpoint.txt`; a test keeps them equal |
| `windows/endpoint.txt` | 1 | The same address, for the two exe files |
| `windows/Readme.txt` | | English text for the one who downloads the package |
| `windows/Kalkylator.exe`, `windows/Endpoint.exe`, `windows/SHA256SUMS` | | **Do not exist yet.** The owner builds the two programs on Windows and copies them into `windows/`; `make_release.py` writes the checksums |
| `tests/` | | 31 test functions, 41 tests: 24 of the loader, 4 of the endpoint, 4 of the banner and the colours, 6 of the package and of the address file, and 3 of the build script |
| `pytest.ini` | 4 | `testpaths = tests` |
| `.github/workflows/tests.yml` | 34 | `python -m pytest -q -rA` on `ubuntu-2025` and `windows-2025`; starts on a push to `main` and by hand. **Not run yet** |
| `handover/` | | Documents of the paused Toolkit integration. They describe the C builder of 2026-12-08 and are left as they are |

## The flow

```mermaid
sequenceDiagram
    participant U as The user
    participant L as Kalkylator.exe
    participant T as endpoint.txt
    participant E as Endpoint.exe
    participant W as kernel32.dll
    participant C as Calculator
    U->>L: starts the loader
    L->>U: the banner
    L->>T: reads the first line, when no address is given as the argument
    T-->>L: the address
    L->>E: one GET, with User-Agent python-requests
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
```

The steps, with their lines in `loader.py`:

1. `main()` (`loader.py:146`) reads the command line: one optional argument, the address; `--version`; `--help`. The banner is printed at every start (`loader.py:155`), except for `--version`. `--help` shows the banner as the first part of the help menu.
2. `endpoint_address()` (`loader.py:54`) settles the address: the argument, or the first line of `endpoint.txt` next to the program. See [The address](#the-address).
3. `[INFO ] GET <address>`, then `fetch()` (`loader.py:69`): **one** `requests.get(address, timeout=(5, 10))` (`loader.py:72`). Five seconds for the connection, ten for the answer.
4. The answer must have status 200 (the status check, `loader.py:83`). `answer.json()` (`loader.py:86`) reads the JSON. The field `payload` must be text. `base64.b64decode(field, validate=True)` (`loader.py:93`) gives the bytes. The bytes must not be empty.
5. `[ OK  ] Payload from the endpoint: <N> bytes`.
6. `run()` (`loader.py:101`) runs the bytes in the loader's own memory: [the five memory steps](#the-five-memory-steps).
7. `[ OK  ] The payload thread has ended with code <n>`. The program ends with exit code 0.
8. Every failure gives one line `[FAIL ] <reason>` on the error output and exit code 1. The program is never silent. There is no fallback: without an answer the loader ends.

Steps 1 to 5 are observed on Linux (2026-12-16): a run there ends with `[FAIL ] The loader runs on 64-bit Windows only.` after step 5. Step 6 has never run.

## The address

`endpoint_file()` (`loader.py:48`) finds `endpoint.txt` next to the program: next to `loader.py` when the loader runs from the source, and next to the exe file when the loader is built (PyInstaller sets `sys.frozen`, and `sys.executable` is the exe file). `endpoint_address()` (`loader.py:54`) reads the file when no address is given as the argument.

- The file is read as UTF-8, with or without the mark of Notepad at the start (`utf-8-sig`).
- Blanks around the text and further lines are ignored: the address is the first line.
- No file and no argument: `[FAIL ] No address: give it as the argument, or write it on one line in endpoint.txt next to the program`. An empty file: `[FAIL ] endpoint.txt is empty: write the address on one line`.
- In the package the file holds `http://127.0.0.1:8000/payload`: the endpoint on the same machine. The project holds the same file in its root, next to `loader.py`, so `python loader.py` without an argument works from the source.

So any endpoint can be used without a new build: the address is changed in `endpoint.txt`, or given as the argument. An endpoint on another machine is started there with `python3 endpoint_server.py --host <address>`, and `endpoint.txt` then holds `http://<address>:8000/payload`. Not tested: `https`, an endpoint on another machine, and a proxy (`requests` reads `HTTP_PROXY`, `HTTPS_PROXY` and `NO_PROXY` from the environment).

## The request and the answer

One `GET`, as the reference endpoint received it on 2026-12-16 (requests 2.34.2):

```
Host: 127.0.0.1:45965
User-Agent: python-requests/2.34.2
Accept-Encoding: gzip, deflate, br, zstd
Accept: */*
Connection: keep-alive
```

No body, no cookie, no name, nothing of the computer. The address is the only thing that is configured. The reference endpoint answers with status 200 and `Content-Type: application/json; charset=utf-8`:

```
{"payload": "<the 296 bytes of the demo payload in base64>"}
```

The loader checks the answer in this order: the status is 200, the answer is JSON, the field `payload` is text, the text is base64, and the bytes are not empty. Each failed check is one `[FAIL ]` line. All the lines are in the [troubleshooting table](user-guide.md#10-troubleshooting) of the user guide.

The reference endpoint (`endpoint_server.py`, Python's standard library only) listens on `127.0.0.1`, port `8000`, by default:

| Request | Answer |
| --- | --- |
| `GET /payload` | `{"payload": "<the payload in base64>"}`; by default the demo payload |
| `GET /` | `{"name": "NorthDetect Loader reference endpoint", "payload_url": "/payload", "bytes": 296, "sha256": "8aa47dcf..."}` |
| Any other path | Status 404 with `{"error": "not found"}` |

The loader asks only `/payload`. Every request is logged **before** the answer is sent, so that the line is there as soon as the answer is: `[INFO ] <address of the one who asks> GET <path> <status> <User-Agent>`. The start line is `[ OK  ] Endpoint http://127.0.0.1:8000/payload serves 296 bytes. Ctrl+C stops it.` The endpoint prints no banner.

The demo payload is 296 bytes, SHA-256 `8aa47dcf594680ceb9f7e68d8468065109f4b75388d884949a1568675a9b72b2`: Metasploit `windows/x64/exec` with `CMD=C:\Windows\System32\calc.exe`, with bytes 229 to 232 changed to `E0 1D 2A 0A` so that the payload ends only its own thread. It opens Calculator and does nothing else. `endpoint_server.py` holds it as 592 hex characters (`endpoint_server.py:32`): text, not the raw bytes.

## The five memory steps

`run()` (`loader.py:101`) works through `ctypes` and `kernel32.dll`, in the loader's own process. Before the first step it refuses everything but 64-bit Windows with `[FAIL ] The loader runs on 64-bit Windows only.` **None of the five steps has ever executed.** They are read from the code.

| Step | Call | Constants | What it does |
| --- | --- | --- | --- |
| 1. Allocate | `VirtualAlloc(...)` (`loader.py:126`) | `MEM_COMMIT` `0x1000` and `MEM_RESERVE` `0x2000`, `PAGE_READWRITE` `0x04` | Reserves and commits private memory in the process, readable and writable |
| 2. Copy | `ctypes.memmove(...)` (`loader.py:130`) | | Copies the bytes into the memory |
| 3. Protect | `VirtualProtect(...)` (`loader.py:132`) | `PAGE_EXECUTE_READ` `0x20` | Changes the protection to readable and executable. The memory is never writable and executable at the same time |
| 4. Run | `CreateThread(...)` (`loader.py:134`) | | Starts a thread at the start of the memory. The payload runs there |
| 5. Release | `VirtualFree(...)` (`loader.py:141`) | `MEM_RELEASE` `0x8000` | Releases the memory. It stands in a `finally`, so it runs when the thread has ended, also after a failure. Then `CloseHandle` |

Between steps 4 and 5 the main thread waits for the payload thread with `WaitForSingleObject(...)` (`loader.py:137`) and `INFINITE` (`loader.py:41`) `0xFFFFFFFF`: without a time limit. Then `GetExitCodeThread` reads the exit code of the thread. `run()` returns it.

The timeouts belong to the request, not to the memory: `TIMEOUT` (`loader.py:36`) is `(5, 10)`.

### Why argtypes and restype are set

`argtypes` and `restype` are set for every function of `kernel32.dll` that the loader calls. They tell `ctypes` the width of each argument and of each answer. Without them `ctypes` takes a 32-bit answer from `VirtualAlloc`, and an address above 4 GiB becomes wrong.

### The exit code of the thread

`GetExitCodeThread` gives the exit code of the payload thread, and `run()` returns it. The loader prints it, `[ OK  ] The payload thread has ended with code <n>`, and ends itself with exit code 0. The exit code of the thread is whatever the shellcode leaves; `0` is not promised. With the demo payload, which ends its own thread, `0` is expected: not observed.

Because `WaitForSingleObject` has no time limit, a payload that never ends its thread keeps the loader waiting, and a payload that ends the process ends the loader at once.

## What the loader does not do

- It **writes no file**. It reads one file, `endpoint.txt`, and prints lines; nothing else leaves the process for the disk.
- It **changes no registry**.
- It **starts no program of its own**: `loader.py` has no `subprocess` and no `startfile`, and the text `calc.exe` is not in it (0 matches). Calculator comes from the shellcode.
- It **installs nothing** that survives a restart: no persistence.
- It **holds no shellcode**. The bytes come from the endpoint at every start.
- It **has no fallback**: without an answer it writes one line with the reason and ends.
- It **sends nothing of the computer**: one `GET`, no body, no cookie, no name. It does not report back.

What is risky about the loader is in [SECURITY.md](../SECURITY.md): the answer of the endpoint is run without any check.

## Inside the two exe files

PyInstaller puts into each program the Python runtime, `requests` where the script uses it, and the script itself with `identity.py`: `Kalkylator.exe` is `loader.py` with Python and `requests` in the file, `Endpoint.exe` is `endpoint_server.py` with Python. That is why the teacher needs no Python. Each is built with `--onefile`. In the built loader PyInstaller sets `sys.frozen`, and `sys.executable` is the exe file: that is how `endpoint_file()` finds `endpoint.txt` next to the program.

- `Kalkylator.exe` holds no shellcode bytes. The names of the Windows functions the script uses are text in the built program: expected, not observed.
- `Endpoint.exe` holds the demo payload as hex text, as `endpoint_server.py` does (`endpoint_server.py:32`), not as the raw bytes.
- Both are console programs: a window with the lines opens.
- Both are unsigned.

**The two exe files are not built yet.** PyInstaller has not run. Their size, their start time and their behaviour are unknown. They are expected to need Windows 10 or later, because Python 3.14 needs it: expected, not tested. In the built loader, `--version` is expected to say `Kalkylator.exe 0.2.0`.

## Trust boundaries

| Boundary | What crosses it | Who controls it | What protects the computer |
| --- | --- | --- | --- |
| `endpoint.txt` next to the program, or the address argument | The address the loader asks | Whoever can write in the program's folder, or gives the argument | Nothing: an address that does not start with `http://` or `https://` is refused |
| The answer of the endpoint | The bytes that run | Whoever runs the endpoint | Nothing: status, JSON, text, base64 and not empty are checked; what the bytes do is never checked |
| The way to the endpoint | The request and the answer | Whoever can change the traffic | `http://` gives no protection. `https://` with a certificate the computer trusts is the only protection; one the computer does not trust ends the loader |
| Proxy settings of the environment | The route of the request | Whoever sets `HTTP_PROXY`, `HTTPS_PROXY` and `NO_PROXY` | `requests` reads them. Not tested with a proxy |
| `--payload <file>` of the reference endpoint | The payload the endpoint serves | The one who starts the endpoint | Nothing: the bytes of the file are served unchanged. For the isolated lab only |
| The build machine | Python, `requests`, PyInstaller | Whoever supplies them | The two programs are unsigned. Nothing checks what is packed into them |
