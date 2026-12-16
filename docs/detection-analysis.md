# Detection analysis

What Microsoft Defender found in this project, what the Python loader looks like to an analyst, and what is still unknown. The views are kept apart on purpose, because mixing them is how a report becomes wrong.

**On the Python loader nothing has been observed on Windows.** The only Defender observation of the project is from the C programs, `run()` (the part that runs the payload) has never executed, and the two exe files, `Kalkylator.exe` and `Endpoint.exe`, are not built. Each statement below says whether it is observed, expected or not verified.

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
| **Observed, source** | `loader.py` holds no shellcode bytes and no function that starts a program | The source, 2026-12-16 |
| **Observed, network** | One `GET` with `User-Agent: python-requests/2.34.2`; no body, no cookie, nothing of the computer | The reference endpoint's log, Linux, 2026-12-16 |
| **Expected, not observed** | The names of the kernel functions are text in the built loader | The code; the programs are not built |
| **Follows from the code, not from a scan** | `Endpoint.exe` holds the demo payload as hex text, so a signature for the raw bytes cannot match it | The code; no file has been scanned |
| **Expected, not observed** | A thread that starts in private memory made executable, and Calculator as a child of the shellcode's call | The code; `run()` has never executed |
| **Confirmed risk** | The loader runs whatever the endpoint answers, unchecked, with the loader technique | The code |
| **Not verified** | Defender on `loader.py`, `Kalkylator.exe` and `Endpoint.exe`; behaviour-based detection; other antivirus engines | Not tested |

## The one Defender observation

On 2026-12-06, Defender named **`Trojan:Win64/Meterpreter.E`** on `loader.exe` and on the release of version 0.1.0. Those are the C programs of the project, and they hold the demo payload as plain bytes. **That is the only Defender observation of the project, and it says nothing about the Python loader.** Defender has not been run on `loader.py`, on `Kalkylator.exe` or on `Endpoint.exe`.

The detection was right about the content of the C programs: shellcode generated with Metasploit was in the file. It was not a false positive, not a bug and not something to hide. It is the expected result, and it is the point of the exercise.

What is different in the Python version:

- **The loader holds no shellcode bytes.** The payload arrives from the endpoint at run time and is decoded from base64. In the source there is nothing for a signature of the demo payload to match; for the built loader the same is expected.
- **The endpoint holds the demo payload as text**: 592 hex characters (`endpoint_server.py:32`). A signature for the raw bytes cannot match that file or the program built from it. This follows from the code, not from a scan.
- **The technique is the same**: private memory made executable and a thread started in it. That is what behaviour-based detection looks for.
- **The programs carry a Python runtime.** Their size, their start time and how Defender sees them are unknown until they are built.

## Static view

What an analyst can read without running anything.

**In `loader.py`** (observed, 2026-12-16):

- The imports are `argparse`, `base64`, `binascii`, `ctypes`, `sys`, `pathlib`, `requests` and `identity`. No `subprocess`, no `startfile`; the text `calc.exe` is not in the file (0 matches). The loader has no function that starts a program.
- No shellcode bytes. The only bytes that become code come from the endpoint, through `base64.b64decode(...)` (`loader.py:93`).
- The names of the Windows functions are text in the source: `VirtualAlloc` (`loader.py:126`), `VirtualProtect` (`loader.py:132`), `CreateThread` (`loader.py:134`), `WaitForSingleObject` (`loader.py:137`) and `VirtualFree` (`loader.py:141`). `ctypes` looks them up by name in `kernel32.dll` at run time.
- The constants of the loader technique: `PAGE_READWRITE` `0x04`, `PAGE_EXECUTE_READ` `0x20`, `MEM_RELEASE` `0x8000`.

**In the built programs** (expected, not observed; they are not built):

| Question | `Kalkylator.exe` | `Endpoint.exe` |
| --- | --- | --- |
| What PyInstaller puts in it | The Python runtime, `requests`, `loader.py` and `identity.py` | The Python runtime, `endpoint_server.py` and `identity.py` |
| Shellcode as raw bytes | None: the loader holds no payload | None: the demo payload is in the script as hex text, so a signature for the raw bytes cannot match it. This follows from the code, not from a scan |
| Names of the kernel functions that the script uses | Text in the built program: expected, not observed | The script uses none |
| Signed | No | No |
| Size | Unknown: not built | Unknown: not built |

## Dynamic view

Expected from the code; none of it is observed. `run()` has never executed.

- **Process.** `Kalkylator.exe` is a console program. It makes one request, runs the payload, prints its last line and ends: the process lives only for a moment.
- **Thread.** `run()` runs in the main thread. `CreateThread` (`loader.py:134`) starts a second thread at the start of the allocated memory: its start address is outside every loaded module. The main thread waits for it with `WaitForSingleObject` (`loader.py:137`), without a time limit.
- **Memory.** `VirtualAlloc` (`loader.py:126`) gives private memory, readable and writable. `ctypes.memmove` (`loader.py:130`) copies the bytes into it. `VirtualProtect` (`loader.py:132`) makes it readable and executable: memory that becomes executable. The memory is never writable and executable at once, but it does become executable, which is a classic behaviour signal. When the thread has ended, `VirtualFree` (`loader.py:141`) releases the memory and the program ends: nothing of it remains to be seen afterwards.
- **Calculator.** The demo payload opens Windows' own Calculator, from inside the loader's process: Calculator is a child of the shellcode's call. The loader's own code starts no program.
- **Exit.** `[ OK  ] The payload thread has ended with code <n>`; the program ends with exit code 0. The exit code of the thread is whatever the shellcode leaves; `0` is not promised.

What carries over from the C version: on 2026-12-15 the owner started the two C demonstration programs on a Windows machine, and both opened Calculator. So the payload works on Windows, and the five memory steps work in C. The `ctypes` calls of the Python loader are the same five calls with the same constants. That is an argument, not a test of `run()`.

## Network view

Observed on Linux on 2026-12-16, as the reference endpoint received the request (requests 2.34.2):

```
Host: 127.0.0.1:45965
User-Agent: python-requests/2.34.2
Accept-Encoding: gzip, deflate, br, zstd
Accept: */*
Connection: keep-alive
```

- One `GET` to the address, at every start of the loader. No body, no cookie, no name, nothing of the computer. The address is the only thing that is configured.
- `User-Agent: python-requests/2.34.2` is the library's own header. It says that a Python program with `requests` asked, not which one.
- The answer: status 200, `Content-Type: application/json; charset=utf-8`, `{"payload": "<the 296 bytes of the demo payload in base64>"}`. On `http://` the payload travels in clear text, as base64.
- The reference endpoint logs every request before it answers: `[INFO ] 127.0.0.1 GET /payload 200 python-requests/2.34.2`. That line is observed, and it is the sign that the payload came from the endpoint.
- `https` was not tested. `https://` with a certificate the computer trusts is the only protection on the way. One the computer does not trust ends the loader with `[FAIL ] The certificate of <address> is not trusted by this computer` (observed on Linux).

## How antivirus reaches its verdict

| Signal | In the Python loader | Kind of detection |
| --- | --- | --- |
| Demo payload as raw bytes | Not in `loader.py` (observed); in the endpoint only as hex text. Expected: the same in the built programs | Signature |
| Names `VirtualAlloc`, `VirtualProtect`, `CreateThread` as text | In the source (observed); in the built loader expected, not observed | Signature, heuristic |
| Private memory becomes executable, and a thread starts in it | Yes, at every run: expected from the code | Behaviour |
| `calc.exe` started by a program whose own code starts no program | Yes, by the shellcode: expected from the code | Behaviour |
| One HTTP `GET` with `User-Agent: python-requests/2.34.2` at the start | Observed on Linux | Network |
| A Python runtime and `requests` packed into the file | Expected: the programs are not built | Heuristic |
| Unsigned, never seen before | Unsigned: expected. Not built | Reputation |

**Signature-based detection** compares the file with patterns of known malicious files: byte sequences, strings, hashes of whole files. It is fast and exact, and it sees only what is in the file. It found the shellcode in the C programs. In the Python loader there are no shellcode bytes to find.

**Heuristic detection** applies rules to the file's properties: packed or compressed content, an interpreter packed with a script, a program that allocates executable memory. It gives a score, not a name. Not tested here.

**Behaviour-based detection** watches the process: memory that changes from writable to executable, a thread that starts outside every loaded module, a child process that the parent normally would not start. It can catch a payload that has no known signature, and it sees less when a folder is excluded. Not tested here.

**Cloud and reputation** look up the file's hash and the signer. A file that has never been seen and is unsigned has no reputation. Not tested here.

## Confirmed security risks

These do not depend on Defender. They are in the code.

1. **The technique is the technique of a trojan.** The loader allocates private memory, makes it executable and starts a thread in it. This is what malicious loaders do, and a security product is right to flag it.
2. **A loader is only as harmless as its payload.** The loader runs whatever the endpoint answers, and `--payload` makes the reference endpoint serve any file's bytes. Nothing checks what they do. The demo payload is harmless; the tool is not.
3. **The endpoint decides what runs.** Whoever controls the endpoint, or can write `endpoint.txt` next to the program, decides what runs on the computer.
4. **The programs are not signed.** Nobody can prove from the file who built it.

## What is not verified

| Statement | Status | How to close it |
| --- | --- | --- |
| Defender's reaction to `loader.py`, `Kalkylator.exe` and `Endpoint.exe` | Not tested | Exercise 4 below, in the lab |
| That `run()` executes, and that Calculator opens | Not verified: `run()` has never executed | A run on 64-bit Windows, as in the [user guide](user-guide.md#7-test-safely-in-the-lab) |
| The names of the kernel functions as text in `Kalkylator.exe` | Expected, not observed | Build the programs; exercise 3 |
| The demo payload as hex text in `Endpoint.exe`, and not as raw bytes | Follows from the code; not examined on a built file | Build the programs; exercise 3 |
| The thread, the executable memory, Calculator as a child | Expected, not observed | Exercises 5 and 6 |
| The request headers on Windows and from the built loader | Observed on Linux with the scripts only | The endpoint's log line on Windows; exercise 7 |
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
   Expected (observed, 2026-12-16): the imports `argparse`, `base64`, `binascii`, `ctypes`, `sys`, `pathlib`, `requests` and `identity`, then `0`.
2. **Read Defender's state**, without changing it:
   ```powershell
   $s = Get-MpComputerStatus
   $s | Format-List AMRunningMode, RealTimeProtectionEnabled
   $s | Format-List AntivirusSignatureLastUpdated
   ```
   Write down the values, with the date.
3. **Read the built programs.** Size, signature and searches for text, with the commands of [Static analysis](user-guide.md#8-static-analysis) in the user guide. Write down what each search gives: the programs have not been examined.
4. **Scan each program without removing it.** `MpCmdRun.exe -Scan -ScanType 3 -File <program> -DisableRemediation` on `Kalkylator.exe`, then on `Endpoint.exe`. Write down the threat name and the exit code for each. Nothing is known in advance.
5. **Processes.** Task Manager on the Details tab, or Process Explorer, while the loader runs; then the process creation events, as in [Dynamic analysis](user-guide.md#9-dynamic-analysis) in the user guide. Expected: one row for the loader and one for `calc.exe`, with the loader's `ProcessID` as parent.
6. **The thread and the memory.** The **Threads** and **Memory** tabs of Process Explorer while the payload runs, or a debugger that stops the loader during the run. Expected: a thread that starts in private memory with the protection read-and-execute. After the run the memory is released (`loader.py:141`), so look during the run.
7. **The request.** Read the endpoint's line for the request. A packet capture is expected to show the headers above, in clear text on `http://`: not observed.
8. **Defender's lists.** `Get-MpThreat` and `Get-MpThreatDetection` list the threats Defender has registered and its protection history. Write down what they show.

None of these steps changes the program. No version of it tries to evade Defender or any other security product, and the project will not add that.
