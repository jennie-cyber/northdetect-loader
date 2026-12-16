# Test results

Every result below comes from the command named next to it, run on the day that is stated. "Not verified" means exactly that: nobody has run it. Nothing is marked as passed unless it was run.

## 2026-12-16: the Python loader

### Environment

| Item | Value |
| --- | --- |
| Linux | Kali Work-VM, kernel `7.2.15+kali-amd64`, x86_64 |
| Python | 3.14.10. The code needs Python 3.10 or later; no other version was tried |
| requests | 2.34.2 |
| pytest | 9.1.1 |
| Windows | Nothing was run on Windows |

### The automated tests

Command, run in the project folder: `python3 -m pytest -q`

Result, in the latest run, after the last change of the code: **40 passed, 1 skipped in 7.18 s** (41 tests). The skipped test is `test_run_executes_bytes_in_memory_on_windows`: it needs Windows. What each test checks is in [test-matrix.md](test-matrix.md).

| File | Tests | Result |
| --- | --- | --- |
| `tests/test_loader.py` | 24 | 23 passed, 1 skipped |
| `tests/test_endpoint_server.py` | 4 | Passed |
| `tests/test_identity.py` | 4 | Passed |
| `tests/test_make_release.py` | 6 | Passed |
| `tests/test_build_exe.py` | 3 | Passed |
| All | 41 | 40 passed, 1 skipped |

What the suite shows, all on Linux:

- **The fetch, which the teacher's addition is about.** The loader fetches the demo payload from the reference endpoint and gets the same 296 bytes (`test_fetch_returns_the_payload_of_the_reference_endpoint`, which also checks that the endpoint logged `python-requests/`). Eight answers without a payload and three addresses are refused with their own line.
- **The address.** It comes from the argument, from `endpoint.txt` (with Notepad's mark and Windows line ends), and is reported when the file is missing or empty. `endpoint.txt` is looked up next to the exe file when the loader is built (`sys.frozen` is set in the test). The script runs from any folder and prints its lines.
- **Bytes that run in memory.** `test_run_executes_bytes_in_memory_on_windows` (Windows only) runs six bytes, `mov eax, 42; ret`, and expects the exit code 42. `test_the_script_runs_from_any_folder` uses the same six bytes, so that it is safe on Windows too. Neither has run: no Windows here. The demo payload is never run by a test: it is fetched over HTTP on the loopback address and compared as bytes.
- **The rest.** The demo payload in `endpoint_server.py` is 296 bytes with the SHA-256 `8aa47dcf594680ceb9f7e68d8468065109f4b75388d884949a1568675a9b72b2`. The endpoint answers JSON, 404 elsewhere, and logs every request with the User-Agent. The endpoint's command line refuses a missing payload file and serves a payload file of one's own. The banner is the approved art, one line in a narrow terminal, coloured only in a terminal that allows it. The package holds the four files and their checksums, and names the programs that are missing; `endpoint.txt` in the root of the project has the same bytes as `windows/endpoint.txt`. The build script shows the end of PyInstaller's output when it fails and refuses other systems than 64-bit Windows.

### The runs by hand on Linux

| Command | Output | Exit code |
| --- | --- | --- |
| `python3 loader.py --version` | `loader.py 0.2.0`. In the built program the name is expected to be `Kalkylator.exe 0.2.0`, because argparse takes the name of the program: not observed | 0 |
| `python3 loader.py --help` | The help menu below | 0 |
| `python3 endpoint_server.py` | `[ OK  ] Endpoint http://127.0.0.1:8000/payload serves 296 bytes. Ctrl+C stops it.`, then one line per request: `[INFO ] 127.0.0.1 GET /payload 200 python-requests/2.34.2` | Stopped with Ctrl+C |
| `python3 loader.py`, with the reference endpoint running | The banner, then the three lines below. The root of the project holds `endpoint.txt` with the address `http://127.0.0.1:8000/payload`, so no argument is needed | 1 |
| `python3 build_exe.py` | `[FAIL ] Run this on 64-bit Windows: PyInstaller builds only for the system it runs on.` | 1 |
| `python3 make_release.py`, without the two programs in `windows/` | `[FAIL ] Missing in windows: Kalkylator.exe, Endpoint.exe. Build the two programs on 64-bit Windows first: python build_exe.py` | 1 |

`python3 loader.py --help` at 80 characters:

```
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

The banner is printed at every start: the same 13 lines of art, with no empty line after them, so the status line comes directly after `v0.2.0 | (c) 2026 ...`. In a terminal on Linux the rose is dark green, LOADER and the version turquoise, NORTHDETECT white and the tagline grey-blue. Colours were not seen on Windows.

With the reference endpoint running, the run on Linux ends before the memory steps:

```
[INFO ] GET http://127.0.0.1:8000/payload
[ OK  ] Payload from the endpoint: 296 bytes
[FAIL ] The loader runs on 64-bit Windows only.
```

On Windows the last line is expected to be (not observed):

```
[ OK  ] The payload thread has ended with code 0
```

and Calculator open. The exit code of the thread is whatever the shellcode leaves; `0` is not promised.

### The request as the endpoint received it

Observed on 2026-12-16, with requests 2.34.2:

```
Host: 127.0.0.1:45965
User-Agent: python-requests/2.34.2
Accept-Encoding: gzip, deflate, br, zstd
Accept: */*
Connection: keep-alive
```

One `GET`. No body, no cookie, no name, nothing of the computer. The address is the only thing that is configured. `requests` reads the proxy settings of the environment (`HTTP_PROXY`, `HTTPS_PROXY`, `NO_PROXY`); nothing was tested with a proxy.

The answer of the reference endpoint: status 200, `Content-Type: application/json; charset=utf-8`:

```
{"payload": "<the 296 bytes of the demo payload in base64>"}
```

### The failure lines

All observed on Linux. `[INFO ]` goes to standard output, `[FAIL ]` to the error output.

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

### Not verified

- **`run()` on Windows**: the five memory steps through `ctypes` have never executed anywhere. That the loader opens Calculator is therefore not verified.
- **`Kalkylator.exe` and `Endpoint.exe`**: not built. PyInstaller has not run. Their size, their start time and their behaviour are unknown.
- **Defender**: its reaction to the Python loader, to the two exe files, and to `Endpoint.exe`, which holds the demo payload as hex text, is not tested. The only Defender observation of the project is from the C programs: `Trojan:Win64/Meterpreter.E`, on 2026-12-06 on `loader.exe` and the release of 0.1.0. That says nothing about the Python loader. The exclusion commands of the project's instructions were not re-verified today.
- Colours of the banner in Windows Terminal, PowerShell and cmd: not seen.
- `https`, an endpoint on another machine, and a proxy: not tested.
- The suite on Windows: `38 passed, 3 skipped` is expected there, because three tests skip themselves on Windows. Expected, not measured.
- The Windows version: the two exe files are expected to need Windows 10 or later, because Python 3.14 needs it. Expected, not tested.
- `.github/workflows/tests.yml`: not run. It runs when the owner pushes.

The manual tests that remain are in the [Windows checklist](test-matrix.md#windows-checklist) of test-matrix.md.

## History: the C programs

The results of the C programs of 2026-12-06 to 2026-12-16 are in the git history: `docs/test-results.md` at commit `830290c`. Two facts of them still matter:

- **2026-12-15, the owner's test.** The owner started the two C demonstration programs on a Windows machine, and both opened Calculator. The demo payload is the same 296 bytes as today, so the payload works on Windows, and the five memory steps work in C. The `ctypes` calls of the Python loader are the same five calls with the same constants. That is an argument, not a test of `run()`.
- **2026-12-06, Defender.** Defender found `Trojan:Win64/Meterpreter.E` on `loader.exe` and the release of 0.1.0, both C programs. That says nothing about the Python loader.
