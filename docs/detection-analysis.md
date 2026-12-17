# Detection analysis

What Microsoft Defender found in this project, what the loader looks like to an analyst, and what is still unknown. The views are kept apart on purpose, because mixing them is how a report becomes wrong.

**The owner's test, a manual test in Windows on 2026-12-17, showed that `Kalkylator.exe` starts and works as it should: the window shows its lines, and Calculator opens, started by the shellcode.** The owner did not report what Defender did, the version of Windows, the lines of the window, the colours of the banner or the start time: those stay not verified. The only Defender observation of the project is from the C programs. From the source, what is verified on Windows was verified on a GitHub Windows runner, with six harmless bytes, not the demo payload. Each statement below says whether it is observed, expected, not reported or not tested. The state is that of 2026-12-17.

- [Summary](#summary)
- [The one Defender observation](#the-one-defender-observation)
- [Static view](#static-view)
- [Dynamic view](#dynamic-view)
- [Network view](#network-view)
- [How antivirus reaches its verdict](#how-antivirus-reaches-its-verdict)
- [Confirmed security risks](#confirmed-security-risks)
- [What is not verified](#what-is-not-verified)
- [Exercises for the lab](#exercises-for-the-lab)

## Summary

| Group | Statement | Basis |
| --- | --- | --- |
| **Observed detection** | Defender names `Trojan:Win64/Meterpreter.E` on `loader.exe` and on the release of 0.1.0: C programs that hold the demo payload as plain bytes | Defender, 2026-12-06 |
| **Observed, source** | `loader.py` holds no shellcode bytes as bytes and no function that starts a program | The source, 2026-12-17 |
| **Observed, file** | `Kalkylator.exe`: 13 194 016 bytes, a console program, not signed. The Python code is packed compressed: no plain text of the source | The file, read without running it, 2026-12-17 |
| **Observed, the owner's test** | `Kalkylator.exe` starts in Windows and works as it should: the window shows its lines, and Calculator opens, started by the shellcode | The owner's manual test in Windows, 2026-12-17 |
| **Observed, from the source** | The loader serves six harmless bytes on its own endpoint, fetches them, and `run()` executes them in its own memory and returns the exit code of the thread: the five memory steps work on Windows | The tests on a GitHub Windows runner, 2026-12-17 |
| **Observed, network** | One `GET` with `User-Agent: python-requests/2.34.2` from the program to its own endpoint: no body, no cookie, nothing of the computer | The endpoint's log line, Linux and Windows, 2026-12-17, from the source |
| **Not reported** | What Defender did with the program; the version of Windows; the lines the window showed; the colours of the banner; the start time | The owner's test, 2026-12-17 |
| **Not verified** | Defender on the Python loader, on the program and on the package; the demo payload from the source; the process, the threads and the memory as tools show them; behaviour-based detection | Not tested |

## The one Defender observation

On 2026-12-06, Defender named **`Trojan:Win64/Meterpreter.E`** on `loader.exe` and on the release of version 0.1.0. Those are the C programs of the project, and they hold the demo payload as plain bytes. **That is the only Defender observation of the project, and it says nothing about the Python loader: Defender has not been tested on `loader.py`, on `Kalkylator.exe` or on the package.** What Defender did with the program in the owner's test was not reported.

The detection was right about the content of the C programs: shellcode generated with Metasploit was in the file. It was not a false positive, not a bug and not something to hide. It is the expected result, and it is the point of the exercise.

What is different in the Python version:

- **The loader holds no shellcode bytes as bytes.** The demo payload is text, 592 hex characters (`loader.py:55`), and the bytes that run come from the answer of the endpoint, decoded at run time. In the source there is nothing for a signature of the raw bytes to match, and in the built program the code is packed.
- **The technique is the same**: private memory made executable and a thread started in it. That is what behaviour-based detection looks for.
- **The program is also a server.** It listens on `127.0.0.1:8000` and connects to it. A program that serves its own payload to itself is unusual, and a listening port is something an analyst looks for.
- **The program carries a Python runtime.** How Defender sees it is unknown: Defender has not been run on it, and the owner did not report what Defender did.

## Static view

What an analyst can read without running anything.

**In `loader.py`** (observed, 2026-12-17):

- The imports are `argparse`, `base64`, `binascii`, `ctypes`, `hashlib`, `http.server`, `json`, `sys`, `threading`, `pathlib`, `requests` and `identity`. No `subprocess`, no `startfile`. The text `calc.exe` occurs once, in the comment above `DEMO_PAYLOAD`; no code starts a program.
- No shellcode bytes as bytes. The demo payload is 592 hex characters (`loader.py:55`). The only bytes that become code come from the endpoint, through `base64.b64decode(...)` (`loader.py:168`).
- The server: `http.server` is imported, and `ThreadingHTTPServer(ENDPOINT, ...)` (`loader.py:105`) listens on `127.0.0.1`, port `8000` (`ENDPOINT`, `loader.py:48`). By the code, anything on the machine can ask `GET /payload` there while the program runs, and gets the payload as JSON.
- The names of the Windows functions are text in the source: `VirtualAlloc` (`loader.py:201`), `VirtualProtect` (`loader.py:207`), `CreateThread` (`loader.py:209`), `WaitForSingleObject` (`loader.py:212`) and `VirtualFree` (`loader.py:216`). `ctypes` looks them up by name in `kernel32.dll` at run time.
- The constants of the loader technique: `PAGE_READWRITE` `0x04`, `PAGE_EXECUTE_READ` `0x20`, `MEM_RELEASE` `0x8000`.

**In `Kalkylator.exe`** (observed on 2026-12-17; the file was read, not run):

| Question | Answer |
| --- | --- |
| What PyInstaller put in it | The Python runtime 3.14.11, `requests` 2.34.2, `loader.py` and `identity.py`, packed by PyInstaller 6.22.3 on a GitHub Windows runner |
| Format and size | `PE32+ executable (console) x86-64, for MS Windows`: a console program, 13 194 016 bytes, SHA-256 `9ed9db79a5ce0403960c10134b477a28a12337beb3c477ab3d30d3f4c6f97652` |
| Signed | No |
| Shellcode as raw bytes | None as bytes and none as text. The demo payload is hex text (`loader.py:55`) inside the packed code, so a signature for the raw bytes cannot match the file. This follows from the code, not from a scan |
| Plain text of the source | None: PyInstaller packs the Python code compressed. `strings -n 6` finds `calc.exe` 0, the first bytes of the demo payload as hex text 0, `python-requests` 0 and `NorthDetect` 0 |
| Names of the kernel functions | `VirtualProtect` 1 and `CreateThread` 1 as plain text, `VirtualAlloc` 0. Where the two come from was not examined |
| Started | By the owner in Windows on 2026-12-17: the owner's test, a manual test. The program starts and works as it should; the version of Windows was not reported |

## Dynamic view

**Observed by the owner's test** (a manual test in Windows, 2026-12-17): `Kalkylator.exe` started and worked as it should. The window showed its lines, and Calculator opened, started by the shellcode that the loader fetched from the endpoint inside the program and ran in its own memory. Which lines the window showed, how long the start took and on which version of Windows: not reported.

**Observed from the source on a GitHub Windows runner** (Windows Server 2025, 2026-12-17), in the tests, with six harmless bytes, `mov eax, 42; ret`, not the demo payload:

- The loader served the six bytes on its own endpoint, logged the request with `python-requests`, fetched them with `requests`, and `run()` executed them in its own memory and returned 42, the exit code of the thread. **So the five memory steps work on Windows.** The program printed its lines in their order and ended with exit code 0.
- The same with an address given, with `--payload`, and as a script from another folder.
- The six bytes open nothing. Nothing of this shows Calculator.

**Not observed:** the process, its threads, the listener and the memory, as tools show them. The owner saw the course, not the inside. So the following is expected from the code:

- **Process.** `Kalkylator.exe` is a console program. It starts its endpoint, makes one request, runs the payload, prints its last line and ends: the process lives only for a moment.
- **Threads.** While the program runs, it has the main thread and a background thread for the endpoint (`start_endpoint()`, `loader.py:102`). `run()` runs in the main thread. `CreateThread` (`loader.py:209`) starts the payload thread at the start of the allocated memory: its start address is outside every loaded module. The main thread waits for it with `WaitForSingleObject` (`loader.py:212`), without a time limit.
- **Network.** The same process listens on `127.0.0.1:8000` and connects to it: one `GET` to its own endpoint, answered with status 200 and JSON. The request goes over HTTP, also to the endpoint inside the program.
- **Memory.** `VirtualAlloc` (`loader.py:201`) gives private memory, readable and writable. `ctypes.memmove` (`loader.py:205`) copies the bytes into it. `VirtualProtect` (`loader.py:207`) makes it readable and executable: memory that becomes executable. The memory is never writable and executable at once, but it does become executable, which is a classic behaviour signal. When the thread has ended, `VirtualFree` (`loader.py:216`) releases the memory and the program ends: nothing of it remains to be seen afterwards, and the listener is gone with the process.
- **Calculator.** Calculator opened in the owner's test. That it is started from inside the loader's process, as a child of the shellcode's call, is expected from the code; the loader's own code starts no program.
- **Exit.** `[ OK  ] The payload thread has ended with code <n>`; the program ends with exit code 0. The exit code of the thread is whatever the shellcode leaves; `0` is not promised. The last line of the window was not reported by the owner.

Observed on Linux on 2026-12-17, `python3 loader.py` run twice in a row. Both runs printed the banner and then:

```
[ OK  ] Endpoint http://127.0.0.1:8000/payload serves 296 bytes
[INFO ] GET http://127.0.0.1:8000/payload
[INFO ] 127.0.0.1 GET /payload 200 python-requests/2.34.2
[ OK  ] Payload from the endpoint: 296 bytes
[FAIL ] The loader runs on 64-bit Windows only.
```

Exit code 1: on Linux the run ends before the memory steps.

What carries over from the C version: on 2026-12-15 the owner started the two C demonstration programs on a Windows machine, and both opened Calculator. So the demo payload works on Windows when a C program runs it. The `ctypes` calls of the Python loader are the same five calls with the same constants, and they work with six harmless bytes. With the demo payload they ran in the owner's test, in the built program; from the source they have never run with it.

## Network view

- **The listener.** The program listens on `127.0.0.1`, port `8000`, from its start to its end. By the code, anything on the machine can ask there.
- **The request.** Observed in the loader's own window on Linux on 2026-12-17: `[INFO ] 127.0.0.1 GET /payload 200 python-requests/2.34.2`. On a GitHub Windows runner the same day the tests confirmed that the request comes from `python-requests`. With `Kalkylator.exe` the lines of the window were not reported by the owner; that Calculator opened shows that the payload was fetched and run. The program asks its own endpoint. The headers, as the endpoint received them on 2026-12-16 (requests 2.34.2), are unchanged:

```
Host: 127.0.0.1:45965
User-Agent: python-requests/2.34.2
Accept-Encoding: gzip, deflate, br, zstd
Accept: */*
Connection: keep-alive
```

- One `GET` to the address, at every start of the loader. No body, no cookie, no name, nothing of the computer. Without an address, the address is the endpoint inside the program.
- `User-Agent: python-requests/2.34.2` is the library's own header. It says that a Python program with `requests` asked, not which one. In `Kalkylator.exe` the text `python-requests` is not to be found: the code is packed.
- The answer: status 200, `Content-Type: application/json; charset=utf-8`, `{"payload": "<the 296 bytes of the demo payload in base64>"}`. On `http://` the payload travels in clear text, as base64, also on the loopback address.
- With another address as the argument, the endpoint inside the program still starts, and the loader asks that address (observed on Linux).
- `https` was not tested. `https://` with a certificate the computer trusts is the only protection on the way. One the computer does not trust ends the loader with `[FAIL ] The certificate of <address> is not trusted by this computer`.

## How antivirus reaches its verdict

| Signal | In the Python loader | Kind of detection |
| --- | --- | --- |
| Demo payload as raw bytes | Not in `loader.py` as bytes (observed), and not as text in `Kalkylator.exe` (observed): the code is packed | Signature |
| Names `VirtualAlloc`, `VirtualProtect`, `CreateThread` as text | In the source (observed). In `Kalkylator.exe` `VirtualProtect` 1 and `CreateThread` 1, `VirtualAlloc` 0; where they come from was not examined | Signature, heuristic |
| A Python runtime and `requests` packed into the file, the Python code compressed | Observed in the file | Heuristic |
| A program that listens on `127.0.0.1:8000` and connects to it | Expected at every start: the request is observed from the source, the sockets are not | Heuristic, behaviour |
| Private memory becomes executable, and a thread starts in it | Verified from the source with six harmless bytes; with the demo payload, Calculator opened in the owner's test | Behaviour |
| `calc.exe` started by a program whose own code starts no program | Calculator opened in the owner's test; that the process is a child of the loader's is expected from the code | Behaviour |
| One HTTP `GET` with `User-Agent: python-requests/2.34.2` at the start | Observed on Linux and on Windows, from the source | Network |
| Unsigned | Observed: the program is not signed | Reputation |

**Signature-based detection** compares the file with patterns of known malicious files: byte sequences, strings, hashes of whole files. It is fast and exact, and it sees only what is in the file. It found the shellcode in the C programs. In `Kalkylator.exe` there are no shellcode bytes and no plain text of the source to find; the hash of the file is another matter.

**Heuristic detection** applies rules to the file's properties: packed or compressed content, an interpreter packed with a script, a program that allocates executable memory or opens a listening socket. It gives a score, not a name. Not tested here.

**Behaviour-based detection** watches the process: memory that changes from writable to executable, a thread that starts outside every loaded module, a child process that the parent normally would not start, a program that listens on a port. It can catch a payload that has no known signature, and it sees less when a folder is excluded. Not tested here.

**Cloud and reputation** look up the file's hash and the signer. A file that has never been seen and is unsigned has no reputation. Not tested here.

## Confirmed security risks

These do not depend on Defender. They are in the code.

1. **The technique is the technique of a trojan.** The loader allocates private memory, makes it executable and starts a thread in it. This is what malicious loaders do, and a security product is right to flag it.
2. **A loader is only as harmless as its payload.** The loader runs whatever the endpoint answers, and `--payload` makes its own endpoint serve any file's bytes. Nothing checks what they do. The demo payload is harmless; the tool is not.
3. **The endpoint decides what runs.** Whoever controls the endpoint that is asked, or can write `endpoint.txt` next to the program, decides what runs on the computer. And when no address is given, whoever listens on `127.0.0.1:8000` first decides: normally the loader's own endpoint; another program that has taken the address, instead.
4. **The program serves its payload to the machine.** While it runs, anything on the machine can fetch the payload from `127.0.0.1:8000`. With `--payload`, a private payload can be read that way.
5. **The program is not signed.** Nobody can prove from the file who built it. `SHA256SUMS` shows only that a file is the one in the repository.

## What is not verified

| Statement | Status | How to close it |
| --- | --- | --- |
| What Defender did with `Kalkylator.exe` in the owner's test, and Defender's reaction to `loader.py` and to the package | Not reported by the owner; not tested | Exercise 4 below, in the lab |
| The lines the window showed, and the exit code, with `Kalkylator.exe` | Not reported by the owner; expected as in the [user guide](user-guide.md#7-test-safely-in-the-lab) | A run from PowerShell, as in the user guide |
| The version of Windows of the owner's test, and the time the program took to start | Not reported | The owner |
| The process, the threads, the memory and the listener of `Kalkylator.exe`, as tools show them | Not observed: the owner saw the course only | Exercises 5 to 7 |
| The demo payload through the Python loader from the source | Never run from the source on Windows. In `Kalkylator.exe` it ran in the owner's test | `python loader.py` on Windows, in the lab |
| `endpoint.txt` next to a real exe file | Never run: the owner's test did not report using one | A run with an `endpoint.txt` next to `Kalkylator.exe` |
| The request headers on Windows and from the built program | Observed from the source; the headers on Linux | The endpoint's line on Windows; exercise 8 |
| A fetch from another program that has taken `127.0.0.1:8000` | Not tested. The refusal of the endpoint is observed in a test | The lab, with a program of your own on that port |
| What happens when the loader runs without a Defender exclusion | Not tested | A run without the exclusion, after the owner's decision |
| Behaviour-based detection and EDR products | None was used | Sysmon or an EDR in the lab, if the course provides one |
| Other antivirus engines | Not tested | Not planned. Uploading the file to a public multi-engine service would publish it |
| `https`, an endpoint on another machine, a proxy | Not tested | The lab |
| The colours of the banner on Windows | Not seen; not reported by the owner | A run on Windows |

## Exercises for the lab

The owner's test in Windows on 2026-12-17 was a manual test: it showed that `Kalkylator.exe` starts and that Calculator opens. The exercises below, with tools, have not been performed with it. Each exercise reads only: it changes nothing on the machine and nothing in the files. Do each in the isolated lab machine, with the exclusion of the [user guide](user-guide.md#7-test-safely-in-the-lab) in place, and write down the output. These steps are meant to understand a detection, not to get past one.

1. **Strings and imports of the source.** On any machine, in the project folder:
   ```bash
   grep -E '^(import|from) ' loader.py
   grep -c 'calc.exe' loader.py
   ```
   Expected (observed, 2026-12-17): the imports `argparse`, `base64`, `binascii`, `ctypes`, `hashlib`, `http.server`, `json`, `sys`, `threading`, `pathlib`, `requests` and `identity`, then `1`.
2. **Read Defender's state**, without changing it:
   ```powershell
   $s = Get-MpComputerStatus
   $s | Format-List AMRunningMode, RealTimeProtectionEnabled
   $s | Format-List AntivirusSignatureLastUpdated
   ```
   Write down the values, with the date.
3. **Read the built program.** On Linux: `strings -n 6 Kalkylator.exe | grep -c -F 'VirtualProtect'`, and the same for the other words of the table in [Static analysis](user-guide.md#8-static-analysis) of the user guide: the counts of 2026-12-17 are known. In the lab machine: `Get-AuthenticodeSignature C:\labb\Kalkylator.exe | Format-List Status`, expected `NotSigned`. Write down what you get.
4. **Scan the program without removing it.** `MpCmdRun.exe -Scan -ScanType 3 -File <program> -DisableRemediation` on `Kalkylator.exe`. Write down the threat name and the exit code. Nothing is known in advance.
5. **Processes.** Task Manager on the Details tab, or Process Explorer, while the loader runs; then the process creation events, as in [Dynamic analysis](user-guide.md#9-dynamic-analysis) in the user guide. Expected: one row for the loader and one for `calc.exe`, with the loader's `ProcessID` as parent.
6. **The listener and the connection.** `Get-NetTCPConnection -LocalPort 8000` while the loader runs. Expected: a listener on `127.0.0.1:8000` owned by the loader, and a connection from the same process. Not observed.
7. **The thread and the memory.** The **Threads** and **Memory** tabs of Process Explorer while the payload runs, or a debugger that stops the loader during the run. Expected: a thread that starts in private memory with the protection read-and-execute. After the run the memory is released (`loader.py:216`), so look during the run.
8. **The request.** Read the third line of the loader's window: the endpoint's line for the request. A packet capture of the loopback traffic is expected to show the headers above, in clear text: not observed.
9. **Defender's lists.** `Get-MpThreat` and `Get-MpThreatDetection` list the threats Defender has registered and its protection history. Write down what they show.

None of these steps changes the program. No version of it tries to evade Defender or any other security product, and the project will not add that.
