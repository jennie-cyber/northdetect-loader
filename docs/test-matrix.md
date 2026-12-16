# Test matrix

Every check of the project, for Linux and for Windows, with how it is run and what the real result was. **Not run** means exactly that: nobody has run it, and nothing says how it would end. Nothing in this matrix is marked as passed unless it was run.

- [Summary](#summary)
- [The matrix](#the-matrix)
- [Windows checklist](#windows-checklist)
- [GitHub Actions workflow](#github-actions-workflow)
- [What the interface test checks](#what-the-interface-test-checks)

## Summary

| System | Automated tests | Interface test | Result |
| --- | --- | --- | --- |
| Linux (Kali), 2026-12-15 | 76 passed, 3 skipped | Skipped: the programs are Windows programs | Everything that can run on Linux passed, late in the evening after the calculator skin was added. The selection `-m "not payload"`: 67 passed, 3 skipped, 9 deselected |
| Linux (Kali), 2026-12-16 | 76 passed, 3 skipped in 11.41 s | Skipped: the programs are Windows programs | Everything that can run on Linux passed, in a clean copy of 41 files after commit `53e968f880`, with the demo payload as fallback. The selection `-m "not payload"`: 66 passed, 3 skipped, 10 deselected in 5.95 s. Compiler warnings: none in nine builds (three skins × normal, reference, endpoint) |
| Windows | Not run | Not run | Open for the tests. The manual tests of 2026-12-15, by the owner: both demonstration programs start and open Calculator (W18), and those two programs are no longer distributed; the endpoint program of the previous build opened the window but no Calculator, cause not established (W21). The ten tests with the marker `payload` and the interface test did not run on a Windows machine. `Kalkylator.exe` has not been run anywhere, and the fallback has never run anywhere |
| Windows, GitHub runner (`windows-2025`, Windows Server 2025), 2026-12-16 | 69 passed, 10 deselected in 31.63 s | Passed for the three reference programs: `SUMMARY passed=24 failed=0 skipped=0`, `SUMMARY passed=21 failed=0 skipped=0` and `SUMMARY passed=30 failed=0 skipped=0` | The run that counts: [49767184399](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49767184399), on commit `53e968f880`, every step green, with the demo payload as fallback. The four checksums of the reference package matched. The run before it, 49766956086, was cancelled: it had started on the previous commit before the push. Details in [test-results.md](test-results.md), section 0.9 |
| Windows, GitHub runner (`windows-2025`, Windows Server 2025), 2026-12-15 | 70 passed, 9 deselected | Passed for the three reference programs: `SUMMARY passed=24 failed=0 skipped=0`, `SUMMARY passed=21 failed=0 skipped=0` and `SUMMARY passed=30 failed=0 skipped=0` | The run that counts: [49644721745](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49644721745), on commit `24ee4b1eb1`, every step green, with the calculator skin. Details in [test-results.md](test-results.md), section 0.9 |

The interface tests use the **reference programs**: the same three windows built with `--reference`, without any shellcode and without the payload thread. Nothing in them needs an antivirus exclusion, and Defender can stay on.

## The matrix

"pytest" is `python3 -m pytest -q`, run in the project folder. "probe" is `ui_probe.exe <reference program> <skin>`, described under [Windows checklist](#windows-checklist).

| ID | Area | Check | How | Linux | Windows |
| --- | --- | --- | --- | --- | --- |
| B1 | Builder | Invalid input is refused with a clear message: unknown skin, three bad file names, missing payload, empty payload and reference combined with payload (7 tests) | pytest | Passed | Passed: GitHub runner |
| B2 | Builder | Every byte of a payload survives the conversion to a C header (1 test) | pytest | Passed | Passed: GitHub runner |
| B2b | Builder | A program built without `--payload` holds the demo payload, 296 bytes plus the closing zero, exactly once (3 tests) | pytest | Passed | Not run: the test has the marker `payload` |
| B3 | Builder | Resource script and manifest carry the right names and version (2 tests) | pytest | Passed | Passed: GitHub runner |
| B4 | Builder | The programs build for every skin: window program, demo payload, version information, default icon, manifest (3 tests) | pytest | Passed | Not run: the test has the marker `payload` |
| B5 | Builder | A custom payload and a custom icon are embedded (2 tests) | pytest | Passed | Not run: the test has the marker `payload` |
| B6 | Builder | The command line builds the file and reports it with `[ OK  ] Built <path>`; errors come without a traceback (2 tests) | pytest | Passed | `test_command_line_reports_errors_without_traceback` passed on the GitHub runner; `test_command_line_builds_and_reports_the_file` not run: it has the marker `payload` |
| B7 | Builder | Both release packages hold their files and `Readme.txt`, and every value in `SHA256SUMS` matches (2 tests). The normal package holds `Kalkylator.exe` and `endpoint.txt`; the reference package holds three reference programs and `ui_probe.exe` | pytest | Passed | The reference package test passed on the GitHub runner. `test_release_zip_holds_program_endpoint_file_and_matching_checksums` has the marker `payload` again since 2026-12-16, because the program of the package holds the demo payload as its fallback: not run on the runner. It passed on Linux |
| B8 | Builder | Reference programs contain no shellcode, no command text and no memory or thread function of the loader, and have their skin's icon (3 tests) | pytest | Passed | Passed: GitHub runner |
| B9 | Builder | The interface test builds as a console program (1 test) | pytest | Passed | Passed: GitHub runner |
| B10 | Builder | The builder's window opens with the title and all its fields | Started on a virtual display; the fields checked in a screenshot | Passed | Not run |
| B11 | Builder | Compiler warnings for every skin, normal, reference and endpoint, and for the interface test (`-Wall -Wextra`) | gcc | None: nine builds and the interface test | Not run |
| B12 | Builder | A clean unpacked copy: tests, release build, `sha256sum -c` | Copy outside the project | Passed | Not run |
| B13 | Builder | Payload thread is the same as in version 0.1.0 | Text comparison with commit `037a572` | Identical | Same source |
| B14 | Builder | The simplification of 0.2.0 changed no program: every section of the four programs (two skins, normal and reference) equals a build of the source of the original school project | Both sources compiled with GCC 16 and the same options; the sections compared byte by byte | Passed | Same source |
| B15 | Builder | Static review of the release programs: import table, strings, payload position, signature, payload hash | `x86_64-w64-mingw32-objdump -h` and `-p`; a search for the payload and the command text; a C static assertion | Passed | Not run |
| B16 | Builder | Without a terminal the banner is exactly the approved 13-line art, 62 characters wide, ASCII except the author's name; the Swedish tagline is right (1 test) | pytest | Passed | Passed: GitHub runner |
| B17 | Builder | In a narrow terminal the banner is one line: width 60 gives the name, the version and `isolated lab only`; width 40 gives the name and the version (1 test) | pytest | Passed | Passed: GitHub runner |
| B18 | Builder | Colour codes only in a terminal that allows it: 16 colours, true colour with `COLORTERM=truecolor`, none with `NO_COLOR` or `TERM=dumb`; the codes add no character to the banner (1 test) | pytest | Passed | Passed: GitHub runner. On Windows true colour is the terminal's mode; the colours were not looked at in a Windows terminal |
| B19 | Builder | `--version` prints one line and ends with 0; both help menus start with the usage line, contain the banner, have no colour code and end with 0; `--lang de` ends with 2 (1 test) | pytest | Passed | Passed: GitHub runner |
| B20 | Builder | The folder `windows/` holds the same four files as the package `northdetect-loader-0.2.0-win64.zip`: `Kalkylator.exe` (until 2026-12-15 `Kalkylator-endpoint.exe`), `endpoint.txt`, `Readme.txt` and `SHA256SUMS`, and every value in `SHA256SUMS` matches | The ZIP under **Code → Download ZIP** downloaded without an account, unpacked, then `sha256sum -c SHA256SUMS` in the folder. Done on 2026-12-15 after the push of commit `0d0598b`, when the folder still held five files: 3 times `OK`. After the push of commit `63894f3`, in the evening, the download was repeated with the notepad program: four files, 2 times `OK`, and every file identical to the package on the release. In the clean copy of 41 files of that evening the unpacked packages gave 2 times `OK` (normal) and 3 times `OK` (reference). The build of the calculator program (`24ee4b1`) gives the sizes and SHA-256 values in section 0.5 of [test-results.md](test-results.md). The build of 2026-12-16 (`53e968f880`), with `Kalkylator.exe` and the demo payload as fallback, gives the values in the same section; after the push of commit `029a995` the download was repeated: four files, 2 times `OK`, every file identical to the package on the release | Passed | Not run |
| B21 | Builder, `--endpoint` | The reference endpoint `endpoint_server.py` answers with JSON: `/payload` is JSON with only the field `payload`, base64 of the demo payload; `/` tells 296 bytes; another path is 404; the request is logged. `demo_payload_bytes()` gives the 296 bytes of the header (`test_reference_endpoint_answers_with_json`, `test_demo_payload_bytes_are_the_bytes_of_the_header`) | pytest | Passed | Passed: GitHub runner |
| B22 | Builder, `--endpoint` | The JSON field and base64 are decoded in plain C, compiled with the machine's own C compiler (`tests/decode_probe.c`): 19 answers, among them a key on a deeper level, escapes, a wrong case, a number, `null`, a list, not base64, an empty field, a refused `\u`, an unfinished string and no JSON at all; and a 300-byte payload plus the demo payload survive byte for byte (20 tests) | pytest | Passed | Passed: GitHub runner, compiled with the runner's MinGW |
| B23 | Builder, `--endpoint` | `--endpoint` cannot be combined with `--payload` or `--reference`: exit code 2 with its own message, and nothing is built (1 test) | pytest | Passed | Passed: GitHub runner |
| B24 | Builder, `--endpoint` | The address is checked before anything is built: `ftp://`, no host, a port that is not a number, whitespace, a quotation mark, a non-ASCII host and more than 2048 characters are refused with exit code 2 and their message; nothing is built (7 addresses, 2 tests) | pytest | Passed | Passed: GitHub runner |
| B25 | Builder, `--endpoint` | A program built with `--endpoint` builds: a window program that holds the address in UTF-16LE, imports `WINHTTP.dll`, holds the demo payload exactly once (296 bytes and the closing zero) as its fallback, and has the five memory steps; the builder prints `[INFO ] Fallback endpoint, used by the program when endpoint.txt next to it is missing or invalid:` (1 test) | pytest | Passed | Passed: GitHub runner |
| B26 | Builder, `--endpoint` | The normal package holds `Kalkylator.exe` with the address and the demo payload exactly once, `endpoint.txt` with the address, and `Readme.txt`, with matching checksums (1 test) | pytest | Passed | Not run: the test has the marker `payload` |
| B27 | `endpoint.txt` | `endpoint_address()` in `src/endpoint_decode.h`, through `tests/decode_probe.c endpoint`: 14 answers. Valid: an address with a line break, a byte order mark with spaces and line breaks around the address, an `https` address with port, query and fragment, and an address of exactly 2047 characters. Invalid: no scheme, `ftp://`, `http://` alone, a space, a tab, a non-ASCII host, two lines, 2048 characters, an empty file, only a byte order mark and line breaks (`test_endpoint_file_holds_one_address`) | pytest | Passed | Passed: GitHub runner |
| B28 | Builder, `--endpoint` | The build test also checks the file functions: the name `endpoint.txt` is in the program as UTF-16LE, `GetModuleFileNameW`, `CreateFileW`, `ReadFile` and `CloseHandle` are imported, and `WriteFile` is not in the file (same test as B25) | pytest | Passed | Passed: GitHub runner |
| B29 | Builder, calculator | A reference program of the skin `calc` holds the keys by their label (`C`, `CE`, `←`, `÷`, `×`, `−`, `±`), the text `Division med noll` and the command `Kopiera resultat` (`test_calculator_skin_holds_its_keys_and_display`) | pytest | Passed | Passed: GitHub runner. The reference build test (B8) also checks the icon of every skin |
| D1 | Documentation | Relative links, heading anchors, tables and code fences in all documents | Script | Passed | Not applicable |
| D2 | Documentation | English and Swedish README say the same thing | Read side by side | Passed | Not applicable |
| T1 | Toolkit | Catalogue entry accepted by the validator; card, search and filters work | Isolated copy of the Toolkit | Passed | Not applicable |
| T2 | Toolkit | 164 catalogue and interface tests of the Toolkit | Without the entry: 164 passed. With it: 154 passed, 3 failed, 7 errors | Done | Not applicable |
| T3 | Toolkit | The phase of the entry on the information page: not `Unknown` | Isolated copy of commit `432df0d`, window drawn offscreen | Passed: `Manual testing` | Not applicable |
| T4 | Toolkit | The five test files with the entry and the proposed changes to three of them | Isolated copies of commits `b2001e5` and `62abeb8`; then a pristine copy with both patches applied | 164 passed, every time | Not applicable |
| T5 | Toolkit | Nine wrong states of the entry or the catalogue are still caught by the changed tests | Each one made by hand in the copy | 9 of 9 caught | Not applicable |
| W1 | Interface | The program starts and opens its window | probe | Skipped | Passed: GitHub runner, the three reference programs |
| W2 | Interface | Window title | probe | Skipped | Passed: GitHub runner, the three reference programs |
| W3 | Interface | Menu bar with the right menus | probe | Skipped | Passed: GitHub runner, the three reference programs |
| W4 | Interface | Content control of the skin exists: the text field, the table or, for the calculator, the display | probe | Skipped | Passed: GitHub runner, the three reference programs |
| W5 | Interface | Status bar with two parts and the right text at start | probe | Skipped | Passed: GitHub runner, the three reference programs |
| W6 | Interface | The window has its icon | probe | Skipped | Passed: GitHub runner, the three reference programs |
| W7 | Interface | Window width follows the screen's DPI | probe | Skipped | Passed: GitHub runner, at DPI 96: 760, 900 and 360 pixels |
| W8 | Interface | Layout: content fills the width, status bar at the bottom; the calculator's display has equal margins and its twenty keys reach the bottom margin | probe | Skipped | Passed: GitHub runner, the three reference programs |
| W9 | Interface | Notepad: character count, Markera allt, Ny | probe | Skipped | Passed: GitHub runner |
| W10 | Interface | Notepad: Ctrl+A and Ctrl+N through the keyboard. Needs an interactive desktop; reported as `SKIP` in a session without one | probe | Skipped | Passed: GitHub runner, which had an interactive desktop |
| W11 | Interface | Spreadsheet: arrow key moves the selection, Kopiera rad fills the clipboard, Ny selects the first row. The copy check is reported as `SKIP` where the session has no clipboard | probe | Skipped | Passed: GitHub runner, 21 checks, none skipped |
| W12 | Interface | Statusrad hides and shows the status bar; the menu item follows | probe | Skipped | Passed: GitHub runner, the three reference programs |
| W13 | Interface | Om opens a dialog that names the tool | probe | Skipped | Passed: GitHub runner, the three reference programs |
| W14 | Interface | Closing the window ends the program with exit code 0 | probe | Skipped | Passed: GitHub runner, the three reference programs |
| W22 | Interface | Calculator: twenty keys found by their label; `7 + 8 = 15`; the status bar shows `7 + 8 = 15`; Kopiera resultat puts `15` on the clipboard; `9 × 6 = 54`; `5 ÷ 0` gives `Division med noll`; `C` starts over; `1,5 − 1 = 0,5`; `←` removes the last digit. In all 30 checks with W1 to W8, W12 to W14 | probe | Skipped | Passed: GitHub runner, run 49644721745, `SUMMARY passed=30 failed=0 skipped=0`. The ninth run failed the reading of the display and a two-pixel margin of the key grid; both are fixed |
| W23 | Interface | Calculator: `7`, `+`, `8` and Enter typed on the keyboard give 15; Esc starts over. Needs an interactive desktop; reported as `SKIP` in a session without one | probe | Skipped | Passed: GitHub runner, which had an interactive desktop |
| W15 | Scaling | The same checks at 150 percent: `DPI: 144`, wider window, same layout | probe after changing the display scale | Not possible | **Not run** |
| W16 | Look | Windows theme, icon in title bar and taskbar, sharp text, no cut-off controls | By eye | Not possible | **Not run** |
| W17 | Defender | Defender leaves the reference programs alone | `Get-MpThreat`, `MpCmdRun.exe -Scan` | Not possible | **Not run** |
| W18 | Programs | A demonstration program runs from an excluded folder: window, Calculator, window stays | By hand | Not possible | **Partly, on 2026-12-15, by the owner:** both programs start and open Calculator. Whether the window stayed open until it was closed, and whether an excluded folder was used, were not reported |
| W19 | Defender | Detection name for the two demonstration programs | `MpCmdRun.exe -Scan -DisableRemediation` | Not possible | **Not run** |
| W20 | Defender | What happens when a demonstration program runs without an exclusion | By hand | Not possible | **Not run** |
| W21 | Endpoint program | `Kalkylator.exe` with `python endpoint_server.py` running on the same machine and `endpoint.txt` next to it holding `http://127.0.0.1:8000/payload`: the program's own calculator window opens, Calculator opens, and the endpoint prints `GET /payload 200`; without the endpoint the calculator window opens and Calculator opens all the same (the demo payload in the file runs); without `endpoint.txt` the program asks the address from the build. The only sign of a fetched payload is the line in the endpoint's own window | By hand, in the lab VM | Not possible | **Partly, on 2026-12-15, by the owner, with the previous build (the notepad window, without fallback):** the window opened, Calculator did not, in two attempts. The second time the reference endpoint was not running at all, so the window and nothing else is what the code of that build gives. The cause of the first attempt is not established: the program says nothing when the fetch fails. `Kalkylator.exe` is not run, and the fallback has never run anywhere |
| G1 | GitHub runner | The tests without payload on Windows, among them the three interface tests and the tests of `--endpoint` and `endpoint.txt` (B21 to B29) | Workflow step "Tests without payload" | The same selection: 66 passed, 3 skipped, 10 deselected (2026-12-16); 67 passed, 3 skipped, 9 deselected (2026-12-15) | **Passed on 2026-12-16:** run [49767184399](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49767184399), on commit `53e968f880`, with the demo payload as fallback: 69 passed, 10 deselected in 31.63 s, and the three interface tests passed with 24, 21 and 30 checks. **Passed on 2026-12-15:** run [49644721745](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49644721745), on commit `24ee4b1eb1`, with the calculator skin: 70 passed, 9 deselected in 31.07 s. The 20 tests of B22 and the 14 tests of B27 passed there, compiled with the runner's MinGW. The three interface tests ran here and passed. The earlier run [49632413266](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49632413266), on commit `954076ab8b`, after the package was reduced to the endpoint program and `endpoint.txt`, gave 67 passed, 7 deselected in 20.82 s with two interface tests |
| G2 | GitHub runner | Reference package built on Windows; every value in `SHA256SUMS` equals the hash of its file | Workflow step. The comparison was tried under PowerShell 7.6.6 on Linux: 4 times OK; a changed value and a missing program end it with exit code 1 | Not possible | **Passed on 2026-12-16:** the four checksums of the reference package matched in run 49767184399. **Passed on 2026-12-15:** the four checksums of the reference package matched in run 49644721745 (`Anteckningar-reference.exe`, `Kalkylark-reference.exe`, `Kalkylator-reference.exe` and `ui_probe.exe`); the three of the earlier package matched in run 49632413266 |
| G3 | GitHub runner | The workflow file: valid YAML, every PowerShell step without syntax errors, the three actions pinned to commits, no secret and no personal data in it | Parsed with PyYAML; each step parsed by PowerShell 7.6.6 on 2026-12-07 and by PowerShell 7.6.10 on 2026-12-15; a search for `secrets.`, Defender commands, uploads, paths and addresses | Passed | **Not run**: the workflow has run, but this check of the file is made on Linux |
| G4 | GitHub runner | Defender's status and list of threats, read only | `Get-MpComputerStatus`, `Get-MpThreat`; nothing is changed | Not possible | **Read on 2026-12-15:** `AMRunningMode: Normal`, `RealTimeProtectionEnabled: False`; no threat listed. The workflow changed nothing in Defender: the runner came that way. That says nothing about a detection |
| G5 | GitHub runner | The endpoint program on the runner: built with `--skin calc` as `dist\Kalkylator.exe`, started twice against two harmless answers of the reference endpoint (one byte `C3`, two bytes `0F 0B`); the endpoint logs `GET /payload 200` both times, the second answer ends the process with `0xC000001D`, the first leaves the window up for the interface test | `.github/workflows/windows-endpoint.yml`, by hand | Not possible | **Not run.** The workflow is prepared; its header says that the fallback would run on the runner if the fetch failed. The owner decides whether it runs |

## Windows checklist

What you need: a 64-bit Windows 10 or 11 machine in the isolated lab and PowerShell. The interface test needs nothing else: no Python, no compiler, no antivirus exclusion. Keep Defender and every other protection on.

1. **Copy the reference package** from Kali, for example from a PowerShell window in the Windows machine:
   ```powershell
   New-Item -ItemType Directory -Force C:\labb\reference | Out-Null
   scp user@kali-host:northdetect-loader/dist/northdetect-loader-0.2.0-reference-win64.zip C:\labb\reference\
   ```
   Check that the copy is whole. The value must equal the one under "Reference package" in [test-results.md](test-results.md):
   ```powershell
   Get-FileHash C:\labb\reference\northdetect-loader-0.2.0-reference-win64.zip -Algorithm SHA256
   ```
2. **Unpack it** into `C:\labb\reference` and check the files against `SHA256SUMS`:
   ```powershell
   cd C:\labb\reference
   Get-ChildItem *.exe | Get-FileHash -Algorithm SHA256 | Format-Table Hash, Path
   ```
3. **Let Defender look**, with everything still on. Expected: no threat listed, and a scan that finds nothing. The reference programs contain no shellcode.
   ```powershell
   Get-MpThreat | Format-List ThreatName, Resources
   $mp = "$env:ProgramFiles\Windows Defender\MpCmdRun.exe"
   & $mp -Scan -ScanType 3 -File C:\labb\reference\Anteckningar-reference.exe -DisableRemediation
   $LASTEXITCODE
   ```
   `0` means that nothing was found. Write down what you get.
4. **Run the interface test**, once per program:
   ```powershell
   .\ui_probe.exe .\Anteckningar-reference.exe notes
   .\ui_probe.exe .\Kalkylark-reference.exe sheet
   .\ui_probe.exe .\Kalkylator-reference.exe calc
   ```
   Each line of the output is one check: `PASS`, `FAIL` with what differed, or `SKIP` for a check that the session cannot do. Expected last lines at a Windows machine you sit at: `SUMMARY passed=24 failed=0 skipped=0` for the notepad, `SUMMARY passed=21 failed=0 skipped=0` for the spreadsheet and `SUMMARY passed=30 failed=0 skipped=0` for the calculator. In a session without an interactive desktop, for example one started over SSH or by a service, the keyboard checks (W10 and W23) are reported as `SKIP` and counted in `skipped`; without a clipboard also the copy checks (W11 and W22). Those must then be made by hand. A window opens and closes for each run. The exit code is the number of failed checks; `99` means that the test refused to start the program because it found a payload.
5. **Test the scaling.** Set the display scale to 150 percent (Settings → System → Display → Scale), then run the three commands again. Expected: `DPI: 144` in the output and the same `SUMMARY` lines as before.
6. **Look at the windows yourself.** Start each reference program by double-clicking. Check: buttons, scroll bars and the table have the Windows theme; the icon is in the title bar and in the taskbar; the text is sharp; nothing is cut off when you make the window narrow; the status bar follows the caret or the selected row; every menu command and shortcut does what it says.
7. **Optional: all automated tests, the command line and argparse on Windows.** This needs Python 3.11 or newer with Tk and MinGW-w64 (w64devkit or MSYS2) on the `PATH`. Copy the project's source to the machine and run:
   ```powershell
   python -m pytest -q
   python build_loader.py --help
   python build_loader.py --lang sv --help
   python build_loader.py --version
   python build_loader.py --skin installer --out $env:TEMP\x.exe
   echo $LASTEXITCODE
   ```
   Expected on a Windows machine: `79 passed`. The three tests that are skipped on Linux run here. With `python -m pytest -q -m "not payload"` only the tests that build nothing with a payload run; that is what the GitHub workflow does, and on the runner `69 passed, 10 deselected` was measured on 2026-12-16 (`70 passed, 9 deselected` on 2026-12-15). The help text is the one in the README, `--version` prints `build_loader.py 0.2.0`, and the wrong skin gives the usage, an error line and exit code 2.
8. **Optional: the demonstration programs.** They are not in the package any more; the builder makes them (`--skin notes`, `--skin sheet`, and `--skin calc` for `Kalkylator.exe`). They contain the demo payload and need the exclusion of the lab folder. The steps are in the [user guide](user-guide.md#5-run-and-observe). Do this last, and remove the exclusion afterwards. The owner did this step once on 2026-12-15 for both programs; only the start and Calculator were reported.
9. **The endpoint program** (W21). The program holds the demo payload, so Defender is expected to react to it as to the demonstration programs; do this step with the exclusion of the lab folder, as in step 8, and remove it afterwards. To see the payload come from the endpoint, start `python endpoint_server.py` on the same machine first (Python 3), then `Kalkylator.exe` from the package, with `endpoint.txt` (holding `http://127.0.0.1:8000/payload`) next to it. Expected: the program's own calculator window opens and works, Calculator opens, and the endpoint prints `GET /payload 200`. Stop the endpoint and start the program again: the calculator window opens and Calculator opens all the same, because the demo payload in the file runs; the program says nothing about which of the two ran. Start it once without `endpoint.txt`: the program asks the address from the build, which is the same. Write down what you get, above all the line in the endpoint's own window: it is the only sign of a fetched payload. The owner's tests of the previous build (the notepad window, without fallback) on 2026-12-15 opened the window but no Calculator, the second time with the endpoint not running; the cause of the first attempt is not established, and this build and its fallback have not been run anywhere.
10. **Send the results back**: the `SUMMARY` lines from steps 4 and 5, the output of step 7, every `FAIL` and `SKIP` line, what Defender said in step 3, and what step 9 showed. They are then entered in this matrix and in [test-results.md](test-results.md).

## GitHub Actions workflow

`.github/workflows/windows-reference.yml` runs on a Windows runner at GitHub what cannot run on Linux. It has run ten times on 2026-12-15, and twice on 2026-12-16: [49766956086](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49766956086) was cancelled because it had started on the previous commit before the push, and [49767184399](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49767184399), on commit `53e968f880`, with the demo payload as fallback, passed every step: 69 passed, 10 deselected in 31.63 s, the four checksums of the reference package matched, and the three interface tests passed with 24, 21 and 30 checks, 0 failed. On 2026-12-15: the ninth run, [49643708224](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49643708224), on commit `0fc3c51419`, failed one test: the interface test read the display through a buffer in the other process, where `WM_GETTEXT` copies into the reading process, and the key grid ended two pixels above the bottom margin. Both are fixed, and the tenth run, [49644721745](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49644721745), on commit `24ee4b1eb1`, passed every step. The third run, [49561934880](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49561934880), with 21 tests before `--endpoint` was added, the fourth, [49606290481](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49606290481), with 34 tests, the seventh, [49618635680](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49618635680), with 52 tests, after the fetch of the payload moved into the program, and the eighth, [49632413266](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49632413266), with 67 tests, after the package was reduced to the endpoint program and `endpoint.txt`, passed every step, before the calculator skin was added. The fifth failed one test of `--endpoint` and the sixth was cancelled because it had started on the previous commit. The results are in [test-results.md](test-results.md), section 0.9. It starts only by hand (on GitHub: **Actions** → **Windows reference tests** → **Run workflow**). The file reaches GitHub only when it is committed and pushed.

What it does, in order:

1. Checks out the source, installs Python 3.14, installs `pytest==9.1.1` in the step "Install pytest", and looks for MinGW-w64 (`gcc` and `windres`). The runner image has MSYS2 but does not put it on the `PATH`; the workflow adds it, or installs MinGW with Chocolatey if it is not there.
2. Runs the tests that build nothing with a payload: `python -m pytest -q -rA -m "not payload"`. The ten tests with the marker `payload` are deselected (nine until 2026-12-15).
3. Builds the reference package, unpacks it and compares the SHA-256 of every program with `SHA256SUMS`. One wrong value or one missing program fails the step.
4. Runs the interface test against the three reference programs and saves the three logs.
5. Reads Defender's status and its list of threats. It changes nothing: no exclusion, no setting.

Nothing that contains a payload is built, started or uploaded. The reference programs and `ui_probe.exe` contain no shellcode.

The second workflow, `.github/workflows/windows-endpoint.yml` (G5), is prepared and has not run. It would build an endpoint program, since 2026-12-16 with `--skin calc` as `dist\Kalkylator.exe`, start it twice against the reference endpoint on the runner with two harmless answers (one byte `C3`, which returns, and two bytes `0F 0B`, which stop the process), and check the endpoint's log line, the exit code `0xC000001D` and the interface test. It uses no secret, may only read the repository and leaves Defender as it is. The owner decides whether it runs; the endpoint program is tested in the lab VM until then.

| Check | On the runner |
| --- | --- |
| Building on Windows with MinGW-w64 | Yes |
| Starting a reference program; window title, menu bar, status bar, icon, layout, menu commands, the end of the program | Yes, through `ui_probe.exe` |
| The calculator's keys, display and arithmetic | Yes, through `ui_probe.exe`: 30 checks, 0 failed, in the runs of 2026-12-15 and 2026-12-16 that count |
| Ctrl+A and Ctrl+N through the keyboard | Only if the session of the runner has an interactive desktop. GitHub's Windows runners do not guarantee one ([source](https://amruthvvkp.github.io/flaui-uiautomation-wrapper/ci-cd)). Without it the test reports `SKIP` for these two checks, and they stay on the checklist for a Windows machine you sit at. The runs of 2026-12-15 and 2026-12-16 had an interactive desktop: both checks passed |
| The spreadsheet's copy of a row to the clipboard | Only if the session has a clipboard; otherwise `SKIP`. The run of 2026-12-15 passed all 21 checks, none skipped |
| The calculator's keys on the keyboard (`7`, `+`, `8`, Enter and Esc) | Only if the session has an interactive desktop; otherwise `SKIP`. The runs of 2026-12-15 and 2026-12-16 that count had one and passed all 30 checks |
| Display scale above 100 percent | No. The scale cannot be changed on the runner |
| The look: theme, icon in the title bar and the taskbar, sharp text | No. Nobody is at the screen |
| What Defender does with the reference programs | Partly. The step only reads, and it says something only if Defender runs on the runner (`AMRunningMode` is `Normal`). On 2026-12-15 `AMRunningMode` was `Normal` but `RealTimeProtectionEnabled` was `False`, so the run says nothing about a detection |

Checked before the first run, on 2026-12-07: the file is valid YAML, and every PowerShell step passes the syntax check of PowerShell 7.6.6. The runner image is fixed (`windows-2025`), the three actions stand at the commits their version tags pointed to that day, and pytest is installed in one version (9.1.1). The checksum comparison ran under PowerShell 7.6.6 on Linux against the reference package: four times `OK`, and a changed value or a missing program ends the step with exit code 1. Checked again on 2026-12-15, after the line for the text editor was removed: valid YAML, and the seven `run` steps pass the syntax check of PowerShell 7.6.10.

A review of what the workflow takes in and lets out, 2026-12-07:

- **No credential.** Every text file a commit would hold was searched for keys, tokens, passwords, addresses, e-mail addresses, home paths and SSH material: nothing found. The one name in the files is the public GitHub account of the repository. The workflow itself uses no secret.
- **Least permission.** It may only read the repository (`contents: read`), starts only by hand, and has no trigger that someone else can set off.
- **Nothing with a payload is built, started or uploaded.** The tests are selected with `-m "not payload"`, only the reference package is built, and what leaves the runner is three log files of the interface test.
- **Defender is read, never changed.** The workflow has no command that adds, changes or removes an exclusion or a setting.
- **What the checkout contains.** It is the whole private repository, among it the three source files that hold the demo payload as text: `payload.h`, `loader.c` and `src/payload_demo.h`. They are part of the repository; the workflow neither builds nor uploads them. Built programs (`loader.exe`, `dist/`) are not in the repository.
- **Not pinned yet.** The fallback `choco install mingw` takes whatever version Chocolatey offers. The runs of 2026-12-15 installed nothing: the workflow found `gcc.exe` 15.2.0 (MinGW-Builds) and GNU windres 2.46.0.20260210 in the runner's `C:\msys64\mingw64\bin`. The fallback was not used, so its path is still not run.

**The manual tests remain required.** The owner decided on 2026-12-07 that the workflow complements them and does not replace them. The checks in the [Windows checklist](#windows-checklist) of the interface, menus, shortcuts, icons, status bar and scaling are made by a person at a Windows machine, with Defender and every other protection on, before the project is finished.

## What the interface test checks

`ui_probe.exe` is built from `tests/ui_probe.c` by `python3 make_release.py --reference`. It starts the reference program, finds its window, and reads it through the Windows API from outside. Before it starts anything it reads the program file and refuses to run it if the demo payload's bytes are in it.

| Check | How |
| --- | --- |
| Window, title, menu bar | Finds the window of class `DecoyLoaderWindow`, reads the title and the menu labels |
| Content control and status bar | Looks for the control of the skin (`RICHEDIT50W`, `SysListView32`, or the calculator's display of class `Edit`) and for `msctls_statusbar32`, counts the parts and reads their text |
| Icon | Asks the window class for its icon |
| Width and layout | Compares the window width with the width the skin should have at the screen's DPI, and checks that the content fills the width above the status bar. For the calculator: the display has equal margins, there are twenty keys, and the last row of keys reaches the bottom margin |
| Calculator keys and display | Finds every key by its label and presses it as a click does (`WM_COMMAND` to the window); reads the display with `WM_GETTEXT` into a buffer of the test itself, because Windows copies the text from the other process for that message |
| Commands | Sends the menu commands to the window and reads the result: text length, selection, status text, clipboard |
| Shortcuts | Brings the window to the front and sends Ctrl+A and Ctrl+N, and for the calculator `7`, `+`, `8`, Enter and Esc, as keyboard input, so the shortcut table is used |
| Statusrad | Hides and shows the status bar, checks visibility, layout and the check mark |
| Om | Sends the menu command as a window message (`PostMessageW`), waits for the dialog, reads its text and closes it |
| End | Closes the window and waits for exit code 0 |

The test cannot see colours, blur or the theme. Those are step 6 of the checklist.
