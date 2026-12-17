# Detection analysis

What Microsoft Defender found in this project, what the Python loader looks like to an analyst, and what is still unknown. The views are kept apart on purpose, because mixing them is how a report becomes wrong.

**On the Python loader nothing has been observed on Windows.** The only Defender observation of the project is from the C programs, `run()` (the part that runs the payload) has never executed, and `Kalkylator.exe` is not built. Each statement below says whether it is observed, expected or not verified. The state of the project is that of 2026-12-17.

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
| **Observed, network** | One `GET` with `User-Agent: python-requests/2.34.2`, from the program to its own endpoint: no body, no cookie, nothing of the computer | The endpoint's log line in the loader's own window, Linux, 2026-12-17 |
| **Expected, not observed** | The names of the kernel functions are text in the built program | The code; the program is not built |
| **Follows from the code, not from a scan** | The demo payload is hex text in the program, so a signature for the raw bytes cannot match it | The code; no file has been scanned |
| **Expected, not observed** | A process that listens on `127.0.0.1:8000` and connects to it, a thread that starts in private memory made executable, and Calculator as a child of the shellcode's call | The code; `run()` has never executed |
| **Confirmed risk** | The loader runs whatever the endpoint answers, unchecked, with the loader technique | The code |
| **Not verified** | Defender on `loader.py` and `Kalkylator.exe`; behaviour-based detection; other antivirus engines | Not tested |

## The one Defender observation

On 2026-12-06, Defender named **`Trojan:Win64/Meterpreter.E`** on `loader.exe` and on the release of version 0.1.0. Those are the C programs of the project, and they hold the demo payload as plain bytes. **That is the only Defender observation of the project, and it says nothing about the Python loader.** Defender has not been run on `loader.py` or on `Kalkylator.exe`.

The detection was right about the content of the C programs: shellcode generated with Metasploit was in the file. It was not a false positive, not a bug and not something to hide. It is the expected result, and it is the point of the exercise.

What is different in the Python version:

- **The loader holds no shellcode bytes as bytes.** The demo payload is text, 592 hex characters (`loader.py:55`), and the bytes that run come from the answer of the endpoint, decoded at run time. In the source there is nothing for a signature of the raw bytes to match; for the built program the same is expected.
- **The technique is the same**: private memory made executable and a thread started in it. That is what behaviour-based detection looks for.
- **The program is also a server.** It listens on `127.0.0.1:8000` and connects to it. A program that serves its own payload to itself is unusual, and a listening port is something an analyst looks for.
- **The program carries a Python runtime.** Its size, its start time and how Defender sees it are unknown until it is built.

## Static view

What an analyst can read without running anything.

**In `loader.py`** (observed, 2026-12-17):

- The imports are `argparse`, `base64`, `binascii`, `ctypes`, `hashlib`, `http.server`, `json`, `sys`, `threading`, `pathlib`, `requests` and `identity`. No `subprocess`, no `startfile`. The text `calc.exe` occurs once, in the comment above `DEMO_PAYLOAD`; no code starts a program.
- No shellcode bytes as bytes. The demo payload is 592 hex characters (`loader.py:55`). The only bytes that become code come from the endpoint, through `base64.b64decode(...)` (`loader.py:168`).
- The server: `http.server` is imported, and `ThreadingHTTPServer(ENDPOINT, ...)` (`loader.py:105`) listens on `127.0.0.1`, port `8000` (`ENDPOINT`, `loader.py:48`). By the code, anything on the machine can ask `GET /payload` there while the program runs, and gets the payload as JSON.
- The names of the Windows functions are text in the source: `VirtualAlloc` (`loader.py:201`), `VirtualProtect` (`loader.py:207`), `CreateThread` (`loader.py:209`), `WaitForSingleObject` (`loader.py:212`) and `VirtualFree` (`loader.py:216`). `ctypes` looks them up by name in `kernel32.dll` at run time.
- The constants of the loader technique: `PAGE_READWRITE` `0x04`, `PAGE_EXECUTE_READ` `0x20`, `MEM_RELEASE` `0x8000`.

**In `Kalkylator.exe`** (expected, not observed; it is not built):

| Question | Answer |
| --- | --- |
| What PyInstaller puts in it | The Python runtime, `requests`, `loader.py` and `identity.py` |
| Shellcode as raw bytes | None: the demo payload is hex text, so a signature for the raw bytes cannot match it. This follows from the code, not from a scan |
| Names of the kernel functions that the script uses | Text in the built program: expected, not observed |
| `calc.exe` | In the source once, in a comment. Whether the built program holds the text has not been examined |
| Signed | No |
| Size | Unknown: not built |

## Dynamic view

Expected from the code; none of it is observed on Windows. `run()` has never executed.

- **Process.** `Kalkylator.exe` is a console program. It starts its endpoint, makes one request, runs the payload, prints its last line and ends: the process lives only for a moment.
- **Threads.** While the program runs, it has the main thread and a background thread for the endpoint (`start_endpoint()`, `loader.py:102`). `run()` runs in the main thread. `CreateThread` (`loader.py:209`) starts the payload thread at the start of the allocated memory: its start address is outside every loaded module. The main thread waits for it with `WaitForSingleObject` (`loader.py:212`), without a time limit.
- **Network.** The same process listens on `127.0.0.1:8000` and connects to it: one `GET` to its own endpoint, answered with status 200 and JSON. The request goes over HTTP, also to the endpoint inside the program.
- **Memory.** `VirtualAlloc` (`loader.py:201`) gives private memory, readable and writable. `ctypes.memmove` (`loader.py:205`) copies the bytes into it. `VirtualProtect` (`loader.py:207`) makes it readable and executable: memory that becomes executable. The memory is never writable and executable at once, but it does become executable, which is a classic behaviour signal. When the thread has ended, `VirtualFree` (`loader.py:216`) releases the memory and the program ends: nothing of it remains to be seen afterwards, and the listener is gone with the process.
- **Calculator.** The demo payload opens Windows' own Calculator, from inside the loader's process: Calculator is a child of the shellcode's call. The loader's own code starts no program.
- **Exit.** `[ OK  ] The payload thread has ended with code <n>`; the program ends with exit code 0. The exit code of the thread is whatever the shellcode leaves; `0` is not promised.

Observed on Linux on 2026-12-17, `python3 loader.py` run twice in a row. Both runs printed the banner and then:

```
[ OK  ] Endpoint http://127.0.0.1:8000/payload serves 296 bytes
[INFO ] GET http://127.0.0.1:8000/payload
[INFO ] 127.0.0.1 GET /payload 200 python-requests/2.34.2
[ OK  ] Payload from the endpoint: 296 bytes
[FAIL ] The loader runs on 64-bit Windows only.
```

Exit code 1: on Linux the run ends before the memory steps.

What carries over from the C version: on 2026-12-15 the owner started the two C demonstration programs on a Windows machine, and both opened Calculator. So the payload works on Windows, and the five memory steps work in C. The `ctypes` calls of the Python loader are the same five calls with the same constants. That is an argument, not a test of `run()`.

## Network view

- **The listener.** The program listens on `127.0.0.1`, port `8000`, from its start to its end. By the code, anything on the machine can ask there.
- **The request.** Observed in the loader's own window on Linux on 2026-12-17: `[INFO ] 127.0.0.1 GET /payload 200 python-requests/2.34.2`. The program asks its own endpoint. The headers, as the endpoint received them on 2026-12-16 (requests 2.34.2), are unchanged:

```
Host: 127.0.0.1:45965
User-Agent: python-requests/2.34.2
Accept-Encoding: gzip, deflate, br, zstd
Accept: */*
Connection: keep-alive
```

- One `GET` to the address, at every start of the loader. No body, no cookie, no name, nothing of the computer. Without an address, the address is the endpoint inside the program.
- `User-Agent: python-requests/2.34.2` is the library's own header. It says that a Python program with `requests` asked, not which one.
- The answer: status 200, `Content-Type: application/json; charset=utf-8`, `{"payload": "<the 296 bytes of the demo payload in base64>"}`. On `http://` the payload travels in clear text, as base64, also on the loopback address.
- With another address as the argument, the endpoint inside the program still starts, and the loader asks that address (observed on Linux).
- `https` was not tested. `https://` with a certificate the computer trusts is the only protection on the way. One the computer does not trust ends the loader with `[FAIL ] The certificate of <address> is not trusted by this computer`.

## How antivirus reaches its verdict

| Signal | In the Python loader | Kind of detection |
| --- | --- | --- |
| Demo payload as raw bytes | Not in `loader.py` as bytes (observed): hex text at `loader.py:55`. Expected: the same in the built program | Signature |
| Names `VirtualAlloc`, `VirtualProtect`, `CreateThread` as text | In the source (observed); in the built program expected, not observed | Signature, heuristic |
| A program that listens on `127.0.0.1:8000` and connects to it | Yes, at every start: the request is observed on Linux, the sockets are not | Heuristic, behaviour |
| Private memory becomes executable, and a thread starts in it | Yes, at every run: expected from the code | Behaviour |
| `calc.exe` started by a program whose own code starts no program | Yes, by the shellcode: expected from the code | Behaviour |
| One HTTP `GET` with `User-Agent: python-requests/2.34.2` at the start | Observed on Linux | Network |
| A Python runtime and `requests` packed into the file | Expected: the program is not built | Heuristic |
| Unsigned, never seen before | Unsigned: expected. Not built | Reputation |

**Signature-based detection** compares the file with patterns of known malicious files: byte sequences, strings, hashes of whole files. It is fast and exact, and it sees only what is in the file. It found the shellcode in the C programs. In the Python loader there are no shellcode bytes to find.

**Heuristic detection** applies rules to the file's properties: packed or compressed content, an interpreter packed with a script, a program that allocates executable memory or opens a listening socket. It gives a score, not a name. Not tested here.

**Behaviour-based detection** watches the process: memory that changes from writable to executable, a thread that starts outside every loaded module, a child process that the parent normally would not start, a program that listens on a port. It can catch a payload that has no known signature, and it sees less when a folder is excluded. Not tested here.

**Cloud and reputation** look up the file's hash and the signer. A file that has never been seen and is unsigned has no reputation. Not tested here.

## Confirmed security risks

These do not depend on Defender. They are in the code.

1. **The technique is the technique of a trojan.** The loader allocates private memory, makes it executable and starts a thread in it. This is what malicious loaders do, and a security product is right to flag it.
2. **A loader is only as harmless as its payload.** The loader runs whatever the endpoint answers, and `--payload` makes its own endpoint serve any file's bytes. Nothing checks what they do. The demo payload is harmless; the tool is not.
3. **The endpoint decides what runs.** Whoever controls the endpoint that is asked, or can write `endpoint.txt` next to the program, decides what runs on the computer. And when no address is given, whoever listens on `127.0.0.1:8000` first decides: normally the loader's own endpoint; another program that has taken the address, instead.
4. **The program serves its payload to the machine.** While it runs, anything on the machine can fetch the payload from `127.0.0.1:8000`. With `--payload`, a private payload can be read that way.
5. **The program is not signed.** Nobody can prove from the file who built it.

## What is not verified

| Statement | Status | How to close it |
| --- | --- | --- |
| Defender's reaction to `loader.py` and `Kalkylator.exe` | Not tested | Exercise 4 below, in the lab |
| That `run()` executes, and that Calculator opens | Not verified: `run()` has never executed | A run on 64-bit Windows, as in the [user guide](user-guide.md#7-test-safely-in-the-lab) |
| The names of the kernel functions as text in `Kalkylator.exe` | Expected, not observed | Build the program; exercise 3 |
| The demo payload as hex text in `Kalkylator.exe`, and not as raw bytes | Follows from the code; not examined on a built file | Build the program; exercise 3 |
| The listener on `127.0.0.1:8000` and the connection of the program to itself | Expected from the code; only the endpoint's log line is observed (Linux, 2026-12-17) | Exercise 6 |
| The threads, the executable memory, Calculator as a child | Expected, not observed | Exercises 5 and 7 |
| The request headers on Windows and from the built program | Observed on Linux with the script only | The endpoint's line on Windows; exercise 8 |
| A fetch from another program that has taken `127.0.0.1:8000` | Not tested. The refusal of the endpoint is observed in a test | The lab, with a program of your own on that port |
| What happens when the loader runs without a Defender exclusion | Not tested | A run without the exclusion, after the owner's decision |
| Behaviour-based detection and EDR products | None was used | Sysmon or an EDR in the lab, if the course provides one |
| Other antivirus engines | Not tested | Not planned. Uploading the file to a public multi-engine service would publish it |
| `https`, an endpoint on another machine, a proxy | Not tested | The lab |
| Colours of the banner on Windows | Not seen | A run on Windows |

## Exercises for the lab

Not yet performed. Each exercise reads only: it changes nothing on the machine and nothing in the files. Do each in the isolated lab machine, with the exclusion of the [user guide](user-guide.md#7-test-safely-in-the-lab) in place, and write down the output. These steps are meant to understand a detection, not to get past one.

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
3. **Read the built program.** Size, signature and searches for text, with the commands of [Static analysis](user-guide.md#8-static-analysis) in the user guide. Write down what each search gives: the program has not been examined.
4. **Scan the program without removing it.** `MpCmdRun.exe -Scan -ScanType 3 -File <program> -DisableRemediation` on `Kalkylator.exe`. Write down the threat name and the exit code. Nothing is known in advance.
5. **Processes.** Task Manager on the Details tab, or Process Explorer, while the loader runs; then the process creation events, as in [Dynamic analysis](user-guide.md#9-dynamic-analysis) in the user guide. Expected: one row for the loader and one for `calc.exe`, with the loader's `ProcessID` as parent.
6. **The listener and the connection.** `Get-NetTCPConnection -LocalPort 8000` while the loader runs. Expected: a listener on `127.0.0.1:8000` owned by the loader, and a connection from the same process. Not observed.
7. **The thread and the memory.** The **Threads** and **Memory** tabs of Process Explorer while the payload runs, or a debugger that stops the loader during the run. Expected: a thread that starts in private memory with the protection read-and-execute. After the run the memory is released (`loader.py:216`), so look during the run.
8. **The request.** Read the third line of the loader's window: the endpoint's line for the request. A packet capture of the loopback traffic is expected to show the headers above, in clear text: not observed.
9. **Defender's lists.** `Get-MpThreat` and `Get-MpThreatDetection` list the threats Defender has registered and its protection history. Write down what they show.

None of these steps changes the program. No version of it tries to evade Defender or any other security product, and the project will not add that.
