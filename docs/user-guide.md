# User guide

How to run NorthDetect Loader from its source, how to build its Windows program, how to make the release package, how to test it safely in an isolated lab, and how to analyse what you built. The guide is written for someone who has not worked with loaders before.

The project is **one program, written in Python** (`loader.py`). It serves the demo payload on an endpoint **inside the program**, fetches it from there with the library `requests`, and runs the bytes in its own memory on 64-bit Windows. It has no window of its own and no fallback: the payload comes only from the endpoint that is asked.

The project is on GitHub since 2026-12-17: `jennie-cyber/northdetect-loader`. The program of the release, `Kalkylator.exe`, was built on GitHub the same day and is in the release `v0.2.0`. **The owner's test, a manual test in Windows on 2026-12-17, showed that it starts and works as it should**: the window shows its lines, and Calculator opens, started by the shellcode. From the source, what is verified on Windows was verified with six harmless bytes, not the demo payload. The state described here is that of 2026-12-17.

- [1. Rules before you start](#1-rules-before-you-start)
- [2. What you need](#2-what-you-need)
- [3. Run from the source](#3-run-from-the-source)
- [4. Build the program](#4-build-the-program)
- [5. Make the package](#5-make-the-package)
- [6. The endpoint and the address](#6-the-endpoint-and-the-address)
- [7. Test safely in the lab](#7-test-safely-in-the-lab)
- [8. Static analysis](#8-static-analysis)
- [9. Dynamic analysis](#9-dynamic-analysis)
- [10. Troubleshooting](#10-troubleshooting)
- [11. Release process](#11-release-process)
- [Licence](#licence)

## 1. Rules before you start

1. **Only your own systems, or systems with written permission.** A school's, a friend's or an employer's computer is not a lab.
2. **An isolated virtual machine on an isolated network.** No shared folders with the host, no access to other machines you care about. Take a snapshot before you start.
3. **Nobody runs a program without agreeing to it.** Do not send the file to anyone. Not by e-mail, not in a chat.
4. **No evasion.** Do not try to get the program past antivirus. Use the lab exception of [section 7](#7-test-safely-in-the-lab), in the lab machine only: add it before the files arrive and remove it afterwards.
5. **Only payloads you generated yourself and understand.** The demo payload opens Calculator, and that is enough for every exercise here.
6. **Only the owner publishes.** Nothing leaves the machine without the owner's approval.

## 2. What you need

| For | You need |
| --- | --- |
| The loader, from the source | Python 3.10 or later (that is what the code of the project needs; verified with 3.14.10 only), 64 bits, and the package `requests`. The endpoint is inside the loader and needs nothing more |
| The tests | `pytest` |
| `Kalkylator.exe` | Nothing but 64-bit Windows: the program is in the release `v0.2.0` and needs no Python |
| Building it on GitHub | Nothing on your machine: the workflow `build-exe.yml` does it, and the GitHub CLI (`gh`) fetches the program |
| Building it on one's own machine | 64-bit Windows with Python, PyInstaller and `requests`. PyInstaller builds only for the system it runs on |
| The package | Python 3: `make_release.py` needs nothing beyond the standard library |

The program is expected to need Windows 10 or later, because Python 3.14 needs it. The owner's test ran in Windows; the version was not reported.

Verified on Linux on 2026-12-17, in this environment: Kali Work-VM, kernel `7.2.15+kali-amd64`, x86_64, Python 3.14.10, `requests` 2.34.2, pytest 9.1.1. On a GitHub Windows runner the same day (`windows-2025`, Windows Server 2025): pytest 9.1.1 and `requests` 2.34.2. Install what is missing for the Python you use, for example:

```bash
python3 -m pip install requests pytest
```

The repository is public. Get it and run its tests before you build anything:

```bash
git clone https://github.com/jennie-cyber/northdetect-loader.git northdetect-loader
cd northdetect-loader
python3 -m pytest -q
```

Measured on the Work-VM on 2026-12-17: `41 passed, 1 skipped in 8.86 s`. The suite holds 33 test functions, 42 tests. The skipped test is `test_run_executes_bytes_in_memory_on_windows`: it needs Windows. On GitHub, on 2026-12-17 (run `50021005106`): Linux `41 passed, 1 skipped in 8.53s`, Windows `39 passed, 3 skipped in 12.06s`. On Windows three tests skip themselves, one of them because it would run the demo payload there. Four tests run bytes in memory on Windows, always the six harmless bytes `mov eax, 42; ret`, not the demo payload: `test_run_executes_bytes_in_memory_on_windows`, `test_main_serves_a_payload_of_ones_own`, `test_main_asks_the_address_it_is_given` and `test_the_script_runs_from_any_folder`. All four passed, so the five memory steps work on Windows. The demo payload is never run by a test.

## 3. Run from the source

**On Linux** (observed on 2026-12-17). One command:

```bash
python3 loader.py
```

The loader prints its banner and then:

```
[ OK  ] Endpoint http://127.0.0.1:8000/payload serves 296 bytes
[INFO ] GET http://127.0.0.1:8000/payload
[INFO ] 127.0.0.1 GET /payload 200 python-requests/2.34.2
[ OK  ] Payload from the endpoint: 296 bytes
[FAIL ] The loader runs on 64-bit Windows only.
```

Exit code 1. The first line is the endpoint inside the program. The third is that endpoint's line for the request of the loader itself: the same program serves the payload and fetches it. Linux shows the endpoint, the fetch and nothing more: the run ends before the memory steps. The loader can be run twice in a row; the endpoint starts again (observed).

Another endpoint as the argument, here one that does not answer (observed):

```bash
python3 loader.py http://127.0.0.1:9/payload
```

```
[ OK  ] Endpoint http://127.0.0.1:8000/payload serves 296 bytes
[INFO ] GET http://127.0.0.1:9/payload
[FAIL ] No endpoint answers at http://127.0.0.1:9/payload
```

The endpoint inside the program starts even when another address is given. The loader asks the address it was given.

**On Windows** (2026-12-17). From the source, the loader ran there only in the tests, on a GitHub Windows runner, and only with six harmless bytes: with `--payload` and a file of six bytes, with an address, and as a script from another folder. Each time it served the six bytes on its own endpoint, fetched them with `requests`, ran them in its own memory and ended with `[ OK  ] The payload thread has ended with code 42` and exit code 0. So the five memory steps work on Windows. The six bytes are `mov eax, 42; ret`: they open nothing. **`python loader.py` with the demo payload has not been run on Windows from the source**: the owner tested the exe file. That `Kalkylator.exe` opens Calculator is verified by the owner's test, a manual test in Windows on 2026-12-17 ([section 7](#7-test-safely-in-the-lab)).

To repeat the verified run in the lab, in PowerShell in the project folder:

```powershell
python -c "open(r'C:\labb\six.bin', 'wb').write(bytes([0xB8, 0x2A, 0, 0, 0, 0xC3]))"   # mov eax, 42; ret
python loader.py --payload C:\labb\six.bin
```

Expected: the banner, the endpoint's line with `serves 6 bytes`, the request, the endpoint's line for the request, `[ OK  ] Payload from the endpoint: 6 bytes` and `[ OK  ] The payload thread has ended with code 42`, then exit code 0. The tests saw these lines on a free port of their own; from the command line the port is `8000`. No Calculator opens: the six bytes are harmless bytes, not the demo payload.

`python3 loader.py --version` prints `loader.py 0.2.0` (observed). `--help` shows the banner as the first part of the help menu. The banner is printed at every start, except for `--version`. In a terminal the banner has colours; they were not seen on Windows and the owner did not report them.

## 4. Build the program

`Kalkylator.exe` is in the release `v0.2.0`. Build it only for a new version or a change of the source. There are two ways, with the same `build_exe.py`.

**On GitHub, by hand.** This is how the program of the release was built, on 2026-12-17.

1. Open the repository on GitHub and choose **Actions**.
2. Choose **Build Kalkylator.exe** on the left and press **Run workflow**.

The workflow `build-exe.yml` starts only by hand and runs on a Windows runner (`windows-2025`). It installs PyInstaller and `requests`, runs `build_exe.py`, prints the SHA-256 of the program in the step **Build**, and saves `dist/Kalkylator.exe` as the artifact `kalkylator` in the step **Save the program**. The program is not started on the runner.

3. When the run is green, fetch the program with the GitHub CLI. `<run>` is the number of the run:

```bash
gh run download <run> -n kalkylator
```

**On one's own 64-bit Windows machine**, in the project folder:

```powershell
py -m pip install pyinstaller requests
python build_exe.py
```

`build_exe.py` runs `python -m PyInstaller --onefile --clean --noconfirm --name Kalkylator loader.py`. The program lands in `dist/Kalkylator.exe`; the intermediate files go to `dist/build`. It is reported with an `[ OK ]` line, followed by its size.

In both ways, copy the program into `windows` next to `Readme.txt` before you make the package.

PyInstaller builds a different file each time: the same source gives the same program with another hash. Not measured here: the program was built once.

**The program of the release** was built on GitHub on 2026-12-17: run `50016209004`, on commit `4178437c78`, on `windows-2025` with Python 3.14.11, PyInstaller 6.22.3 and `requests` 2.34.2. The build took eleven seconds. The program is 13 194 016 bytes, SHA-256 `9ed9db79a5ce0403960c10134b477a28a12337beb3c477ab3d30d3f4c6f97652`: the same value was computed on the runner and on the Work-VM after the download. It is a console program (`PE32+ executable (console) x86-64, for MS Windows`), and it is not signed. **The owner's test, a manual test in Windows on 2026-12-17, showed that it starts and works as it should** ([section 7](#7-test-safely-in-the-lab)).

If PyInstaller fails, the last fifteen lines of its output are shown with `[FAIL ]`. The other lines the build can end with are in [section 10](#10-troubleshooting).

## 5. Make the package

```bash
python3 make_release.py
```

It takes `Kalkylator.exe` and `Readme.txt` from `windows/`, writes `windows/SHA256SUMS` (LF line ends, in the form `sha256sum -c` reads) and makes `dist/northdetect-loader-0.2.0-win64.zip` with `Kalkylator.exe`, `Readme.txt` and `SHA256SUMS`.

Without the program it ends with `[FAIL ] Missing in windows: Kalkylator.exe. Build the program on 64-bit Windows first: python build_exe.py` and exit code 1.

The package of the release was made on the Work-VM on 2026-12-17: 12 977 253 bytes, SHA-256 `63b2dea5f2c06c744956a9545866010626a2b67aa7a90399909ef9236f538542`. It holds `Kalkylator.exe` (13 194 016 B), `Readme.txt` (1 700 B) and `SHA256SUMS` (158 B). It was unpacked and checked: `sha256sum -c SHA256SUMS` gives `Kalkylator.exe: OK` and `Readme.txt: OK`.

The folder `windows/` in the repository holds the same three files, so the ZIP under **Code → Download ZIP** on GitHub holds them too. So the teacher downloads that ZIP or the package of the release, opens `windows/`, and double-clicks `Kalkylator.exe`: one program, one window.

## 6. The endpoint and the address

**The endpoint inside the program.** At every start the loader serves its payload on `127.0.0.1`, port `8000`, from a thread of its own, and fetches it from there over HTTP. Without an address it asks `http://127.0.0.1:8000/payload`. The endpoint answers:

| Request | Answer |
| --- | --- |
| `GET /payload` | `{"payload": "<the payload in base64>"}`; by default the demo payload |
| `GET /` | `{"name": "NorthDetect Loader reference endpoint", "payload_url": "/payload", "bytes": 296, "sha256": "8aa47dcf..."}` |
| Any other path | Status 404 with `{"error": "not found"}` |

The loader asks only `/payload`. Every request is logged **before** the answer is sent, so that the line is there as soon as the answer is: `[INFO ] <address of the one who asks> GET <path> <status> <User-Agent>`. The endpoint lives as long as the program and ends with it.

**When the address is taken.** If another program already listens on `127.0.0.1:8000`, the loader does not start its own endpoint, writes nothing about it, and goes on: it asks the address it has. Without an address that is `http://127.0.0.1:8000/payload`, where the other program listens, and whatever answers there decides what runs. The refusal is observed in a test; a fetch from another program there is not tested.

**Another endpoint.** Any endpoint can be used, without a new build, as long as JSON can be got from it. Its address is given as the argument, or written on the first line of `endpoint.txt` next to the program. **The file is optional, and the project ships none**: whoever wants another endpoint creates it. `endpoint_file()` (`loader.py:124`) finds the file next to the program: next to `loader.py` when the loader runs from the source, next to the exe file when it is built. It is read as UTF-8, with or without the mark of Notepad at the start, and the address is its first line. A file that exists and is empty is an error: `[FAIL ] endpoint.txt is empty: write the address on one line`.

The address must start with `http://` or `https://`. The endpoint must answer with status 200 and JSON: `{"payload": "<shellcode in base64>"}`. The field must be text, valid base64, and not empty.

**No fallback.** Without an answer from the address it asks, the loader writes one `[FAIL ]` line with the reason and ends with exit code 1. No payload in the file runs instead.

**The demo payload** is 296 bytes, SHA-256 `8aa47dcf594680ceb9f7e68d8468065109f4b75388d884949a1568675a9b72b2`: Metasploit `windows/x64/exec` with `CMD=C:\Windows\System32\calc.exe`, with bytes 229 to 232 changed to `E0 1D 2A 0A` so that the payload ends only its own thread. It opens Calculator and does nothing else. `loader.py` holds it as 592 hex characters (`loader.py:55`): text, not the raw bytes.

**A payload file of one's own**, for the isolated lab only: `python3 loader.py --payload last.bin`. The endpoint inside the program serves that file instead of the demo payload. A file that cannot be read: `[FAIL ] The payload file can not be read: <path>`, exit code 1. Before you use that, know this:

- The payload must be **x64 shellcode in raw format** (`msfvenom -f raw`), not a DLL or an EXE.
- The payload must **end its own thread**. The loader waits for the thread without a time limit: a payload that never ends keeps the loader waiting, and one that ends the process ends the loader at once.
- The payload must **not expect arguments or a socket**. It is started like a function with no arguments.
- **Nothing checks the payload**, at the endpoint or in the loader.
- **While the loader runs, any program on the machine can fetch the payload** from the endpoint inside it: `127.0.0.1:8000` answers anyone who asks there. That follows from the code. So a private payload is not private on that machine.

The project ships no endpoint program for another machine: the endpoint inside the loader answers only on `127.0.0.1`. An endpoint on another machine is a program of your own that answers with JSON. Not tested: `https`, an endpoint on another machine, and a proxy (`requests` reads `HTTP_PROXY`, `HTTPS_PROXY` and `NO_PROXY` from the environment). The lookup of `endpoint.txt` next to a real exe file has never run either: the owner's test did not report using one.

**The lab exception in Defender does not make a payload safe.** It only stops Defender from complaining about it.

## 7. Test safely in the lab

This is the lab checklist for a test of the downloaded program. The owner's test in Windows on 2026-12-17, a manual test, showed that the program starts and works as it should; how the test was done was not reported. What was not reported is still open: the lines the window showed, the version of Windows, what Defender did, the colours of the banner and the time the program took to start. The rules of [section 1](#1-rules-before-you-start) hold for every step. The Defender commands are the ones the project's instructions have used since 2026-12-06; they were not re-verified when this was written.

1. Make sure the machine is isolated, with an isolated network, and take a snapshot.
2. Create a folder for the test, for example `C:\labb`. Nothing else belongs in it.
3. Add the folder to Defender's exclusions **before** the files arrive. This is the smallest change that makes the test possible; it leaves the rest of the machine protected. In PowerShell as administrator:
   ```powershell
   Add-MpPreference -ExclusionPath C:\labb
   ```
   Defender detected the demo payload as `Trojan:Win64/Meterpreter.E` in the C programs that hold it as plain bytes. What Defender did with this file in the owner's test was not reported; Defender has not been tested on it.
4. Download into the folder and unpack there: the package `northdetect-loader-0.2.0-win64.zip` from the release `v0.2.0`, or the ZIP under **Code → Download ZIP**, whose folder `windows` holds the same three files.
5. Check that the files are the right ones. The values must equal those in `SHA256SUMS`; PowerShell prints them with capital letters:
   ```powershell
   Get-FileHash C:\labb\Kalkylator.exe -Algorithm SHA256
   Get-FileHash C:\labb\Readme.txt -Algorithm SHA256
   ```
6. Open `C:\labb` in Explorer and double-click `Kalkylator.exe`. Do it as an ordinary user, not as administrator.

The course is verified by the owner's test, a manual test in Windows on 2026-12-17: the window shows its lines, and Calculator opens. The lines themselves were not reported by the owner; they are expected as here. One window with the banner and:

```
[ OK  ] Endpoint http://127.0.0.1:8000/payload serves 296 bytes
[INFO ] GET http://127.0.0.1:8000/payload
[INFO ] 127.0.0.1 GET /payload 200 python-requests/2.34.2
[ OK  ] Payload from the endpoint: 296 bytes
[ OK  ] The payload thread has ended with code 0
```

The four first lines were observed on Linux on 2026-12-17, from the source. That Windows' own Calculator opens is verified by the owner's test: it is the shellcode's, the loader starts no program of its own. The number in the third line is the version of `requests`. The exit code of the thread is whatever the shellcode leaves; `0` is not promised, and the last line was not reported by the owner.

If the window has no `[ OK  ] Endpoint ...` line, another program has taken `127.0.0.1:8000`: see [section 10](#10-troubleshooting).

When the loader is started by a double-click, its lines are gone when the window closes. To read them, start the program from PowerShell instead:

```powershell
C:\labb\Kalkylator.exe
$LASTEXITCODE               # 0 when the payload thread has ended, 1 after a [FAIL ] line
```

**Write down what you see.** The owner's test did not report the lines of the window, the version of Windows, what Defender did, the colours of the banner or the start time: your notes close those points.

- the date, and the SHA-256 of the program you ran;
- the lines of the loader's window, and its exit code;
- the endpoint's line for the request, with its User-Agent. That line is the sign that the payload came from the endpoint inside the program;
- whether Calculator opened, and whether it was Windows' own Calculator;
- what Defender did, or that it did nothing;
- everything that differs from the expected lines. The observation wins.

**Clean up.** In the lab machine, in PowerShell as administrator:

```powershell
Remove-MpPreference -ExclusionPath C:\labb
Remove-Item C:\labb -Recurse
(Get-MpPreference).ExclusionPath
```

Expected: the last command prints nothing for `C:\labb`. Delete the downloaded ZIP and its unpacked files, and restore the snapshot if you want the machine as it was.

On the build machine, remove what you do not want to keep:

```bash
rm -rf dist/ .pytest_cache/ __pycache__/ tests/__pycache__/
```

## 8. Static analysis

Static analysis reads the file without running it. Everything here can be done before or after the exclusion. The full analysis is in [detection-analysis.md](detection-analysis.md).

**The source**, on any machine (observed on 2026-12-17):

```bash
grep -E '^(import|from) ' loader.py        # the imports
grep -c 'calc.exe' loader.py              # 1: the comment above DEMO_PAYLOAD
grep -cE 'subprocess|startfile' loader.py # 0
grep -oE 'VirtualAlloc|VirtualProtect|CreateThread|VirtualFree' loader.py | sort | uniq -c
```

Expected:

- The imports are `argparse`, `base64`, `binascii`, `ctypes`, `hashlib`, `http.server`, `json`, `sys`, `threading`, `pathlib`, `requests` and `identity`. The server is `http.server`: the program opens a listening socket.
- `1` for `calc.exe`: the text occurs once, in the comment above `DEMO_PAYLOAD` (`loader.py:55`); no code starts a program. `0` for `subprocess` and `startfile`.
- The names of the Windows functions, each with a count: text, which `ctypes` looks up in `kernel32.dll` at run time.
- No shellcode bytes as bytes: the demo payload is 592 hex characters (`loader.py:55`). The bytes that run come from the answer of the endpoint, decoded at run time (`base64.b64decode(...)`, `loader.py:168`).

**The built program** (observed on the Work-VM on 2026-12-17, without running it):

```bash
ls -l Kalkylator.exe
sha256sum Kalkylator.exe
file Kalkylator.exe
strings -n 6 Kalkylator.exe | grep -c -F 'calc.exe'
```

- 13 194 016 bytes; SHA-256 `9ed9db79a5ce0403960c10134b477a28a12337beb3c477ab3d30d3f4c6f97652`; `PE32+ executable (console) x86-64, for MS Windows`.
- The counts of the search for plain text of six characters or more (`strings -n 6`):

| Search for | Lines found |
| --- | --- |
| `calc.exe` | 0 |
| The first bytes of the demo payload as hex text (`fc4883e4f0`) | 0 |
| `python-requests` | 0 |
| `NorthDetect` | 0 |
| `VirtualAlloc` | 0 |
| `VirtualProtect` | 1 |
| `CreateThread` | 1 |

What it shows: PyInstaller packs the Python code compressed, so the source is not plain text in the file. Neither the comment with `calc.exe`, nor the hex text of the demo payload, nor the name of the tool is to be read. Two names of kernel functions occur once each; where they come from was not examined. The demo payload is in the file as hex text inside the packed code, not as the raw bytes: a signature for the raw bytes cannot match it. That follows from the code; no scanner has been run on the file.

In the lab machine, in PowerShell:

```powershell
(Get-Item C:\labb\Kalkylator.exe).Length
Get-AuthenticodeSignature C:\labb\Kalkylator.exe | Format-List Status
```

Expected: `13194016`, and `NotSigned`: the program is not signed.

Let Defender look, without removing the file. `-DisableRemediation` leaves the file in place:

```powershell
$mp = "$env:ProgramFiles\Windows Defender\MpCmdRun.exe"
& $mp -Scan -ScanType 3 -File C:\labb\Kalkylator.exe -DisableRemediation
$LASTEXITCODE
```

Write down the threat name and the exit code. Nothing is known in advance: **Defender has not been run on the Python loader, on `Kalkylator.exe` or on the package.** Its one detection in this project is `Trojan:Win64/Meterpreter.E` on 2026-12-06, on the C programs that hold the demo payload as plain bytes.

## 9. Dynamic analysis

Dynamic analysis looks at the program while it runs. Do this after the exclusion is in place. **The owner's test, a manual test in Windows on 2026-12-17, saw `Kalkylator.exe` start and Calculator open; nothing else was reported.** The process, the threads, the listener and the memory, as tools show them, have not been seen with the built program. What else has been seen on Windows was seen from the source, on a GitHub Windows runner, with six harmless bytes that open nothing ([section 3](#3-run-from-the-source)). Everything below is expected from the code. If a result differs, the observation wins: write it down.

The loader is a console program that ends when the payload thread has ended, so its process lives only for a moment. Look while it runs, or read what Windows recorded.

**Processes.** Open Task Manager on the Details tab (or Process Explorer) while the loader runs. Expected: `Kalkylator.exe`, and then `Calculator` or `calc.exe`, started by the shellcode inside the loader's process. In Process Explorer the child's parent is the loader.

**Process creation events.** The parent is recorded when the child starts, so this can be read after the loader has ended. In PowerShell as administrator, before you start the loader:

```powershell
Register-CimIndicationEvent -Query "SELECT * FROM Win32_ProcessStartTrace" -SourceIdentifier ps
```

Start the loader, wait two seconds, then:

```powershell
Get-Event -SourceIdentifier ps | ForEach-Object { $_.SourceEventArgs.NewEvent } |
  Format-Table ProcessName, ProcessID, ParentProcessID
Unregister-Event -SourceIdentifier ps
```

Expected: one row for `Kalkylator.exe` and one for `calc.exe` (on Windows 10 and 11 probably also the Calculator app process), with the loader's `ProcessID` as `ParentProcessID`. The loader's own code starts no program (section 8): the shellcode does, from inside the loader's process.

**The listener and the connection.** While the loader runs, the same process listens on `127.0.0.1:8000` and connects to it: the endpoint inside the program, and the request of the loader to it. Read-only, in PowerShell:

```powershell
Get-NetTCPConnection -LocalPort 8000 | Format-Table LocalAddress, LocalPort, State, OwningProcess
```

Expected: one row with `127.0.0.1`, `8000`, `Listen` and the loader's process ID; while the request lasts, one more row for the connection from the same process. Not observed. After the program has ended, nothing listens there.

**The thread and the memory.** While the loader runs, the process has the main thread and a thread for the endpoint. `run()` runs in the main thread. It allocates private memory, copies the bytes into it and makes it readable and executable (`VirtualProtect`, `loader.py:207`), then starts the payload thread at the start of that memory (`CreateThread`, `loader.py:209`): a thread whose start address lies outside every module, in memory that became executable. The main thread waits for it (`WaitForSingleObject`, `loader.py:212`). When the thread has ended, the memory is released (`VirtualFree`, `loader.py:216`) and the program ends. So the **Threads** and **Memory** tabs of Process Explorer show it only during the run, and a look afterwards finds none of it. To see the moment itself you need a debugger that stops the loader during the run, or a trace of memory and thread events (Sysmon or an EDR, if the course provides one).

**The request.** The endpoint's line for the request is the third line of the window. Observed from the source: `[INFO ] 127.0.0.1 GET /payload 200 python-requests/2.34.2`. With `Kalkylator.exe` the lines of the window were not reported by the owner. The request is one `GET` with `User-Agent: python-requests/2.34.2`: no body, no cookie, no name, nothing of the computer. The headers, as the endpoint received them on 2026-12-16, are in the [network view](detection-analysis.md#network-view). The request goes over HTTP, also to the endpoint inside the program. On the loopback address a packet capture is expected to show the same headers, and the answer with the payload as base64 in clear text: not observed.

**Defender's view.** `Get-MpThreat` lists the threats Defender has registered, and `Get-MpThreatDetection` its protection history. Write down what they show: what Defender did in the owner's test was not reported, and Defender has not been tested on the Python loader.

## 10. Troubleshooting

Every failure of the loader gives one `[FAIL ]` line on the error output and exit code 1; the program is never silent.

| Line | Cause | What to do |
| --- | --- | --- |
| `[INFO ] GET <address>`, then `[FAIL ] Not a valid http:// or https:// address: <address>` | The address does not start with `http://` or `https://` | Give the full address, for example `http://127.0.0.1:8000/payload`. Check the argument and the first line of `endpoint.txt` |
| `[INFO ] GET <address>`, then `[FAIL ] No endpoint answers at <address>` | Nothing listens at the address given: what should answer does not run, or the address is wrong. The loader waits five seconds for the connection and ten for the answer | Start what should answer there, or give another address. Without an address the endpoint inside the program is asked |
| `[FAIL ] The endpoint answers with status 404, not 200` | The endpoint answers, but not on that path. Any other status than 200 is named in the line | The endpoint inside the program answers on `/payload`; `GET /` shows what it serves |
| `[FAIL ] The answer is not JSON` | The address answers with something else than JSON | Look at the answer, for example in a browser, and use an address that answers with JSON |
| `[FAIL ] The JSON has no field "payload" with text` | The JSON has no field `payload`, or its value is not text | The answer must look like `{"payload": "<shellcode in base64>"}` |
| `[FAIL ] The field "payload" is not base64` | The field holds characters that are not base64 | Serve the payload as base64, as the endpoint inside the program does |
| `[FAIL ] The field "payload" is empty` | The field is empty, so there are no bytes to run | The endpoint must serve at least one byte |
| `[FAIL ] endpoint.txt is empty: write the address on one line` | An `endpoint.txt` next to the program exists but holds no text. The project ships none; someone created it | Write the address on one line, or remove the file: then the endpoint inside the program is asked |
| `[FAIL ] The certificate of <address> is not trusted by this computer` | An `https://` address whose certificate the computer does not trust | Use a certificate the computer trusts, or an `http://` address in the isolated lab. The loader has no option to accept such a certificate. `https` is not tested |
| `[FAIL ] requests could not get <address>: <the text of requests>` | Another error from the library `requests` | Read the text of `requests` at the end of the line: it is the library's own message |
| `[FAIL ] The payload file can not be read: <path>` | `--payload` names a file that cannot be read | Give a path to a file that exists and can be read |
| `[FAIL ] The loader runs on 64-bit Windows only.` | The loader runs on another system than 64-bit Windows. On Linux it comes after the payload was fetched | Run it on 64-bit Windows. On Linux this line is the expected end of a run |

Without a `[FAIL ]` line, and in the other tools of the project:

| What you see | Cause | What to do |
| --- | --- | --- |
| The window has no `[ OK  ] Endpoint ...` line | Another program already listens on `127.0.0.1:8000`. The loader did not start its own endpoint, wrote nothing about it, and asks `http://127.0.0.1:8000/payload` there: whatever answers decides what runs. The refusal is observed in a test; a fetch from another program there is not tested | Find the other program (`Get-NetTCPConnection -LocalPort 8000`) and stop it in the lab, or give another address as the argument |
| The loader's lines are right, but Calculator does not open | Not known. The owner's test in Windows on 2026-12-17 showed that the program works as it should, but the version of Windows and the lines of the window were not reported | Write down the lines, the exit code and the version of Windows, and tell the owner |
| The run of **Build Kalkylator.exe** on GitHub is red | PyInstaller failed on the runner | Read the end of the output in the log of the run, in the step **Build**. The program is not built |
| `[FAIL ] Run this on 64-bit Windows: PyInstaller builds only for the system it runs on.` (exit code 1) | `build_exe.py` on another system than 64-bit Windows | Build on 64-bit Windows, or on GitHub |
| `[FAIL ] PyInstaller is missing. Run: python -m pip install pyinstaller requests` | PyInstaller is not installed for that Python | `py -m pip install pyinstaller requests` |
| `[FAIL ]` followed by the last fifteen lines of PyInstaller's output | PyInstaller failed, and the program is not built | Read the end of the output |
| `[FAIL ] Missing in windows: Kalkylator.exe. Build the program on 64-bit Windows first: python build_exe.py` | `make_release.py` without the program in `windows/` | Build it (section 4) and copy it into `windows/` |
| A test prints `s` instead of `.` | The test needs Windows, or it is one of the three that skip themselves on Windows | Expected: `1 skipped` on Linux, `3 skipped` on Windows |

## 11. Release process

Only the project owner publishes. This is how version 0.2.0 was published, on 2026-12-17, after the owner's approval. The next version follows the same steps.

1. **Version.** `VERSION` (`identity.py:16`) is `0.2.0`, and the name of the package follows it. [CHANGELOG.md](../CHANGELOG.md) tells what changed.
2. **Tests.** `python3 -m pytest -q` must pass. On the Work-VM, on 2026-12-17: `41 passed, 1 skipped`.
3. **Push the source, the tests and the documents** to `main`: commit `4178437c78`. The push started the workflow `tests.yml` (run `50016128126`). Its Windows job passed with `39 passed, 3 skipped in 10.26s`. Its Linux job stayed in GitHub's queue for fourteen minutes and was cancelled. The workflow then got `ubuntu-latest` instead of `ubuntu-2025`, and it starts nothing on a push that changes documents only.
4. **Build the program on GitHub, by hand** ([section 4](#4-build-the-program)): run `50016209004`, on commit `4178437c78`.
5. **Fetch the program and copy it into `windows/`**, next to `Readme.txt`:
   ```bash
   gh run download 50016209004 -n kalkylator
   ```
   The SHA-256 computed on the Work-VM after the download was the one the runner had printed.
6. **The package.** `python3 make_release.py` on the Work-VM gave the ZIP of 12 977 253 bytes. It was unpacked and checked with `sha256sum -c SHA256SUMS`: `Kalkylator.exe: OK` and `Readme.txt: OK`.
7. **Commit and push** the program in `windows/`, `SHA256SUMS` and the documents:
   ```bash
   git commit -m "NorthDetect Loader <version>"
   git push
   ```
   This push started run `50021005106` of the tests, on commit `e3c78b813e`: both jobs passed, Linux with `41 passed, 1 skipped in 8.53s` and Windows with `39 passed, 3 skipped in 12.06s`.
8. **Replace the package on the release `v0.2.0`**, remove the reference package of the C version, and replace the release text and the description under **About**. The commands are in [release-notes.md](release-notes.md#release-notes-for-v020). Done on 2026-12-17. Then the ZIP under **Code → Download ZIP** and the package of the release were downloaded without an account and checked: the ZIP holds `windows/` with the three files, `sha256sum -c SHA256SUMS` gave two times `OK`, and the package gave its SHA-256.
9. **The test of the download. Done on 2026-12-17: the owner's test, a manual test in Windows.** The program starts and works as it should, as in [section 7](#7-test-safely-in-the-lab). The version of Windows, the lines of the window and what Defender did were not reported.

## Licence

No licence has been chosen for the repository. Until one is, all rights are reserved.

