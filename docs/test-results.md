# Test results

Every result below comes from the command named next to it, run on the day that is stated. "Not run" means that nobody ran it. Nothing here is an estimate, and nothing is marked as passed unless it was run. Section 0 holds the results of the distribution version (2026-12-15, brought up to date on 2026-12-16). The sections after it hold the results of the original school project as it stood on 2026-12-07 and 2026-12-08, unchanged, as the record of that state: it had three programs and the option to build with a custom payload, and it was never published.

- [0. Version 0.2.0, 2026-12-15](#0-version-020-2026-12-15)
- [Environment](#environment)
- [1. Automated tests on Linux](#1-automated-tests-on-linux)
- [2. Windows](#2-windows)
- [3. Build from a clean unpacked copy](#3-build-from-a-clean-unpacked-copy)
- [4. Release packages](#4-release-packages)
- [5. Payload compared with version 0.1.0](#5-payload-compared-with-version-010)
- [6. Static facts of the built programs](#6-static-facts-of-the-built-programs)
- [7. Documentation (original school project)](#7-documentation-original-school-project)
- [8. NorthDetect Toolkit, in an isolated copy](#8-northdetect-toolkit-in-an-isolated-copy)
- [9. Not verified](#9-not-verified)

## 0. Version 0.2.0, 2026-12-15

Version 0.2.0 is the distribution version: the builder takes the demo payload or a payload file of one's own, and the text editor is gone. The argument `--endpoint` was added on 2026-12-15 in the same version number: the built program holds no payload and fetches it from a REST endpoint when it starts. Since the evening of 2026-12-15 the package holds only that program with `endpoint.txt`: the program reads the address from the file next to itself at every start, and falls back to the address from the build when the file is missing or invalid. Late that evening the program of the package became `Kalkylator-endpoint.exe`, built with the third skin, the calculator: its window is a calculator of its own that works. On 2026-12-16 the owner asked why a server has to run, and the program changed: it is named only `Kalkylator.exe`, it asks the endpoint first, and when no endpoint answers it runs the demo payload that is in the file. So Windows' own Calculator opens with and without an endpoint; the payload comes from the endpoint only when the endpoint answers, and the only sign of that is the line in the endpoint's own window. The two demonstration programs are no longer distributed; the builder still makes them. What changed is in `CHANGELOG.md`. What has run on Windows is in section 0.9: 69 of the 79 tests on 2026-12-16 (70 on 2026-12-15), the three reference programs and the interface test, on a GitHub Windows runner. Section 0.10 holds the owner's manual tests: both demonstration programs were started on a Windows machine and opened Calculator; the endpoint program of the previous build opened the window but no Calculator. Section 0.13 is about the endpoint program: `Kalkylator.exe` has not been run, and its fallback has never run.

### 0.1 Environment

| Item | Value |
| --- | --- |
| Linux | Kali, kernel `7.2.15+kali-amd64`, x64 |
| Python | 3.14.10 |
| pytest | 9.1.1 |
| Tk | 8.6 |
| Compiler | `x86_64-w64-mingw32-gcc` 16-win32 (GCC) |
| Resource compiler | GNU windres 2.47 |
| Project version | 0.2.0 (`python3 build_loader.py --version` prints `build_loader.py 0.2.0`) |
| `--endpoint` | Example 4 of the README, `python3 build_loader.py --skin calc --endpoint http://127.0.0.1:8765/payload --out dist/Kalkylator.exe`, 2026-12-16, in a clean copy after commit `53e968f880`: after the banner `[INFO ] Fallback endpoint, used by the program when endpoint.txt next to it is missing or invalid: http://127.0.0.1:8765/payload`, then `[INFO ] Building dist/Kalkylator.exe` and `[ OK  ] Built dist/Kalkylator.exe`, 107 520 bytes, exit code 0. The built file holds the demo payload exactly once, as the fallback; the address and the file name `endpoint.txt` are in it as UTF-16 strings; `WINHTTP.dll` and the file functions are imported. On 2026-12-15, late, the same command with `--out dist/Kalkylator-endpoint.exe` gave 107 008 bytes and a file without payload; earlier that day `--skin notes --out Egen.exe` gave 73 216 bytes |
| Tests | 79 tests, 10 with the marker `payload` (9 until 2026-12-15). The tests of the endpoint use the reference endpoint on the loopback address with plain HTTP; the decoder and the check of `endpoint.txt` are compiled with the machine's own C compiler |
| Windows | The tests that need Windows ran on a GitHub runner: `windows-2025`, Microsoft Windows Server 2025, image 20261207.648, Python 3.14.10, `gcc.exe` 15.2.0 (MinGW-Builds), GNU windres 2.46.0.20260210; the step "Install pytest" installs `pytest==9.1.1`. The owner's manual test of the two demonstration programs (section 0.10) ran on a Windows machine whose version was not reported |

### 0.2 Automated tests on Linux

Command, run in the project folder: `python3 -m pytest -q`

Result, 2026-12-16, in a clean copy of 41 files after commit `53e968f880`: **76 passed, 3 skipped, 0 failed, 0 warnings** in 11.41 s. On 2026-12-15, late, in a clean copy of 41 files after the calculator skin was added: **76 passed, 3 skipped, 0 failed, 0 warnings** in 16.76 s. Earlier the same day: 72 passed, 2 skipped in 8.25 s, and before that 58 passed, 2 skipped in 9.42 s. The three skipped tests are the interface tests: they start Windows programs and run only on Windows. They passed on the GitHub Windows runner (section 0.9).

`python3 -m pytest -q -m "not payload" --strict-markers` selects the tests that build nothing with a payload: **66 passed, 3 skipped, 10 deselected** in 5.95 s on 2026-12-16; on 2026-12-15, late: **67 passed, 3 skipped, 9 deselected** in 8.83 s (earlier the same day: 65 passed, 2 skipped, 7 deselected in 4.90 s, and before that 50 passed, 2 skipped, 8 deselected in 4.33 s). The marker `payload` sits on exactly the ten tests that build a program with a payload, three of them for each of the three skins; since 2026-12-16 the test of the normal package carries the marker again, because the program of the package holds the demo payload as its fallback (until 2026-12-15 it had no marker, because that package held no payload). It is registered in `tests/conftest.py`; the same selection passes with `--strict-markers`. `pytest.ini` makes a start without arguments look in the folder `tests` only. The GitHub workflow runs this selection.

| Test | What it verifies | Result |
| --- | --- | --- |
| `test_unknown_skin_is_rejected` | An unknown skin stops the build with the message `Okänt skal` | Passed |
| `test_bad_file_names_are_rejected` (3 cases) | A name without `.exe`, a reserved device name and a second dot are refused with `Filnamnet` | Passed |
| `test_missing_payload_file_is_reported` | A payload file that does not exist is reported with `Lastfilen finns inte` | Passed |
| `test_empty_payload_is_rejected` | An empty payload file is refused with `Lastfilen är tom` | Passed |
| `test_payload_header_keeps_every_byte` | All 256 byte values, three times, survive the conversion to a C array unchanged | Passed |
| `test_resource_describes_the_chosen_skin` | The version information names the skin and the file and carries version `0,2,0,0` | Passed |
| `test_manifest_names_the_program_and_turns_on_the_theme` | The manifest names the program and version `0.2.0.0` | Passed |
| `test_builds_a_window_program_with_the_demo_payload` (3 cases) | The built file is a window program with the demo payload, the skin's description, the manifest and the default icon | Passed |
| `test_builds_with_a_custom_payload` | 64 marked bytes of a payload file are in the built program unchanged | Passed |
| `test_program_holds_exactly_the_demo_payload` (3 cases) | A program built without `--payload` holds the 296 bytes of `src/payload_demo.h` plus the closing zero exactly once | Passed |
| `test_command_line_builds_and_reports_the_file` | The command line builds a file and prints `[ OK  ] Built <path>` and the file with its size and SHA-256 | Passed |
| `test_command_line_reports_errors_without_traceback` | A bad file name gives exit code 2 and `[FAIL ] Filnamnet` (Swedish `[FEL  ] Filnamnet`), without a traceback | Passed |
| `test_release_zip_holds_program_endpoint_file_and_matching_checksums` | The normal package holds `Kalkylator.exe` (until 2026-12-15 `Kalkylator-endpoint.exe`), `endpoint.txt` and `Readme.txt`; every value in `SHA256SUMS` is right; the endpoint program holds the demo payload exactly once (296 bytes and the closing zero), the address and the calculator's texts as UTF-16LE; `endpoint.txt` holds the address; `Readme.txt` names `endpoint.txt` and not the notepad. Marker `payload` since 2026-12-16 | Passed on Linux. Until 2026-12-15 also passed on the GitHub runner; since then not run there: the marker `payload` |
| `test_builds_with_an_icon` | The pixel data of an icon you give yourself is in the program | Passed |
| `test_builds_a_reference_program_without_payload` (3 cases) | The reference program has no shellcode, no `VirtualAlloc`, `VirtualFree` or `CreateThread`, is marked `Reference build: no payload` and holds its skin's default icon | Passed |
| `test_calculator_skin_holds_its_keys_and_display` | A reference program of the skin `calc` holds the calculator's name, the keys `CE`, `←`, `÷`, `×`, `−` and `±`, the text `Division med noll` and the command `Kopiera resultat`, as UTF-16LE | Passed |
| `test_builds_the_interface_probe` | `ui_probe.exe` builds as a console program | Passed |
| `test_reference_and_payload_cannot_be_combined` | `--reference` together with a payload is refused | Passed |
| `test_reference_zip_holds_programs_probe_and_matching_checksums` | The reference package holds three reference programs and `ui_probe.exe`, with right values in `SHA256SUMS` and no payload | Passed |
| `test_reference_program_interface` (3 cases) | The interface test passes for each reference program | **Skipped**: Windows programs |
| `test_banner_is_the_approved_art` | Without a terminal the banner is exactly the approved 13-line art, 62 characters wide, ASCII except the author's name; the Swedish tagline is right | Passed |
| `test_banner_is_one_line_in_a_narrow_terminal` | Width 60 gives `NorthDetect Loader v0.2.0 \| isolated lab only`; width 40 gives `NorthDetect Loader v0.2.0` | Passed |
| `test_colour_only_in_a_terminal_that_allows_it` | With a terminal: 16 colours, true colour with `COLORTERM=truecolor`, none with `NO_COLOR` or `TERM=dumb`; the colour codes add no character to the banner | Passed |
| `test_version_has_no_banner_and_the_help_menu_has_it` | `--version` prints one line and ends with 0; both help menus start with the usage line, contain the banner and `--endpoint ENDPOINT`, have no colour code and end with 0; `--lang de` ends with 2 | Passed |
| `test_demo_payload_bytes_are_the_bytes_of_the_header` | `demo_payload_bytes()` gives the 296 bytes of the header | Passed |
| `test_reference_endpoint_answers_with_json` | `/payload` is JSON with only the field `payload`, base64 of the demo payload; `/` tells 296 bytes; another path is 404; all three requests are logged before the answer is sent | Passed |
| `test_json_field_and_base64_are_decoded` (19 cases) | `tests/decode_probe.c`, compiled from `src/endpoint_decode.h` with the machine's own C compiler: the field `payload` is found in pretty-printed JSON and next to other keys, even one written inside another string; no other key counts; a value that is not a string, not base64, empty, a lone character, a character after the padding, a `\u` escape or an unterminated string gives nothing | Passed |
| `test_every_byte_of_a_payload_survives_the_endpoint_answer` | 300 marked bytes and the 296 bytes of the demo payload make the round trip through base64 and the decoder | Passed |
| `test_endpoint_address_is_checked_before_building` (7 cases) | `ftp://`, an address without a host, a port that is not a number, a space, a quotation mark, a non-ASCII letter and an address over 2048 characters are each refused with their own message, exit code 2, and nothing is built | Passed |
| `test_endpoint_cannot_be_combined_with_payload_or_reference` | `--endpoint` with `--payload` and with `--reference` both end with exit code 2 before anything is built | Passed |
| `test_endpoint_file_holds_one_address` (14 cases) | `tests/decode_probe.c endpoint`: the address for a line with an address, also with a byte order mark and with spaces and line breaks around it, for an `https` address with a port, a query and a fragment, and for exactly 2047 characters; nothing for no scheme, `ftp://`, `http://` alone, a space, a tab, a non-ASCII host, two lines, 2048 characters, an empty file, and a file with only a byte order mark and line breaks | Passed, on Linux and on the GitHub runner |
| `test_builds_a_program_that_fetches_the_payload_when_it_starts` | A program built with `--endpoint` is a window program that holds the address and the file name `endpoint.txt` as UTF-16, imports `WINHTTP.dll`, `WinHttpOpen` and the four file functions `GetModuleFileNameW`, `CreateFileW`, `ReadFile` and `CloseHandle`, holds the demo payload exactly once (296 bytes and the closing zero; until 2026-12-15 it held no payload byte and no `calc.exe`), no `WriteFile`, and keeps the five memory steps; the `[INFO ]` line names the fallback address | Passed, on Linux and on the GitHub runner (2026-12-15 and 2026-12-16) |

The test `test_custom_payload_is_refused` of the morning is removed because it checked the opposite. The thirteen tests of the fetch at build time went with the fetch; the endpoint program, its decoder and `endpoint.txt` have 45 tests in their place. The calculator skin adds five: one test of its own and a third case in each of four tests that run once per skin. Expected on a Windows machine, not run: `79 passed`. On the GitHub Windows runner `69 passed, 10 deselected` was measured on 2026-12-16 and `70 passed, 9 deselected` on 2026-12-15 (section 0.9).

### 0.3 Build from a clean unpacked copy

Purpose: show that the project works from the files alone, as a download from GitHub will hold them after a commit. Method: copy every file that the commit will hold (41 files in the evening of 2026-12-15; 36 files earlier that day, the folder `windows/` left out because it is made by this step) into an empty folder outside the project, and work only there.

| Step | Result |
| --- | --- |
| `python3 -m pytest -q` | 76 passed, 3 skipped in 11.41 s (2026-12-16, in the clean copy of 41 files after commit `53e968f880`); 76 passed, 3 skipped in 16.76 s (late on 2026-12-15, after the calculator skin was added, in the clean copy of 41 files). Earlier: 72 passed, 2 skipped in 8.25 s (evening) and 58 passed, 2 skipped in 9.43 s, measured on the committed source with the endpoint program |
| `python3 -m pytest -q -m "not payload" --strict-markers` | 66 passed, 3 skipped, 10 deselected in 5.95 s (2026-12-16); 67 passed, 3 skipped, 9 deselected in 8.83 s (late on 2026-12-15). Earlier: 65 passed, 2 skipped, 7 deselected in 4.90 s, and 50 passed, 2 skipped, 8 deselected in 4.25 s |
| README example 4: `python3 endpoint_server.py --port 8765 &`, then `python3 build_loader.py --skin calc --endpoint http://127.0.0.1:8765/payload --out dist/Kalkylator.exe` | Run on 2026-12-16, after commit `53e968f880`: the builder printed `[INFO ] Fallback endpoint, used by the program when endpoint.txt next to it is missing or invalid: http://127.0.0.1:8765/payload`, then `[INFO ] Building dist/Kalkylator.exe` and `[ OK  ] Built dist/Kalkylator.exe`, 107 520 bytes. Run again late on 2026-12-15, with `--out dist/Kalkylator-endpoint.exe`, after the calculator skin was added: the endpoint prints `[ OK  ] Endpoint http://127.0.0.1:8765/payload serves 296 bytes. Ctrl+C stops it.` The builder printed `[INFO ] Fallback endpoint, used by the program when endpoint.txt next to it is missing or invalid: http://127.0.0.1:8765/payload`, then `[INFO ] Building dist/Kalkylator-endpoint.exe` and `[ OK  ] Built dist/Kalkylator-endpoint.exe`, 107 008 bytes, exit code 0. The endpoint logs nothing at the build: the program asks when it starts, on Windows. In the evening the same example with `--skin notes --out dist/Egen.exe` gave 73 216 bytes |
| `python3 make_release.py` | The banner, one `[INFO ]` line, `[INFO ] Building Kalkylator.exe` (2026-12-16), then `[ OK  ] Built dist/northdetect-loader-0.2.0-win64.zip` with size and SHA-256 |
| `python3 make_release.py --reference` | The banner, three `[INFO ]` lines (two before the calculator skin), then `[ OK  ] Built dist/northdetect-loader-0.2.0-reference-win64.zip` with size and SHA-256 |
| Unpack the normal ZIP, then `sha256sum -c SHA256SUMS` | 2 times `OK` (evening; 3 times earlier that day) |
| Unpack the reference ZIP, then `sha256sum -c SHA256SUMS` | 3 times `OK` with the two reference programs of the evening; the package with three programs has four values in `SHA256SUMS` |
| `python3 build_loader.py --version` | `build_loader.py 0.2.0` |
| The four programs built without `--endpoint` and the published programs of the previous commit | Every section the same (`.text`, `.data`, `.rdata`, `.pdata`, `.xdata`, `.idata`, `.tls`, `.rsrc`, `.reloc`), for `Anteckningar.exe`, `Kalkylark.exe`, `Anteckningar-reference.exe` and `Kalkylark-reference.exe`; `ui_probe.exe` too, except its `.rsrc`, which it does not have. Measured earlier that day |
| The files of `windows/` after the copy | The four files of the normal package, byte for byte: 2 times `OK` (evening). Earlier that day, with five files: 3 times `OK`. Since the late evening of 2026-12-15 the program of the folder was `Kalkylator-endpoint.exe`; since 2026-12-16 it is `Kalkylator.exe`. After the push of commit `029a995` the download was repeated: four files, 2 times `OK`, every file identical to the package on the release |

### 0.4 Machine code compared with the source of the original school project

Purpose: show that removing the text editor changed no program. Method: compile the source of the original school project and the source of version 0.2.0 with the same compiler and the same options, for both skins and for the normal and the reference build, and compare every section of the four programs byte by byte.

| Program | Sections compared | Result |
| --- | --- | --- |
| `notes`, normal | `.text` 10 320 B, `.data` 560 B, `.rdata` 3 480 B, `.pdata`, `.xdata`, `.idata`, `.tls`, `.reloc` | Every section the same |
| `notes`, reference | `.text` 10 064 B and the rest | Every section the same |
| `sheet`, normal | `.text` 11 472 B and the rest | Every section the same |
| `sheet`, reference | `.text` 11 216 B and the rest | Every section the same |

The compiler (`x86_64-w64-mingw32-gcc` 16-win32, `-O2 -Wall -Wextra -s -mwindows`) printed no warning in any of the eight builds. The disassembly listing of `objdump -d` differed only in its second line, which holds the path of the file.

Repeated on 2026-12-15 after the endpoint program was added, with the same compiler and the same options: the four programs built without `--endpoint` have every section equal to those of the previous commit, and through them to the original school project. The five memory steps moved into `run_payload()` and are inlined to the same code.

### 0.5 Release packages

Built on 2026-12-15 from the clean copy of section 0.3 and published the same day as the two assets of release `v0.2.0`.

#### Normal package

Built on 2026-12-16, in the clean copy of 41 files after commit `53e968f880`, with `Kalkylator.exe` as the program: it asks the endpoint first and holds the demo payload as its fallback. Published the same day: the normal package on the release holds these files, and the reference package on the release is unchanged.

`northdetect-loader-0.2.0-win64.zip`: 56 013 bytes, SHA-256 `cd3ee5f6066b042441457e1d4cb54294610e392a48e05c98249c7c230a2cfe26`.

| File | Size (bytes) | SHA-256 |
| --- | --- | --- |
| `Kalkylator.exe` | 107 520 | `9ec005ca7ca16c983b1ec9b6f3e30afcca23cef9c5e5670ef9ad1ea33d780d3e`. The program's own calculator window; it holds the demo payload exactly once, as the fallback |
| `endpoint.txt` | 30 | `0117b46ade1a1f83e3e9fea7e03333d8c1fd7bce0a15a497ae7291a011a13cca`. Holds `http://127.0.0.1:8000/payload` and one line break |
| `Readme.txt` | 2 794 | `3a7923097bcf5b98a676cd43aa585d2942605628ba7de3741ea2419d9a635670`. Says that Calculator opens every time, that the payload comes from the endpoint only when the endpoint answers, how to see it, and that Defender has detected the demo payload in programs that hold it. Text file, not a program, so it is not in `SHA256SUMS` |
| `SHA256SUMS` | 160 | `6f3e6c7e3959fe8265413161c4c0060c6642047ff1af83dea707758fe5df6cc5`. Holds the values of the program and of `endpoint.txt` |

Built on 2026-12-15, late, in the clean copy of 41 files after the last code change of that day (`24ee4b1`), when the program of the package became the calculator `Kalkylator-endpoint.exe`. Until 2026-12-16 the folder `windows/` and the normal package on the release held the files of this build.

`northdetect-loader-0.2.0-win64.zip`: 55 731 bytes, SHA-256 `0a9ac5ffedb760e1e84230f0fe07c109bdab1df79dccccd158ecc34996e44813`.

| File | Size (bytes) | SHA-256 |
| --- | --- | --- |
| `Kalkylator-endpoint.exe` | 107 008 | `53a422e1711e97fbc207a104e4ff2e71611c40f179cc46788a2b8184bea066e9`. The program's own calculator window; it holds no payload |
| `endpoint.txt` | 30 | `0117b46ade1a1f83e3e9fea7e03333d8c1fd7bce0a15a497ae7291a011a13cca`. Holds `http://127.0.0.1:8000/payload` and one line break |
| `Readme.txt` | 2 638 | `94388ab772836b80ee327bb2fb8de28c45afdbb7ccf80c43708243a34bed5c8e`. Says in capital letters that the endpoint must be running for the payload to run. Text file, not a program, so it is not in `SHA256SUMS` |
| `SHA256SUMS` | 169 | `78bb2f63b40fbaee6c75512660e09446be6d532191ae25811bce1306766f607e`. Holds the values of the program and of `endpoint.txt` |

The package of the earlier evening, built after the two demonstration programs were removed and `endpoint.txt` was added, and published the same day in the place of the earlier assets of release `v0.2.0`: `northdetect-loader-0.2.0-win64.zip` 31 959 bytes, SHA-256 `4af77b3b1f03132180dae83276a7c6a776e302d130764be7616e9473890af274`, downloaded again without an account after the publication with the same value.

| File | Size (bytes) | SHA-256 |
| --- | --- | --- |
| `Anteckningar-endpoint.exe` | 73 728 | `4772a1990ee78dcfc3e97728d02e36320cbca89d03b96a80da48815a77db93ae` |
| `endpoint.txt` | 30 | `0117b46ade1a1f83e3e9fea7e03333d8c1fd7bce0a15a497ae7291a011a13cca`. Holds `http://127.0.0.1:8000/payload` and one line break |
| `Readme.txt` | 2 146 | `dac78f3dbfa7cd9cff29cd6c2b7e8c6397f287fa1066c28d1ba6b44eff45e7b4`. Text file, not a program, so it is not in `SHA256SUMS` |
| `SHA256SUMS` | 171 | `0c679c082cccf9d7844bee14525692b6c37e3c82ed31de7c10583f2fcc443120`. Holds the values of the program and of `endpoint.txt` |

Earlier that day the package held three programs: `northdetect-loader-0.2.0-win64.zip` was 90 007 bytes with SHA-256 `43d9276a02b98a4e51419c8fa1e165694bcd6260fca17b30139f88f2e1c796d7`, `Anteckningar.exe` 69 120 bytes, `Kalkylark.exe` 72 192 bytes and `Anteckningar-endpoint.exe` 72 192 bytes.

#### Reference package

Built on 2026-12-15, late, in the same clean copy of that day, and unchanged on 2026-12-16. It holds three reference programs and `ui_probe.exe`.

`northdetect-loader-0.2.0-reference-win64.zip`: 140 817 bytes, SHA-256 `82b2a1eef351f99c8badb708fdcdcc5f83b3cbf10f6a9099183c8ed09b151fa8`. The members are the ones below; the ZIP on the release was written anew from them, so its own value is this one and not the one of the clean copy.

| File | Size (bytes) | SHA-256 |
| --- | --- | --- |
| `Anteckningar-reference.exe` | 68 096 | `f5b4ef9c3b5b9598da1958ffdc6719448b83149f62c6d2a5a7924ebd9dae8087` |
| `Kalkylark-reference.exe` | 71 168 | `f2e5004324cbd39dcbd6e60ce60ba87b7e68581350b03debb2aee7891938a795` |
| `Kalkylator-reference.exe` | 101 888 | `ff580520fe5ef580bdd3e6818b175e9ac0f377fb03915d68df4933eab70c9e4e` |
| `ui_probe.exe` | 64 000 | `19110838e428623d7e0732636a632ce8da984388544d0c80e512977a68e5d896` |
| `Readme.txt` | 902 | `78bcdf67d74f83b4bd53705fd30b21af9fdcb2ec6a664b943cb6adf2bb9fc13b`. Text file, not a program, so it is not in `SHA256SUMS` |
| `SHA256SUMS` | 353 | `2f07254512b2a46193fa4beb6422cb14f8ed50764406e697ff25e14e7be6f4f5`. Holds the four values above |

The reference package of the evening, with two reference programs: `northdetect-loader-0.2.0-reference-win64.zip` 86 531 bytes, SHA-256 `5e3721b45109cc1bbf4f2827ab46375994921a3e7b74e76cd335f413500a60fd`.

| File | Size (bytes) | SHA-256 |
| --- | --- | --- |
| `Anteckningar-reference.exe` | 68 096 | `b73bb9023cee360f86ce260273ca5aebd9f4c56daa42dc8291316cffdcb0fe20` |
| `Kalkylark-reference.exe` | 71 168 | `965f6af56ff0b230d6f01edd59d0e6984c586e2ae69991dc033c385af108d45e` |
| `ui_probe.exe` | 56 320 | `0417b11b7b06b090d45e09f025e4e2ad615c2f511cff32b77cd0b213a7f1499b` |
| `Readme.txt` | 831 | Text file, not a program, so it is not in `SHA256SUMS` |
| `SHA256SUMS` | 262 | Holds the three values above |

In the evening every value was recomputed from the files in the ZIPs and compared with `SHA256SUMS`: 2 times `OK` for the normal package and 3 times `OK` for the reference package. Every build gives a new hash: two builds of the same source gave two different SHA-256 values while `.text`, `.rdata` and `.data` were identical (the PE time stamp and the checksum differ).

#### The folder `windows` in the repository

On 2026-12-15, on the owner's request, the files of the normal package were committed to the repository as `windows/`, so that the ZIP under **Code → Download ZIP** on the page of the repository holds the program without any other step. Since the evening the folder holds the four files of the normal package: the endpoint program, `endpoint.txt`, `Readme.txt` and `SHA256SUMS`, since the late evening with `Kalkylator-endpoint.exe` as the program, and since 2026-12-16 with `Kalkylator.exe`, which holds the demo payload as its fallback; after the push of commit `029a995` the same download gave four files, 2 times `OK`, every file identical to the package on the release, and both packages on the release gave the SHA-256 values of the tables above. Checked the same day after the push of commit `0d0598b`, without an account, when the folder still held five files: that ZIP was downloaded (GitHub makes it anew at every download, so its size and its SHA-256 change with every commit), unpacked, and `sha256sum -c SHA256SUMS` in `windows/` gave 3 times `OK`. Those five files had the sizes and the SHA-256 values of the package of that time; the four files of the folder since the evening had the sizes and the SHA-256 values in the second table above, and the build of the calculator program has those of the first. The two packages on the release page were downloaded in the evening the same way, without an account, and their SHA-256 values were the two of the evening packages.

### 0.6 Static facts of the built programs

Commands: `x86_64-w64-mingw32-objdump -h` and `-p` on the built programs; a search for the first 16 payload bytes and for the command text; a C static assertion compiled with `x86_64-w64-mingw32-gcc`.

| Check | Result |
| --- | --- |
| Format | PE32+ (magic `0x20b`), image base `0x140000000`, subsystem 2 (Windows GUI) |
| Digital signature | None. The certificate table of every program is empty |
| Sections of `Anteckningar.exe` | `.text` 0x2850 at 0x400, `.data` 0x230 at 0x2e00, `.rdata` 0xd98 at 0x3200, `.pdata` 0x27c at 0x4000, `.xdata` 0x1ec at 0x4400, `.bss` 0x1c0 (not in the file), `.idata` 0xbbc at 0x4600, `.tls` 0x10 at 0x5200, `.rsrc` 0xb608 at 0x5400, `.reloc` 0x70 at 0x10c00 |
| Sections of `Kalkylark.exe` | `.text` 0x2cd0 at 0x400, `.data` 0x230 at 0x3200, `.rdata` 0xf38 at 0x3600, `.pdata` 0x288 at 0x4600, `.xdata` 0x210 at 0x4a00, `.bss` 0x1c0 (not in the file), `.idata` 0xd14 at 0x4e00, `.tls` 0x10 at 0x5c00, `.rsrc` 0xb880 at 0x5e00, `.reloc` 0xa4 at 0x11800 |
| Sections of `Anteckningar-endpoint.exe` (evening) | `.text` 0x34f0, `.data` 0xe0, `.rdata` 0xe38, `.pdata` 0x294, `.xdata` 0x224, `.bss` 0x1c0 (not in the file), `.idata` 0xeb4, `.tls` 0x10, `.rsrc` 0xb630, `.reloc` 0x70 |
| Sections of `Kalkylator-endpoint.exe` (late, 2026-12-15) | `.text` 0x9700, `.data` 0x310, `.rdata` 0x14b8, `.pdata` 0x468, `.xdata` 0x41c, `.bss` 0xcf0 (not in the file), `.idata` 0x1154, `.tls` 0x10, `.rsrc` 0xc988, `.reloc` 0xc0 |
| Sections of `Kalkylator.exe` (2026-12-16) | `.text` 0x9740, `.data` 0x450, `.rdata` 0x14b8, `.pdata` 0x474, `.xdata` 0x424, `.bss` 0xcf0 (not in the file), `.idata` 0x1154, `.tls` 0x10, `.rsrc` 0xc960, `.reloc` 0xc0 |
| Imported functions | `Anteckningar.exe`: `KERNEL32.dll` 18, `USER32.dll` 28, `msvcrt.dll` 27, `GDI32.dll` 3, `COMCTL32.dll` 1. `Kalkylark.exe` adds 11 functions for the clipboard and text. `Anteckningar-endpoint.exe`: as `Anteckningar.exe`, with `msvcrt.dll` 29 and `WINHTTP.dll` 11: `WinHttpCloseHandle`, `WinHttpConnect`, `WinHttpCrackUrl`, `WinHttpOpen`, `WinHttpOpenRequest`, `WinHttpQueryDataAvailable`, `WinHttpQueryHeaders`, `WinHttpReadData`, `WinHttpReceiveResponse`, `WinHttpSendRequest`, `WinHttpSetTimeouts`. Since the evening it also imports the four file functions `GetModuleFileNameW`, `CreateFileW`, `ReadFile` and `CloseHandle` from `KERNEL32.dll`; `WriteFile` is not in the import table. `Kalkylator-endpoint.exe`: `WINHTTP.dll` 11, the same functions, and the same four file functions; the certificate table is 0 bytes and `DllCharacteristics` is 0x160. `Kalkylator.exe` (2026-12-16): `WINHTTP.dll` and the file functions imported; the certificate table is 0 bytes and `DllCharacteristics` is 0x160 |
| What is not imported | In the four programs without `--endpoint`: no network library, no file or registry function, no function for writing into another process. The endpoint program imports `WINHTTP.dll` with the eleven functions above and no other network library; it reads one file and imports no function that writes one. No program imports a registry function, or a function for writing into another process. All six programs were compared with a list of such libraries and functions |
| Payload position | `Anteckningar.exe` 0x2e20 (`11808`), `Kalkylark.exe` 0x3220 (`12832`). The command text lies 267 bytes later in each. `Anteckningar-endpoint.exe` has no payload byte and no `calc.exe`; its address lies at file offset 15400 and the file name `endpoint.txt` at 15460, both as UTF-16 strings (evening), and the User-Agent `NorthDetect Loader/0.2.0` is in the file too. `Kalkylator-endpoint.exe` (late) has no payload byte and no `calc.exe` either; its address lies at file offset 40984 and the file name at 41044, both in UTF-16LE. `Kalkylator.exe` (2026-12-16) holds the demo payload at file offset 40032, exactly once, and `calc.exe` at 40319, inside the payload; the address lies at 41496 and the file name at 41556, both in UTF-16LE |
| Reference programs | No payload bytes and no command text. `KERNEL32.dll` 14 functions (`Kalkylark-reference.exe` 17): without `VirtualAlloc`, `VirtualFree`, `CreateThread` and `CloseHandle`. The C runtime's `VirtualProtect` and `VirtualQuery` remain in every build |
| Interface test | Console program, 56 320 bytes in the evening, 64 000 bytes since the calculator skin was added (late), no payload bytes |
| `sizeof(payload)` | 297 (296 bytes plus the closing zero), confirmed by a static assertion |
| Payload length and hash | 296 bytes. The hash is the value in section 6 below, measured on 2026-12-07: the payload did not change |
| Compiler warnings with `-Wall -Wextra` | None: every skin normal and reference, the interface test, the endpoint build of both skins, and `tests/decode_probe.c` with the system compiler. Late, after the calculator skin was added: none in nine builds (three skins × normal, reference, endpoint) and in the interface test. 2026-12-16: none in nine builds |

### 0.7 Builder's window, on a virtual display (Xvfb)

Started with `python3 build_loader.py` without arguments. Title `NorthDetect Loader 0.2.0`, 510 × 229 pixels. A screenshot shows the fields `Programtyp (skalet)` with the two choices, `Filnamn`, `Last` that shows `Demolast (öppnar Kalkylatorn)` or the name of a chosen file, with the button `Välj .bin-fil…`, `Ikon (valfritt)` with the button `Välj .ico-fil…`, the button `Bygg…` and the status line `Endast för isolerad labbmiljö.` Nothing was clicked: building through the window was not tested.

### 0.8 Command line

| Command | Output | Exit code |
| --- | --- | --- |
| `python3 build_loader.py --version` | `build_loader.py 0.2.0` | 0 |
| `python3 build_loader.py --help` | No banner. The help menu in English: the usage line, the banner, two sentences about the tool, `options:` and `examples:`. The text stands in the README | 0 |
| `python3 build_loader.py --lang sv --help` | The same help menu in Swedish: Swedish tagline, sentences, argument texts and `exempel:`; the usage line, `options:` and the texts of `-h, --help` and `--version` are English | 0 |
| `python3 build_loader.py --skin installer --out x.exe` | The banner on standard output; then on standard error the usage lines and `build_loader.py: error: argument --skin: invalid choice: 'installer' (choose from 'notes', 'sheet', 'calc')` | 2 |
| `python3 build_loader.py --out x.txt` | The banner on standard output; `[FAIL ] Filnamnet måste sluta med .exe och får innehålla bokstäver, siffror, mellanslag, - och _. Det får inte vara ett reserverat namn som CON eller NUL.` on standard error | 2 |
| `python3 build_loader.py --lang sv --out x.txt` | The banner on standard output; `[FEL  ] Filnamnet måste sluta med .exe och får innehålla bokstäver, siffror, mellanslag, - och _. Det får inte vara ett reserverat namn som CON eller NUL.` on standard error | 2 |
| `python3 build_loader.py --skin sheet --out con.exe` | The banner on standard output; the same message about the file name, with `[FAIL ]`, on standard error | 2 |
| `python3 build_loader.py --skin notes --icon finns-inte.ico --out x.exe` | The banner on standard output; `[FAIL ] Ikonfilen finns inte: finns-inte.ico` on standard error | 2 |
| `python3 build_loader.py --skin notes --payload finns-inte.bin --out x.exe` | The banner on standard output; `[FAIL ] Lastfilen finns inte: finns-inte.bin` on standard error | 2 |
| `python3 build_loader.py --skin notes --payload tom.bin --out x.exe` (an empty `tom.bin`) | The banner on standard output; `[FAIL ] Lastfilen är tom.` on standard error | 2 |
| `python3 build_loader.py --skin notes --payload egen.bin --reference --out x.exe` | The banner on standard output; `[FAIL ] En referensversion har ingen last. Välj antingen --reference, --payload eller --endpoint.` on standard error | 2 |
| `python3 build_loader.py --skin notes --endpoint http://localhost:8000/payload --payload egen.bin --out x.exe` | The banner on standard output; `[FAIL ] Välj antingen --payload eller --endpoint.` on standard error | 2 |
| `python3 build_loader.py --skin notes --endpoint http://localhost:8000/payload --reference --out x.exe` | The banner on standard output; the same message about the reference version, with `[FAIL ]`, on standard error | 2 |
| `python3 build_loader.py --skin notes --endpoint ftp://localhost/payload --out x.exe` | The banner on standard output; `[FAIL ] Endpointen måste vara en http://- eller https://-adress med en värd: ftp://localhost/payload` on standard error | 2 |
| `python3 build_loader.py --skin notes --endpoint http://localhost:port/payload --out x.exe` | The banner on standard output; `[FAIL ] Endpointens port är felaktig: http://localhost:port/payload` on standard error | 2 |
| `python3 build_loader.py --lang sv --skin notes --endpoint "http://localhost/en last" --out x.exe` | The banner on standard output; `[FEL  ] Endpointens adress får vara högst 2048 tecken, bara ASCII och inga blanksteg, citattecken eller omvända snedstreck.` on standard error | 2 |
| `python3 build_loader.py --lang de --help` | The banner on standard output; on standard error the usage lines and `build_loader.py: error: argument --lang: invalid choice: 'de' (choose from 'en', 'sv')` | 2 |

No command with exit code 2 created a file.

The banner, checked by hand on Linux:

| Check | Result |
| --- | --- |
| Output redirected to a file or a pipe | The whole banner, 13 lines, in plain text: no escape code |
| Pseudo-terminal (`script`) | The banner carries the codes `38;2;46;160;67` (green), `38;2;53;216;188` (turquoise), `38;2;238;245;255` (white) and `38;2;139;163;187` (grey) |
| `NO_COLOR=1` | No escape code |
| Terminal width 60 and 40 | `COLUMNS=60`: one line, `NorthDetect Loader v0.2.0 \| isolated lab only`, under the usage line. Width 40: `NorthDetect Loader v0.2.0` |

### 0.9 Windows: the GitHub runner, 2026-12-15

**2026-12-16.** The workflow was started twice more. The run [49766956086](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49766956086) was cancelled: it had started on the previous commit before the push. The run [49767184399](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49767184399), on commit `53e968f880`, with `Kalkylator.exe` and the demo payload as fallback, had **every step green**: `pytest -m "not payload"` 69 passed, 10 deselected in 31.63 s (the ten tests with the marker `payload` were deselected, among them the test of the normal package, which has the marker since that day); the four checksums of the reference package matched; the interface test passed for the three reference programs with 24, 21 and 30 checks, 0 failed. So the workflow has run twice on 2026-12-16, after ten times on 2026-12-15.

**2026-12-15.** The workflow "Windows reference tests" (`.github/workflows/windows-reference.yml`) was started by hand on 2026-12-15, ten times in all. The run that counts is [49644721745](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49644721745), on commit `24ee4b1eb1`, late, after the calculator skin was added. **Conclusion: success. Every step green.** The ninth run, [49643708224](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49643708224), on commit `0fc3c51419`, failed one test. The eighth run, [49632413266](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49632413266), on commit `954076ab8b`, in the evening, after the package was reduced to the endpoint program and `endpoint.txt`, had every step green too. The run before it, [49618635680](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49618635680), on commit `ec622574fe`, 18:44 to 18:45 UTC, after the endpoint program was added, had every step green too. The earlier runs [49606290481](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49606290481), on commit `079b4a6b1e`, 17:45 to 17:46 UTC, when the fetch was still in the builder, and [49561934880](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49561934880), on commit `d942b0d838`, 14:22 to 14:23 UTC, before that, had every step green too. The file still states `on: workflow_dispatch`, `permissions: contents: read` and `runs-on: windows-2025`; checked on 2026-12-15 on Linux: valid YAML (PyYAML), repeated after the install line changed; and the seventh run executed all seven `run` steps on the runner's PowerShell without error. The second workflow, [windows-endpoint.yml](https://github.com/jennie-cyber/northdetect-loader/blob/main/.github/workflows/windows-endpoint.yml), is valid YAML too and has not run.

| Step | Result |
| --- | --- |
| Install pytest (`python -m pip install pytest==9.1.1`) | Installed. The step installed `requests` too until run 49618635680 |
| Tests without payload (`python -m pytest -q -rA -m "not payload"`) | **70 passed, 9 deselected** in 31.07 s, in run 49644721745 (67 passed, 7 deselected in 20.82 s in run 49632413266, and 52 passed, 8 deselected in 22.39 s in run 49618635680). The three interface tests, which are skipped on Linux, ran here and passed, and so did the twenty decoder tests, the fourteen tests of `endpoint.txt`, compiled with the runner's MinGW-w64, the seven address checks, the test of the calculator skin, the build of the endpoint program and the test of the normal package, which built the endpoint program there. So 70 of the 79 tests have passed on Windows; the nine tests with the marker `payload` were not run |
| Reference package with checksums (`python make_release.py --reference`, then `Get-FileHash` against `SHA256SUMS`) | `Anteckningar-reference.exe`, `Kalkylark-reference.exe`, `Kalkylator-reference.exe` and `ui_probe.exe`: the four checksums matched (three times `OK` in run 49632413266) |
| Interface test, `ui_probe.exe Anteckningar-reference.exe notes` | **SUMMARY passed=24 failed=0 skipped=0**, DPI 96, interactive desktop: yes |
| Interface test, `ui_probe.exe Kalkylark-reference.exe sheet` | **SUMMARY passed=21 failed=0 skipped=0**, DPI 96, interactive desktop: yes |
| Interface test, `ui_probe.exe Kalkylator-reference.exe calc` | **SUMMARY passed=30 failed=0 skipped=0**, DPI 96, interactive desktop: yes |
| Defender, read only (`Get-MpComputerStatus`, `Get-MpThreat`) | `AMRunningMode: Normal`, `RealTimeProtectionEnabled: False`; nothing changed |
| Save the logs | Artifact `windows-reference-test-logs` with three files: `probe-notes.txt`, `probe-sheet.txt` and `probe-calc.txt` (two files in the earlier runs) |

In the earlier run 49561934880 the same steps gave: 21 passed, 8 deselected in 22.57 s; 3 times `OK`; the two `SUMMARY` lines above, both at DPI 96, the notepad on an interactive desktop; the same Defender status, no threat listed; and the artifact `windows-reference-test-logs` with `probe-notes.txt` and `probe-sheet.txt`, 1 134 bytes.

What the interface test confirmed on Windows Server 2025, for the three reference programs: the program starts and opens a window; the title; the menu bar; the content control; the status bar with two parts and its text at start; the window icon; the window width at DPI 96; the content fills the width; the status bar at the bottom; **Statusrad** hides and shows the status bar and the menu item loses its check mark; **Om** opens a dialog that says what the program is; closing the window ends the program with code 0.

For the calculator also, 30 checks in run 49644721745: the display with equal margins; twenty keys, each found by its label; `7 + 8 = 15` and the expression `7 + 8 = 15` in the status bar's first part; **Kopiera resultat** puts `15` on the clipboard; `9 × 6 = 54`; `5 ÷ 0` gives `Division med noll` and no crash; `C` starts over; `1,5 − 1 = 0,5` with a decimal comma; `←` removes the last digit; `7`, `+`, `8` and Enter typed on the keyboard give 15; Esc starts over; without the status bar the keys reach the bottom margin. The runner had an interactive desktop this time, so the keyboard checks ran.

For the notepad also: text given to the control as a keyboard gives it (`WM_CHAR`) makes the status bar count "3 tecken" and follow the caret ("Rad 1, Kolumn 4"); **Markera allt** selects the text (the status bar shows "Rad 1, Kolumn 1"); **Ny** empties it; Ctrl+A and Ctrl+N work through the real keyboard (`SendInput`) on this interactive desktop.

For the spreadsheet also: the arrow key moves the selection and the status bar shows "Rad 2 av 8"; **Kopiera rad** puts the row on the clipboard; **Ny** selects the first row.

The other runs of the same day:

| Run | Result | Cause |
| --- | --- | --- |
| https://github.com/jennie-cyber/northdetect-loader/actions/runs/49558920964 (commit `4bfba14aa6`) | 19 passed, 2 failed | The interface test for the notepad failed 3 checks because the test had put the text into the control with `SetWindowText` from another process: that call returned OK but left 0 characters. The colour test expected 16 colours, which is the rule outside Windows |
| https://github.com/jennie-cyber/northdetect-loader/actions/runs/49560943941 (commit `4a3ac53d13`) | 19 passed, 2 failed | The text now reached the control as `WM_CHAR`: "3 characters", and the status bar counted it. The two selection checks still failed because `EM_GETSEL`, sent from the test process, returned 0 and 0 |
| Run 49561934880 (commit `d942b0d838`) | 21 passed | The test reads the selection through the status bar and checks that the status bar follows the caret |
| https://github.com/jennie-cyber/northdetect-loader/actions/runs/49606290481 (commit `079b4a6b1e`), after the fetch with `requests` was added to the builder | 34 passed, 9 deselected | Every step green. The thirteen new tests without the marker `payload` passed, with their endpoints on the loopback address |
| https://github.com/jennie-cyber/northdetect-loader/actions/runs/49617159078 (commit `50de073a42`), after the fetch moved into the program | 51 passed, 1 failed | The test of the reference endpoint counted two logged requests where three were made: the server wrote its log line after the answer, and the client of the 404 request had returned before it. The server now logs before it answers |
| Run 49618193631 | Cancelled | It had started on the previous commit: the push and the dispatch went out at the same moment |
| https://github.com/jennie-cyber/northdetect-loader/actions/runs/49618635680 (commit `ec622574fe`) | 52 passed, 8 deselected | Every step green |
| https://github.com/jennie-cyber/northdetect-loader/actions/runs/49632413266 (commit `954076ab8b`), after the package was reduced to the endpoint program and `endpoint.txt` | 67 passed, 7 deselected in 20.82 s | Every step green. The run that counted before the calculator skin |
| https://github.com/jennie-cyber/northdetect-loader/actions/runs/49643708224 (commit `0fc3c51419`), after the calculator skin was added | 1 failed | The interface test of the calculator read the display through a buffer in the other process, and the key grid ended two pixels above the bottom margin. Both fixed |
| https://github.com/jennie-cyber/northdetect-loader/actions/runs/49644721745 (commit `24ee4b1eb1`) | 70 passed, 9 deselected in 31.07 s | Every step green. The run that counts. The three interface tests: 24, 21 and 30 checks, 0 failed |

The ninth run, 49643708224, failed the interface test of the calculator: the test read the display through a buffer in the other process, but `WM_GETTEXT` copies the text into the process that asks, so the test's own buffer must hold it; and the key grid ended two pixels above the bottom margin. Both are fixed: `display_text()` in `tests/ui_probe.c` reads into a buffer of the test, and `layout()` of the calculator gives the pixels that are left over to the last row of keys. The tenth run passed with 30 checks.

So the failures of the eighth run and before were in the test's way of reading the other program, not in the program: `SetWindowText` and `EM_GETSEL` from another process did not work on the notepad's rich edit control on Windows Server 2025. The tests changed (`tests/ui_probe.c`: `put_text`, and the selection read through the status bar; `tests/test_build_loader.py`: true colour on Windows). `src/decoy_loader.c` was not changed for those.

Verified on a GitHub Windows runner (Windows Server 2025), not on a Windows 10 or 11 desktop:

- Building on Windows with the runner's MinGW-w64 15.2.0: the reference programs, the interface test, the reference package, and the endpoint program (built, not started), with the file functions for `endpoint.txt` since the evening.
- The JSON field and the base64 decoder of the endpoint program and the check of `endpoint.txt`, compiled with the runner's MinGW-w64: their 20 and 14 tests passed.
- The builder's command line on Windows: the tests `test_command_line_reports_errors_without_traceback` and `test_version_has_no_banner_and_the_help_menu_has_it` passed there, so `--help`, `--lang sv --help`, `--lang de --help` and `--version` work on Windows.
- The banner tests on Windows: the approved art, the narrow forms, and true colour as the mode of a terminal on Windows (`paint_mode()` returns `truecolor` there). The colours themselves were not looked at in a Windows terminal: no step of the workflow shows the banner.
- 70 of the 79 automated tests, in run 49644721745: among them the reference program of the calculator and its interface test.

Not run by the workflow, and not reported by the owner either (the owner's own tests are section 0.10):

- The ten tests with the marker `payload` (nine on 2026-12-15; since 2026-12-16 the test of the normal package has the marker too).
- The endpoint program, started: that it asks the endpoint, gets the JSON and runs the bytes, and that it runs the demo payload when no endpoint answers. The owner decided on 2026-12-15 that it does not run on GitHub's runner. `windows-endpoint.yml` is prepared for that run and has not run (section 0.13).
- Reading `endpoint.txt` on Windows.
- Defender's reaction to the programs of version 0.2.0. The runner's real-time protection was off, and the workflow builds nothing with a payload.
- DPI scaling other than 96 (100 percent); the look on a real screen (theme, sharpness).
- The builder's window (Tkinter) on Windows.

### 0.10 The owner's manual test on Windows, 2026-12-15

The owner tested the two demonstration programs by hand on a Windows machine and reported the result on 2026-12-15. The report in the owner's words (Swedish): "Både Anteckningar.exe och Kalkylark.exe startar och öppnar Kalkylatorn som avsett. Jag accepterar att båda använder samma demonstrationslast."

| Point | Value |
| --- | --- |
| Who, how | The owner, by hand |
| Machine | A Windows machine. Its version and its display scale were not reported |
| Files | `Anteckningar.exe` and `Kalkylark.exe` of version 0.2.0. Which package they came from, and whether `SHA256SUMS` was compared, were not reported |
| Observed | Both programs start and open Calculator, as intended |
| Payload | Both use the same demo payload; the owner accepts that |
| Not reported, so not verified | The window after the start: typing, menus, shortcuts, status bar; whether the window stayed open until it was closed; the look. Defender: the detection name, whether an exclusion was used, any reaction |

This is the first run of the demonstration programs of version 0.2.0 on Windows. It shows one thing: both start and open Calculator. Every other point about the demonstration programs on Windows stays as it was. Nothing was changed in the programs for this section, and no test was repeated.

The two demonstration programs are no longer distributed since the evening of 2026-12-15: the package and the folder `windows/` hold only the endpoint program with `endpoint.txt`. The builder still makes them, and this test stands as evidence for the window code and the five memory steps that the endpoint program shares. It is not a test of the endpoint program.

The owner's later tests of the endpoint program, with the previous build (the notepad window) on 2026-12-15: the window opened, Calculator did not. There were two attempts. The last one was made without the reference endpoint running, which the owner had not seen was needed: the window opened and nothing else, which is what the code gives. The cause of the first attempt is not established, because the program says nothing when the fetch fails. This led to the owner's decision that the window of the release program shall be a calculator of its own, `Kalkylator-endpoint.exe`. `Kalkylator-endpoint.exe` was not run. On 2026-12-16 the program was named `Kalkylator.exe` and got the demo payload as its fallback, so that Calculator opens without an endpoint too; `Kalkylator.exe` has not been run either, and the owner has made no attempt with a fallback.

### 0.11 Documentation

| Check | Result |
| --- | --- |
| Relative links and their anchors in the 14 Markdown files of the commit | Script, 2026-12-16, after the last change to the documents: 210 links checked, 0 problems. Every code fence is closed, every table row has as many cells as its table's header, and the English and Swedish README have the same shape: 14 second-level and 34 third-level headings, 13 tables with 145 rows and 30 code blocks each |
| English and Swedish README | The same 14 second-level and 34 third-level headings, 13 tables with 145 rows and 30 code blocks each. The code blocks are the same, except translated comments, the three mermaid diagrams and the help menu, which the English file shows in English and the Swedish file in Swedish (`--lang sv --help`). The English file has the headings of the teacher's list |
| Line references in the two walkthroughs | Script: 198 table rows in the Swedish walkthrough and 81 references in the English code walkthrough checked against the sources on 2026-12-16, after the fallback was added. All match |
| SHA-256 values in the documents | Every value is the hash of a file that exists: the two packages of version 0.2.0 with their programs (the normal package with the four files of the late build, and the evening packages before them), the four files of the folder `windows/` (those of the normal package), the two local packages of the original school project, `loader.exe` and the 296 bytes of the demo payload |
| The examples of the README | On 2026-12-16, after the fallback was added: example 4, both commands, was run again in a clean copy as written and printed what the README says (`dist/Kalkylator.exe`, 107 520 bytes); on 2026-12-15, late, after the calculator skin was added, it gave `dist/Kalkylator-endpoint.exe`, 107 008 bytes; in the evening, after `endpoint.txt` was added, it gave `dist/Egen.exe`, 73 216 bytes. `make_release.py` was run there too and gave the package with the four files. The help text in both README files is the actual output of `--help` and `--lang sv --help`. The two `wget` commands of the installation part were run as written, without an account, after the push of commit `029a995` on 2026-12-16: the ZIP under **Code → Download ZIP** gave `windows/` with `Kalkylator.exe`, `endpoint.txt`, `Readme.txt` and `SHA256SUMS`; `sha256sum -c SHA256SUMS` gave 2 times `OK`; every file was identical to the package on the release; and both packages on the release gave the SHA-256 values of section 0.5. The same was done after commit `043b75f` on 2026-12-15, with the calculator program without fallback. The same was done after commit `63894f3`, when the folder held the notepad. The error table's rows and the other examples ran earlier the same day on code that has not changed since. The command `endpoint_server.py --host` for another machine was not run. The PowerShell command names the same address as the `wget` command for Windows; it was not run on Windows |

### 0.12 Not verified

| Point | Why |
| --- | --- |
| The 79 automated tests on Windows | 69 of the 79 passed on the GitHub Windows runner on 2026-12-16, 70 on 2026-12-15 (section 0.9); ten were not run |
| The ten tests with the marker `payload` on Windows | Not run |
| The fallback: the demo payload of the file runs when no endpoint answers | **Never run anywhere.** It follows from the source code. Not measured either: when nothing listens on the address the connection is refused at once, so the fallback is expected at once; when the address points at a machine that does not answer, the fallback comes after the timeouts (5 s for the name, 5 for the connection, 10 for the request, 10 for the answer) |
| Defender on `Kalkylator.exe` | Not tested. The file holds the same payload bytes as the programs in which Defender reported `Trojan:Win64/Meterpreter.E`, so the same detection is expected |
| The endpoint program, started: that it asks the endpoint, gets the JSON and runs the bytes | **`Kalkylator.exe` has never been run** (`Kalkylator-endpoint.exe`, until 2026-12-15, was not run either). With the previous build the owner's tests on 2026-12-15 opened the window but no Calculator, the last one without the endpoint running; the cause of the first attempt is not established (section 0.10). The owner decided on 2026-12-15 that it does not run on GitHub's runner (section 0.13) |
| The look of the calculator on a real screen, and at other display scales than 96 DPI | Not seen. The interface test checks its geometry and its arithmetic on the runner only |
| Reading `endpoint.txt` on Windows | Not run. The check of the content is tested on Linux and on the runner, in plain C; the Windows calls around it are not |
| The endpoint program against an endpoint on another machine, with https and a certificate of its own | Not run. `endpoint_server.py --host <address>` for another machine was not run either; only `127.0.0.1` was tested |
| Colours in Windows Terminal, PowerShell and cmd | Not seen: needs Windows |
| The interface test: title, menus, shortcuts, status bar, icon, layout, end | Passed on the GitHub Windows runner for the three reference programs (section 0.9). Not seen on Windows 10 or 11 |
| DPI scaling at 125 or 150 percent | Not run |
| The look of the windows: theme, icon, sharpness | Not seen |
| Defender's reaction to the reference programs and to the programs of 0.2.0 | Not verified. The owner's test (section 0.10) says nothing about Defender. On the runner Defender was read only, with real-time protection off: that says nothing about a detection |
| The window of the demonstration programs on Windows after the start: typing, menus, shortcuts, status bar, and whether the window stays open | Not reported in the owner's test (section 0.10). The interface test covers the reference programs only |
| The patched demo payload at run time | It opened Calculator on Windows in the owner's test (section 0.10). That the window stays open afterwards, which is the purpose of the patch, was not reported |
| Behaviour-based detection, EDR, other antivirus engines | Not available in the lab |
| Building on macOS | Not run there. Building on Windows passed on the GitHub Windows runner (section 0.9) |
| The workflow for GitHub Actions | Has run: ten runs on 2026-12-15 and two on 2026-12-16, the last with every step green (section 0.9). The second workflow, `windows-endpoint.yml`, is prepared and has not run |
| Building through the builder's window | Not tested: the window was only looked at |
| The builder's window on Windows | Not run |

### 0.13 The endpoint program, 2026-12-15

`Kalkylator.exe` is since 2026-12-16 the only program in the normal package and in the folder `windows/`, next to `endpoint.txt`; until 2026-12-15 it was named `Kalkylator-endpoint.exe` (`Anteckningar-endpoint.exe` before the evening of that day). It asks the endpoint first and holds the demo payload as its fallback. Its window is the program's own calculator, which works on its own; Windows' own Calculator opens with and without an endpoint. At every start it reads the address from `endpoint.txt` next to itself; when the file is missing or invalid it uses the address from the build, `http://127.0.0.1:8000/payload`. It asks that address with Windows' own WinHTTP; when the endpoint answers, its payload runs, otherwise the demo payload of the file. The program says nothing about which of the two ran: the only sign of a fetched payload is the line in the endpoint's own window.

| Point | Result |
| --- | --- |
| The code | `endpoint_from_file()` in `src/decoy_loader.c` reads `endpoint.txt` in the program's own folder (`GetModuleFileNameW`, `CreateFileW`, `ReadFile`, `CloseHandle`) and `endpoint_address()` in `src/endpoint_decode.h` checks the content: one line with an `http://` or `https://` address of ASCII characters from `!` to `~`, at most 2047 characters; a UTF-8 byte order mark and spaces and line breaks around the address are allowed. Then `endpoint_payload()`: one GET, timeouts of 5, 5, 10 and 10 seconds, status 200, at most 16 MiB. `json_string_field()` and `base64_decode()` in `src/endpoint_decode.h`. Then the five memory steps through `run_payload()`: with the bytes of the endpoint when `endpoint_payload()` gives any, otherwise with the payload of the file (`payload_thread()`). The program reads one file and writes nothing: `WriteFile` is not imported |
| `endpoint.txt` | 30 bytes: `http://127.0.0.1:8000/payload` and one line break. `SHA256SUMS` lists it with the program. For another machine: `python endpoint_server.py --host <that machine's address>` and `http://<that address>:8000/payload` in the file; no new build. Not run: only `127.0.0.1` was tested |
| Trust | Whoever can write in the program's folder can point it at another endpoint; the answer is never checked. The program runs what the endpoint answers when something answers, otherwise the demo payload. The program says nothing when the fetch fails, so a wrong address looks like no endpoint |
| Built on Linux | Yes: 107 520 bytes on 2026-12-16, with the demo payload exactly once (107 008 bytes without payload on 2026-12-15; 73 728 bytes for the notepad program of the evening). No compiler warning with `-Wall -Wextra`, for the endpoint build of the three skins and for `tests/decode_probe.c` with the system compiler |
| Built on the GitHub Windows runner | Yes: `test_builds_a_program_that_fetches_the_payload_when_it_starts` passed in run 49767184399 (2026-12-16), in run 49644721745 and before it in run 49632413266. The test of the normal package, which built `Kalkylator-endpoint.exe` there, passed on 2026-12-15; since 2026-12-16 it has the marker `payload` and does not run there |
| The decoder and the file check | 20 and 14 tests on Linux and on the runner, with the machine's own C compiler in both places |
| The address check | 7 cases on Linux and on the runner |
| **Started on Windows** | **`Kalkylator.exe`: never run**, with an endpoint answering nor without one (`Kalkylator-endpoint.exe`, which had no fallback, was not run either). With the previous build, on 2026-12-15, the owner's two tests opened the window but no Calculator; the second time the reference endpoint was not running at all, so the cause of the first attempt is not established, because the program says nothing when the fetch fails. The owner decided on 2026-12-15 that the program does not run on GitHub's runner. The workflow `.github/workflows/windows-endpoint.yml` is prepared for it: it would start the program twice against the reference endpoint on the runner, with two harmless answers of one and two bytes. It has not run. The owner tests the program in the lab VM |
| Started on Linux | Not possible: it is a Windows program and the machine has no Wine |
| Defender on the endpoint program | Not tested. `Kalkylator.exe` holds the same payload bytes as the programs in which `Trojan:Win64/Meterpreter.E` was observed, so the same detection is expected. `Kalkylator-endpoint.exe` held no payload and was not tested either |
| With the payload: Calculator opens | Not run and not seen, neither with an endpoint answering nor without one. The calculator window of the program itself works without the payload: the reference program of the calculator passed 30 checks on the GitHub Windows runner (section 0.9) |
| An endpoint on another machine; https; a certificate of its own | Not run |
| What happens when the endpoint fails to answer | Written from the code: the demo payload of the file runs, so Calculator opens all the same; the fallback has never run anywhere. When nothing listens on the address the connection is refused at once, so the fallback is expected at once; when the address points at a machine that does not answer, the fallback comes after the timeouts (5, 5, 10 and 10 seconds). Not measured. The owner's last test of the previous build, without the endpoint running, showed the window and nothing else: that build had no fallback |

The sections from here on are the results of the original school project, measured on 2026-12-07 and 2026-12-08: three programs, with the option to build with a custom payload. They are kept unchanged as the record of that state.

## Environment

| Item | Value |
| --- | --- |
| Linux | Kali, kernel `7.1.5+kali-amd64`, x64 |
| Python | 3.14.8 |
| pytest | 9.1.1 |
| Tkinter | 8.6 |
| Pillow | 12.3.0, used once to draw the three default icons |
| Compiler | `x86_64-w64-mingw32-gcc` 16-win32 (GCC), thread model win32 |
| Resource compiler | GNU windres 2.47 |
| Project version | 0.2.0 (`python3 build_loader.py --version` prints `build_loader.py 0.2.0`) |
| Windows | No Windows machine was reachable during the review. The lab's virtual machine cannot start at the moment, because the host has too little memory for it. No Wine is installed, and installing it needs the owner's password. A workflow for GitHub Actions is prepared; it has not run |
| Date | 2026-12-07 and 2026-12-08 |

## 1. Automated tests on Linux

Command, run in the project folder: `python3 -m pytest -q`

Result: **23 passed, 3 skipped, 0 failed, 0 warnings** in 11.7 s on 2026-12-08 at 10:32, after the last change. The three skipped tests are the interface tests: they start Windows programs and run only on Windows.

`python3 -m pytest -q -m "not payload"` selects the tests that build nothing with a payload: **16 passed, 3 skipped, 7 deselected** in 5.4 s, the same morning. The marker `payload` sits on exactly the seven tests that build a program with the demo payload or a custom payload. It is registered in `tests/conftest.py`; the same selection passes with `--strict-markers`. `pytest.ini` makes a start without arguments look in the folder `tests` only. The GitHub workflow runs this selection.

| Test | What it verifies | Result |
| --- | --- | --- |
| `test_unknown_skin_is_rejected` | An unknown skin stops the build with the message `Okänt skal` | Passed |
| `test_bad_file_names_are_rejected` (3 cases) | A name without `.exe`, a reserved device name and a second dot are refused with the message `Filnamnet` | Passed |
| `test_missing_payload_file_is_reported` | A payload file that does not exist is reported, not traced | Passed |
| `test_empty_payload_is_rejected` | An empty payload file is refused | Passed |
| `test_reference_and_payload_cannot_be_combined` | `--reference` together with `--payload` is refused | Passed |
| `test_payload_header_keeps_every_byte` | All 256 byte values, three times, survive the conversion to a C array unchanged | Passed |
| `test_resource_describes_the_chosen_skin` | The version information names the skin and the file and carries version `0,2,0,0`; the resource script names the icon and the manifest | Passed |
| `test_manifest_names_the_program_and_turns_on_the_theme` | The manifest names the program and version `0.2.0.0`, and contains the common-controls dependency and the DPI setting | Passed |
| `test_builds_a_window_program_with_the_demo_payload` (3 cases) | The built file starts with `MZ`, has subsystem 2 (GUI), contains the skin's description, the manifest text and the pixel data of the skin's default icon | Passed |
| `test_builds_with_a_custom_payload` | 64 marked bytes of a payload file are found unchanged in the built program | Passed |
| `test_command_line_builds_and_reports_the_file` | The command line builds a file and prints its path | Passed |
| `test_command_line_reports_errors_without_traceback` | A bad file name gives exit code 2 and a message, without a traceback | Passed |
| `test_release_zip_holds_programs_and_matching_checksums` | The normal package holds the three programs and `Readme.txt`; every value in `SHA256SUMS` equals the hash of the file | Passed |
| `test_builds_with_an_icon` | The pixel data of an icon you give yourself is embedded in the built program | Passed |
| `test_builds_a_reference_program_without_payload` (3 cases) | The reference program is a window program without the demo payload's bytes, without the command text, without `VirtualAlloc`, `VirtualFree` and `CreateThread`, and marked `Reference build: no payload` | Passed |
| `test_builds_the_interface_probe` | The interface test builds as a console program | Passed |
| `test_reference_zip_holds_programs_probe_and_matching_checksums` | The reference package holds the three reference programs and `ui_probe.exe`; every value in `SHA256SUMS` matches; the programs contain no payload | Passed |
| Selection with `-m "not payload"` | The marker `payload` is on the seven tests that build with a payload; the other 19 are selected | 16 passed, 3 skipped, 7 deselected |
| `test_reference_program_interface` (3 cases) | The interface test passes for each reference program | **Skipped**: Windows programs |

## 2. Windows

**Nothing of that state has been run on Windows.** Not the 26 automated tests, not the interface test, not a reference program, not a demonstration program.

The lab's Windows machine does not answer (no reply to a ping, port 22 closed), and nothing else here can run Windows programs. The commands for a Windows run, step by step, are in [test-matrix.md](test-matrix.md#windows-checklist). Expected there, when it is run: `26 passed` for the automated tests, and `SUMMARY passed=23 failed=0 skipped=0` twice and `SUMMARY passed=21 failed=0 skipped=0` once for the interface test. These are expectations, not results.

**A workflow for GitHub Actions is prepared and has never run**: [`.github/workflows/windows-reference.yml`](../.github/workflows/windows-reference.yml). On a Windows runner at GitHub it would run the 19 tests that build nothing with a payload, build the reference package and compare its checksums, and run the interface test against the three reference programs. What it cannot check, and what was verified about it before its first run, is in [test-matrix.md](test-matrix.md#github-actions-workflow). The file is on GitHub only after it is committed and pushed, and the workflow starts only by hand. Both need the owner's approval.

## 3. Build from a clean unpacked copy

Purpose: show that the project works from the files alone, as a download from GitHub will hold them after a commit. Method: copy every file that version control holds (`git ls-files -co --exclude-standard`) into an empty folder outside the project, and work only there. On 2026-12-08 at 10:36 the copy held 71 files, 33 of them outside the folder `education/`.

| Step | Result |
| --- | --- |
| `python3 -m pytest -q` | 23 passed, 3 skipped in 13.9 s |
| `python3 -m pytest -q -m "not payload" --strict-markers` | 16 passed, 3 skipped, 7 deselected in 6.8 s |
| `python3 make_release.py` | `Klar: dist/northdetect-loader-0.2.0-win64.zip` |
| `python3 make_release.py --reference` | `Klar: dist/northdetect-loader-0.2.0-reference-win64.zip` |
| Unpack the reference ZIP, then `sha256sum -c SHA256SUMS` | 4 times `OK` |
| Unpack the normal ZIP, then `sha256sum -c SHA256SUMS` | 3 times `OK` |
| `python3 build_loader.py --version` | `build_loader.py 0.2.0` |
| `python3 build_loader.py --skin sheet --reference --out <path>` | `Klar: <path>` |

Date: 2026-12-08.

## 4. Release packages

Local builds on 2026-12-07. Not published. The reference package was built again at 16:52, after the last change to `tests/ui_probe.c`; the normal package is the earlier build, because its source did not change.

### Normal package

`northdetect-loader-0.2.0-win64.zip`: 89 731 bytes, SHA-256 `f2b3741f2fba7e443fbd39d76aaa290513e58d53369202e9bf0b52cc91c25a04`.

| File | Size (bytes) | SHA-256 |
| --- | --- | --- |
| `Anteckningar.exe` | 69 120 | `ac97582b641b4d4006b8668060aa3cfed49ad4b189c498f3f7c7a6ed9288cf30` |
| `Textredigerare.exe` | 71 168 | `9ab246e83807cc6c0402e37995e406c8cb6f0566f1f3cf6ad1fd73c76caae2ce` |
| `Kalkylark.exe` | 72 192 | `e2a2b4d513fce807fd61e017c788a8448792786d9e94e9e10634d42a63bc51e4` |
| `Readme.txt` | 802 | Text file, not a program, so it is not in `SHA256SUMS` |
| `SHA256SUMS` | 248 | Holds the three values above |

### Reference package

`northdetect-loader-0.2.0-reference-win64.zip`: 116 062 bytes, SHA-256 `5cbd62044322c88e73950cc18c7500981d1a9c0d90f39e7511c7b9e25b4cb1b2`.

| File | Size (bytes) | SHA-256 |
| --- | --- | --- |
| `Anteckningar-reference.exe` | 68 096 | `1dcac898f124781908cb7f1767b7aea0cc412b8a25cfb92f0abbe92d3077cabe` |
| `Textredigerare-reference.exe` | 70 144 | `f07c7376dd1bfd1427abf439218216789eff5da0c44d8889f6313e1b2ec646c1` |
| `Kalkylark-reference.exe` | 71 168 | `1a0cd694617ba21e76faaf88cf6daab9af89033eea908994f9c0c45e0f7a51b6` |
| `ui_probe.exe` | 56 320 | `da18234f6abdfb68a5d5dd39c86ecda338aa10b321d6a939127e21b919eeb971` |
| `Readme.txt` | 955 | Text file, not a program, so it is not in `SHA256SUMS` |
| `SHA256SUMS` | 357 | Holds the four values above |

Every value was recomputed from the files in the ZIPs and compared with `SHA256SUMS`, the last time at 16:57 after the rebuild: all seven match.

The values belong to these two builds. Every new build gives new values, because the PE header stores the build time. A published package must therefore be shipped with the `SHA256SUMS` made in the same build, which `make_release.py` does.

## 5. Payload compared with version 0.1.0

| Check | Method | Result |
| --- | --- | --- |
| `payload_thread` in `src/decoy_loader.c` | The text of the function in the working tree compared with the text in commit `037a572` | Identical |
| `src/payload_demo.h` | `git status` | Not changed |
| `loader.c`, `payload.h` | `git status` | Not changed |

The five memory steps and the demo payload are therefore the same in 0.1.0 and 0.2.0. The line that starts the payload thread in `WinMain` is also unchanged; a reference build skips it through `#ifdef`.

## 6. Static facts of the built programs

Commands: `x86_64-w64-mingw32-objdump -h` and `-p` on the built programs; a search for the first 16 payload bytes; a C static assertion compiled with `x86_64-w64-mingw32-gcc`; a recomputation of the payload's hash values in Python.

| Check | Result |
| --- | --- |
| Format | PE32+ (magic `0x20b`), image base `0x140000000`, subsystem 2 (Windows GUI) |
| Digital signature | None. The security directory is empty |
| Resources | 7 icon images, 1 icon group, 1 version information, 1 application manifest |
| Manifest text | Names the program and version `0.2.0.0`; depends on `Microsoft.Windows.Common-Controls` 6.0.0.0; `dpiAware` is `true`; declares no execution level |
| Data directories present | import, resource, exception, relocation, thread-local storage, import address table |
| Sections of `Anteckningar.exe` | `.text` 0x2850 at 0x400, `.data` 0x230 at 0x2e00, `.rdata` 0xd98 at 0x3200, `.pdata` 0x27c at 0x4000, `.xdata` 0x1ec at 0x4400, `.bss` 0x1c0 (not in the file), `.idata` 0xbbc at 0x4600, `.tls` 0x10 at 0x5200, `.rsrc` 0xb608 at 0x5400, `.reloc` 0x70 at 0x10c00 |
| Imported functions | `Anteckningar.exe`: `KERNEL32.dll` 18, `USER32.dll` 28, `msvcrt.dll` 27, `GDI32.dll` 3, `COMCTL32.dll` 1. `Textredigerare.exe` adds `CreateFontW` and `SetFocus`. `Kalkylark.exe` adds 11 functions for the clipboard and text |
| What is not imported | No network library, no file or registry function, no function for writing into another process |
| Payload position | `Anteckningar.exe` 0x2e20 (`11808`); `Textredigerare.exe` and `Kalkylark.exe` 0x3220 (`12832`). The command text lies 267 bytes later in each |
| Reference programs | No payload bytes and no command text. `KERNEL32.dll` 14 functions (`Kalkylark-reference.exe` 17): without `VirtualAlloc`, `VirtualFree`, `CreateThread` and `CloseHandle`. The C runtime's `VirtualProtect` and `VirtualQuery` remain in every build |
| Interface test | Console program, 56 320 bytes in the current build, no payload bytes |
| `sizeof(payload)` | 297 (296 bytes plus the closing zero), confirmed by a static assertion; `sizeof(buf)` in `loader.c` is 297 too |
| Payload length and hash | 296 bytes, SHA-256 `8aa47dcf594680ceb9f7e68d8468065109f4b75388d884949a1568675a9b72b2` |
| `payload.h` against `payload_demo.h` | Same 296 bytes, except offsets 229 to 232 |
| Hash values in the payload | `0x876F8B31` is `kernel32.dll!WinExec`, `0x9DBD95A6` is `kernel32.dll!GetVersion`, `0x0A2A1DE0` is `kernel32.dll!ExitThread`, `0x6F721347` is `ntdll.dll!RtlExitUserThread`. Found by computing the hash for these names |
| Compiler warnings with `-Wall -Wextra` | None: every skin normal and reference, and the interface test |
| Builder's window, started on a virtual display (Xvfb) | Opens with the title `NorthDetect Loader 0.2.0`, 510 × 229 pixels. The fields `Programtyp (skalet)`, `Filnamn`, `Last` and `Ikon (valfritt)`, the button `Bygg…` and the status line `Endast för isolerad labbmiljö.` are present |

## 7. Documentation (original school project)

| Check | Result |
| --- | --- |
| Relative links, heading anchors, tables and code fences in the 15 Markdown files of the project: the two README files, `CHANGELOG.md`, `SECURITY.md`, the ten documents in `docs/` (eight in English, the master plan and the final report in Swedish) and the instruction in `handover/` | Script, 2026-12-08, after the last change: 209 relative links checked, 0 problems |
| English and Swedish README | Same 24 second-level headings, 9 tables and 11 code blocks each; read side by side |

## 8. NorthDetect Toolkit, in an isolated copy

The Toolkit's own rules do not allow another session to change its main project, and a maintainer session is active there. Every check was therefore made in a copy: the files of a commit, exported with `git archive` into a folder outside the Toolkit. The catalogue entry from `handover/northdetect-external-tools.json` was added to the copy's `catalogue.json`, and the Toolkit's own interpreter was used against the copy. The Toolkit's working folder itself was not changed by this project. The first commit was `432df0d`, then `b2001e5` on 2026-12-07 at 17:20, and on 2026-12-08 `62abeb8`, again the newest commit. Between the last two, the Toolkit's validator and catalogue changed (a `workflow` list for the four web programs); the five test files did not.

| Check | Result |
| --- | --- |
| Catalogue validator (`external_catalog.load`) with the entry | No errors. The entry is published and shows `Verified 2026-12-08`. Its phase is `Manual testing`, and its four lines of `workflow` appear as bullets on the page |
| Page **External Tools**, drawn offscreen (commit `432df0d`) | Five cards. The loader is alone in the category `Malware Analysis & Research`, and Web Application Security has four. Search for `loader` finds it. The platform filters list it under Windows and Linux, not under macOS or Cross-platform |
| Information page (commit `432df0d`, offscreen) | Shows "Training and learning", "Manual testing" and "None listed" twice under **Alternatives & Related Tools**, with three buttons: Hash Generator, Hex Viewer, Entropy Analysis |
| Information page on a virtual display (commit `0f03f24`, earlier on 2026-12-07) | All six tabs render; checked in screenshots. The entry had no phase then, and the page showed `Unknown` |
| The five test files without the entry (164 tests) | 164 passed in 74.6 s on `432df0d`, and 164 passed in 57.6 s on `b2001e5` |
| The same tests with the entry, tests unchanged | 154 passed, 3 failed, 7 errors: in 59.2 s on `432df0d` and in 58.1 s on `b2001e5` |
| The same tests with the entry, and only the fixed date in one test file moved to 2026-12-07 (an experiment in the copy; the change is neither kept nor proposed) | 157 passed, 7 failed in 97.2 s |
| The first two measurements again on `62abeb8`, 2026-12-08 | Without the entry 164 passed in 43.4 s; with it, tests unchanged, 154 passed, 3 failed, 7 errors in 46.3 s: the same ten tests |
| The patch `handover/northdetect-loader.catalogue.patch`, made anew against `62abeb8` | 104 lines: one insertion at the end of the `tools` list, no line removed, so no line of the maintainer's work is touched. Applies to a pristine copy of `62abeb8` |
| The patch for the tests, `handover/northdetect-loader.toolkit-tests.patch`, which changes three test files (21 lines added, 9 replaced) | In the isolated copy of `62abeb8`, with the entry and these changes, the five test files give **164 passed** in 62.3 s. Both patches applied to a pristine copy: 164 passed in 54.1 s, and the catalogue file and the three test files equal the checked copy |
| Both patches against the Toolkit's working folder, 2026-12-08 | `git apply --check` passes for both. The maintainer session has 19 files changed there and not committed; neither patch touches any of them |
| Nine wrong states, each made by hand in the copy: the entry set to unverified, a complement invented, the verification date changed, the source moved to another host, macOS added as a platform, the licence kind changed, a phase outside the vocabulary, no phase at all, and another entry removed from the catalogue | **Every one still fails its test.** No assertion was removed and no rule weakened |

The ten tests that do not pass belong to the Toolkit. They were written for a catalogue with four entries, verified on 2026-12-06.

| Test | Why it does not pass |
| --- | --- |
| `tests/test_external_catalog.py::test_the_shipped_catalogue_is_valid_and_publishes_nothing_unverified` | Compares the published entries with the list of the four |
| `tests/test_ext002b.py::test_the_catalogue_filters_for_platform_cost_licence_and_level` | Expects every entry to be cross-platform and to run on macOS, and proprietary to mean Burp Suite only |
| `tests/test_external_web_security.py::test_the_real_catalogue_opens_the_library_with_cards_search_and_details` | Compares the shown cards with the list of the four |
| Seven tests in `tests/test_external_web_security.py` that share one setup | The setup demands a catalogue without errors and uses the fixed date 2026-12-06. The entry's verification date, 2026-12-08, is later, so the validator refuses it there |

When only the date is corrected in the copy, three of the seven pass as they are: `test_every_claim_is_covered_by_a_source_naming_it`, `test_unknown_things_are_not_filled_in` and `test_details_keep_maker_facts_apart_from_the_own_assessment`. The other four fail on a fixed list of the four: `test_the_four_programs_are_valid_verified_and_complete` (the entries are exactly the four, each verified on the fixed date), `test_every_source_is_an_official_https_page_without_a_query` (no official host is listed for the loader), `test_the_advisor_metadata_points_only_at_existing_things` (every entry must have a complementing program; the loader has none) and `test_search_and_details_use_the_advisor_metadata` (one category is expected to hold every entry).

No test of the Toolkit was changed, and no rule of its validator. What the maintainer has to change, test by test, and what must stay as it is, is written in `handover/toolkit-maintainer-instruction.md`; the changes to the three test files are ready as a second patch. The entry is not activated.

## 9. Not verified

| Point | Why |
| --- | --- |
| The 26 automated tests on Windows | Not run: no Windows machine |
| The workflow for GitHub Actions | Prepared, never run. It is not on GitHub until it is committed and pushed, and the owner approves the first run |
| The interface test: title, menus, shortcuts, status bar, icon, layout, end | Not run: it needs Windows |
| DPI scaling at 125 or 150 percent | Not run |
| The look of the windows: theme, icon, sharpness | Not seen |
| Defender's reaction to the reference programs | Not run |
| Running `Anteckningar.exe`, `Textredigerare.exe` and `Kalkylark.exe` of the original school project on Windows | Never run |
| Running the three programs of version 0.1.0 on Windows | Never run either. Only the step-1 console loader was run on Windows, on 2026-12-06, and it opened Calculator |
| Defender's detection name for the three programs | Never scanned. The same name is expected, because the payload is the same |
| The patched demo payload at run time | Verified by computing hashes only |
| Behaviour-based detection, EDR, other antivirus engines | Not available in the lab |
| Building on Windows and macOS | Not run there |
| Other versions of Python, GCC or windres | Only the versions in the environment table were used |
| The address `https://github.com/jennie-cyber/northdetect-loader` | The repository is not renamed yet |
| The Toolkit's tests in its working folder | The entry is not applied there |
