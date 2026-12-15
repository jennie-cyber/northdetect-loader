# Assignment requirements

The assignment's requirements compared with what the project contains. The purpose is that the teacher can assess the project quickly and see which knowledge was applied, and that nothing is claimed that was not built or tested.

- [About the source text](#about-the-source-text)
- [Status at a glance](#status-at-a-glance)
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
| 1 | Build a loader, for education | **Fulfilled.** The owner ran both demonstration programs on a Windows machine on 2026-12-15, and both opened Calculator. The reference programs and 21 tests passed on a GitHub Windows runner |
| 2 | Publish on GitHub so the teacher can test it | **Fulfilled.** The repository `northdetect-loader` is public, release `v0.2.0` holds both packages, and the two programs are in the folder `windows` of the repository, so the ZIP under **Code → Download ZIP** holds them |
| 3 | Look like another program and be it, so nothing looks strange | **Partly fulfilled.** A working window of a program type, not a document file |
| 4 | Really be a loader | **Fulfilled** |
| 5 | Enter the computer of the person who clicked | **Not fulfilled.** Deliberately not built |
| 6 | Educational purpose for the red team course | **Fulfilled** through the documentation |

## Requirement 1: Build a loader for education

| | |
| --- | --- |
| Requirement | "vi ska bygga en loader i utbildningssyfte" |
| Status | **Fulfilled** |
| Implementation | `src/decoy_loader.c` runs a payload in a thread of the program's own process in five steps: `VirtualAlloc`, `CopyMemory`, `VirtualProtect`, call, `VirtualFree`. `build_loader.py` builds the program from it, with the demo payload or with a payload file of one's own (`--payload`). `loader.c` is the same loader in its simplest form, as step 1 |
| Files | `src/decoy_loader.c` (the function `payload_thread`), `build_loader.py`, `src/payload_demo.h`, `loader.c`, `payload.h` |
| How it was verified | Three automated tests build the two programs and check that each is a window program that contains the demo payload. One test embeds a custom payload byte for byte. Two tests check that a program built without `--payload` holds the demo payload, 296 bytes plus the closing zero, exactly once. The step-1 loader was started on the lab's Windows machine and opened Calculator. On a GitHub Windows runner on 2026-12-15, 21 of the 29 tests passed: the reference package was built there, and the two interface tests passed against the reference programs. The eight tests with the marker `payload` did not run there. On 2026-12-15 the owner started both demonstration programs on a Windows machine, and both opened Calculator |
| Result | 27 passed, 2 skipped (the interface tests need Windows) on 2026-12-15. Calculator opened on Windows when the step-1 loader was run on 2026-12-06. The owner started both demonstration programs of this release on a Windows machine on 2026-12-15, and both opened Calculator (`docs/test-results.md`, section 0.10); the reference programs ran on a GitHub Windows runner (`docs/test-results.md`, section 0.9) |
| Deviation | None against the requirement. The window's behaviour after the start is unverified on Windows, because the owner's test reports only that both programs start and open Calculator |

## Requirement 2: Publish on GitHub for the teacher to test

| | |
| --- | --- |
| Requirement | "som vi ska lägga ut på github så läraren kan testa den" |
| Status | **Fulfilled.** The owner ran both demonstration programs on a Windows machine on 2026-12-15, and both opened Calculator; the reference programs, the interface test and 21 tests passed on a GitHub Windows runner on 2026-12-15 |
| Implementation | A public repository, `jennie-cyber/northdetect-loader`, with the source. Release `v0.1.0` holds the three programs of that version. Release `v0.2.0` holds the two programs of this version, `Readme.txt` and `SHA256SUMS`, and a second package with the reference programs without payload. The two programs are also in the repository itself, in the folder `windows`, so the ZIP under **Code → Download ZIP** on the page of the repository holds them. README files in English and Swedish have a download part and explain how to test safely |
| Files | The repository on GitHub; `README.md`, `README.sv.md`, `docs/user-guide.md`, `make_release.py` |
| How it was verified | The repository and the release `v0.1.0` were read back from GitHub on 2026-12-06. On 2026-12-15 the repository was renamed to `northdetect-loader`, made public, and release `v0.2.0` was published with both packages, built from a clean copy of the project. The same day both packages were downloaded again without an account: both downloads gave the file, and its SHA-256 value was the one in `docs/test-results.md`. The old address `decoy-loader-lab` redirects to the new one. Later the same day the folder `windows` was committed, and the ZIP under **Code → Download ZIP** was downloaded without an account: it holds the four files, and the two programs are byte for byte the ones of the release package |
| Result | The project is on GitHub and anyone can download it |
| Deviation and limitations | No licence has been chosen; until one is, all rights reserved. The two programs of this release ran once on a Windows machine, by the owner on 2026-12-15: both opened Calculator, and nothing else was written down (`docs/test-results.md`, section 0.10); what the tests on a GitHub Windows runner showed is in section 0.9 |

## Requirement 3: Look like another program and be it

| | |
| --- | --- |
| Requirement | "ett program kan se ut som exempelvis en excelfil, när man klickar på den är det också det, så inget ser konstigt ut" |
| Status | **Partly fulfilled** |
| Implementation | Two skins: a notepad, and a spreadsheet with a table, name box and formula bar. The window is a real window with working controls. Since version 0.2.0 every program has the Windows theme, its own icon, a menu bar with working commands and a status bar. The program is built as a window program, so no console window appears. The file's version information names the skin, not the loader |
| Files | `src/decoy_loader.c` (the two skin blocks and `create_menu`), `build_loader.py` (`resource_text`), `src/icons/`, `tests/ui_probe.c` |
| How it was verified | Automated tests check for every skin that the program is a window program (GUI subsystem) and that the version information, the icon and the manifest are in the file. The builder's window was checked on a virtual display. The owner started both demonstration programs on a Windows machine on 2026-12-15; whether the window was looked at was not reported. The interface test (`ui_probe.exe`) passed against both reference programs on a GitHub Windows runner on 2026-12-15: it confirmed title, menu bar, content control, status bar, icon, width at DPI 96, layout, the commands of the menus, Ctrl+A and Ctrl+N, and the end with code 0 |
| Result | 27 passed, 2 skipped (the interface tests need Windows) on 2026-12-15. On the GitHub Windows runner the interface test passed for both reference programs (`SUMMARY passed=24 failed=0 skipped=0` and `SUMMARY passed=21 failed=0 skipped=0`). How the window looks on a real Windows 10 or 11 screen was not verified; the owner started the demonstration programs on 2026-12-15, and both opened Calculator |
| Deviation and limitations | (1) The example in the assignment names an Excel **file**. The project imitates types of **programs**, not a document file, and it does not use Microsoft's names, icons or logos. (2) "It is also that" holds only in part: you can type and format, but nothing can be opened or saved, and the spreadsheet does not calculate. (3) The windows and the builder's window are in Swedish; the command line is English by default and Swedish with `--lang sv`. The look introduced in version 0.2.0 (theme, icon, menu bar, status bar) has been confirmed by the interface test on a GitHub Windows runner (Windows Server 2025) for the reference programs, but not seen on a real Windows screen, and the owner's run of the demonstration programs says nothing about the look. (4) The skins do not use the assignment's example of a document file on purpose: a file that pretends to be a document is the trick of real malicious mail, and the teacher should say whether it is required |

## Requirement 4: Really be a loader

| | |
| --- | --- |
| Requirement | "men egentligen är det en loader" |
| Status | **Fulfilled** |
| Implementation | The payload thread starts before the window is created and runs invisibly next to it. The demo payload opens Calculator, so it is visible that something ran |
| Files | `src/decoy_loader.c` (the function `payload_thread`, and the start of `WinMain`), `src/payload_demo.h` |
| How it was verified | Same tests as requirement 1. The step-1 loader with (almost) the same payload opened Calculator on Windows. Both demonstration programs opened Calculator on Windows in the owner's test on 2026-12-15 |
| Result | 27 passed, 2 skipped (the interface tests need Windows). The payload is in every program built without `--payload`, exactly once. Both demonstration programs of this release opened Calculator on Windows in the owner's test on 2026-12-15 |
| Deviation | The demo payload differs from Metasploit's output in four bytes so that it ends only its own thread. Calculator opened in the owner's run on Windows on 2026-12-15; that the window stays open after it was not reported, so the patch is confirmed only in part |

## Requirement 5: Enter the computer of the person who clicked

| | |
| --- | --- |
| Requirement | "så när nån klickat på den kan man komma in och se saker från personens dator" |
| Status | **Not fulfilled.** Not built, on purpose |
| Implementation | None. The demo payload starts Calculator and ends. The project contains no remote access, no collection of information, no command channel and no persistence. The built program imports no networking function and cannot open a connection |
| Files | `src/payload_demo.h`, `src/decoy_loader.c` (import table, see [architecture.md](architecture.md#the-pe-file)) |
| How it was verified | The import table of a built program was read: no network library, no file or registry function, no function for writing into another process |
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
| 2. Publish on GitHub | Unchanged. The packages are built with the demo payload, and the builder also takes a payload of one's own | Published as release `v0.2.0` on 2026-12-15 |
| 3. Look like another program and be it | Two program types instead of three: the text editor is removed. The note for the teacher stays: the assignment's example names a document file, not a program | Done |
| 4. Really be a loader | Unchanged. The demo payload and the five memory steps are not changed | Nothing to do |
| 5. Enter the computer of the person who clicked | Unchanged: not built, on purpose. The distribution version cannot take any other payload than the demo component | Nothing to do |
| 6. Educational purpose | Unchanged. The differences between the original school project and the distribution version are documented here and in the README | Done |

What the teacher should be told: the packages run the fixed harmless demo payload. The builder can also embed a payload file of one's own, for the lab only.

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
| Continuous integration | A workflow for GitHub Actions on a Windows runner, limited to builds without payload. It ran three times on 2026-12-15; the third run passed every step |

## Questions for the teacher

The material does not answer these. They are asked instead of assumed.

1. Is a harmless payload enough to pass, or is remote access to the computer of the person who clicked required?
2. Must the decoy imitate a document file such as an Excel sheet, or is a working program window enough?
3. Does the assignment require the program to pass antivirus? The project does not attempt that and will not.
4. How will the teacher test: on which system, with antivirus on or off, and with what access to the repository?
5. What are the grading criteria?
6. May the project be made public, or should the repository stay private with the teacher invited?
