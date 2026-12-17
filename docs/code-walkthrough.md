# Code walkthrough

A walk through the code of the Python loader, for the owner who shall explain it to the teacher. Read it next to `loader.py`, one section at a time. Line numbers were measured on 2026-12-17 and name the line where a function or a statement starts.

What has run and what has not: the endpoint inside the loader, the fetch, the command line and the failure lines were observed on Linux on 2026-12-17. `run()` needs 64-bit Windows, and it ran there on the same day, on the GitHub Windows runner: it executed six harmless bytes, `mov eax, 42; ret`, and gave the exit code 42. The same day the owner tested `Kalkylator.exe` by hand in Windows, the owner's test: the program starts and works as it should, and Calculator opens. The owner did not report the lines of the window. From the source, `python loader.py` with the demo payload has not run on Windows. The results are in [test-results.md](test-results.md), and each test in [test-matrix.md](test-matrix.md).

## 1. The picture in whole

A **loader** is a small program that puts shellcode (the **payload**) into memory and runs it from there. `loader.py` is the whole program, 257 lines. It does three things in a row, in one and the same program:

1. It serves the payload on an **endpoint of its own**, on `127.0.0.1:8000`.
2. It fetches the payload from there with **`requests`**. Any other endpoint whose address is given goes as well.
3. It **runs** the bytes in its own memory.

The functions, in the order the program uses them:

| Function | Line | What it does |
| --- | --- | --- |
| `main()` | `loader.py:221` | Reads the command line, prints the banner, calls the others and prints the result |
| `endpoint_payload()` | `loader.py:112` | Gives the bytes to serve: the demo payload, or the file of `--payload` |
| `start_endpoint()` | `loader.py:102` | Starts the endpoint inside the program, in a thread |
| `endpoint_address()` | `loader.py:130` | Gives the address that will be asked: the argument, `endpoint.txt` next to the program, or the endpoint inside |
| `fetch()` | `loader.py:144` | Sends one `GET` with `requests` and gives the bytes of the payload |
| `run()` | `loader.py:176` | Executes the bytes in the loader's own memory |

`make_handler()` (`loader.py:77`) belongs to the endpoint: it is the code that answers a request.

What happens when someone starts the loader, with `python loader.py` or with a double-click on `Kalkylator.exe`:

1. `main()` reads the command line: one optional argument, the address; `--payload <file>`; `--version`; `--help`.
2. The banner is printed (`loader.py:235`), at every start except `--version`.
3. `endpoint_payload()` gives the bytes: the demo payload, or the content of the file of `--payload`.
4. `start_endpoint(served)` (`loader.py:238`) starts the endpoint inside the program on `127.0.0.1`, port 8000, and the line `[ OK  ] Endpoint http://127.0.0.1:8000/payload serves <N> bytes` is written (`loader.py:241`). Is the address already taken by another program, the endpoint does not start, nothing is written about it, and the loader goes on.
5. `endpoint_address()` gives the address: the argument; else the first line of `endpoint.txt` next to the program, if that file exists; else the endpoint inside the program.
6. `[INFO ] GET <address>` (`loader.py:245`), then `fetch()` sends **one** `GET`: five seconds for the connection, ten for the answer. The request goes over HTTP, also when it goes to the endpoint inside the program.
7. The endpoint logs the request before it answers (`loader.py:89`): `[INFO ] 127.0.0.1 GET /payload 200 python-requests/<version>`.
8. The answer must be status 200 and JSON with the field `payload` in base64, and the bytes must not be empty. Then `[ OK  ] Payload from the endpoint: <N> bytes`.
9. `run()` does the five memory steps. With the demo payload, Windows' Calculator opens.
10. `[ OK  ] The payload thread has ended with code <n>`. The program ends with code 0, and the endpoint inside it ends with the program.

Every failure gives one line `[FAIL ] <reason>` on the error output and exit code 1. The program is never silent.

Observed on Linux on 2026-12-17, with no argument and no `endpoint.txt`, the same at two runs in a row. The banner comes first, then:

```
[ OK  ] Endpoint http://127.0.0.1:8000/payload serves 296 bytes
[INFO ] GET http://127.0.0.1:8000/payload
[INFO ] 127.0.0.1 GET /payload 200 python-requests/2.34.2
[ OK  ] Payload from the endpoint: 296 bytes
[FAIL ] The loader runs on 64-bit Windows only.
```

The five lines in their order: the endpoint's line, the request, the endpoint's line for the request, the payload, and on Linux the refusal of `run()`. On Windows the last line is expected to be `[ OK  ] The payload thread has ended with code <n>`, and Calculator open: the owner's test did not report the lines of the window.

The loader starts **no program of its own**. `loader.py` has no `subprocess`, no `startfile`, and the text `calc.exe` occurs once, in the comment above the demo payload: no code starts a program. Its imports are `argparse`, `base64`, `binascii`, `ctypes`, `hashlib`, `http.server`, `json`, `sys`, `threading`, `pathlib`, `requests` and `identity`. Calculator comes from the shellcode.

The five memory steps of `run()`:

| Step | Call | Line | What happens |
| --- | --- | --- | --- |
| 1 | `VirtualAlloc` | `loader.py:201` | Windows reserves memory and makes it readable and writable |
| 2 | `ctypes.memmove` | `loader.py:205` | The bytes are copied into it |
| 3 | `VirtualProtect` | `loader.py:207` | The memory becomes readable and executable |
| 4 | `CreateThread` | `loader.py:209` | A thread starts at the first byte of the memory. **The payload runs here** |
| 5 | `VirtualFree` | `loader.py:216` | The memory is released |

Say it like this: "One program. It serves the demo payload on its own endpoint, fetches it from there with `requests`, and makes Windows run it from the loader's own memory: allocate, copy, change the protection, run, free. The memory is writable or executable, never both at once. The loader starts no program itself. The shellcode opens Calculator."

## 2. `loader.py`, in the order of the file

### The constants

- `ABOUT` (`loader.py:36`) and `EXAMPLES` (`loader.py:41`): the sentences and the two examples of the help menu.
- `TIMEOUT` (`loader.py:44`): `(5, 10)`. Five seconds for the connection, ten for the answer. An endpoint that does not answer does not hold the loader.
- `ENDPOINT` (`loader.py:48`): `("127.0.0.1", 8000)`. The address of the endpoint inside the program: the loader serves the payload there and fetches it there. An address given as the argument or in `endpoint.txt` goes somewhere else.
- The numbers of the memory steps, `INFINITE` among them (`loader.py:68`). They are the values Windows has given these calls: `MEM_COMMIT` `0x1000`, `MEM_RESERVE` `0x2000`, `MEM_RELEASE` `0x8000`, `PAGE_READWRITE` `0x04`, `PAGE_EXECUTE_READ` `0x20`, and `INFINITE` `0xFFFFFFFF`, which means: wait without a time limit.
- `LoaderError` (`loader.py:71`): the exception for every error the user can fix. `main()` prints its message after `[FAIL ]` and ends with 1.

### The demo payload

`DEMO_PAYLOAD` (`loader.py:55`) holds the demo payload as 592 hex characters, so the file holds text, not the raw bytes. It is 296 bytes with the SHA-256 `8aa47dcf594680ceb9f7e68d8468065109f4b75388d884949a1568675a9b72b2`: Metasploit `windows/x64/exec` with `CMD=C:\Windows\System32\calc.exe`. Bytes 229 to 232 are changed to `E0 1D 2A 0A`, the hash of `ExitThread` as the shellcode itself computes it, so that the payload ends only its own thread. It opens Calculator and does nothing else.

The comment above the payload is the only place in the file where `calc.exe` is written. It documents what the shellcode does; it is not code.

### The endpoint inside the loader: `make_handler()` and `start_endpoint()`

On 2026-12-16 the endpoint was a program of its own, `endpoint_server.py`. Its code is now inside the loader, on Python's standard library (`http.server`).

`make_handler(payload)` (`loader.py:77`) makes the code that answers a request:

| Path | Answer |
| --- | --- |
| `/payload` | `{"payload": "<the payload in base64>"}` |
| `/` | `{"name": "NorthDetect Loader reference endpoint", "payload_url": "/payload", "bytes": 296, "sha256": "8aa47dcf..."}` |
| Anything else | 404 with `{"error": "not found"}` |

Every request is logged **before** the answer is sent, so the line is there as soon as the answer is (`loader.py:89`): `[INFO ] <address of the one who asks> GET <path> <status> <User-Agent>`. The loader asks only `/payload`.

`start_endpoint(payload)` (`loader.py:102`) starts the server on `ENDPOINT` (`loader.py:105`) with that handler, in a thread that runs in the background, and gives the server back. The endpoint lives as long as the program: when the program ends, the endpoint ends. Run the loader again, and the endpoint starts again (observed on Linux).

Does another program already listen on the address, then `start_endpoint()` gives up and returns nothing. No endpoint line is written, and `main()` asks the address it has anyway: whatever answers there decides. The refusal is observed in a test; the fetch from another program there is not tested.

Say it like this: "The loader brings its own endpoint: a small web server in a thread of the program. It answers `/payload` with the payload as JSON and logs every request before it answers."

### `endpoint_payload()`: the bytes to serve

`endpoint_payload()` (`loader.py:112`) gives the bytes that the endpoint inside will serve. Without `--payload` it is `DEMO_PAYLOAD`. With `--payload <file>` it is the content of the file. That is for the isolated lab only: the endpoint inside serves the file instead of the demo payload, and the loader runs it. A file that cannot be read gives `[FAIL ] The payload file can not be read: <path>` and exit code 1 (observed on Linux).

### The address: `endpoint_file()` and `endpoint_address()`

`endpoint_file()` (`loader.py:124`) gives the path of `endpoint.txt` next to the program. There are two cases. PyInstaller sets `sys.frozen` in a built program, and the function asks for it:

| The loader is | Then `endpoint.txt` is looked up next to |
| --- | --- |
| The script `loader.py` | `loader.py` itself (`__file__`) |
| The built `Kalkylator.exe` | The exe file (`sys.executable` is the exe file then) |

The file is optional: nothing ships it. Whoever wants another endpoint creates it and writes the address on the first line.

`endpoint_address()` (`loader.py:130`) gives the address that will be asked, in this order:

1. The argument, as it is.
2. Else the first line of `endpoint.txt`, if the file exists. It is read as UTF-8, with or without the mark of Notepad at the start (`utf-8-sig`); blanks around the text and further lines are ignored.
3. Else the endpoint inside the program.

An `endpoint.txt` that exists and is empty is an error: `[FAIL ] endpoint.txt is empty: write the address on one line`. The function does not check whether the address is valid. `fetch()` does, and refuses an address without `http://` or `https://`.

The lookup next to a real exe file: not reported by the owner, so not verified.

### `fetch()`: where `requests` is

`fetch()` (`loader.py:144`) is the teacher's addition of 2026-12-15. **`requests` is in one line**, `loader.py:147`:

```python
answer = requests.get(address, timeout=TIMEOUT)
```

One `GET`. Also to the endpoint inside the program the request goes over HTTP, through the network of the machine to `127.0.0.1:8000`: it is a real request, which is why the endpoint logs it with `python-requests` in the User-Agent. Nothing else leaves the computer: no body, no cookie, no name, nothing of the computer. `requests` reads the proxy settings of the environment (`HTTP_PROXY`, `HTTPS_PROXY`, `NO_PROXY`); nothing was tested with a proxy.

**What the answer must look like.** Status 200, and JSON with the field `payload`:

```
{"payload": "<the 296 bytes of the demo payload in base64>"}
```

The endpoint inside answers that with `Content-Type: application/json; charset=utf-8`. Why base64: JSON is text, and shellcode is bytes, among them bytes that cannot stand in a string. Base64 turns any bytes into letters, digits, `+`, `/` and `=`: four text characters for every three bytes. `make_handler()` makes that text, and `fetch()` turns it back.

`fetch()` checks the answer in this order:

| Step | Line | What must hold |
| --- | --- | --- |
| 1 | `loader.py:147` | `requests.get(...)` succeeds |
| 2 | `loader.py:158` | The status is 200 |
| 3 | `loader.py:161` | `answer.json()` gives JSON |
| 4 | | The field `payload` is text |
| 5 | `loader.py:168` | `base64.b64decode(field, validate=True)` succeeds: plain base64, nothing else |
| 6 | | The bytes are not empty |

**Every failure line.** All were observed on Linux. Each one is a `LoaderError`, and `main()` prints it after `[FAIL ]`:

| What goes wrong | Line on the error output |
| --- | --- |
| Address without `http://` or `https://` | `[FAIL ] Not a valid http:// or https:// address: <address>` |
| Certificate that the computer does not trust | `[FAIL ] The certificate of <address> is not trusted by this computer` |
| Nothing answers at the address (`loader.py:155`) | `[FAIL ] No endpoint answers at <address>` |
| Other error from `requests` | `[FAIL ] requests could not get <address>: <the text of requests>` |
| Status other than 200 | `[FAIL ] The endpoint answers with status <n>, not 200` |
| Answer that is not JSON | `[FAIL ] The answer is not JSON` |
| JSON without the field `payload` as text | `[FAIL ] The JSON has no field "payload" with text` |
| Field is not base64 | `[FAIL ] The field "payload" is not base64` |
| Field is empty | `[FAIL ] The field "payload" is empty` |

The first four lines come from `requests` itself: `fetch()` catches its exceptions and gives each group a line of its own. The user gets one line, never a traceback. The full table with the lines before each one is in [test-results.md](test-results.md).

**The security boundary.** The endpoint decides what runs. By default that is the endpoint inside the program, which serves the demo payload. An address given leads to another endpoint, and then that endpoint decides. The loader executes the bytes it gets, at every start, and checks nothing but their form: status, JSON, the field, base64, not empty. `https` with a certificate the computer trusts is the protection on the way. A certificate the computer does not trust fails, and there is no option that ignores certificate errors. Whoever can write in the program's folder can point the loader at another endpoint through `endpoint.txt`. Use an endpoint you run yourself, in the isolated lab.

Say it like this: "`requests.get` at line 147 sends one `GET`, also when the endpoint is the loader's own. The answer must be status 200 and JSON with the field `payload` in base64. Every mistake gives one line with `[FAIL ]`, and the loader has no fallback: without an endpoint that answers, nothing runs."

### `run()`: the five memory steps

**Verified.** `run()` (`loader.py:176`) needs 64-bit Windows. On the GitHub Windows runner, on 2026-12-17, it executed six harmless bytes, `mov eax, 42; ret`, in memory and gave the exit code 42: the five memory steps work. With the demo payload it ran in the owner's test the same day: `Kalkylator.exe` works as it should, and Calculator opens. From the source, `python loader.py` with the demo payload has not run on Windows.

The function starts with a guard. On any other system, or with a 32-bit Python, it raises `The loader runs on 64-bit Windows only.` (observed on Linux). Then `ctypes.WinDLL("kernel32")` gives the loader Windows' `kernel32.dll`, where the functions of the five steps live.

**Why `argtypes` and `restype` are set.** They tell `ctypes` how wide every argument is and how wide the answer is. Without them `ctypes` takes a 32-bit answer from `VirtualAlloc`, and an address above 4 GiB becomes wrong. `VirtualAlloc.restype = ctypes.c_void_p` says: the answer is a 64-bit pointer. `CreateThread.restype` says the same of the thread's handle. Every function gets its `argtypes`.

| Step | Line | Call | What happens |
| --- | --- | --- | --- |
| 1 | `loader.py:201` | `VirtualAlloc(None, len(payload), MEM_COMMIT \| MEM_RESERVE, PAGE_READWRITE)` | Ask Windows for as many bytes as the payload has. `None` lets Windows choose the address. The memory may be read and written, not executed. A `0` back means failure: the loader raises the error of Windows |
| 2 | `loader.py:205` | `ctypes.memmove(memory, payload, len(payload))` | Copy the bytes into the new memory |
| 3 | `loader.py:207` | `VirtualProtect(memory, len(payload), PAGE_EXECUTE_READ, ...)` | Change the protection to readable and executable. The memory is never writable and executable at the same time |
| 4 | `loader.py:209` | `CreateThread(None, 0, memory, None, 0, None)` | Start a thread whose start address is the first byte of the memory. **The payload runs here** |
| | `loader.py:212` | `WaitForSingleObject(thread, INFINITE)` | Wait until the thread has ended, without a time limit |
| | | `GetExitCodeThread(thread, ...)` | Read the exit code of the thread |
| 5 | `loader.py:216` | `VirtualFree(memory, 0, MEM_RELEASE)` | Release the memory, in a `finally` |

After that comes `CloseHandle(thread)`, and the function returns the exit code of the thread. `main()` prints it: `[ OK  ] The payload thread has ended with code <n>`. The exit code is whatever the shellcode leaves: `0` is not promised.

**Why a thread and a wait.**

- The shellcode is made to run as a thread. The demo payload ends by calling `ExitThread`, which ends only the thread it runs in. Had the loader called the memory as a function, `ExitThread` would have ended the loader's own thread: no last line, no memory released. With `CreateThread` the payload ends its own thread, and the loader goes on.
- The loader must not free the memory while the payload may still run in it. So it waits, with `WaitForSingleObject` and `INFINITE` (`loader.py:68`), until the thread has ended. Then it reads the exit code, frees the memory and prints the result.

**Why `finally`.** The memory is released on every way out after step 1. When `VirtualProtect` or `CreateThread` fails, the loader raises the error of Windows, and `finally` still runs `VirtualFree` (`loader.py:216`). No memory stays allocated. And because the loader waits for the thread first, the memory is never released under a running payload.

The errors of Windows are `OSError`s. That is why `main()` catches `(LoaderError, OSError)`: a failed `VirtualAlloc` would also give one `[FAIL ]` line and exit code 1. Not observed: no step has failed in any run.

Say it like this: "Allocate, copy, change the protection, run in a thread of its own, wait, free. The payload ends its own thread. The loader waits for that, reads the exit code and frees the memory, also when a step fails."

### `main()`: the command line and the order

`main()` (`loader.py:221`) reads the command line with `argparse`:

- one optional argument: any `http://` or `https://` address that answers with JSON. Without it, the first line of `endpoint.txt` next to the program, else the endpoint inside the program;
- `--payload <file>`: raw shellcode in a `.bin` file that the endpoint inside the program serves, for an isolated lab only. Without it the demo payload is served;
- `--version`: prints `loader.py 0.2.0` and ends. No banner;
- `--help`: the help menu. The banner is its first part, and the two examples stand at the end.

Then `print(banner())` (`loader.py:235`), and after it, in one `try` block, in this order:

| Line | What |
| --- | --- |
| | `endpoint_payload(args.payload)`: the bytes to serve |
| `loader.py:238` | `start_endpoint(served)`: the endpoint inside the program, in a thread |
| `loader.py:241` | `[ OK  ] Endpoint <address> serves <N> bytes`, when the endpoint started |
| | `endpoint_address(args.address, built_in)`: the address that will be asked |
| `loader.py:245` | `[INFO ] GET <address>` |
| | `fetch(address)`, then `[ OK  ] Payload from the endpoint: <N> bytes` |
| | `run(payload)` |

A `LoaderError` or an `OSError` gives `[FAIL ] <reason>` and exit code 1. Otherwise comes `[ OK  ] The payload thread has ended with code <n>` and exit code 0.

Why the lines come in order, although the endpoint writes from its own thread: `main()` makes standard output write every line at once, so the endpoint's line is out before the answer it belongs to.

Say it like this: "First the banner. Then the endpoint inside starts and says so. Then the address is chosen: the argument, `endpoint.txt`, or the endpoint inside. Then one `GET` with `requests`, and the bytes run in memory."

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

### `build_exe.py`: the program

`build_exe.py` (73 lines) builds `Kalkylator.exe` on Windows with PyInstaller.

- `PROGRAMS` (`build_exe.py:27`): `Kalkylator` from `loader.py`.
- `BuildError` (`build_exe.py:30`), `build()` (`build_exe.py:34`) and `main()` (`build_exe.py:51`).
- It runs on 64-bit Windows only. On any other system: `[FAIL ] Run this on 64-bit Windows: PyInstaller builds only for the system it runs on.` and exit code 1 (observed on Linux).
- It needs PyInstaller and requests: `python -m pip install pyinstaller requests`.
- It runs `python -m PyInstaller --onefile --clean --noconfirm --name Kalkylator loader.py`. The program comes to `dist/Kalkylator.exe`; the intermediate files go to `dist/build`.
- When PyInstaller fails, the last fifteen lines of its output are shown with `[FAIL ]`.

The program is a console program: one window with the banner and the lines. It was built on 2026-12-17 by the workflow `.github/workflows/build-exe.yml`, on a GitHub Windows runner, in eleven seconds: 13 194 016 bytes, not signed. The owner started it by hand in Windows the same day, the owner's test: it works as it should. The time it took to start and the lines of the window were not reported.

### `make_release.py`: the package

`make_release.py` (58 lines) makes the package the teacher downloads.

- `FILES` (`make_release.py:17`): `Kalkylator.exe` and `Readme.txt`.
- `ReleaseError` (`make_release.py:20`), `digest()` (`make_release.py:24`), `release()` (`make_release.py:28`) and `main()` (`make_release.py:45`).
- `python3 make_release.py` writes `windows/SHA256SUMS`, with LF line ends, in the form `sha256sum -c` reads, and makes `dist/northdetect-loader-0.2.0-win64.zip` with `Kalkylator.exe`, `Readme.txt` and `SHA256SUMS`.
- Without the program: `[FAIL ] Missing in windows: Kalkylator.exe. Build the program on 64-bit Windows first: python build_exe.py`, exit code 1 (observed on Linux).

There are two ways to build the program, with the same `build_exe.py`: on GitHub by hand, with `build-exe.yml` (the exe file comes back as an artifact), or on a 64-bit Windows machine with the two commands above. PyInstaller builds a different file each time: the same source gives the same program with another hash.

The package `northdetect-loader-0.2.0-win64.zip`, made with `make_release.py`, has been on the release `v0.2.0` since 2026-12-17. It holds `Kalkylator.exe`, `Readme.txt` and `SHA256SUMS`, and the folder `windows/` of the repository holds the same three files. The teacher downloads the ZIP under **Code → Download ZIP** or the package, and double-clicks `Kalkylator.exe`: one program, one window.

## 4. Questions the teacher may ask

| Question | Short answer | Show |
| --- | --- | --- |
| Where does the payload come from? | From an endpoint, over HTTP. By default from the endpoint inside the program, which serves the demo payload; any other endpoint by address | `loader.py:238` and `loader.py:245` |
| Where is `requests`? | In `fetch()`: one call, `requests.get(address, timeout=TIMEOUT)`. It sends one `GET` and gives the answer | `loader.py:147` |
| Where does the shellcode run? | In memory the loader itself asked Windows for, in the loader's own process, in a thread that starts at the first byte of that memory. Not from a file, and not as another program | `loader.py:201` and `loader.py:209` |
| Does the loader start `calc.exe`? | No. `loader.py` has no `subprocess` and no `startfile`. The text `calc.exe` occurs once, in the comment above the demo payload: it documents what the shellcode does. The shellcode starts Calculator itself: the demo payload is Metasploit `windows/x64/exec` with `CMD=C:\Windows\System32\calc.exe` | `loader.py:55` and `loader.py:209` |
| What goes over the network? | One `GET` with the headers `requests` makes: `Host`, `User-Agent`, `Accept-Encoding`, `Accept`, `Connection`. No body, no cookie, no name, nothing of the computer. Back comes JSON with the payload in base64. Also to the endpoint inside the program it is a real request over HTTP | `loader.py:147` and `loader.py:89` |
| What happens when no endpoint answers? | With an address where nothing listens: the line of the endpoint inside, `[INFO ] GET <address>`, then `[FAIL ] No endpoint answers at <address>`, and exit code 1. Five seconds for the connection, ten for the answer. There is no fallback: no Calculator | `loader.py:155` and `loader.py:44` |
| Why is there no window? | The owner's decision of 2026-12-16: one loader in Python with the teacher's requirements and nothing else. The Calculator that opens is the shellcode's. The loader shows only its console window with the banner and the lines. The example of the assignment, a program that looks like another program, is not built; that is a question for the teacher, see [assignment-requirements.md](assignment-requirements.md) | `loader.py:235` |
