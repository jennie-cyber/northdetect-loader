# User guide

How to run NorthDetect Loader from its source, how to build its two Windows programs, how to make the release package, how to test it safely in an isolated lab, and how to analyse what you built. The guide is written for someone who has not worked with loaders before.

The project is **one loader, written in Python** (`loader.py`). It fetches shellcode from a REST endpoint with the library `requests` and runs the bytes in its own memory on 64-bit Windows. It has no window of its own and no fallback: the payload comes only from the endpoint.

**The two programs of the release, `Kalkylator.exe` and `Endpoint.exe`, are not built yet, and the package does not exist yet.** Sections 4 and 5 describe how to make them. Everything this guide says about the two programs is expected from the code until the owner has run them in the Windows VM.

- [1. Rules before you start](#1-rules-before-you-start)
- [2. What you need](#2-what-you-need)
- [3. Run from the source](#3-run-from-the-source)
- [4. Build the two programs](#4-build-the-two-programs)
- [5. Make the package](#5-make-the-package)
- [6. The address and the endpoint](#6-the-address-and-the-endpoint)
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
| The loader and the reference endpoint, from the source | Python 3.10 or later (that is what the code of the project needs; verified with 3.14.10 only), 64 bits, and for the loader the package `requests`. The endpoint needs no third-party module |
| The tests | `pytest` |
| `Kalkylator.exe` and `Endpoint.exe` | 64-bit Windows with Python, PyInstaller and `requests`. PyInstaller builds only for the system it runs on |
| The package | Python 3: `make_release.py` needs nothing beyond the standard library |

The two exe files are expected to need Windows 10 or later, because Python 3.14 needs it. That is expected, not tested.

Verified on Linux on 2026-12-16, in this environment: Kali Work-VM, kernel `7.2.15+kali-amd64`, x86_64, Python 3.14.10, `requests` 2.34.2, pytest 9.1.1. Install what is missing for the Python you use, for example:

```bash
python3 -m pip install requests pytest
```

**Nothing is published yet.** The owner tests the two programs in the Windows VM first and approves the push after that. Until then GitHub holds the C programs of version 0.2.0, so take the project folder from the owner, and run its tests before you build anything:

```bash
python3 -m pytest -q
```

Measured on Linux on 2026-12-16: `40 passed, 1 skipped in 7.18 s`. The suite holds 31 test functions, 41 tests. The skipped test is `test_run_executes_bytes_in_memory_on_windows`: it needs Windows. On Windows three tests skip themselves, and the suite is expected to give `38 passed, 3 skipped`: expected, not measured. The demo payload is never run by a test: it is fetched over HTTP on the loopback address and compared as bytes. The two tests that run bytes in memory use six harmless bytes, `mov eax, 42; ret`.

## 3. Run from the source

**On Linux** (observed on 2026-12-16). Two terminals in the project folder:

```bash
python3 endpoint_server.py      # terminal 1: the reference endpoint; let it run
python3 loader.py               # terminal 2: the address from endpoint.txt next to loader.py
```

The loader prints its banner and then:

```
[INFO ] GET http://127.0.0.1:8000/payload
[ OK  ] Payload from the endpoint: 296 bytes
[FAIL ] The loader runs on 64-bit Windows only.
```

Exit code 1. Linux shows the fetch and nothing more: the run ends before the memory steps. The endpoint's window shows one line for the request, `[INFO ] 127.0.0.1 GET /payload 200 python-requests/2.34.2`, and no banner.

The project holds `endpoint.txt` in its root, next to `loader.py`, with the same bytes as `windows/endpoint.txt`; a test keeps the two files equal. Without an argument the loader reads the address from that file. With an argument, for example `python3 loader.py http://127.0.0.1:8000/payload`, the argument wins.

**On Windows** (expected from the code; not observed):

```powershell
python endpoint_server.py
python loader.py
```

After the two first lines, `[ OK  ] The payload thread has ended with code 0` is expected, and Calculator open. The exit code of the thread is whatever the shellcode leaves; `0` is not promised. **`run()` has never executed anywhere**: the five memory steps have not been run, on Windows or anywhere else.

`python3 loader.py --version` prints `loader.py 0.2.0` (observed). `--help` shows the banner as the first part of the help menu. The banner is printed at every start, except for `--version`. In a terminal the banner has colours; they were not seen on Windows.

## 4. Build the two programs

Build on 64-bit Windows, in the project folder:

```powershell
py -m pip install pyinstaller requests
python build_exe.py
```

`build_exe.py` runs `python -m PyInstaller --onefile --clean --noconfirm --name Kalkylator loader.py`, and the same with `--name Endpoint endpoint_server.py`. The programs land in `dist/Kalkylator.exe` and `dist/Endpoint.exe`; the intermediate files go to `dist/build`. Each program is reported with an `[ OK ]` line, followed by its size. Both are console programs: a window with the banner and the lines opens.

Then copy the two programs from `dist` into `windows`, next to `endpoint.txt` and `Readme.txt`:

```powershell
Copy-Item dist\Kalkylator.exe, dist\Endpoint.exe windows\
```

**The two programs are not built yet.** PyInstaller has not run. Their size, their start time and their behaviour are unknown, and nobody has run them. In the built loader, `--version` is expected to say `Kalkylator.exe 0.2.0`: not observed.

If PyInstaller fails, the last fifteen lines of its output are shown with `[FAIL ]`. The other lines the build can end with are in [section 10](#10-troubleshooting).

## 5. Make the package

```bash
python3 make_release.py
```

It takes the four files of `windows/` (`Kalkylator.exe`, `Endpoint.exe`, `endpoint.txt`, `Readme.txt`), writes `windows/SHA256SUMS` (LF line ends, in the form `sha256sum -c` reads) and makes `dist/northdetect-loader-0.2.0-win64.zip` with the four files and `SHA256SUMS`. It prints the path of the ZIP, its size and its SHA-256.

Without the two programs it ends with `[FAIL ] Missing in windows: Kalkylator.exe, Endpoint.exe. Build the two programs on 64-bit Windows first: python build_exe.py` and exit code 1. **That is the state of the repository today: the package does not exist yet.**

The folder `windows/` in the repository is what the ZIP under **Code → Download ZIP** on GitHub holds. So the teacher downloads that ZIP, opens `windows/`, and double-clicks `Endpoint.exe` and then `Kalkylator.exe`.

## 6. The address and the endpoint

**`endpoint.txt`** holds one line, the address the loader asks. In the package it is `http://127.0.0.1:8000/payload`: the endpoint on the same machine. `endpoint_file()` (`loader.py:48`) finds the file next to the program: next to `loader.py` when the loader runs from the source, next to the exe file when it is built. The file is read as UTF-8, with or without the mark of Notepad at the start; blanks around the text and further lines are ignored. An address given as the argument wins over the file.

The address must start with `http://` or `https://`. Any endpoint can be used, without a new build. It must answer with status 200 and JSON: `{"payload": "<shellcode in base64>"}`. The field must be text, valid base64, and not empty.

**No fallback.** The payload comes only from the endpoint. Without an answer the loader writes one `[FAIL ]` line with the reason and ends with exit code 1.

**The reference endpoint**, `endpoint_server.py`, needs Python's standard library only. Its default address is `127.0.0.1` and its port `8000`. It answers `GET /payload` with the payload as JSON, `GET /` with the name, the size and the SHA-256 of the payload, and any other path with status 404: the table is in [architecture.md](architecture.md#the-request-and-the-answer). The loader asks only `/payload`. Every request is logged **before** the answer is sent, so that the line is there as soon as the answer is: `[INFO ] <address of the one who asks> GET <path> <status> <User-Agent>`. The start line is `[ OK  ] Endpoint http://127.0.0.1:8000/payload serves 296 bytes. Ctrl+C stops it.` Its console stays open and shows the lines, also as `Endpoint.exe`. It prints no banner.

**The demo payload** is 296 bytes, SHA-256 `8aa47dcf594680ceb9f7e68d8468065109f4b75388d884949a1568675a9b72b2`: Metasploit `windows/x64/exec` with `CMD=C:\Windows\System32\calc.exe`, with bytes 229 to 232 changed to `E0 1D 2A 0A` so that the payload ends only its own thread. It opens Calculator and does nothing else. `endpoint_server.py` holds it as 592 hex characters (`endpoint_server.py:32`): text, not the raw bytes.

**An endpoint on another machine:** start it there with `python3 endpoint_server.py --host <address>`, and put `http://<address>:8000/payload` in `endpoint.txt`. `--port` changes the port. Not tested: `https`, an endpoint on another machine, and a proxy (`requests` reads `HTTP_PROXY`, `HTTPS_PROXY` and `NO_PROXY` from the environment).

**A payload file of one's own**, for the isolated lab only: `python3 endpoint_server.py --payload last.bin`. The file holds raw shellcode and is served byte for byte. Before you use that, know this:

- The payload must be **x64 shellcode in raw format** (`msfvenom -f raw`), not a DLL or an EXE.
- The payload must **end its own thread**. The loader waits for the thread without a time limit: a payload that never ends keeps the loader waiting, and one that ends the process ends the loader at once.
- The payload must **not expect arguments or a socket**. It is started like a function with no arguments.
- **Nothing checks the payload**, at the endpoint or in the loader.
- A file that does not exist: `[FAIL ] The payload file does not exist: <path>`, exit code 2.

**The lab exception in Defender does not make a payload safe.** It only stops Defender from complaining about it.

## 7. Test safely in the lab

The rules of [section 1](#1-rules-before-you-start) hold for every step. The Defender commands below are the ones the project's instructions have used since 2026-12-06; they were not re-verified today.

1. Make sure the machine is isolated, with an isolated network, and take a snapshot.
2. Create a folder for the test, for example `C:\labb`. Nothing else belongs in it.
3. Add the folder to Defender's exclusions **before** the files arrive. This is the smallest change that makes the test possible; it leaves the rest of the machine protected. In PowerShell as administrator:
   ```powershell
   Add-MpPreference -ExclusionPath C:\labb
   ```
   Defender detected the demo payload as `Trojan:Win64/Meterpreter.E` in the C programs that hold it as plain bytes. Whether it reacts to these files is not tested.
4. Put the five files of the package into the folder: unpack the ZIP there, or copy them from `windows/` of the repository, for example with `scp` from a PowerShell window in the machine. Replace `user` and `kali-host` with the user name and the address of your build machine:
   ```powershell
   scp user@kali-host:northdetect-loader/windows/* C:\labb\
   ```
5. Check that the copy is complete. The values must equal those in `SHA256SUMS`:
   ```powershell
   Get-FileHash C:\labb\Kalkylator.exe -Algorithm SHA256
   Get-FileHash C:\labb\Endpoint.exe -Algorithm SHA256
   ```
6. Open `C:\labb` in Explorer and double-click `Endpoint.exe`, then `Kalkylator.exe`. Do it as an ordinary user, not as administrator.

Expected, from the code; not observed on Windows:

- `Endpoint.exe`: a console window with the line `[ OK  ] Endpoint http://127.0.0.1:8000/payload serves 296 bytes. Ctrl+C stops it.` It prints no banner and stays open.
- `Kalkylator.exe`: a console window with the banner, `[INFO ] GET http://127.0.0.1:8000/payload`, `[ OK  ] Payload from the endpoint: 296 bytes` and `[ OK  ] The payload thread has ended with code 0`. Then the program has ended and the window closes.
- Windows' own Calculator opens. It is the shellcode's: the loader starts no program of its own.
- The endpoint's window prints one line for the request: `[INFO ] 127.0.0.1 GET /payload 200 python-requests/2.34.2`. The number is the version of `requests`.

The exit code of the thread is whatever the shellcode leaves; `0` is not promised.

When the loader is started by a double-click, its lines are gone when the window closes. To read them, start both programs from PowerShell instead:

```powershell
C:\labb\Endpoint.exe        # one window; let it run
C:\labb\Kalkylator.exe      # another window
$LASTEXITCODE               # 0 when the payload thread has ended, 1 after a [FAIL ] line
```

**Write down what you see.** Nobody has run the Python loader on Windows yet, so your notes are the evidence:

- the date, and the SHA-256 of the two programs you ran;
- the lines of the loader's window, and its exit code;
- the endpoint's line for the request, with its User-Agent. That line is the sign that the payload came from the endpoint;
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

**The source**, on any machine (observed on 2026-12-16):

```bash
grep -E '^(import|from) ' loader.py        # the imports
grep -c 'calc.exe' loader.py              # 0
grep -cE 'subprocess|startfile' loader.py # 0
grep -oE 'VirtualAlloc|VirtualProtect|CreateThread|VirtualFree' loader.py | sort | uniq -c
```

Expected:

- The imports are `argparse`, `base64`, `binascii`, `ctypes`, `sys`, `pathlib`, `requests` and `identity`.
- `0` for `calc.exe`, and `0` for `subprocess` and `startfile`: the loader has no function that starts a program.
- The names of the Windows functions, each with a count: text, which `ctypes` looks up in `kernel32.dll` at run time.
- No shellcode bytes anywhere in the file. The payload arrives from the endpoint and is decoded at run time (`base64.b64decode(...)`, `loader.py:93`).

**The built programs**, in the lab machine. **They are not built yet**, so no value is known; each point says what the code leads you to expect.

```powershell
# Size, and whether the file is signed
(Get-Item C:\labb\Kalkylator.exe).Length
Get-AuthenticodeSignature C:\labb\Kalkylator.exe | Format-List Status

# The loader: the name of a kernel function as text, and calc.exe
$b = [IO.File]::ReadAllBytes('C:\labb\Kalkylator.exe')
[Text.Encoding]::ASCII.GetString($b).IndexOf('VirtualAlloc')
[Text.Encoding]::ASCII.GetString($b).IndexOf('calc.exe')

# The endpoint: the demo payload as hex text, and as raw bytes
$b = [IO.File]::ReadAllBytes('C:\labb\Endpoint.exe')
[Text.Encoding]::ASCII.GetString($b).IndexOf('fc4883e4f0')
[Text.Encoding]::GetEncoding(28591).GetString($b).IndexOf(([string][char]0xFC + [char]0x48 + [char]0x83 + [char]0xE4 + [char]0xF0))
```

Expected:

- The signature: `NotSigned`. The two programs are not signed.
- `Kalkylator.exe`: the names of the kernel functions are text in the built program: expected, not observed. `calc.exe` is not in the loader: expected `-1`, not observed.
- `Endpoint.exe`: the demo payload is in `endpoint_server.py` as 592 hex characters (`endpoint_server.py:32`), so the file holds text and not the raw bytes. A search for the raw bytes (`FC 48 83 E4 F0` is the start of the payload) is expected to give `-1`: a signature for the raw bytes cannot match the file. This follows from the code, not from a scan. Write down what the search for the hex text gives: the built file has not been examined.

Let Defender look, without removing the file. `-DisableRemediation` leaves the file in place:

```powershell
$mp = "$env:ProgramFiles\Windows Defender\MpCmdRun.exe"
& $mp -Scan -ScanType 3 -File C:\labb\Kalkylator.exe -DisableRemediation
$LASTEXITCODE
```

Then the same on `Endpoint.exe`. Write down the threat name and the exit code for each. Nothing is known in advance: **Defender has not been run on the Python loader, on `Kalkylator.exe` or on `Endpoint.exe`.** Its one detection in this project is `Trojan:Win64/Meterpreter.E` on 2026-12-06, on the C programs that hold the demo payload as plain bytes.

## 9. Dynamic analysis

Dynamic analysis looks at the program while it runs. Do this after the exclusion is in place. **None of it has been measured with the Python loader.** Everything below is expected from the code. If a result differs, the observation wins: write it down.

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

**The thread and the memory.** `run()` runs in the main thread of the loader. It allocates private memory, copies the bytes into it and makes it readable and executable (`VirtualProtect`, `loader.py:132`), then starts a second thread at the start of that memory (`CreateThread`, `loader.py:134`): a thread whose start address lies outside every module, in memory that became executable. The main thread waits for it (`WaitForSingleObject`, `loader.py:137`). When the thread has ended, the memory is released (`VirtualFree`, `loader.py:141`) and the program ends. So the **Threads** and **Memory** tabs of Process Explorer show it only during the run, and a look afterwards finds none of it. To see the moment itself you need a debugger that stops the loader during the run, or a trace of memory and thread events (Sysmon or an EDR, if the course provides one).

**The request.** The endpoint's window prints one line per start of the loader. Observed on Linux with the scripts on 2026-12-16: `[INFO ] 127.0.0.1 GET /payload 200 python-requests/2.34.2`. The request is one `GET` with `User-Agent: python-requests/2.34.2`: no body, no cookie, no name, nothing of the computer. The headers, as the reference endpoint received them, are in the [network view](detection-analysis.md#network-view). On `http://` a packet capture is expected to show the same headers, and the answer with the payload as base64 in clear text: not observed.

**Defender's view.** `Get-MpThreat` lists the threats Defender has registered, and `Get-MpThreatDetection` its protection history. Write down what they show: Defender has not been tested on the Python loader.

## 10. Troubleshooting

Every failure of the loader gives one `[FAIL ]` line on the error output and exit code 1; the program is never silent. The lines of the loader were all observed on Linux on 2026-12-16.

| Line | Cause | What to do |
| --- | --- | --- |
| `[FAIL ] No address: give it as the argument, or write it on one line in endpoint.txt next to the program` | No address as the argument, and no `endpoint.txt` next to the program | Give the address as the argument, or put `endpoint.txt` with the address on one line next to `loader.py` or next to `Kalkylator.exe` |
| `[FAIL ] endpoint.txt is empty: write the address on one line` | The file is there but holds no text | Write the address on one line, for example `http://127.0.0.1:8000/payload` |
| `[INFO ] GET <address>`, then `[FAIL ] No endpoint answers at <address>` | Nothing listens at the address: the endpoint does not run, or the address is wrong. The loader waits five seconds for the connection and ten for the answer | Start `Endpoint.exe`, or `python3 endpoint_server.py`, first, and check the address in `endpoint.txt` |
| `[FAIL ] Not a valid http:// or https:// address: 127.0.0.1:8765/payload` | The address does not start with `http://` or `https://` | Give the full address, for example `http://127.0.0.1:8765/payload` |
| `[FAIL ] The endpoint answers with status 404, not 200` | The endpoint answers, but not on that path | The reference endpoint answers on `/payload`; `GET /` shows what it serves |
| `[FAIL ] The answer is not JSON` | The address answers with something else than JSON | Look at the answer, for example in a browser, and use an address that answers with JSON |
| `[FAIL ] The JSON has no field "payload" with text` | The JSON has no field `payload`, or its value is not text | The answer must look like `{"payload": "<shellcode in base64>"}` |
| `[FAIL ] The field "payload" is not base64` | The field holds characters that are not base64 | Serve the payload as base64, as `endpoint_server.py` does |
| `[FAIL ] The field "payload" is empty` | The field is empty, so there are no bytes to run | The endpoint must serve at least one byte |
| `[FAIL ] The certificate of <address> is not trusted by this computer` | An `https://` address whose certificate the computer does not trust | Use a certificate the computer trusts, or the reference endpoint on `http://127.0.0.1`. The loader has no option to accept such a certificate. `https` is not tested |
| `[FAIL ] requests could not get <address>: <the text of requests>` | Another error from the library `requests` | Read the text of `requests` at the end of the line: it is the library's own message |
| `[FAIL ] The loader runs on 64-bit Windows only.` | The loader runs on another system than 64-bit Windows. On Linux it comes after the payload was fetched | Run it on 64-bit Windows. On Linux this line is the expected end of a run |

The other tools of the project:

| Line | Cause | What to do |
| --- | --- | --- |
| `[FAIL ] The payload file does not exist: <path>` (exit code 2) | `--payload` names a file that is not there | Give the path as it is on your system |
| `[FAIL ] Run this on 64-bit Windows: PyInstaller builds only for the system it runs on.` | `build_exe.py` on another system than 64-bit Windows | Build on 64-bit Windows |
| `[FAIL ] PyInstaller is missing. Run: python -m pip install pyinstaller requests` | PyInstaller is not installed for that Python | `py -m pip install pyinstaller requests` |
| `[FAIL ]` followed by the last fifteen lines of PyInstaller's output | PyInstaller failed, and the two programs are not built | Read the end of the output |
| `[FAIL ] Missing in windows: Kalkylator.exe, Endpoint.exe. Build the two programs on 64-bit Windows first: python build_exe.py` | `make_release.py` without the two programs in `windows/` | Build them (section 4) and copy them into `windows/` |
| The loader's lines are right, but Calculator does not open | Not known: `run()` has never executed on Windows | Write down the lines, the exit code and the version of Windows, and tell the owner |
| A test prints `s` instead of `.` | The test needs Windows, or it is one of the three that skip themselves on Windows | Expected: `1 skipped` on Linux, `3 skipped` on Windows |

## 11. Release process

Only the project owner publishes. Every step that leaves the machine needs the owner's approval first. **The two exe files are not built yet and the package does not exist yet**, so every step below is still to be done. Until then the release `v0.2.0` on GitHub holds the C programs published on 2026-12-15.

1. **Version.** `VERSION` (`identity.py:16`) is `0.2.0`, and the name of the package follows it. [CHANGELOG.md](../CHANGELOG.md) tells what changed.
2. **Tests.** `python3 -m pytest -q` must pass. Measured on Linux on 2026-12-16: `40 passed, 1 skipped`.
3. **Build on Windows.** `py -m pip install pyinstaller requests`, then `python build_exe.py` (section 4).
4. **Copy into `windows/`.** `Kalkylator.exe` and `Endpoint.exe` from `dist/`, next to `endpoint.txt` and `Readme.txt`. This folder is what the ZIP under **Code → Download ZIP** holds.
5. **The package.** `python3 make_release.py` writes `windows/SHA256SUMS` and `dist/northdetect-loader-0.2.0-win64.zip`. Unpack the ZIP in an empty folder and compare the files with `SHA256SUMS` (`sha256sum -c SHA256SUMS` gives four lines `OK`).
6. **Test in the lab.** The owner runs the two programs in the Windows VM as in section 7 and brings the documents' "not verified" up to date with what was observed.
7. **Commit** the source, the folder `windows/` with its five files and the documents:
   ```bash
   git commit -m "NorthDetect Loader <version>"
   ```
8. **Push**, with the owner's approval: `git push`. The push starts the workflow `.github/workflows/tests.yml` on `ubuntu-2025` and `windows-2025`. It has not run yet.
9. **Replace the package on the release** `v0.2.0`: the new ZIP replaces the C package of the same name, and the reference package of the C version is deleted.
10. **Update the release text and the description** under **About**. The texts and the commands for steps 9 and 10 are in [release-notes.md](release-notes.md).

## Licence

No licence has been chosen for the repository. Until one is, all rights are reserved.

