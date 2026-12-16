# Code walkthrough

A walk through the code of the Python loader, for the owner who shall explain it to the teacher. Read it next to `loader.py`, one section at a time. Line numbers were measured on 2026-12-16 and name the line where a function or a statement starts.

What has run and what has not: the fetch, the command line and the failure lines were observed on Linux on 2026-12-16. `run()` has never executed anywhere, because it needs 64-bit Windows. Everything about it is what the code says, not a result. The results are in [test-results.md](test-results.md), and each test in [test-matrix.md](test-matrix.md).

## 1. The picture in whole

A **loader** is a small program that puts shellcode (the **payload**) into memory and runs it from there. `loader.py` is the whole loader, 170 lines. Its functions, in the order the program uses them:

| Function | Line | What it does |
| --- | --- | --- |
| `main()` | `loader.py:146` | Reads the command line, prints the banner, calls the others and prints the result |
| `endpoint_address()` | `loader.py:54` | Gives the address of the endpoint: the argument, or `endpoint.txt` next to the program |
| `fetch()` | `loader.py:69` | Sends one `GET` with `requests` and gives the bytes of the payload |
| `run()` | `loader.py:101` | Executes the bytes in the loader's own memory |

What happens when someone starts the loader, with `python loader.py` or with a double-click on `Kalkylator.exe`:

1. `main()` reads the command line: one optional argument, the address; `--version`; `--help`.
2. The banner is printed (`loader.py:155`), at every start except `--version`.
3. `endpoint_address()` gives the address.
4. `[INFO ] GET <address>`, then `fetch()` sends **one** `GET`: five seconds for the connection, ten for the answer.
5. `[ OK  ] Payload from the endpoint: <N> bytes`.
6. `run()` does the five memory steps. With the demo payload, Windows' Calculator opens.
7. `[ OK  ] The payload thread has ended with code <n>`. The program ends with code 0.
8. Every failure gives one line `[FAIL ] <reason>` on the error output and exit code 1. The program is never silent.

The loader starts **no program of its own**. `loader.py` has no `subprocess`, no `startfile`, and the text `calc.exe` is not in it (0 matches). Its imports are `argparse`, `base64`, `binascii`, `ctypes`, `sys`, `pathlib`, `requests` and `identity`. Calculator comes from the shellcode.

The five memory steps of `run()`:

| Step | Call | Line | What happens |
| --- | --- | --- | --- |
| 1 | `VirtualAlloc` | `loader.py:126` | Windows reserves memory and makes it readable and writable |
| 2 | `ctypes.memmove` | `loader.py:130` | The bytes are copied into it |
| 3 | `VirtualProtect` | `loader.py:132` | The memory becomes readable and executable |
| 4 | `CreateThread` | `loader.py:134` | A thread starts at the first byte of the memory. **The payload runs here** |
| 5 | `VirtualFree` | `loader.py:141` | The memory is released |

Say it like this: "The loader fetches shellcode from an endpoint with `requests` and makes Windows run it from the loader's own memory: allocate, copy, change the protection, run, free. The memory is writable or executable, never both at once. The loader starts no program itself. The shellcode opens Calculator."

## 2. `loader.py`, function by function

### The constants

- `ABOUT` (`loader.py:27`) and `EXAMPLES` (`loader.py:32`): the sentences and the two examples of the help menu.
- `TIMEOUT` (`loader.py:36`): `(5, 10)`. Five seconds for the connection, ten for the answer. An endpoint that does not answer does not hold the loader.
- The numbers of the memory steps, `INFINITE` among them (`loader.py:41`). They are the values Windows has given these calls: `MEM_COMMIT` `0x1000`, `MEM_RESERVE` `0x2000`, `MEM_RELEASE` `0x8000`, `PAGE_READWRITE` `0x04`, `PAGE_EXECUTE_READ` `0x20`, and `INFINITE` `0xFFFFFFFF`, which means: wait without a time limit.
- `LoaderError` (`loader.py:44`): the exception for every error the user can fix. `main()` prints its message after `[FAIL ]` and ends with 1.

### `endpoint_file()`: where the address file is

`endpoint_file()` (`loader.py:48`) gives the path of `endpoint.txt` next to the program. There are two cases. PyInstaller sets `sys.frozen` in a built program, and the function asks for it:

| The loader is | Then `endpoint.txt` is looked up next to |
| --- | --- |
| The script `loader.py` | `loader.py` itself (`__file__`) |
| The built `Kalkylator.exe` | The exe file (`sys.executable` is the exe file then) |

So one text file serves both, and the address can be changed without touching the program. The root of the project holds an `endpoint.txt` with the same bytes as `windows/endpoint.txt`, so `python loader.py` without an argument works from the source; a test keeps the two files equal. Two tests check it: `test_endpoint_file_is_next_to_the_script` and `test_endpoint_file_is_next_to_the_program_when_it_is_built`, which sets `sys.frozen` itself. The lookup next to a real exe file has not run: the exe files are not built.

### `endpoint_address()`: the address

`endpoint_address()` (`loader.py:54`) gives the address of the endpoint. The argument counts first, as it is. Without an argument the address is the first line of `endpoint.txt`:

- The file is read as UTF-8, with or without the mark of Notepad at the start (`utf-8-sig`).
- Blanks around the text and further lines are ignored.
- The file is missing: `[FAIL ] No address: give it as the argument, or write it on one line in endpoint.txt next to the program`.
- The file is empty: `[FAIL ] endpoint.txt is empty: write the address on one line`.

The function does not check whether the address is valid. `fetch()` does, and refuses an address without `http://` or `https://`.

### `fetch()`: where `requests` is

`fetch()` (`loader.py:69`) is the teacher's addition of 2026-12-15. **`requests` is in one line**, `loader.py:72`:

```python
answer = requests.get(address, timeout=TIMEOUT)
```

One `GET`. Nothing else leaves the computer: no body, no cookie, no name, nothing of the computer. The address is the only thing that is configured. `requests` reads the proxy settings of the environment (`HTTP_PROXY`, `HTTPS_PROXY`, `NO_PROXY`); nothing was tested with a proxy.

**What the answer must look like.** Status 200, and JSON with the field `payload`:

```
{"payload": "<the 296 bytes of the demo payload in base64>"}
```

The reference endpoint answers that with `Content-Type: application/json; charset=utf-8`. Why base64: JSON is text, and shellcode is bytes, among them bytes that cannot stand in a string. Base64 turns any bytes into letters, digits, `+`, `/` and `=`: four text characters for every three bytes. `endpoint_server.py` makes that text, and `fetch()` turns it back.

`fetch()` checks the answer in this order:

| Step | Line | What must hold |
| --- | --- | --- |
| 1 | `loader.py:72` | `requests.get(...)` succeeds |
| 2 | `loader.py:83` | The status is 200 |
| 3 | `loader.py:86` | `answer.json()` gives JSON |
| 4 | | The field `payload` is text |
| 5 | `loader.py:93` | `base64.b64decode(field, validate=True)` succeeds: plain base64, nothing else |
| 6 | | The bytes are not empty |

**Every failure line.** All were observed on Linux. Each one is a `LoaderError`, and `main()` prints it after `[FAIL ]`:

| What goes wrong | Line on the error output |
| --- | --- |
| Address without `http://` or `https://` | `[FAIL ] Not a valid http:// or https:// address: <address>` |
| Certificate that the computer does not trust | `[FAIL ] The certificate of <address> is not trusted by this computer` |
| Nothing answers at the address (`loader.py:80`) | `[FAIL ] No endpoint answers at <address>` |
| Other error from `requests` | `[FAIL ] requests could not get <address>: <the text of requests>` |
| Status other than 200 | `[FAIL ] The endpoint answers with status <n>, not 200` |
| Answer that is not JSON | `[FAIL ] The answer is not JSON` |
| JSON without the field `payload` as text | `[FAIL ] The JSON has no field "payload" with text` |
| Field is not base64 | `[FAIL ] The field "payload" is not base64` |
| Field is empty | `[FAIL ] The field "payload" is empty` |

The first four lines come from `requests` itself: `fetch()` catches its exceptions and gives each group a line of its own. The user gets one line, never a traceback.

**The security boundary.** The endpoint decides what runs. The loader executes the bytes the endpoint answers, at every start, and checks nothing but their form: status, JSON, the field, base64, not empty. `https` with a certificate the computer trusts is the protection on the way. A certificate the computer does not trust fails, and there is no option that ignores certificate errors. Whoever can write in the program's folder can point the loader at another endpoint through `endpoint.txt`. Use an endpoint you run yourself, in the isolated lab.

Say it like this: "`requests.get` at line 72 sends one `GET`. The answer must be status 200 and JSON with the field `payload` in base64. Every mistake gives one line with `[FAIL ]`, and the loader never falls back to anything: without the endpoint nothing runs."

### `run()`: the five memory steps

**Not verified.** `run()` (`loader.py:101`) needs 64-bit Windows, and there was none for the tests of 2026-12-16. Everything in this section is what the code says.

The function starts with a guard. On any other system, or with a 32-bit Python, it raises `The loader runs on 64-bit Windows only.` (observed on Linux). Then `ctypes.WinDLL("kernel32")` gives the loader Windows' `kernel32.dll`, where the functions of the five steps live.

**Why `argtypes` and `restype` are set.** They tell `ctypes` how wide every argument is and how wide the answer is. Without them `ctypes` takes a 32-bit answer from `VirtualAlloc`, and an address above 4 GiB becomes wrong. `VirtualAlloc.restype = ctypes.c_void_p` says: the answer is a 64-bit pointer. `CreateThread.restype` says the same of the thread's handle. Every function gets its `argtypes`.

| Step | Line | Call | What happens |
| --- | --- | --- | --- |
| 1 | `loader.py:126` | `VirtualAlloc(None, len(payload), MEM_COMMIT \| MEM_RESERVE, PAGE_READWRITE)` | Ask Windows for as many bytes as the payload has. `None` lets Windows choose the address. The memory may be read and written, not executed. A `0` back means failure: the loader raises the error of Windows |
| 2 | `loader.py:130` | `ctypes.memmove(memory, payload, len(payload))` | Copy the bytes into the new memory |
| 3 | `loader.py:132` | `VirtualProtect(memory, len(payload), PAGE_EXECUTE_READ, ...)` | Change the protection to readable and executable. The memory is never writable and executable at the same time |
| 4 | `loader.py:134` | `CreateThread(None, 0, memory, None, 0, None)` | Start a thread whose start address is the first byte of the memory. **The payload runs here** |
| | `loader.py:137` | `WaitForSingleObject(thread, INFINITE)` | Wait until the thread has ended, without a time limit |
| | | `GetExitCodeThread(thread, ...)` | Read the exit code of the thread |
| 5 | `loader.py:141` | `VirtualFree(memory, 0, MEM_RELEASE)` | Release the memory, in a `finally` |

After that comes `CloseHandle(thread)`, and the function returns the exit code of the thread. `main()` prints it: `[ OK  ] The payload thread has ended with code <n>`. The exit code is whatever the shellcode leaves: `0` is not promised.

**Why a thread and a wait.**

- The shellcode is made to run as a thread. The demo payload ends by calling `ExitThread`, which ends only the thread it runs in. Had the loader called the memory as a function, `ExitThread` would have ended the loader's own thread: no last line, no memory released. With `CreateThread` the payload ends its own thread, and the loader goes on.
- The loader must not free the memory while the payload may still run in it. So it waits, with `WaitForSingleObject` and `INFINITE` (`loader.py:41`), until the thread has ended. Then it reads the exit code, frees the memory and prints the result.

**Why `finally`.** The memory is released on every way out after step 1. When `VirtualProtect` or `CreateThread` fails, the loader raises the error of Windows, and `finally` still runs `VirtualFree` (`loader.py:141`). No memory stays allocated. And because the loader waits for the thread first, the memory is never released under a running payload.

The errors of Windows are `OSError`s. That is why `main()` catches `(LoaderError, OSError)`: a failed `VirtualAlloc` would also give one `[FAIL ]` line and exit code 1. Not observed: no Windows here.

Say it like this: "Allocate, copy, change the protection, run in a thread of its own, wait, free. The payload ends its own thread. The loader waits for that, reads the exit code and frees the memory, also when a step fails."

### `main()`: the command line and the order

`main()` (`loader.py:146`) reads the command line with `argparse`:

- one optional argument: the `http://` or `https://` address of the endpoint. Without it, the first line of `endpoint.txt` next to the program;
- `--version`: prints `loader.py 0.2.0` and ends. No banner;
- `--help`: the help menu. The banner is its first part, and the two examples stand at the end.

Then `print(banner())` (`loader.py:155`), and after it, in one `try` block: `endpoint_address()`, the line `[INFO ] GET <address>`, `fetch()`, the line `[ OK  ] Payload from the endpoint: <N> bytes`, and `run()`. A `LoaderError` or an `OSError` gives `[FAIL ] <reason>` and exit code 1. Otherwise comes `[ OK  ] The payload thread has ended with code <n>` and exit code 0.

Observed on Linux, with the reference endpoint running:

```
[INFO ] GET http://127.0.0.1:8000/payload
[ OK  ] Payload from the endpoint: 296 bytes
[FAIL ] The loader runs on 64-bit Windows only.
```

Exit code 1. Expected on Windows, not observed: the last line is `[ OK  ] The payload thread has ended with code <n>`, and Calculator is open.

The status lines come from `identity.py`: `[INFO ]` and `[ OK  ]` go to standard output, `[FAIL ]` to the error output.

## 3. The other files

### `identity.py`: the look in the terminal

`identity.py` (139 lines) is the visual identity of the terminal, alternative E with the compass rose. Only `loader.py` prints the banner; the other programs use the status lines alone.

| Line | Name | What it is |
| --- | --- | --- |
| `identity.py:16` | `VERSION` | `0.2.0`, in one place. `--version`, the banner and the name of the package read it here |
| `identity.py:18` | `AUTHOR` | The author's name on the last row of the banner |
| `identity.py:21` | `PALETTE` | The colours of the roles |
| `identity.py:25` | `ROSE` | The compass rose, the left part of the banner |
| `identity.py:28` | `NAME` | `NORTHDETECT`, `LOADER`, the tagline and the version, the right part |
| `identity.py:37` | `TAGLINE` | `Windows loader - isolated lab only` |
| `identity.py:40` | `LABELS` | `[INFO ]`, `[ OK  ]`, `[FAIL ]` |
| `identity.py:44` | `_enable_vt()` | On Windows, switches the console to ANSI colour |
| `identity.py:59` | `paint_mode()` | `truecolor`, `basic` or nothing. Nothing without a terminal, with `NO_COLOR` or with `TERM=dumb`, so redirected output never gets a colour code |
| `identity.py:76` | `paint()` | A text in the colour of its role |
| `identity.py:87` | `banner()` | The banner as text: 13 rows in a wide terminal, one row in a narrow one |
| `identity.py:120` | `help_text()` | The description of the help menu: the banner and the sentences about the tool |
| `identity.py:126` | `MenuFormatter` | Keeps the rows of the banner and of the examples as they are written. Without it, argparse would re-wrap them into running text |
| `identity.py:133` | `report()` | Prints one status line. `[FAIL ]` goes to the error output, the others to standard output |

In a terminal on Linux the rose is dark green, LOADER and the version turquoise, NORTHDETECT white and the tagline grey-blue. The colours were not seen on Windows.

### `endpoint_server.py`: the reference endpoint

`endpoint_server.py` (108 lines) is the reference endpoint for the lab, on Python's standard library only.

- `DEFAULT` (`endpoint_server.py:25`): address `127.0.0.1`, port 8000.
- `DEMO_PAYLOAD` (`endpoint_server.py:32`): the demo payload as 592 hex characters, so the file holds text, not the raw bytes. It is 296 bytes with the SHA-256 `8aa47dcf594680ceb9f7e68d8468065109f4b75388d884949a1568675a9b72b2`: Metasploit `windows/x64/exec` with `CMD=C:\Windows\System32\calc.exe`. Bytes 229 to 232 are changed to `E0 1D 2A 0A`, the hash of `ExitThread` as the shellcode itself computes it, so that the payload ends only its own thread. It opens Calculator and does nothing else.
- `make_handler()` (`endpoint_server.py:43`): `GET /payload` answers `{"payload": "<the payload in base64>"}`. `GET /` tells the name, the path, the number of bytes and the SHA-256. Any other path is 404 with `{"error": "not found"}`. Every request is logged **before** the answer is sent, so the line is there as soon as the answer is.
- `serve()` (`endpoint_server.py:68`): the server on an address and a port.
- `main()` (`endpoint_server.py:73`): the command line. `--host` (default `127.0.0.1`), `--port` (default 8000) and `--payload <file>` (raw shellcode in a `.bin` file, for an isolated lab only). The start line is `[ OK  ] Endpoint http://127.0.0.1:8000/payload serves 296 bytes. Ctrl+C stops it.` A payload file that does not exist gives `[FAIL ] The payload file does not exist: <path>` and exit code 2.

The endpoint is a console program, also as `Endpoint.exe`. Its console stays open and shows the lines. It prints no banner: only the start line and one line per request.

### `build_exe.py`: the two programs

`build_exe.py` (74 lines) builds `Kalkylator.exe` and `Endpoint.exe` on Windows with PyInstaller.

- `PROGRAMS` (`build_exe.py:28`): `Kalkylator` from `loader.py`, `Endpoint` from `endpoint_server.py`.
- `BuildError` (`build_exe.py:31`), `build()` (`build_exe.py:35`) and `main()` (`build_exe.py:52`).
- It runs on 64-bit Windows only. On any other system: `[FAIL ] Run this on 64-bit Windows: PyInstaller builds only for the system it runs on.` and exit code 1 (observed on Linux).
- It needs PyInstaller and requests: `python -m pip install pyinstaller requests`.
- It runs `python -m PyInstaller --onefile --clean --noconfirm --name Kalkylator loader.py`, and the same with `--name Endpoint endpoint_server.py`. The programs come to `dist/Kalkylator.exe` and `dist/Endpoint.exe`; the intermediate files go to `dist/build`.
- When PyInstaller fails, the last fifteen lines of its output are shown with `[FAIL ]`.

Both programs are console programs. **They are not built**: PyInstaller has not run, and their size, their start time and their behaviour are unknown.

### `make_release.py`: the package

`make_release.py` (58 lines) makes the package the teacher downloads.

- `FILES` (`make_release.py:17`): the four files of `windows/`: `Kalkylator.exe`, `Endpoint.exe`, `endpoint.txt` and `Readme.txt`.
- `ReleaseError` (`make_release.py:20`), `digest()` (`make_release.py:24`), `release()` (`make_release.py:28`) and `main()` (`make_release.py:45`).
- `python3 make_release.py` writes `windows/SHA256SUMS`, with LF line ends, in the form `sha256sum -c` reads, and makes `dist/northdetect-loader-0.2.0-win64.zip` with the four files and `SHA256SUMS`.
- Without the two programs: `[FAIL ] Missing in windows: Kalkylator.exe, Endpoint.exe. Build the two programs on 64-bit Windows first: python build_exe.py`, exit code 1.

The order is therefore: `python build_exe.py` on Windows, copy the two programs into `windows/`, then `python make_release.py`. The folder `windows/` of the repository is what the ZIP under **Code → Download ZIP** on GitHub holds. The teacher downloads that ZIP, opens `windows/`, double-clicks `Endpoint.exe` and then `Kalkylator.exe`. **The package does not exist yet.**

## 4. Questions the teacher may ask

| Question | Short answer | Show |
| --- | --- | --- |
| Where is `requests`? | In `fetch()`: one call, `requests.get(address, timeout=TIMEOUT)`. It sends one `GET` and gives the answer | `loader.py:72` |
| Where does the shellcode run? | In memory the loader itself asked Windows for, in the loader's own process, in a thread that starts at the first byte of that memory. Not from a file, and not as another program | `loader.py:126` and `loader.py:134` |
| Does the loader start `calc.exe`? | No. `loader.py` has no `subprocess`, no `startfile`, and the text `calc.exe` is not in it: 0 matches. The shellcode starts Calculator itself. The demo payload is Metasploit `windows/x64/exec` with `CMD=C:\Windows\System32\calc.exe` | `loader.py:134`, and a search for `calc.exe` in `loader.py` |
| What goes over the network? | One `GET` with the headers `requests` makes: `Host`, `User-Agent`, `Accept-Encoding`, `Accept`, `Connection`. No body, no cookie, no name, nothing of the computer. Back comes JSON with the payload in base64 | `loader.py:72` |
| What happens when no endpoint answers? | `[INFO ] GET <address>`, then `[FAIL ] No endpoint answers at <address>`, and exit code 1. Five seconds for the connection, ten for the answer. There is no fallback: no Calculator | `loader.py:80` and `loader.py:36` |
| Why is there no window? | The owner's decision of 2026-12-16: one loader in Python with the teacher's requirements and nothing else. The Calculator that opens is the shellcode's. The loader shows only its console window with the banner and the lines. The example of the assignment, a program that looks like another program, is not built; that is a question for the teacher, see [assignment-requirements.md](assignment-requirements.md) | `loader.py:155` |
