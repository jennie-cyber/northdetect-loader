# Test results

Every result below comes from the command named next to it, run on the day that is stated. "Not run" means that nobody ran it. Nothing here is an estimate, and nothing is marked as passed unless it was run. Section 0 holds the results of the distribution version (2026-12-15). The sections after it hold the results of the original school project as it stood on 2026-12-07 and 2026-12-08, unchanged, as the record of that state: it had three programs and the option to build with a custom payload, and it was never published.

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

Version 0.2.0 is the distribution version: the builder takes the demo payload or a payload file of one's own, and the text editor is gone. The argument `--endpoint` was added on 2026-12-15 in the same version number: the built program holds no payload and fetches it from a REST endpoint when it starts. Since the evening of 2026-12-15 the package holds only that program, `Anteckningar-endpoint.exe`, with `endpoint.txt`: the program reads the address from the file next to itself at every start, and falls back to the address from the build when the file is missing or invalid. The two demonstration programs are no longer distributed; the builder still makes them. What changed is in `CHANGELOG.md`. What has run on Windows is in section 0.9: 67 of the 74 tests, the reference programs and the interface test, on a GitHub Windows runner. Section 0.10 holds the owner's manual tests: both demonstration programs were started on a Windows machine and opened Calculator; the endpoint program of the previous build opened the window but no Calculator. Section 0.13 is about the endpoint program: the current build has not been run.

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
| `--endpoint` | `python3 build_loader.py --skin notes --endpoint http://127.0.0.1:8765/payload --out Egen.exe`, 2026-12-15: after the banner `[INFO ] Fallback endpoint, used by the program when endpoint.txt next to it is missing or invalid: http://127.0.0.1:8765/payload`, then `[INFO ] Building` and `[ OK  ] Built`, 73 216 bytes, exit code 0. The built file holds no payload; the address and the file name `endpoint.txt` are in it as UTF-16 strings; `WINHTTP.dll` and the file functions are imported |
| Tests | 74 tests. The tests of the endpoint use the reference endpoint on the loopback address with plain HTTP; the decoder and the check of `endpoint.txt` are compiled with the machine's own C compiler |
| Windows | The tests that need Windows ran on a GitHub runner: `windows-2025`, Microsoft Windows Server 2025, image 20261207.648, Python 3.14.10, `gcc.exe` 15.2.0 (MinGW-Builds), GNU windres 2.46.0.20260210; the step "Install pytest" installs `pytest==9.1.1`. The owner's manual test of the two demonstration programs (section 0.10) ran on a Windows machine whose version was not reported |

### 0.2 Automated tests on Linux

Command, run in the project folder: `python3 -m pytest -q`

Result, 2026-12-15 in a clean copy of 41 files: **72 passed, 2 skipped, 0 failed, 0 warnings** in 8.25 s. Earlier the same day: 58 passed, 2 skipped in 9.42 s. The two skipped tests are the interface tests: they start Windows programs and run only on Windows. They passed on the GitHub Windows runner (section 0.9).

`python3 -m pytest -q -m "not payload" --strict-markers` selects the tests that build nothing with a payload: **65 passed, 2 skipped, 7 deselected** in 4.90 s (earlier the same day: 50 passed, 2 skipped, 8 deselected in 4.33 s). The marker `payload` sits on exactly the seven tests that build a program with a payload; the test of the normal package lost the marker because the package holds no payload. It is registered in `tests/conftest.py`; the same selection passes with `--strict-markers`. `pytest.ini` makes a start without arguments look in the folder `tests` only. The GitHub workflow runs this selection.

| Test | What it verifies | Result |
| --- | --- | --- |
| `test_unknown_skin_is_rejected` | An unknown skin stops the build with the message `Okänt skal` | Passed |
| `test_bad_file_names_are_rejected` (3 cases) | A name without `.exe`, a reserved device name and a second dot are refused with `Filnamnet` | Passed |
| `test_missing_payload_file_is_reported` | A payload file that does not exist is reported with `Lastfilen finns inte` | Passed |
| `test_empty_payload_is_rejected` | An empty payload file is refused with `Lastfilen är tom` | Passed |
| `test_payload_header_keeps_every_byte` | All 256 byte values, three times, survive the conversion to a C array unchanged | Passed |
| `test_resource_describes_the_chosen_skin` | The version information names the skin and the file and carries version `0,2,0,0` | Passed |
| `test_manifest_names_the_program_and_turns_on_the_theme` | The manifest names the program and version `0.2.0.0` | Passed |
| `test_builds_a_window_program_with_the_demo_payload` (2 cases) | The built file is a window program with the demo payload, the skin's description, the manifest and the default icon | Passed |
| `test_builds_with_a_custom_payload` | 64 marked bytes of a payload file are in the built program unchanged | Passed |
| `test_program_holds_exactly_the_demo_payload` (2 cases) | A program built without `--payload` holds the 296 bytes of `src/payload_demo.h` plus the closing zero exactly once | Passed |
| `test_command_line_builds_and_reports_the_file` | The command line builds a file and prints `[ OK  ] Built <path>` and the file with its size and SHA-256 | Passed |
| `test_command_line_reports_errors_without_traceback` | A bad file name gives exit code 2 and `[FAIL ] Filnamnet` (Swedish `[FEL  ] Filnamnet`), without a traceback | Passed |
| `test_release_zip_holds_program_endpoint_file_and_matching_checksums` | The normal package holds `Anteckningar-endpoint.exe`, `endpoint.txt` and `Readme.txt`; every value in `SHA256SUMS` is right; the endpoint program holds no payload and the address as UTF-16LE; `endpoint.txt` holds the address. No marker `payload` | Passed, on Linux and on the GitHub runner |
| `test_builds_with_an_icon` | The pixel data of an icon you give yourself is in the program | Passed |
| `test_builds_a_reference_program_without_payload` (2 cases) | The reference program has no shellcode, no `VirtualAlloc`, `VirtualFree` or `CreateThread`, and is marked `Reference build: no payload` | Passed |
| `test_builds_the_interface_probe` | `ui_probe.exe` builds as a console program | Passed |
| `test_reference_and_payload_cannot_be_combined` | `--reference` together with a payload is refused | Passed |
| `test_reference_zip_holds_programs_probe_and_matching_checksums` | The reference package is right and contains no payload | Passed |
| `test_reference_program_interface` (2 cases) | The interface test passes for each reference program | **Skipped**: Windows programs |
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
| `test_builds_a_program_that_fetches_the_payload_when_it_starts` | A program built with `--endpoint` is a window program that holds the address and the file name `endpoint.txt` as UTF-16, imports `WINHTTP.dll`, `WinHttpOpen` and the four file functions `GetModuleFileNameW`, `CreateFileW`, `ReadFile` and `CloseHandle`, holds no payload byte, no `calc.exe` and no `WriteFile`, and keeps the five memory steps; the `[INFO ]` line names the fallback address | Passed, on Linux and on the GitHub runner |

The test `test_custom_payload_is_refused` of the morning is removed because it checked the opposite. The thirteen tests of the fetch at build time went with the fetch; the endpoint program, its decoder and `endpoint.txt` have 45 tests in their place. Expected on a Windows machine, not run: `74 passed`. On the GitHub Windows runner `67 passed, 7 deselected` was measured (section 0.9).

### 0.3 Build from a clean unpacked copy

Purpose: show that the project works from the files alone, as a download from GitHub will hold them after a commit. Method: copy every file that the commit will hold (41 files in the evening of 2026-12-15; 36 files earlier that day, the folder `windows/` left out because it is made by this step) into an empty folder outside the project, and work only there.

| Step | Result |
| --- | --- |
| `python3 -m pytest -q` | 72 passed, 2 skipped in 8.25 s (evening). Earlier that day: 58 passed, 2 skipped in 9.43 s, measured on the committed source with the endpoint program |
| `python3 -m pytest -q -m "not payload" --strict-markers` | 65 passed, 2 skipped, 7 deselected in 4.90 s. Earlier that day: 50 passed, 2 skipped, 8 deselected in 4.25 s |
| README example 4: `python3 endpoint_server.py --port 8765 &`, then `python3 build_loader.py --skin notes --endpoint http://127.0.0.1:8765/payload --out dist/Egen.exe` | Run again in the evening of 2026-12-15, after `endpoint.txt` was added: the endpoint prints `[ OK  ] Endpoint http://127.0.0.1:8765/payload serves 296 bytes. Ctrl+C stops it.` The builder printed `[INFO ] Fallback endpoint, used by the program when endpoint.txt next to it is missing or invalid: http://127.0.0.1:8765/payload`, then `[INFO ] Building dist/Egen.exe` and `[ OK  ] Built dist/Egen.exe`, 73 216 bytes, exit code 0. The endpoint logs nothing at the build: the program asks when it starts, on Windows |
| `python3 make_release.py` | The banner, one `[INFO ]` line (three earlier that day), then `[ OK  ] Built dist/northdetect-loader-0.2.0-win64.zip` with size and SHA-256 |
| `python3 make_release.py --reference` | The banner, two `[INFO ]` lines, then `[ OK  ] Built dist/northdetect-loader-0.2.0-reference-win64.zip` with size and SHA-256 |
| Unpack the normal ZIP, then `sha256sum -c SHA256SUMS` | 2 times `OK` (evening; 3 times earlier that day) |
| Unpack the reference ZIP, then `sha256sum -c SHA256SUMS` | 3 times `OK` |
| `python3 build_loader.py --version` | `build_loader.py 0.2.0` |
| The four programs built without `--endpoint` and the published programs of the previous commit | Every section the same (`.text`, `.data`, `.rdata`, `.pdata`, `.xdata`, `.idata`, `.tls`, `.rsrc`, `.reloc`), for `Anteckningar.exe`, `Kalkylark.exe`, `Anteckningar-reference.exe` and `Kalkylark-reference.exe`; `ui_probe.exe` too, except its `.rsrc`, which it does not have. Measured earlier that day |
| The files of `windows/` after the copy | The four files of the normal package, byte for byte: 2 times `OK` (evening). Earlier that day, with five files: 3 times `OK` |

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

Built again on 2026-12-15 in the evening, after the two demonstration programs were removed from the package and `endpoint.txt` was added, and published the same day in the place of the earlier assets of release `v0.2.0`.

`northdetect-loader-0.2.0-win64.zip`: 31 959 bytes, SHA-256 `4af77b3b1f03132180dae83276a7c6a776e302d130764be7616e9473890af274`. Downloaded again without an account after the publication: the same value.

| File | Size (bytes) | SHA-256 |
| --- | --- | --- |
| `Anteckningar-endpoint.exe` | 73 728 | `4772a1990ee78dcfc3e97728d02e36320cbca89d03b96a80da48815a77db93ae` |
| `endpoint.txt` | 30 | `0117b46ade1a1f83e3e9fea7e03333d8c1fd7bce0a15a497ae7291a011a13cca`. Holds `http://127.0.0.1:8000/payload` and one line break |
| `Readme.txt` | 2 146 | `dac78f3dbfa7cd9cff29cd6c2b7e8c6397f287fa1066c28d1ba6b44eff45e7b4`. Text file, not a program, so it is not in `SHA256SUMS` |
| `SHA256SUMS` | 171 | `0c679c082cccf9d7844bee14525692b6c37e3c82ed31de7c10583f2fcc443120`. Holds the values of the program and of `endpoint.txt` |

Earlier that day the package held three programs: `northdetect-loader-0.2.0-win64.zip` was 90 007 bytes with SHA-256 `43d9276a02b98a4e51419c8fa1e165694bcd6260fca17b30139f88f2e1c796d7`, `Anteckningar.exe` 69 120 bytes, `Kalkylark.exe` 72 192 bytes and `Anteckningar-endpoint.exe` 72 192 bytes.

#### Reference package

`northdetect-loader-0.2.0-reference-win64.zip`: 86 531 bytes, SHA-256 `5e3721b45109cc1bbf4f2827ab46375994921a3e7b74e76cd335f413500a60fd`.

| File | Size (bytes) | SHA-256 |
| --- | --- | --- |
| `Anteckningar-reference.exe` | 68 096 | `b73bb9023cee360f86ce260273ca5aebd9f4c56daa42dc8291316cffdcb0fe20` |
| `Kalkylark-reference.exe` | 71 168 | `965f6af56ff0b230d6f01edd59d0e6984c586e2ae69991dc033c385af108d45e` |
| `ui_probe.exe` | 56 320 | `0417b11b7b06b090d45e09f025e4e2ad615c2f511cff32b77cd0b213a7f1499b` |
| `Readme.txt` | 831 | Text file, not a program, so it is not in `SHA256SUMS` |
| `SHA256SUMS` | 262 | Holds the three values above |

In the evening every value was recomputed from the files in the ZIPs and compared with `SHA256SUMS`: 2 times `OK` for the normal package and 3 times `OK` for the reference package. Every build gives a new hash: two builds of the same source gave two different SHA-256 values while `.text`, `.rdata` and `.data` were identical (the PE time stamp and the checksum differ). The reference package is unchanged on the release.

#### The folder `windows` in the repository

On 2026-12-15, on the owner's request, the files of the normal package were committed to the repository as `windows/`, so that the ZIP under **Code → Download ZIP** on the page of the repository holds the program without any other step. Since the evening the folder holds the four files of the normal package: `Anteckningar-endpoint.exe`, `endpoint.txt`, `Readme.txt` and `SHA256SUMS`. Checked the same day after the push of commit `0d0598b`, without an account, when the folder still held five files: that ZIP was downloaded (GitHub makes it anew at every download, so its size and its SHA-256 change with every commit), unpacked, and `sha256sum -c SHA256SUMS` in `windows/` gave 3 times `OK`. Those five files had the sizes and the SHA-256 values of the package of that time; the four files of the folder since the evening have the sizes and the SHA-256 values in the table above. The two packages on the release page were downloaded the same way, without an account, and their SHA-256 values are the two above.

### 0.6 Static facts of the built programs

Commands: `x86_64-w64-mingw32-objdump -h` and `-p` on the built programs; a search for the first 16 payload bytes and for the command text; a C static assertion compiled with `x86_64-w64-mingw32-gcc`.

| Check | Result |
| --- | --- |
| Format | PE32+ (magic `0x20b`), image base `0x140000000`, subsystem 2 (Windows GUI) |
| Digital signature | None. The certificate table of every program is empty |
| Sections of `Anteckningar.exe` | `.text` 0x2850 at 0x400, `.data` 0x230 at 0x2e00, `.rdata` 0xd98 at 0x3200, `.pdata` 0x27c at 0x4000, `.xdata` 0x1ec at 0x4400, `.bss` 0x1c0 (not in the file), `.idata` 0xbbc at 0x4600, `.tls` 0x10 at 0x5200, `.rsrc` 0xb608 at 0x5400, `.reloc` 0x70 at 0x10c00 |
| Sections of `Kalkylark.exe` | `.text` 0x2cd0 at 0x400, `.data` 0x230 at 0x3200, `.rdata` 0xf38 at 0x3600, `.pdata` 0x288 at 0x4600, `.xdata` 0x210 at 0x4a00, `.bss` 0x1c0 (not in the file), `.idata` 0xd14 at 0x4e00, `.tls` 0x10 at 0x5c00, `.rsrc` 0xb880 at 0x5e00, `.reloc` 0xa4 at 0x11800 |
| Sections of `Anteckningar-endpoint.exe` (evening) | `.text` 0x34f0, `.data` 0xe0, `.rdata` 0xe38, `.pdata` 0x294, `.xdata` 0x224, `.bss` 0x1c0 (not in the file), `.idata` 0xeb4, `.tls` 0x10, `.rsrc` 0xb630, `.reloc` 0x70 |
| Imported functions | `Anteckningar.exe`: `KERNEL32.dll` 18, `USER32.dll` 28, `msvcrt.dll` 27, `GDI32.dll` 3, `COMCTL32.dll` 1. `Kalkylark.exe` adds 11 functions for the clipboard and text. `Anteckningar-endpoint.exe`: as `Anteckningar.exe`, with `msvcrt.dll` 29 and `WINHTTP.dll` 11: `WinHttpCloseHandle`, `WinHttpConnect`, `WinHttpCrackUrl`, `WinHttpOpen`, `WinHttpOpenRequest`, `WinHttpQueryDataAvailable`, `WinHttpQueryHeaders`, `WinHttpReadData`, `WinHttpReceiveResponse`, `WinHttpSendRequest`, `WinHttpSetTimeouts`. Since the evening it also imports the four file functions `GetModuleFileNameW`, `CreateFileW`, `ReadFile` and `CloseHandle` from `KERNEL32.dll`; `WriteFile` is not in the import table |
| What is not imported | In the four programs without `--endpoint`: no network library, no file or registry function, no function for writing into another process. The endpoint program imports `WINHTTP.dll` with the eleven functions above and no other network library; it reads one file and imports no function that writes one. No program imports a registry function, or a function for writing into another process. All six programs were compared with a list of such libraries and functions |
| Payload position | `Anteckningar.exe` 0x2e20 (`11808`), `Kalkylark.exe` 0x3220 (`12832`). The command text lies 267 bytes later in each. `Anteckningar-endpoint.exe` has no payload byte and no `calc.exe`; its address lies at file offset 15400 and the file name `endpoint.txt` at 15460, both as UTF-16 strings (evening), and the User-Agent `NorthDetect Loader/0.2.0` is in the file too |
| Reference programs | No payload bytes and no command text. `KERNEL32.dll` 14 functions (`Kalkylark-reference.exe` 17): without `VirtualAlloc`, `VirtualFree`, `CreateThread` and `CloseHandle`. The C runtime's `VirtualProtect` and `VirtualQuery` remain in every build |
| Interface test | Console program, 56 320 bytes, no payload bytes |
| `sizeof(payload)` | 297 (296 bytes plus the closing zero), confirmed by a static assertion |
| Payload length and hash | 296 bytes. The hash is the value in section 6 below, measured on 2026-12-07: the payload did not change |
| Compiler warnings with `-Wall -Wextra` | None: every skin normal and reference, the interface test, the endpoint build of both skins, and `tests/decode_probe.c` with the system compiler |

### 0.7 Builder's window, on a virtual display (Xvfb)

Started with `python3 build_loader.py` without arguments. Title `NorthDetect Loader 0.2.0`, 510 × 229 pixels. A screenshot shows the fields `Programtyp (skalet)` with the two choices, `Filnamn`, `Last` that shows `Demolast (öppnar Kalkylatorn)` or the name of a chosen file, with the button `Välj .bin-fil…`, `Ikon (valfritt)` with the button `Välj .ico-fil…`, the button `Bygg…` and the status line `Endast för isolerad labbmiljö.` Nothing was clicked: building through the window was not tested.

### 0.8 Command line

| Command | Output | Exit code |
| --- | --- | --- |
| `python3 build_loader.py --version` | `build_loader.py 0.2.0` | 0 |
| `python3 build_loader.py --help` | No banner. The help menu in English: the usage line, the banner, two sentences about the tool, `options:` and `examples:`. The text stands in the README | 0 |
| `python3 build_loader.py --lang sv --help` | The same help menu in Swedish: Swedish tagline, sentences, argument texts and `exempel:`; the usage line, `options:` and the texts of `-h, --help` and `--version` are English | 0 |
| `python3 build_loader.py --skin installer --out x.exe` | The banner on standard output; then on standard error the usage lines and `build_loader.py: error: argument --skin: invalid choice: 'installer' (choose from 'notes', 'sheet')` | 2 |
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

The workflow "Windows reference tests" (`.github/workflows/windows-reference.yml`) was started by hand on 2026-12-15, eight times in all. The run that counts is [49632413266](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49632413266), on commit `954076ab8b`, in the evening, after the package was reduced to the endpoint program and `endpoint.txt`. **Conclusion: success. Every step green.** The run before it, [49618635680](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49618635680), on commit `ec622574fe`, 18:44 to 18:45 UTC, after the endpoint program was added, had every step green too. The earlier runs [49606290481](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49606290481), on commit `079b4a6b1e`, 17:45 to 17:46 UTC, when the fetch was still in the builder, and [49561934880](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49561934880), on commit `d942b0d838`, 14:22 to 14:23 UTC, before that, had every step green too. The file still states `on: workflow_dispatch`, `permissions: contents: read` and `runs-on: windows-2025`; checked on 2026-12-15 on Linux: valid YAML (PyYAML), repeated after the install line changed; and the seventh run executed all seven `run` steps on the runner's PowerShell without error. The second workflow, [windows-endpoint.yml](https://github.com/jennie-cyber/northdetect-loader/blob/main/.github/workflows/windows-endpoint.yml), is valid YAML too and has not run.

| Step | Result |
| --- | --- |
| Install pytest (`python -m pip install pytest==9.1.1`) | Installed. The step installed `requests` too until run 49618635680 |
| Tests without payload (`python -m pytest -q -rA -m "not payload"`) | **67 passed, 7 deselected** in 20.82 s, in run 49632413266 (52 passed, 8 deselected in 22.39 s in run 49618635680). The two interface tests, which are skipped on Linux, ran here and passed, and so did the twenty decoder tests, the fourteen tests of `endpoint.txt`, compiled with the runner's MinGW-w64, the seven address checks, the build of the endpoint program and the test of the normal package, which built the endpoint program there. So 67 of the 74 tests have passed on Windows; the seven tests with the marker `payload` were not run |
| Reference package with checksums (`python make_release.py --reference`, then `Get-FileHash` against `SHA256SUMS`) | `Anteckningar-reference.exe`, `Kalkylark-reference.exe` and `ui_probe.exe`: 3 times `OK` |
| Interface test, `ui_probe.exe Anteckningar-reference.exe notes` | **SUMMARY passed=24 failed=0 skipped=0**, DPI 96, interactive desktop: yes |
| Interface test, `ui_probe.exe Kalkylark-reference.exe sheet` | **SUMMARY passed=21 failed=0 skipped=0**, DPI 96, interactive desktop: yes |
| Defender, read only (`Get-MpComputerStatus`, `Get-MpThreat`) | `AMRunningMode: Normal`, `RealTimeProtectionEnabled: False`; nothing changed |
| Save the logs | Artifact `windows-reference-test-logs` with two files, `probe-notes.txt` and `probe-sheet.txt` |

In the earlier run 49561934880 the same steps gave: 21 passed, 8 deselected in 22.57 s; 3 times `OK`; the two `SUMMARY` lines above, both at DPI 96, the notepad on an interactive desktop; the same Defender status, no threat listed; and the artifact `windows-reference-test-logs` with `probe-notes.txt` and `probe-sheet.txt`, 1 134 bytes.

What the interface test confirmed on Windows Server 2025, for both reference programs: the program starts and opens a window; the title; the menu bar; the content control; the status bar with two parts and its text at start; the window icon; the window width at DPI 96; the content fills the width; the status bar at the bottom; **Statusrad** hides and shows the status bar and the menu item loses its check mark; **Om** opens a dialog that says what the program is; closing the window ends the program with code 0.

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
| https://github.com/jennie-cyber/northdetect-loader/actions/runs/49632413266 (commit `954076ab8b`), after the package was reduced to the endpoint program and `endpoint.txt` | 67 passed, 7 deselected in 20.82 s | Every step green. The run that counts |

So the two failures were in the test's way of reading the other program, not in the program: `SetWindowText` and `EM_GETSEL` from another process did not work on the notepad's rich edit control on Windows Server 2025. The tests changed (`tests/ui_probe.c`: `put_text`, and the selection read through the status bar; `tests/test_build_loader.py`: true colour on Windows). `src/decoy_loader.c` was not changed.

Verified on a GitHub Windows runner (Windows Server 2025), not on a Windows 10 or 11 desktop:

- Building on Windows with the runner's MinGW-w64 15.2.0: the reference programs, the interface test, the reference package, and the endpoint program (built, not started), with the file functions for `endpoint.txt` since the evening.
- The JSON field and the base64 decoder of the endpoint program and the check of `endpoint.txt`, compiled with the runner's MinGW-w64: their 20 and 14 tests passed.
- The builder's command line on Windows: the tests `test_command_line_reports_errors_without_traceback` and `test_version_has_no_banner_and_the_help_menu_has_it` passed there, so `--help`, `--lang sv --help`, `--lang de --help` and `--version` work on Windows.
- The banner tests on Windows: the approved art, the narrow forms, and true colour as the mode of a terminal on Windows (`paint_mode()` returns `truecolor` there). The colours themselves were not looked at in a Windows terminal: no step of the workflow shows the banner.
- 67 of the 74 automated tests.

Not run by the workflow, and not reported by the owner either (the owner's own tests are section 0.10):

- The seven tests with the marker `payload`.
- The endpoint program, started: that it asks the endpoint, gets the JSON and runs the bytes. The owner decided on 2026-12-15 that it does not run on GitHub's runner. `windows-endpoint.yml` is prepared for that run and has not run (section 0.13).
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

The owner's later test of the endpoint program, with the previous build on 2026-12-15: the window opened, Calculator did not. The cause is not established, because the program says nothing when the fetch fails. The current build, which reads the address from `endpoint.txt`, has not been run.

### 0.11 Documentation

| Check | Result |
| --- | --- |
| Relative links and their anchors in the 14 Markdown files of the commit | Script, 2026-12-15, after the last change to the documents: 205 links checked, 0 problems. Every code fence is closed, every table row has as many cells as its table's header, and the English and Swedish README have the same shape: 14 second-level and 34 third-level headings, 13 tables with 142 rows and 30 code blocks each |
| English and Swedish README | The same 14 second-level and 34 third-level headings, 13 tables with 142 rows and 30 code blocks each. The code blocks are the same, except translated comments, the three mermaid diagrams and the help menu, which the English file shows in English and the Swedish file in Swedish (`--lang sv --help`). The English file has the headings of the teacher's list |
| Line references in the two walkthroughs | Script: 170 table rows in the Swedish walkthrough and 75 references in the English code walkthrough checked against the sources after `endpoint.txt` was added. All match |
| SHA-256 values in the documents | Every value is the hash of a file that exists: the two packages of version 0.2.0 with their programs (the normal package with the four files of the evening), the four files of the folder `windows/` (those of the normal package), the two local packages of the original school project, `loader.exe` and the 296 bytes of the demo payload |
| The examples of the README | On 2026-12-15, in the evening, after `endpoint.txt` was added: example 4, both commands, was run again in a clean copy as written and printed what the README says (73 216 bytes). `make_release.py` was run there too and gave the package with the four files. The help text in both README files is the actual output of `--help` and `--lang sv --help`. The two `wget` commands of the installation part were run as written, without an account, after the push of commit `63894f3`: the ZIP under **Code → Download ZIP** gave `windows/` with four files, `sha256sum -c SHA256SUMS` gave 2 times `OK`, every file was identical to the package on the release, and that package gave its SHA-256. The error table's rows and the other examples ran earlier the same day on code that has not changed since. The command `endpoint_server.py --host` for another machine was not run. The PowerShell command names the same address as the `wget` command for Windows; it was not run on Windows |

### 0.12 Not verified

| Point | Why |
| --- | --- |
| The 74 automated tests on Windows | 67 of the 74 passed on the GitHub Windows runner (section 0.9); seven were not run |
| The seven tests with the marker `payload` on Windows | Not run |
| The endpoint program, started: that it asks the endpoint, gets the JSON and runs the bytes | **Not run with the current build anywhere.** With the previous build the owner's test on 2026-12-15 opened the window but no Calculator; the cause is not established (section 0.10). The owner decided on 2026-12-15 that it does not run on GitHub's runner (section 0.13) |
| Reading `endpoint.txt` on Windows | Not run. The check of the content is tested on Linux and on the runner, in plain C; the Windows calls around it are not |
| The endpoint program against an endpoint on another machine, with https and a certificate of its own | Not run. `endpoint_server.py --host <address>` for another machine was not run either; only `127.0.0.1` was tested |
| Colours in Windows Terminal, PowerShell and cmd | Not seen: needs Windows |
| The interface test: title, menus, shortcuts, status bar, icon, layout, end | Passed on the GitHub Windows runner for both reference programs (section 0.9). Not seen on Windows 10 or 11 |
| DPI scaling at 125 or 150 percent | Not run |
| The look of the windows: theme, icon, sharpness | Not seen |
| Defender's reaction to the reference programs and to the programs of 0.2.0 | Not verified. The owner's test (section 0.10) says nothing about Defender. On the runner Defender was read only, with real-time protection off: that says nothing about a detection |
| The window of the demonstration programs on Windows after the start: typing, menus, shortcuts, status bar, and whether the window stays open | Not reported in the owner's test (section 0.10). The interface test covers the reference programs only |
| The patched demo payload at run time | It opened Calculator on Windows in the owner's test (section 0.10). That the window stays open afterwards, which is the purpose of the patch, was not reported |
| Behaviour-based detection, EDR, other antivirus engines | Not available in the lab |
| Building on macOS | Not run there. Building on Windows passed on the GitHub Windows runner (section 0.9) |
| The workflow for GitHub Actions | Has run: eight runs on 2026-12-15, the last with every step green (section 0.9). The second workflow, `windows-endpoint.yml`, is prepared and has not run |
| Building through the builder's window | Not tested: the window was only looked at |
| The builder's window on Windows | Not run |

### 0.13 The endpoint program, 2026-12-15

`Anteckningar-endpoint.exe` is since the evening of 2026-12-15 the only program in the normal package and in the folder `windows/`, next to `endpoint.txt`. It holds no payload. At every start it reads the address from `endpoint.txt` next to itself; when the file is missing or invalid it uses the address from the build, `http://127.0.0.1:8000/payload`. It asks that address with Windows' own WinHTTP.

| Point | Result |
| --- | --- |
| The code | `endpoint_from_file()` in `src/decoy_loader.c` reads `endpoint.txt` in the program's own folder (`GetModuleFileNameW`, `CreateFileW`, `ReadFile`, `CloseHandle`) and `endpoint_address()` in `src/endpoint_decode.h` checks the content: one line with an `http://` or `https://` address of ASCII characters from `!` to `~`, at most 2047 characters; a UTF-8 byte order mark and spaces and line breaks around the address are allowed. Then `endpoint_payload()`: one GET, timeouts of 5, 5, 10 and 10 seconds, status 200, at most 16 MiB. `json_string_field()` and `base64_decode()` in `src/endpoint_decode.h`. Then the five memory steps through `run_payload()`. The program reads one file and writes nothing: `WriteFile` is not imported |
| `endpoint.txt` | 30 bytes: `http://127.0.0.1:8000/payload` and one line break. `SHA256SUMS` lists it with the program. For another machine: `python endpoint_server.py --host <that machine's address>` and `http://<that address>:8000/payload` in the file; no new build. Not run: only `127.0.0.1` was tested |
| Trust | Whoever can write in the program's folder can point it at another endpoint; the answer is never checked. The program says nothing when the fetch fails, so a wrong address looks like no endpoint |
| Built on Linux | Yes: 73 728 bytes, in the package and in `windows/`. No compiler warning with `-Wall -Wextra`, for the endpoint build of both skins and for `tests/decode_probe.c` with the system compiler |
| Built on the GitHub Windows runner | Yes, in run 49632413266: `test_builds_a_program_that_fetches_the_payload_when_it_starts` passed there, and so did the test of the normal package |
| The decoder and the file check | 20 and 14 tests on Linux and on the runner, with the machine's own C compiler in both places |
| The address check | 7 cases on Linux and on the runner |
| **Started on Windows** | **The current build: not run.** With the previous build, on 2026-12-15, the owner's test opened the window but no Calculator; the cause is not established, because the program says nothing when the fetch fails. The owner decided on 2026-12-15 that the program does not run on GitHub's runner. The workflow `.github/workflows/windows-endpoint.yml` is prepared for it: it would start the program twice against the reference endpoint on the runner, with two harmless answers of one and two bytes. It has not run. The owner tests the program in the lab VM |
| Started on Linux | Not possible: it is a Windows program and the machine has no Wine |
| Defender on the endpoint program | Not tested. `Trojan:Win64/Meterpreter.E` was observed on the programs that hold the demo payload |
| With the demo payload: Calculator opens | Not run and not seen |
| An endpoint on another machine; https; a certificate of its own | Not run |
| What happens when the endpoint fails to answer | Written from the code: the window stays and nothing runs. The owner's test of the previous build is consistent with it; the cause is not established |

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
