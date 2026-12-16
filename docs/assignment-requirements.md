# Assignment requirements

The assignment's requirements compared with what the project contains. The purpose is that the teacher can assess the project quickly and see which knowledge was applied, and that nothing is claimed that was not built or tested.

- [About the source text](#about-the-source-text)
- [Status at a glance](#status-at-a-glance)
- [Addition by the teacher on 2026-12-15: the payload from a REST endpoint](#addition-by-the-teacher-on-2026-12-15-the-payload-from-a-rest-endpoint)
- [Requirement 1: Build a loader for education](#requirement-1-build-a-loader-for-education)
- [Requirement 2: Publish on GitHub for the teacher to test](#requirement-2-publish-on-github-for-the-teacher-to-test)
- [Requirement 3: Look like another program, and be it](#requirement-3-look-like-another-program-and-be-it)
- [Requirement 4: Really be a loader](#requirement-4-really-be-a-loader)
- [Requirement 5: Enter the computer of the person who clicked](#requirement-5-enter-the-computer-of-the-person-who-clicked)
- [Requirement 6: Educational purpose for the red team course](#requirement-6-educational-purpose-for-the-red-team-course)
- [Knowledge demonstrated](#knowledge-demonstrated)
- [Questions for the teacher](#questions-for-the-teacher)

## About the source text

The teacher's original text was not available when this document was written. The requirements below are taken from the student's account of the assignment, worded as closely as possible. **They are not the teacher's original wording, and they have not been checked against it.** Nothing has been added to them. Where the material does not say something, it is listed under [questions for the teacher](#questions-for-the-teacher) instead of being assumed.

The assignment as relayed by the student (Swedish, verbatim):

> vi ska bygga en loader i utbildningssyfte som vi ska lägga ut på github så läraren kan testa den. ett exempel är då att ett program kan se ut som exempelvis en excelfil, när man klickar på den är det också det, så inget ser konstigt ut, men egentligen är det en loader, så när nån klickat på den kan man komma in och se saker från personens dator. detta är i utbildnignsyfte för redteam kursen vi kommer ha

In English: *We shall build a loader for educational purposes and publish it on GitHub so that the teacher can test it. One example is a program that can look like, for example, an Excel file: when you click it, it is also that, so nothing looks strange, but really it is a loader, so when someone has clicked it you can get in and look at things from that person's computer. This is for educational purposes for the red team course we will have.*

The text was split into six requirements. Test results refer to [test-results.md](test-results.md); the evidence for Defender's detection is in [detection-analysis.md](detection-analysis.md).

## Status at a glance

| # | Requirement, in short | Status |
| --- | --- | --- |
| 1 | Build a loader, for education | **Fulfilled.** The owner ran both demonstration programs on a Windows machine on 2026-12-15, and both opened Calculator: evidence for the window code and the five memory steps, which the endpoint program shares. The endpoint program itself is not verified. The reference programs and 69 tests passed on a GitHub Windows runner on 2026-12-16 |
| 2 | Publish on GitHub so the teacher can test it | **Fulfilled.** The repository `northdetect-loader` is public, release `v0.2.0` holds both packages, and the folder `windows` of the repository holds the endpoint program with `endpoint.txt`, `Readme.txt` and `SHA256SUMS`, so the ZIP under **Code → Download ZIP** holds them |
| 3 | Look like another program and be it, so nothing looks strange | **Partly fulfilled.** A working window of a program type, not a document file. Three skins; the calculator, the window of the program of the release, is checked by the interface test: 30 checks |
| 4 | Really be a loader | **Fulfilled** |
| 5 | Enter the computer of the person who clicked | **Not fulfilled.** Deliberately not built |
| 6 | Educational purpose for the red team course | **Fulfilled** through the documentation |
| 7 | The payload from a REST endpoint (addition by the teacher on 2026-12-15) | **Fulfilled.** The program itself asks an arbitrary REST endpoint when it starts, and runs the demo payload in the file when nothing answers. Not verified on Windows: the endpoint program has not been run, and the fallback has never run anywhere |

## Addition by the teacher on 2026-12-15: the payload from a REST endpoint

| | |
| --- | --- |
| Requirement | "inlämnings uppgift ett är requests lib för att interaktera med en endpunkt tidigare var det en exakt port och ip nu kan den ju göras med arbiträrt så länge du kan få ut json från den. Loadern ska köra shellcode som är en calc inte starta calc.exe för det finns shellcode för det som klr ett program bara för att förtydliga". The owner's report of the teacher's words, as above. In English: the first assignment is the `requests` library for interacting with an endpoint. Earlier the endpoint was an exact port and IP; now it can be any endpoint, as long as JSON can be got from it. The loader shall run shellcode that is a calc, not start `calc.exe` |
| Status | **Fulfilled.** The program of the release, `Kalkylator.exe`, opens its own calculator window and asks the endpoint itself when it starts, as the owner corrected on 2026-12-15: the fetch belongs in the program, not in the builder. With an endpoint answering, the payload comes from the endpoint; without one, the demo payload in the file runs (the owner's decision of 2026-12-16). The address comes from `endpoint.txt` next to the program, so any endpoint can be used without a new build. Not verified on Windows: the endpoint program has not been run |
| Implementation | `build_loader.py --endpoint URL` builds a program that holds the demo payload as a fallback. Every time the program starts, its payload thread reads the address from `endpoint.txt` in the program's own folder (`endpoint_from_file()` in `src/decoy_loader.c`, checked by `endpoint_address()` in `src/endpoint_decode.h`; one `http://` or `https://` address, else the address from the build) and sends one `GET` to it with Windows' own WinHTTP (timeouts 5, 5, 10 and 10 seconds, at most 16 MiB, status 200 required), reads the field `payload` of the JSON answer as base64 (`src/endpoint_decode.h`) and runs the bytes through the same five memory steps (`run_payload()` in `src/decoy_loader.c`). When `endpoint_payload()` returns `NULL`, `payload_thread()` runs the demo payload from the file through the same steps. Nothing is fetched at build time, and the builder needs no package beyond Python's standard library. `endpoint_server.py` is a reference endpoint on Python's standard library only: `GET /payload` answers with the demo payload in base64, `GET /` tells its size and SHA-256, any other path is 404. The second point, the shellcode that starts Calculator, was already met: see requirement 4 |
| Files | `build_loader.py` (the argument `--endpoint`, the address check), `src/decoy_loader.c` (`endpoint_from_file()`, `endpoint_payload()`, `run_payload()`), `src/endpoint_decode.h` (`endpoint_address()`, `json_string_field()`, `base64_decode()`), `endpoint.txt` in the package, `endpoint_server.py`, `tests/test_build_loader.py`, `tests/decode_probe.c`, `.github/workflows/windows-endpoint.yml` (prepared, not run) |
| How it was verified | The JSON field and base64 reader were tested in plain C with the machine's own compiler: 19 answers and a 300-byte payload (20 tests); they passed on the GitHub Windows runner too, compiled there with MinGW. Seven bad addresses are refused and two forbidden combinations (2 tests). `endpoint.txt` is read and checked in plain C with 14 answers (1 test). An endpoint program builds, holds the address and the file name in UTF-16LE, imports `WINHTTP.dll` and the four file functions `GetModuleFileNameW`, `CreateFileW`, `ReadFile` and `CloseHandle`, has no `WriteFile`, the demo payload exactly once (296 bytes and the closing zero) and the five steps present (1 test, with the marker `payload`). The reference workflow passed every step: [run 49767184399](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49767184399) on 2026-12-16, 69 passed, 10 deselected; the interface test passed for the three reference programs with 24, 21 and 30 checks. **The endpoint program `Kalkylator.exe` has never been run, neither on Windows nor on Linux, with an endpoint answering or without one, and the fallback has never run anywhere. Reading `endpoint.txt` has not run on Windows either.** The owner tests it in the lab VM |
| Result | 76 passed, 3 skipped on Linux on 2026-12-16; without the tests with a payload: 66 passed, 3 skipped, 10 deselected. On the GitHub Windows runner 69 of the 79 tests passed; the ten with the marker `payload` were not run there. The run of the endpoint program: Never run |
| Deviation and limitations | The endpoint program contacts a remote endpoint and runs what it answers, unchecked, every time it starts; `https` with a trusted certificate is the only protection on the way, and a certificate the machine does not trust fails. The builder's window has no field for it: `--endpoint` is on the command line only. Endpoints on another machine and `https` were not tested. Whoever can write in the program's folder can point it at another endpoint through `endpoint.txt`. The content of the payload is never checked, as with `--payload`. The workflow `windows-endpoint.yml` is prepared and has not run: it needs the owner's explicit acceptance, because the demo payload in the program would run on the runner if the fetch failed |

## Requirement 1: Build a loader for education

| | |
| --- | --- |
| Requirement | "vi ska bygga en loader i utbildningssyfte" |
| Status | **Fulfilled** |
| Implementation | `src/decoy_loader.c` runs a payload in a thread of the program's own process in five steps: `VirtualAlloc`, `CopyMemory`, `VirtualProtect`, call, `VirtualFree`. `build_loader.py` builds the program from it, with the demo payload or with a payload file of one's own (`--payload`). `loader.c` is the same loader in its simplest form, as step 1 |
| Files | `src/decoy_loader.c` (the function `payload_thread`), `build_loader.py`, `src/payload_demo.h`, `loader.c`, `payload.h` |
| How it was verified | Three automated tests build the two programs and check that each is a window program that contains the demo payload. One test embeds a custom payload byte for byte. Two tests check that a program built without `--payload` holds the demo payload, 296 bytes plus the closing zero, exactly once. The step-1 loader was started on the lab's Windows machine and opened Calculator. On a GitHub Windows runner on 2026-12-16, 69 of the 79 tests passed: the reference package was built there, and the three interface tests passed against the reference programs. The ten tests with the marker `payload` did not run there. On 2026-12-15 the owner started both demonstration programs on a Windows machine, and both opened Calculator. That is evidence for the window code and the five memory steps, which the endpoint program shares; the endpoint program itself, the only program in the package, is not verified |
| Result | 76 passed, 3 skipped (the interface tests need Windows) on 2026-12-16. Calculator opened on Windows when the step-1 loader was run on 2026-12-06. The owner started both demonstration programs of this release on a Windows machine on 2026-12-15, and both opened Calculator (`docs/test-results.md`, section 0.10); the reference programs ran on a GitHub Windows runner (`docs/test-results.md`, section 0.9) |
| Deviation | None against the requirement. The window's behaviour after the start is unverified on Windows, because the owner's test reports only that both programs start and open Calculator |

## Requirement 2: Publish on GitHub for the teacher to test

| | |
| --- | --- |
| Requirement | "som vi ska lägga ut på github så läraren kan testa den" |
| Status | **Fulfilled.** The owner ran both demonstration programs on a Windows machine on 2026-12-15, and both opened Calculator; the reference programs, the interface test and 70 tests passed on a GitHub Windows runner on 2026-12-15 |
| Implementation | A public repository, `jennie-cyber/northdetect-loader`, with the source. Release `v0.1.0` holds the three programs of that version. Release `v0.2.0` holds the one program of this version, the calculator `Kalkylator.exe`, with `endpoint.txt`, `Readme.txt` and `SHA256SUMS`, and a second package with the reference programs without payload. The two demonstration programs with the demo payload are still built by the builder, but they are not in the package any more. The same four files are in the repository itself, in the folder `windows`, so the ZIP under **Code → Download ZIP** on the page of the repository holds them. README files in English and Swedish have a download part and explain how to test safely |
| Files | The repository on GitHub; `README.md`, `README.sv.md`, `docs/user-guide.md`, `make_release.py` |
| How it was verified | The repository and the release `v0.1.0` were read back from GitHub on 2026-12-06. On 2026-12-15 the repository was renamed to `northdetect-loader`, made public, and release `v0.2.0` was published with both packages, built from a clean copy of the project. The same day both packages were downloaded again without an account: both downloads gave the file, and its SHA-256 value was the one in `docs/test-results.md`. The old address `decoy-loader-lab` redirects to the new one. Later the same day the folder `windows` was committed, and the ZIP under **Code → Download ZIP** was downloaded without an account. After the endpoint program was added, the packages of the release were published again and that ZIP was downloaded again, after the push of commit `0d0598b`: it held the five files of the folder, `sha256sum -c SHA256SUMS` gave 3 times `OK`, and the three programs were byte for byte the ones of the release package. In the evening the package was built again with one program and `endpoint.txt`, and the folder `windows` was given the same four files; both packages were built in a clean copy and unpacked, and every value in `SHA256SUMS` matched (2 times `OK` and 3 times `OK`) |
| Result | The project is on GitHub and anyone can download it. The packages on the release of the late evening of 2026-12-15: `northdetect-loader-0.2.0-win64.zip` with SHA-256 `0a9ac5ffedb760e1e84230f0fe07c109bdab1df79dccccd158ecc34996e44813` and `northdetect-loader-0.2.0-reference-win64.zip` with `82b2a1eef351f99c8badb708fdcdcc5f83b3cbf10f6a9099183c8ed09b151fa8`; every file in them has the size and the SHA-256 of the clean copy of commit `24ee4b1`. On 2026-12-16 the normal package was built again in a clean copy of 41 files after commit `53e968f880`, with `Kalkylator.exe`: 56 013 B and SHA-256 `cd3ee5f6066b042441457e1d4cb54294610e392a48e05c98249c7c230a2cfe26`. The reference package is unchanged |
| Deviation and limitations | No licence has been chosen; until one is, all rights reserved. The two demonstration programs ran once on a Windows machine, by the owner on 2026-12-15: both opened Calculator, and nothing else was written down (`docs/test-results.md`, section 0.10); what the tests on a GitHub Windows runner showed is in section 0.9 |

## Requirement 3: Look like another program and be it

| | |
| --- | --- |
| Requirement | "ett program kan se ut som exempelvis en excelfil, när man klickar på den är det också det, så inget ser konstigt ut" |
| Status | **Partly fulfilled** |
| Implementation | Three skins: a notepad, a spreadsheet with a table, name box and formula bar, and a calculator with a display and twenty keys that calculates. The calculator is the window of the program of the release, `Kalkylator.exe`. The window is a real window with working controls. Since version 0.2.0 every program has the Windows theme, its own icon, a menu bar with working commands and a status bar. The program is built as a window program, so no console window appears. The file's version information names the skin, not the loader |
| Files | `src/decoy_loader.c` (the three skin blocks, `create_menu` and `copy_text_to_clipboard`), `build_loader.py` (`resource_text`), `src/icons/`, `tests/ui_probe.c` |
| How it was verified | Automated tests check for every skin that the program is a window program (GUI subsystem) and that the version information, the icon and the manifest are in the file. The builder's window was checked on a virtual display. The owner started both demonstration programs on a Windows machine on 2026-12-15; whether the window was looked at was not reported. A fourth test, `test_calculator_skin_holds_its_keys_and_display`, checks that the calculator holds its keys and its display. The interface test (`ui_probe.exe`) passed against the three reference programs on a GitHub Windows runner on 2026-12-15; for the calculator, `ui_probe.exe Kalkylator-reference.exe calc`, it made 30 checks: window, title, menu bar, display, status bar and its two parts, icon, width 360 at DPI 96, equal margins, the twenty keys, `7 + 8 = 15`, the expression in the status bar, Kopiera resultat puts `15` on the clipboard, `9 × 6 = 54`, `5 ÷ 0` gives the message, `C` starts over, `1,5 − 1 = 0,5`, `←`, typing `7 + 8` and Enter gives 15, Esc, Statusrad hides and shows the bar, Om, and the end with code 0. For the others it confirmed title, menu bar, content control, status bar, icon, width at DPI 96, layout, the commands of the menus, Ctrl+A and Ctrl+N, and the end with code 0 |
| Result | 76 passed, 3 skipped (the interface tests need Windows) on 2026-12-15. On the GitHub Windows runner the interface test passed for the three reference programs (`SUMMARY passed=24 failed=0 skipped=0`, `SUMMARY passed=21 failed=0 skipped=0` and `SUMMARY passed=30 failed=0 skipped=0`). How the window looks on a real Windows 10 or 11 screen was not verified; the owner started the demonstration programs on 2026-12-15, and both opened Calculator |
| Deviation and limitations | (1) The example in the assignment names an Excel **file**. The project imitates types of **programs**, not a document file, and it does not use Microsoft's names, icons or logos. (2) "It is also that" holds only in part: you can type and format, but nothing can be opened or saved, the spreadsheet does not calculate, and the calculator shows nothing on a real screen yet. (3) The windows and the builder's window are in Swedish; the command line is English by default and Swedish with `--lang sv`. The look introduced in version 0.2.0 (theme, icon, menu bar, status bar) has been confirmed by the interface test on a GitHub Windows runner (Windows Server 2025) for the reference programs, but not seen on a real Windows screen, and the owner's run of the demonstration programs says nothing about the look. (4) The skins do not use the assignment's example of a document file on purpose: a file that pretends to be a document is the trick of real malicious mail, and the teacher should say whether it is required |

## Requirement 4: Really be a loader

| | |
| --- | --- |
| Requirement | "men egentligen är det en loader" |
| Status | **Fulfilled** |
| Implementation | The payload thread starts before the window is created and runs invisibly next to it. The demo payload opens Calculator, so it is visible that something ran. The shellcode starts Calculator itself; the program's own code starts no program. That holds for the endpoint program too: its payload comes from the endpoint when it answers and otherwise is the demo payload in the file, and the program's own code starts no program either way |
| Files | `src/decoy_loader.c` (the function `payload_thread`, and the start of `WinMain`), `src/payload_demo.h` |
| How it was verified | Same tests as requirement 1. The step-1 loader with (almost) the same payload opened Calculator on Windows. Both demonstration programs opened Calculator on Windows in the owner's test on 2026-12-15: evidence for the window code and the five memory steps that the endpoint program shares. The endpoint program itself has not been run. The teacher asked for it to be clear that the shellcode starts Calculator and not the program's own code. So the two demonstration programs, `Anteckningar.exe` and `Kalkylark.exe` (then published, now built by the builder only), were read on 2026-12-15 (`x86_64-w64-mingw32-objdump -p`): their import tables hold no function that starts a program, no `WinExec`, no `CreateProcess`, no `ShellExecute` (0 matches in both files). From `KERNEL32.dll` the program's own code imports the five loader functions and window helpers only. `calc.exe` occurs exactly once in each file, and that place lies inside the 296 bytes of the payload |
| Result | 76 passed, 3 skipped (the interface tests need Windows). The loader runs shellcode, and the program's own code starts no program: the shellcode resolves `WinExec` itself, at run time, through the process environment block, and calls it. The C code never starts a program. That was already so in 0.1.0 and in the first 0.2.0. The payload is in every program built without `--payload`, exactly once. Both demonstration programs of this release opened Calculator on Windows in the owner's test on 2026-12-15 |
| Deviation | The demo payload differs from Metasploit's output in four bytes so that it ends only its own thread. Calculator opened in the owner's run on Windows on 2026-12-15; that the window stays open after it was not reported, so the patch is confirmed only in part |

## Requirement 5: Enter the computer of the person who clicked

| | |
| --- | --- |
| Requirement | "så när nån klickat på den kan man komma in och se saker från personens dator" |
| Status | **Not fulfilled.** Not built, on purpose |
| Implementation | None. The demo payload starts Calculator and ends. The project contains no remote access, no collection of information, no command channel and no persistence. The programs built without `--endpoint` import no networking function and cannot open a connection. The endpoint program (`--endpoint`) is the one exception on the connection: it contacts a remote endpoint and runs what it answers when it starts. It sends only one `GET` with the User-Agent `NorthDetect Loader/0.2.0` and nothing of the computer; there is no command channel and no remote access |
| Files | `src/payload_demo.h`, `src/decoy_loader.c` (import table, see [architecture.md](architecture.md#the-pe-file)), `src/endpoint_decode.h` |
| How it was verified | The import table of a built program was read: no network library, no file or registry function, no function for writing into another process. The endpoint program's import table was read too: `WINHTTP.dll` with 11 functions and the four file functions that read `endpoint.txt`; no registry function, no function for writing a file or for writing into another process |
| Result | The requirement is not met |
| Deviation and limitations | This part of the example describes a trojan with remote access to another person's computer. Building it would turn a training tool into a functioning intrusion tool, which cannot be used on anyone without their written permission and is a crime otherwise. The student chose to leave it out and to document the mechanism with a harmless payload instead. **This is a deviation from the assignment's example and must be discussed with the teacher** |

## Requirement 6: Educational purpose for the red team course

| | |
| --- | --- |
| Requirement | "detta är i utbildnignsyfte för redteam kursen vi kommer ha" |
| Status | **Fulfilled** |
| Implementation | Documentation that explains the technique and its detection: README in English and Swedish, architecture, code walkthrough, detection analysis, user guide with static and dynamic analysis, test results, security policy |
| Files | `README.md`, `README.sv.md`, `docs/`, `SECURITY.md` |
| How it was verified | Every technical statement in the documents was compared with the source code and with a build. The statements are marked as observed, expected or not verified |
| Result | The documents exist and were reviewed |
| Deviation | None |

## Decisions of 2026-12-08 and their consequences

**Status: implemented on 2026-12-15, as version 0.2.0.** The tables above describe version 0.2.0.

The owner decided on 2026-12-08:

1. The **original school project** is preserved separately: version 0.1.0 as committed (`037a572`) and published (release `v0.1.0`), and a snapshot of the working state of 0.2.0 before the change below. The snapshot is the backup of 2026-12-08, `northdetect-loader-school-project-2026-12-08`.
2. The **distribution version** of NorthDetect Loader, the one that is given to the teacher and published, uses a fixed, harmless demonstration component only: the demo payload of `src/payload_demo.h`, which opens Calculator. The option to build a program around a payload file of one's own (`--payload`) is removed from it.
3. The text editor is removed as a demonstration option. The program types left are the notepad and the spreadsheet.

Consequences for the requirements:

| Requirement | Consequence | Status |
| --- | --- | --- |
| 1. Build a loader for education | Still fulfilled, and reversed on 2026-12-15: the option to build with a payload of one's own is back. A loader is a program that makes the operating system run shellcode; the demo payload is shellcode. Both tests exist: one embeds a custom payload byte for byte, one proves that a program built without `--payload` holds the demo payload exactly once | Done |
| 2. Publish on GitHub | Unchanged. The normal package holds the endpoint program with `endpoint.txt`; the builder still makes the demonstration programs with the demo payload, and it also takes a payload of one's own | Published as release `v0.2.0` on 2026-12-15 |
| 3. Look like another program and be it | Two program types instead of three: the text editor is removed. Late on 2026-12-15 the calculator was added as a third type; it is the program of the release. The note for the teacher stays: the assignment's example names a document file, not a program | Done |
| 4. Really be a loader | Unchanged. The demo payload and the five memory steps are not changed | Nothing to do |
| 5. Enter the computer of the person who clicked | Unchanged: not built, on purpose. The distribution version cannot take any other payload than the demo component | Nothing to do |
| 6. Educational purpose | Unchanged. The differences between the original school project and the distribution version are documented here and in the README | Done |

What the teacher should be told: the programs run the fixed harmless demo payload, or what the endpoint answers. The builder can also embed a payload file of one's own, for the lab only.

**On 2026-12-15 the owner reversed decision 2 for the school project.** The option to build with a payload file of one's own is back. It is not a backdoor, it is for the school environment only, and it is to be published only so that the teacher can look at it.

## Knowledge demonstrated

| Area | Applied in |
| --- | --- |
| Windows memory management | `VirtualAlloc`, `VirtualProtect`, `VirtualFree`, page protection, writable and executable kept apart |
| Threads and processes | A payload thread next to the window's message loop |
| Win32 programming | Window classes, messages, common controls, rich edit, resources |
| Cross-compilation and the PE format | MinGW-w64, `windres`, sections, import table, subsystem, version information |
| Shellcode | Metasploit generation, `block_api` hash resolution, `EXITFUNC`, byte-level analysis |
| Python | `argparse`, `tkinter`, `subprocess`, `tempfile`, `pathlib`, threads, input validation |
| Testing | `pytest`, parametrized tests, tests of error paths, checksums, an interface test that drives a Windows program from outside |
| Static and dynamic analysis | Hashes, strings, PE structure, process and thread analysis, Defender's command line |
| Detection | Signature-based, heuristic and behaviour-based detection, with an observed detection |
| Security thinking | Trust boundaries, least change in the lab, cleanup, responsible use, what the project will not build |
| Release hygiene | Version number in one place, checksums, changelog |
| Continuous integration | A workflow for GitHub Actions on a Windows runner, limited to builds without payload. It ran ten times on 2026-12-15 and twice on 2026-12-16; the last run, [49767184399](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49767184399), passed every step. A second workflow for the endpoint program is prepared and has not run; it needs the owner's explicit acceptance, because the fallback would run on the runner if the fetch failed |

## Questions for the teacher

The material does not answer these. They are asked instead of assumed.

1. Is a harmless payload enough to pass, or is remote access to the computer of the person who clicked required?
2. Must the decoy imitate a document file such as an Excel sheet, or is a working program window enough?
3. Does the assignment require the program to pass antivirus? The project does not attempt that and will not.
4. How will the teacher test: on which system, with antivirus on or off, and with what access to the repository?
5. What are the grading criteria?
6. May the project be made public, or should the repository stay private with the teacher invited?
