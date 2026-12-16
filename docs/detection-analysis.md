# Detection analysis

What Microsoft Defender found in the lab, what that means, and what is still unknown. The four groups are kept apart on purpose, because mixing them is how a report becomes wrong.

- [Summary](#summary)
- [What was observed](#what-was-observed)
- [Confirmed security risks](#confirmed-security-risks)
- [Is the detection a false positive?](#is-the-detection-a-false-positive)
- [Static review of the programs of version 0.2.0](#static-review-of-the-programs-of-version-020)
- [What is not verified](#what-is-not-verified)
- [How antivirus reaches its verdict](#how-antivirus-reaches-its-verdict)
- [What an analyst can see](#what-an-analyst-can-see)
- [Analysis steps for the lab, not yet performed](#analysis-steps-for-the-lab-not-yet-performed)

## Summary

| Group | Statement | Basis |
| --- | --- | --- |
| **Observed detection** | Defender's on-demand scan names `Trojan:Win64/Meterpreter.E` on `loader.exe`, the console loader of step 1 | Defender's own output in the lab, 2026-12-06 |
| **Observed detection, version 0.1.0** | Defender names `Trojan:Win64/Meterpreter.E` (Severe) and `HackTool:Win32/PowerSploit.A` (High) on the downloaded release of 0.1.0 and its three programs | The owner's report from the lab's Windows machine, 2026-12-08 |
| **Observed, by the user, details missing** | Defender reacted when the release ZIP was downloaded from GitHub | The user's report of 2026-12-06; the threat name was not noted then |
| **Confirmed risk** | The programs contain Metasploit shellcode as plain bytes and use the loader technique (private memory made executable, thread started in it) | Source code and the built file |
| **Confirmed risk** | The builder embeds and the program runs any payload it is given, unchecked. A program built with `--endpoint` runs whatever its endpoint answers, at every start, or the demo payload in the file when nothing answers | Source code |
| **Suspected false positive** | None in the technical sense. The detection is right about the content. The name `Meterpreter` is broader than what the demo payload does | Reasoning below |
| **Not verified** | The same for version 0.2.0: its demonstration programs were never scanned or run on Windows. On 2026-12-15 the workflow read Defender on a GitHub Windows runner with real-time protection off, which says nothing about a detection. Which file of 0.1.0 gave which of the two names is not recorded. The endpoint program `Kalkylator.exe` holds the same payload bytes, so the same detection is expected, but it was never scanned or run. Reaction at run time without an exclusion; behaviour-based detection; other antivirus engines | Not tested |

## What was observed

All of it on 2026-12-06 in the lab's isolated Windows virtual machine. The file under test was `loader.exe` from step 1: 123 526 bytes, SHA-256 `FD1103C186BE03D704CBF3E4F5B445084BD2B4CAAC91C92F635C102606003A3C`, copied from Kali with `scp`; the hash on Windows matched the original.

**1. Defender was active.**

```powershell
$s = Get-MpComputerStatus
$s | Format-List AMRunningMode, RealTimeProtectionEnabled
$s | Format-List AntivirusSignatureLastUpdated
```

```text
AMRunningMode             : Normal
RealTimeProtectionEnabled : True
AntivirusSignatureLastUpdated : 2026-12-06 02:37:40
```

**2. The program ran, from an excluded folder.** `C:\labb` had been added to Defender's folder exclusions. `.\loader.exe` was started there and opened Calculator. That shows the mechanism works on Windows with the demo payload. It says nothing about detection, because an excluded folder is not scanned.

**3. A copy outside the exclusion was not blocked when it was written.** After the exclusion was removed:

```powershell
Copy-Item C:\labb\loader.exe $env:TEMP\loader.exe
Test-Path $env:TEMP\loader.exe
Get-MpThreat | Format-List ThreatName, SeverityID, IsActive, Resources
```

Result: `True` and an empty list. The file lay in `%TEMP%` and no threat was registered. Two explanations are possible; the test did not tell them apart: real-time protection scans a file when it is opened for reading or execution, and `Copy-Item` only writes and `Test-Path` only reads metadata; or an exclusion still covered the folder.

**4. An on-demand scan found the threat.**

```powershell
$mp = "$env:ProgramFiles\Windows Defender\MpCmdRun.exe"
& $mp -Scan -ScanType 3 -File $env:TEMP\loader.exe -DisableRemediation
$LASTEXITCODE
```

```text
Scanning C:\Users\...\AppData\Local\Temp\loader.exe found 1 threats.
Threat                  : Trojan:Win64/Meterpreter.E
Resources               : 1 total
        file                : C:\Users\...\AppData\Local\Temp\loader.exe
2
```

`-DisableRemediation` leaves the file in place and does not put the threat in the list, which is why step 3's list stayed empty and this scan did not change it. Exit code 2 means that threats were found.

**5. The release ZIP triggered a reaction at download.** The user reported that Defender reacted while `decoy-loader-lab-0.1.0-win64.zip` was downloaded from GitHub in the lab machine. Which protection reacted, and with which name, was not recorded.

**6. The owner's observations on the release of version 0.1.0, 2026-12-08.** The file was `decoy-loader-lab-0.1.0-win64.zip`, downloaded on 2026-12-06 from the GitHub release of that day. That release was built from the commit `037a572`, the version 0.1.0 of the project. It is **not** the code of version 0.2.0. Antivirus and real-time protection were on.

| What Defender showed | Value |
| --- | --- |
| Threat | `Trojan:Win64/Meterpreter.E`, severity Severe, threat ID 2147721833 |
| Threat | `HackTool:Win32/PowerSploit.A`, severity High, threat ID 2147725414 |
| Detection type and source | Concrete; Downloads and attachments, System and Real-Time Protection |
| Versions | Security intelligence 1.463.633.0, engine 1.1.26110.6 |
| Resources | `decoy-loader-lab-0.1.0-win64.zip`, `Anteckningar.exe`, `Kalkylark.exe`, `Textredigerare.exe` |
| Remediation | `Textredigerare.exe` was put in quarantine, result `0x00000000` |

The owner's report does not say which file caused which of the two names; Defender's protection history does (`Get-MpThreatDetection`). This closes step 1 of the analysis list below for version 0.1.0. It says nothing about version 0.2.0, whose demo payload is the same but whose programs were never scanned.

## Confirmed security risks

These do not depend on Defender. They are in the file and in the code.

1. **The file is what the scanner says.** `src/payload_demo.h` holds 296 bytes generated by Metasploit, stored unchanged except four bytes. In the built program they lie in `.data`, readable with a hex editor, together with the text `C:\Windows\System32\calc.exe`. A signature for this shellcode family must match.
2. **The technique is the technique of a trojan.** The program allocates private memory, makes it executable and starts a thread in it, behind a window that looks like something else. This is what malicious loaders do, and a security product is right to flag it.
3. **A loader is only as harmless as its payload.** `--payload` embeds any file's bytes, and the program runs them. The builder does not check, and cannot check, what they do. The demo payload is harmless; the tool is not. The endpoint program goes further: it holds the demo payload, and it takes whatever its endpoint answers when it starts, and runs it.
4. **The programs are not signed.** Nobody can prove from the file who built it, and the user's system has no signature to trust.

## Is the detection a false positive?

A false positive is when a product reports something that is not there. Here it is there: the file contains shellcode from Metasploit's framework. So the detection is correct about the content.

What the name suggests is wider than the truth. `Meterpreter` in `Trojan:Win64/Meterpreter.E` is the family that Microsoft gives to files with this shellcode. The demo payload is not a Meterpreter session: it starts Calculator and ends. Defender cannot see the purpose, only the bytes. Which bytes of the 296 trigger the signature is known only to Microsoft; [the analysis steps](#analysis-steps-for-the-lab-not-yet-performed) show how to narrow it down.

**Conclusion for the report:** the detection is a true positive on a harmless demonstration. It is not something to fix, hide or complain about. It is the expected result, and it is the point of the exercise.

## Static review of the programs of version 0.2.0

Done on 2026-12-15 on Linux, on the programs of the two packages of 0.2.0, without running them. Commands: `x86_64-w64-mingw32-objdump -h` and `-p`; a search for the first 16 bytes of the payload and for the command text; a C static assertion.

| Question | Result |
| --- | --- |
| What does the import table let the program do? | The notepad imports 77 functions from `KERNEL32.dll`, `USER32.dll`, `msvcrt.dll`, `GDI32.dll` and `COMCTL32.dll`; the spreadsheet adds 11 functions for the clipboard and text. No network library, no file or registry function, no function for writing into another process. The five programs without `--endpoint` of the packages were compared with a list of such libraries and functions: nothing found. The sixth, the endpoint program, imports `WINHTTP.dll`, and since the evening of 2026-12-15 the four file functions for `endpoint.txt`: no registry function, none for writing into another process, and no `WriteFile` (next table) |
| Which strings show what it does? | The payload lies as plain bytes in `.data`: at `0x2e20` in `Anteckningar.exe` and at `0x3220` in `Kalkylark.exe`. The command text `C:\Windows\System32\calc.exe` lies 267 bytes later in each |
| Is it signed? | No. The certificate table of every program is empty |
| Is it the demo payload and nothing else? | Each program holds the 296 bytes of `src/payload_demo.h` plus the closing zero exactly once. The hash of the 296 bytes is the same as in version 0.1.0. `sizeof(payload)` is 297, confirmed by a static assertion |
| Did the simplification of 0.2.0 change a program? | No. Every section of the four programs is byte for byte the same as in a build of the source of the original school project with the same compiler and the same options |
| What does a reference program hold? | No payload bytes and no command text. `KERNEL32.dll` without `VirtualAlloc`, `VirtualFree`, `CreateThread` and `CloseHandle`. The C runtime's `VirtualProtect` and `VirtualQuery` are in every build |
| What did the endpoint program hold on 2026-12-15? (`Kalkylator-endpoint.exe`, then the one program of the package, 107 008 bytes; earlier that evening the same was read on `Anteckningar-endpoint.exe`, 73 728 bytes) | No payload bytes and no command text. The address `http://127.0.0.1:8000/payload` as UTF-16LE at file offset 40 984 and the file name `endpoint.txt` at 41 044, the User-Agent text `NorthDetect Loader/0.2.0`, and `WINHTTP.dll` with 11 functions in the import table: `WinHttpOpen`, `WinHttpConnect`, `WinHttpCrackUrl`, `WinHttpOpenRequest`, `WinHttpSendRequest`, `WinHttpReceiveResponse`, `WinHttpQueryHeaders`, `WinHttpQueryDataAvailable`, `WinHttpReadData`, `WinHttpSetTimeouts`, `WinHttpCloseHandle`. For reading `endpoint.txt`, `KERNEL32.dll` with `GetModuleFileNameW`, `CreateFileW`, `ReadFile` and `CloseHandle`; `WriteFile` is not there. Not signed. The file was read, not run |

**On 2026-12-16 the program of the package is `Kalkylator.exe`** (107 520 bytes), and it holds the demo payload once, as a fallback for when no endpoint answers. Read on Linux with the same commands, not run: the 296 bytes of `src/payload_demo.h` plus the closing zero at file offset 40 032, exactly once, with the command text `C:\Windows\System32\calc.exe` inside the payload at 40 319. So it has the same static indicators as the demonstration programs, and three more: the address as UTF-16LE at 41 496, the file name `endpoint.txt` at 41 556, and `WINHTTP.dll` with 11 functions in the import table. The certificate table is empty. The same detection as on the programs that hold the demo payload is expected; Defender was not run on this file.

## What is not verified

| Statement | Why it is open | How to close it |
| --- | --- | --- |
| Defender gives the two programs of version 0.2.0 the same name | They were never scanned in the lab. Their payload is identical to `loader.exe` for the first 228 bytes and after byte 233; four bytes differ | `MpCmdRun.exe -Scan -ScanType 3 -File <program> -DisableRemediation` on each program |
| What happens when a program runs without a Defender exclusion | The only run was from an excluded folder | Remove the exclusion, start the program, read `Get-MpThreat` |
| Why the copy to `%TEMP%` was not blocked at write time | Two explanations fit | `Get-MpPreference` lists the exclusions; a read of the file by another program shows if real-time protection reacts then |
| Which protection reacted at the download, and with which name | Not recorded | Defender's protection history: `Get-MpThreatDetection` |
| What Defender does with the programs of version 0.2.0 on the GitHub runner | The workflow of 2026-12-15 built nothing with a payload, and the runner's Defender had real-time protection off (`RealTimeProtectionEnabled: False`), so the run says nothing about a detection | Nothing: the runner cannot answer it. A scan on a Windows machine, as in the rows above |
| Which name Defender gives the endpoint program `Kalkylator.exe` | It was never scanned or run. It holds the same payload bytes as the programs in which Defender reported `Trojan:Win64/Meterpreter.E`, so the same detection is expected; `WINHTTP.dll`, the address and the file name are added | `MpCmdRun.exe -Scan -ScanType 3 -File <program> -DisableRemediation` on it, in the lab |
| Behaviour-based detection and EDR products | None was used | Sysmon or an EDR in the lab, if the course provides one |
| Other antivirus engines | Not tested | Not planned. Uploading the file to a public multi-engine service would publish it |
| That the patched demo payload really ends only its thread | By computation only | Start a program and see if the window stays open |

## How antivirus reaches its verdict

**Signature-based detection** compares the file with patterns of known malicious files: byte sequences, strings, hashes of whole files. It is fast and exact, and it sees only what is in the file. Here it finds the shellcode and the command string. This is what happened in the lab.

**Heuristic detection** applies rules to the file's properties: packed or encrypted sections, unusual section names, an import table that mixes things that rarely belong together, a tiny program that allocates executable memory. It gives a score, not a name. Not tested here.

**Behaviour-based detection** watches the process: memory that changes from writable to executable, a thread that starts outside every loaded module, a child process that the parent normally would not start, scripts interpreted in memory, encryption of many files. It can catch a payload that has no known signature, and it sees less when a folder is excluded. Not tested here.

**Cloud and reputation** look up the file's hash and the signer. A file that has never been seen, is unsigned and comes from a private repository has no reputation. The download reaction probably belongs here, but that was not recorded.

| Signal | In this program | Kind of detection |
| --- | --- | --- |
| Metasploit shellcode bytes, unencrypted | Yes, in `.data` | Signature |
| Text `C:\Windows\System32\calc.exe` | Yes | Signature |
| `VirtualAlloc`, `VirtualProtect`, `CreateThread` in a small window program | Yes, in the import table | Heuristic |
| Unsigned, no reputation | Yes | Reputation |
| Private memory becomes executable | Yes, at start | Behaviour |
| Thread with start address outside every module | Yes, the payload thread | Behaviour |
| `calc.exe` started by a program that has no reason to start other programs | Yes | Behaviour |
| `WINHTTP.dll` in the import table of a small window program, with the User-Agent `NorthDetect Loader/0.2.0` and the address as UTF-16 text | Only in the endpoint program. The other programs have no network import | Signature, heuristic |
| One HTTP `GET` to the endpoint at the start of the program, before the payload runs | Only in the endpoint program; expected from the code, not measured | Behaviour, network |
| The file name `endpoint.txt` as UTF-16 text, with `CreateFileW` and `ReadFile` in the import table of a small window program | Only in the endpoint program. The program reads that one file at start and writes nothing | Signature, heuristic |

## What an analyst can see

**Without running the program:**

- `strings` or a hex editor shows the payload bytes and the command.
- A PE viewer shows GUI subsystem, no signature, the application manifest that turns on the theme, the icon, version information that names the decoy, and the import table with the three memory and thread functions.
- The window class name `DecoyLoaderWindow` stands in the file as UTF-16 text.
- The SHA-256 of the file identifies it exactly, and it can be compared with a value recorded elsewhere.
- In the endpoint program, a PE viewer shows `WINHTTP.dll` with 11 functions and the four file functions `GetModuleFileNameW`, `CreateFileW`, `ReadFile` and `CloseHandle` among the imports, and a hex editor shows the address, the file name `endpoint.txt` and the User-Agent text as UTF-16. The demo payload is in the file too, so the same detection as on the demonstration programs is expected; the file was not scanned. The endpoint's log shows one `GET` from the program at each start, and it is the only sign that the payload came from the endpoint.

**With the program running** (expected from the code; not measured in this lab):

- The process has one private memory region of 4 096 bytes with the protection read-and-execute. It is not backed by a file.
- One thread of the process starts at an address in that region.
- A child process `calc.exe` has the program as parent.
- The program's exit code is always 0, whatever the payload did.

Process creation events (Windows event 4688, Sysmon event 1) show the second point's child process; thread and memory telemetry can show the first two.

## Analysis steps for the lab, not yet performed

These steps are meant to understand a detection, not to get past one. Do each in the isolated lab machine and write down the output.

1. **Scan each program of the release.** Run the `MpCmdRun.exe` command above on `Kalkylator.exe`, and on `Anteckningar.exe` and `Kalkylark.exe` from a build of your own (they are no longer in the package). Note the threat name for each. **Done for version 0.1.0 by the owner on 2026-12-08 (observation 6). Not done for version 0.2.0.**
2. **Find out which part triggers.** Scan a reference program of the notepad, `Anteckningar-reference.exe`: it has the window code of the notepad and no payload. If it is clean, the signature sits in the shellcode and not in the window code. The result says something about signatures, nothing about safety: the program runs the shellcode that is built into it.
3. **Read the protection history.** `Get-MpThreatDetection` and `Get-MpThreat` list every detection with its name and the file. Compare with the names from the download.
4. **Run without the exclusion.** Remove the exclusion, start the program, and read `Test-Path` and `Get-MpThreat`. Then restore the exclusion only if you need it again.
5. **Check the thread claim.** With the program running, look at its threads and their start addresses in a tool such as Process Explorer, or in a debugger. The payload thread has finished by then; the allocated memory region is still there.

None of these steps changes the program. No version of it tries to evade Defender or any other security product, and the project will not add that.
