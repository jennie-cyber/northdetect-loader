# NorthDetect Loader

**Windows Execution & Security Detection Research Tool**
Version 0.2.0 · NorthDetect Development

Language: **English** | [Svenska](README.sv.md)

```text
       N
       |
   \   |   /       N  O  R  T  H  D  E  T  E  C  T
    \  |  /
     \ | /         #      ###   ###  ####  ##### ####
   ---\|/---       #     #   # #   # #   # #     #   #
       o           #     #   # ##### #   # ####  ####
   ---/|\---       #     #   # #   # #   # #     #  #
     / | \         #####  ###  #   # ####  ##### #   #
    /  |  \
   /   |   \       Windows loader - isolated lab only
       |
       S           v0.2.0 | (c) 2026 Jennie Söderlund Lärkfors
```

> [!WARNING]
> **Isolated lab environment only.** NorthDetect Loader runs shellcode in its own memory. That is the technique a trojan uses. Run it only on systems you own, or on systems where you have written permission. Deceiving someone into running a payload is unauthorized access to a computer, whatever the intention.
>
> The demo payload is harmless: it only opens Calculator. **Whoever answers at the address in `endpoint.txt` decides what runs.** The loader has no fallback and does not check what the endpoint answers. This tool does not try to evade antivirus, and it is not built to.

## Contents

- [Project Overview](#project-overview)
- [How the Loader Demonstration Works](#how-the-loader-demonstration-works)
- [Command-Line Interface](#command-line-interface)
- [Verified Benign Usage Examples](#verified-benign-usage-examples)
- [Testing](#testing)
- [Security Considerations](#security-considerations)
- [Limitations](#limitations)
- [Documentation](#documentation)

## Project Overview

NorthDetect Loader is a loader for education, security research and lab testing with written permission. It is **one Python program, `loader.py`**, with no window of its own. It fetches shellcode from a REST endpoint of any address with the library `requests`: the endpoint answers with JSON, and the loader runs the bytes in its own memory on 64-bit Windows. The demo payload opens Calculator and nothing else.

The loader starts no program of its own. `loader.py` has no `subprocess`, no `startfile`, and the text `calc.exe` is not in it. Calculator comes from the shellcode.

The owner decided this shape on 2026-12-16. The C builder and its window programs were removed from the repository; they remain in the git history (commit `830290c` and earlier). **Nothing is published yet**: the owner tests in the Windows VM first, then approves the push.

### Components and files

| File | What it is |
| --- | --- |
| `loader.py` | The loader. The whole program: the command line, the fetch with `requests`, and the memory steps |
| `identity.py` | The look of the terminal: the banner, the colours, the lines `[INFO ]`, `[ OK  ]`, `[FAIL ]`, and `VERSION` |
| `endpoint_server.py` | The reference endpoint. Python's standard library only |
| `build_exe.py` | Builds `Kalkylator.exe` and `Endpoint.exe` on Windows with PyInstaller |
| `make_release.py` | Writes `windows/SHA256SUMS` and the package `dist/northdetect-loader-0.2.0-win64.zip` |
| `windows/` | `endpoint.txt` and `Readme.txt`. **`Kalkylator.exe` and `Endpoint.exe` do not exist yet** |
| `endpoint.txt` (root) | The same address, for `python loader.py` without an argument from the source |
| `tests/` | 31 test functions; the suite collects 41 tests |
| `.github/workflows/tests.yml` | Runs the tests on `ubuntu-2025` and `windows-2025`. Not run yet |

### Why it was built

The project is a school assignment in a cybersecurity programme with a red team course. The assignment, as the owner relayed it (Swedish, verbatim):

> vi ska bygga en loader i utbildningssyfte som vi ska lägga ut på github så läraren kan testa den. ett exempel är då att ett program kan se ut som exempelvis en excelfil, när man klickar på den är det också det, så inget ser konstigt ut, men egentligen är det en loader, så när nån klickat på den kan man komma in och se saker från personens dator. detta är i utbildnignsyfte för redteam kursen vi kommer ha

In English: we shall build a loader for educational purposes and publish it on GitHub so that the teacher can test it. One example is a program that can look like, for example, an Excel file: when you click it, it is also that, so nothing looks strange, but really it is a loader, so when someone has clicked it you can get in and look at things from that person's computer. This is for educational purposes for the red team course we will have.

These are the owner's accounts of the teacher's words, not the teacher's original text. The part about entering a person's computer is **not** implemented: the loader fetches shellcode and runs it, nothing more.

### What it teaches

| Knowledge area | Where it appears in the project |
| --- | --- |
| Loaders and payloads | `run()` takes memory, copies the bytes in, and starts a thread there |
| HTTP with `requests` | One `GET` with timeouts, a status check, JSON and base64 in `fetch()` |
| Windows memory management | `VirtualAlloc`, `VirtualProtect`, `VirtualFree`: allocate, change the protection, release |
| Threads | `CreateThread` runs the payload; `WaitForSingleObject` waits for it |
| `ctypes` and the Windows API | `argtypes` and `restype` for every function of `kernel32.dll` |
| Python's `argparse` | The address as an optional argument, `--version`, `--help` |
| Testing | 31 test functions; the tests with bytes that run in memory use six harmless bytes |
| Detection | Defender's reaction to the C programs of the earlier versions |

### The assignment of 2026-12-15 and how the loader meets it

The addition to the assignment, as the owner relayed it (Swedish, verbatim):

> inlämnings uppgift ett är requests lib för att interaktera med en endpunkt tidigare var det en exakt port och ip nu kan den ju göras med arbiträrt så länge du kan få ut json från den. Loadern ska köra shellcode som är en calc inte starta calc.exe för det finns shellcode för det som klr ett program bara för att förtydliga

In English: the first assignment is the `requests` library for interacting with an endpoint. Earlier the endpoint was an exact port and IP; now it can be any endpoint, as long as JSON can be got from it. The loader shall run shellcode that is a calc, not start `calc.exe`.

| Requirement | How the loader meets it | Status |
| --- | --- | --- |
| The `requests` library | `fetch()` makes one `requests.get(address, timeout=(5, 10))` at `loader.py:72` | Observed on Linux |
| Any address, as long as JSON comes from it | The address is the argument, or the first line of `endpoint.txt` next to the program; the answer must be JSON with the field `payload` in base64 | Observed on Linux: the reference endpoint and eight answers without a payload |
| Shellcode that is a calculator, not a program the loader starts | `run()` runs the bytes in memory: `VirtualAlloc` at `loader.py:126`, `CreateThread` at `loader.py:134`. `loader.py` has no `subprocess`, no `startfile` and no `calc.exe` | **Not verified on Windows.** The payload was fetched on Linux; the memory steps have never executed |
| The teacher only clicks | `Kalkylator.exe` (the loader) and `Endpoint.exe` (the reference endpoint), built with PyInstaller | **Not built yet.** |

## How the Loader Demonstration Works

**Shellcode** is raw machine code. It has no file header and no start address, so Windows cannot start it as a program. **A loader** makes Windows run it anyway: it takes memory in its own process, copies the shellcode there, marks the memory as executable and starts a thread at that address. **The payload** is the shellcode that does the actual work. In this project the demo payload starts Calculator.

```mermaid
sequenceDiagram
    actor T as The user
    participant L as Loader (Kalkylator.exe)
    participant E as Endpoint (Endpoint.exe)
    participant M as Memory of the loader
    participant S as Shellcode
    participant C as Calculator
    T->>L: Double-click
    L->>L: Read endpoint.txt
    L->>E: GET http://127.0.0.1:8000/payload
    E-->>L: 200, JSON with payload in base64
    L->>M: VirtualAlloc, copy the bytes, VirtualProtect
    L->>S: CreateThread at the start of the memory
    S->>C: Start Calculator
    S-->>L: The thread ends
    L->>M: VirtualFree
    L-->>T: [ OK  ] The payload thread has ended with code n
```

### What happens when the program starts

1. The banner is printed at every start (`loader.py:155`), except for `--version`.
2. The address: the argument, or without an argument the first line of `endpoint.txt` next to the program. The file is read as UTF-8, with or without the mark of Notepad at the start. `endpoint_file()` finds it next to `loader.py`, and next to the exe file when the loader is built.
3. `[INFO ] GET <address>`, then `fetch()`: **one** `requests.get` with five seconds for the connection and ten for the answer.
4. The answer must have status 200 and be JSON. The field `payload` must be text; `base64.b64decode(field, validate=True)` gives the bytes, and they must not be empty.
5. `[ OK  ] Payload from the endpoint: <N> bytes`.
6. `run()` runs the bytes in the loader's own memory, through `ctypes` and `kernel32.dll`: `VirtualAlloc` (reserve and commit, readable and writable), `ctypes.memmove` (copy the bytes), `VirtualProtect` (readable and executable), `CreateThread` at the start of the memory, `WaitForSingleObject` without a time limit, `GetExitCodeThread`, then `VirtualFree` in a `finally` and `CloseHandle`. The function returns the exit code of the thread.
7. `[ OK  ] The payload thread has ended with code <n>`; the program ends with code 0.

Every failure gives one line `[FAIL ] <reason>` on the error output and exit code 1. Without an answer the loader writes one line with the reason and ends. The program is never silent.

### What is sent and received

The request, as the reference endpoint received it on 2026-12-16:

```text
Host: 127.0.0.1:45965
User-Agent: python-requests/2.34.2
Accept-Encoding: gzip, deflate, br, zstd
Accept: */*
Connection: keep-alive
```

One `GET`. No body, no cookie, no name, nothing of the computer. The answer of the reference endpoint, status 200 with `Content-Type: application/json; charset=utf-8`:

```text
{"payload": "<the 296 bytes of the demo payload in base64>"}
```

## Command-Line Interface

The loader takes one optional argument, the address. The help menu, `python3 loader.py --help`, observed on 2026-12-16 at 80 characters:

```text
usage: loader.py [-h] [--version] [address]

       N
       |
   \   |   /       N  O  R  T  H  D  E  T  E  C  T
    \  |  /
     \ | /         #      ###   ###  ####  ##### ####
   ---\|/---       #     #   # #   # #   # #     #   #
       o           #     #   # ##### #   # ####  ####
   ---/|\---       #     #   # #   # #   # #     #  #
     / | \         #####  ###  #   # ####  ##### #   #
    /  |  \
   /   |   \       Windows loader - isolated lab only
       |
       S           v0.2.0 | (c) 2026 Jennie Söderlund Lärkfors

NorthDetect Loader is a loader for education, security research and lab
testing with written permission. It fetches shellcode from a REST endpoint of
any address with the library requests: the endpoint answers with JSON, and the
loader runs the bytes in its own memory on 64-bit Windows. The demo payload
opens Calculator and nothing else.

positional arguments:
  address     the endpoint's http:// or https:// address; without it, the
              first line of endpoint.txt next to the program

options:
  -h, --help  show this help message and exit
  --version   show program's version number and exit

examples:
  python loader.py http://127.0.0.1:8000/payload   # the address as the argument
  python loader.py                                 # the first line of endpoint.txt next to loader.py
```

In a terminal the rose is dark green, LOADER and the version turquoise, NORTHDETECT white and the tagline grey-blue. Colours were not seen on Windows. `python3 loader.py --version` prints `loader.py 0.2.0`.

With the reference endpoint running, the run on Linux ends before the memory steps. Observed:

```text
[INFO ] GET http://127.0.0.1:8000/payload
[ OK  ] Payload from the endpoint: 296 bytes
[FAIL ] The loader runs on 64-bit Windows only.
```

Exit code 1. On Windows the next line and Calculator are expected (not observed):

```text
[ OK  ] The payload thread has ended with code 0
```

The exit code of the thread is whatever the shellcode leaves; `0` is not promised.

The failure lines, all observed on Linux:

| Situation | Line on the error output | Exit code |
| --- | --- | --- |
| No argument and no `endpoint.txt` | `[FAIL ] No address: give it as the argument, or write it on one line in endpoint.txt next to the program` | 1 |
| `endpoint.txt` empty | `[FAIL ] endpoint.txt is empty: write the address on one line` | 1 |
| Nothing listens at the address | `[INFO ] GET http://127.0.0.1:9/payload` then `[FAIL ] No endpoint answers at http://127.0.0.1:9/payload` | 1 |
| Address without `http://` or `https://` | `[FAIL ] Not a valid http:// or https:// address: 127.0.0.1:8765/payload` | 1 |
| Other path on the endpoint | `[FAIL ] The endpoint answers with status 404, not 200` | 1 |
| Answer that is not JSON | `[FAIL ] The answer is not JSON` | 1 |
| JSON without the field `payload` as text | `[FAIL ] The JSON has no field "payload" with text` | 1 |
| Field is not base64 | `[FAIL ] The field "payload" is not base64` | 1 |
| Field is empty | `[FAIL ] The field "payload" is empty` | 1 |
| Certificate that the computer does not trust | `[FAIL ] The certificate of <address> is not trusted by this computer` | 1 |
| Other error from `requests` | `[FAIL ] requests could not get <address>: <the text of requests>` | 1 |

## Verified Benign Usage Examples

### 1. For the teacher: download and test

**The two programs, `Kalkylator.exe` and `Endpoint.exe`, are not built at the time of writing.** They are built on 64-bit Windows with `build_exe.py`; the way is in example 3. Until the owner has built them and approved the push, the download at GitHub holds the earlier C version.

1. On the page of the repository, click the green button **Code** and then **Download ZIP**. The ZIP holds one folder, `northdetect-loader-main`.
2. **Before you unpack it**, add an exclusion for the folder in Microsoft Defender, in PowerShell as administrator. The demo payload is the same as in the C programs, which Defender detected; whether Defender reacts to the Python loader is not tested.

   ```powershell
   Add-MpPreference -ExclusionPath C:\labb
   ```
3. Unpack the ZIP and open the folder `windows` in it.
4. **Double-click `Endpoint.exe`** and leave its window open. It is a console program: its window shows `[ OK  ] Endpoint http://127.0.0.1:8000/payload serves 296 bytes. Ctrl+C stops it.` For every request it shows `[INFO ] 127.0.0.1 GET /payload 200 python-requests/2.34.2`.
5. **Double-click `Kalkylator.exe`.** Its window shows the banner and the lines of the run, and Windows' own Calculator opens: that is the shellcode, fetched from the endpoint and run in the loader's memory. **Expected, not observed:** the run of the two programs is the first thing the owner tests in the Windows VM.
6. Close both windows. **Remove the Defender exclusion** when you are done, in PowerShell as administrator:

   ```powershell
   Remove-MpPreference -ExclusionPath C:\labb
   ```

The address is in `endpoint.txt`, one line: as shipped `http://127.0.0.1:8000/payload`. Change the line to point the loader at another endpoint; no new build is needed. An endpoint on another machine and `https` are not tested.

### 2. Run from the source

By its code the project needs Python 3.10 or later (`Path.write_text(newline=...)` in `make_release.py`); it is verified with 3.14.10 only. 64-bit, with `requests`: `sudo apt install python3-requests` on Linux, `py -m pip install requests` on Windows. The memory steps run on 64-bit Windows only; on Linux the run ends after the payload is fetched.

Download the repository as a ZIP on Linux:

```bash
wget https://github.com/jennie-cyber/northdetect-loader/archive/refs/heads/main.zip
```

In the folder of the project, start the reference endpoint and the loader in two terminals:

```bash
python endpoint_server.py
```

```bash
python loader.py http://127.0.0.1:8000/payload
```

Without the argument the loader reads the address from `endpoint.txt` next to the program:

```bash
python loader.py
```

The endpoint takes `--host`, `--port` and `--payload <file>` (raw shellcode in a `.bin` file, for an isolated lab only).

### 3. Build the two programs and the package

On 64-bit Windows only, with PyInstaller and requests installed (`python -m pip install pyinstaller requests`):

```bash
python -m pip install pyinstaller requests
python build_exe.py
```

`build_exe.py` runs `python -m PyInstaller --onefile --clean --noconfirm --name Kalkylator loader.py`, and the same with `--name Endpoint endpoint_server.py`. The programs land in `dist/`; copy them into `windows/`. Then `python3 make_release.py` writes `windows/SHA256SUMS` and the package `dist/northdetect-loader-0.2.0-win64.zip` with `Kalkylator.exe`, `Endpoint.exe`, `endpoint.txt`, `Readme.txt` and `SHA256SUMS`. Without the two programs it ends with `[FAIL ] Missing in windows: Kalkylator.exe, Endpoint.exe. Build the two programs on 64-bit Windows first: python build_exe.py`.

The package does not exist yet, so its size and the size of the exe files are unknown.

## Testing

Run from the project folder:

```bash
python3 -m pytest -q
```

| What | Status on 2026-12-16 |
| --- | --- |
| The test suite on Linux (Kali Work-VM, Python 3.14.10, requests 2.34.2) | Observed: `40 passed, 1 skipped in 7.18 s` |
| The loader fetches the demo payload from the reference endpoint and gets the same 296 bytes; eight answers without a payload and three addresses are refused with their own line | Observed in the tests |
| The address from the argument and from `endpoint.txt`, also next to the exe file when the loader is built | Observed in the tests |
| The reference endpoint answers JSON, 404 elsewhere, and logs every request | Observed |
| The banner, the colours and the help menu | Observed on Linux; the colours not seen on Windows |
| `run()` on Windows: the five memory steps through `ctypes` | **Not verified.** The test `test_run_executes_bytes_in_memory_on_windows` needs Windows and was skipped; the memory steps have never executed anywhere |
| That the loader opens Calculator | **Not verified.** The demo payload opened Calculator from the C programs on 2026-12-15; that is an argument, not a test of `run()` |
| `Kalkylator.exe` and `Endpoint.exe` | **Not built.** PyInstaller has not run; size, start time and behaviour are unknown |
| The package `northdetect-loader-0.2.0-win64.zip` | Not made yet |
| Defender's reaction to the Python loader and the two exe files | **Not tested** |
| `https`, an endpoint on another machine, a proxy | Not tested |
| The workflow `.github/workflows/tests.yml` | Not run yet; it starts on a push to `main` |
| The suite on Windows | Expected to give 38 passed and 3 skipped; not measured |

## Security Considerations

**The loader runs whatever the endpoint answers.** It does not check what the bytes do, and it has no fallback: without an answer it writes one line with the reason and ends. The address stands in a plain text file, `endpoint.txt`, next to the program. Whoever can write in that folder, or who answers at the address, decides what runs in the loader's memory. Point it only at an endpoint you control, and in the isolated lab only.

**The demo payload is harmless.** It is 296 bytes with SHA-256 `8aa47dcf594680ceb9f7e68d8468065109f4b75388d884949a1568675a9b72b2`: Metasploit `windows/x64/exec` with `CMD=C:\Windows\System32\calc.exe`, with bytes 229 to 232 changed to `E0 1D 2A 0A` so that the payload ends only its own thread. It opens Calculator and does nothing else. It is stored as 592 hex characters in `endpoint_server.py:32`, so the file holds text, not the raw bytes.

**The technique is not harmless.** With another endpoint the same loader could run anything. Treat every loader as dangerous, whatever its author says about it.

**The request carries little.** One `GET`, no body, no cookie, nothing of the computer. `requests` reads the proxy settings of the environment (`HTTP_PROXY`, `HTTPS_PROXY`, `NO_PROXY`); nothing was tested with a proxy.

**Antivirus.** This tool does not try to get past antivirus, and it is not built to. The only Defender observation of the project is from the C programs: `Trojan:Win64/Meterpreter.E` on `loader.exe` and the release of 0.1.0, observed on 2026-12-06. That says nothing about the Python loader, whose reaction is not tested.

## Limitations

- `run()` on Windows has never executed anywhere. That the loader opens Calculator is not verified.
- `Kalkylator.exe` and `Endpoint.exe` are not built, and the package does not exist.
- Nothing is published yet: the owner tests in the Windows VM first, then approves the push.
- No fallback: without an answer the loader ends with one line.
- The loader runs on 64-bit Windows only.
- The colours of the banner were not seen on Windows.
- `https`, an endpoint on another machine and a proxy are not tested.
- The loader has no window of its own. The decoy of the assignment's example, a program that looks like something else, is not part of this version.
- The teacher's words are known only as the owner relayed them.
- No licence has been chosen for the repository. Until one is, all rights are reserved.
- The two exe files are expected to need 64-bit Windows 10 or later, because Python 3.14 needs it; not tested.

## Documentation

| Document | Contents |
| --- | --- |
| [docs/architecture.md](docs/architecture.md) | How the loader works |
| [docs/code-walkthrough.md](docs/code-walkthrough.md) | Walk through the code |
| [docs/user-guide.md](docs/user-guide.md) | How to test safely, step by step |
| [docs/test-matrix.md](docs/test-matrix.md) | Every check with its result |
| [docs/test-results.md](docs/test-results.md) | Environment, commands and results |
| [docs/assignment-requirements.md](docs/assignment-requirements.md) | The requirements with their status |
| [docs/detection-analysis.md](docs/detection-analysis.md) | Defender: what is observed and what is not |
| [docs/release-notes.md](docs/release-notes.md) | Release notes |
| [CHANGELOG.md](CHANGELOG.md) | Version history |
| [SECURITY.md](SECURITY.md) | Security policy |
