# Changelog

All notable changes to **NorthDetect Loader** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2026-12-15

The distribution version. A new look for the two programs, reference programs without payload and an interface test. The builder takes the demo payload or a payload file of one's own, as in 0.1.0, and since the same day an address of a REST endpoint with `--endpoint`: the program built that way fetches its payload itself when it starts (see below). There are two programs instead of three. The payload, the payload thread and the five memory steps are unchanged. Published on 2026-12-15; what has run on Windows is in `docs/test-results.md`, sections 0.9 and 0.10.

The work on this version was started on 2026-12-07 and finished on 2026-12-15. During that time the text editor was removed. The option to build with a payload of one's own stayed. The version was published on 2026-12-15 as release `v0.2.0` in the repository `northdetect-loader`, which was renamed from `decoy-loader-lab` and made public the same day.

### Removed

- The text editor as a third skin (`document`, `Textredigerare.exe`): its toolbar with the B, I and U buttons, the **Format** menu, the Calibri font, the function `toggle_effect`, the macro `IS_DOCUMENT`, the shortcuts Ctrl+B, Ctrl+I and Ctrl+U, its row in the interface test, and its line in the workflow and in the two `Readme.txt` texts.

### Changed

- The two programs have the look of a current Windows program. An application manifest turns on the Windows theme, and it declares the program DPI aware, so every size follows the scale of the screen.
- Text in the window uses the system font instead of an old standard font.
- The notepad uses a rich edit control, so it can report where the caret is.
- The text field and the table have no sunken edge any more.
- The window cannot be made smaller than 520 × 360 pixels.
- The window procedure fills the status bar as soon as the window is created. Before, the status bar of the spreadsheet stayed empty until a row was selected.
- The normal package holds one program with `endpoint.txt`: `Anteckningar-endpoint.exe`, which asks the address in `endpoint.txt` when it starts, by default `http://127.0.0.1:8000/payload`. The two demonstration programs `Anteckningar.exe` and `Kalkylark.exe` with the demo payload are still built by the builder, but they are not distributed any more. The reference package is unchanged: `Anteckningar-reference.exe`, `Kalkylark-reference.exe` and `ui_probe.exe`.
- `Readme.txt` in the release package is written in English. English is the main language of the project on GitHub.
- `make_release.py` takes an argument, `--reference`.
- The texts of the command line are English by default and Swedish with `--lang sv`. The builder's window, its dialogs and the error messages are still Swedish.
- `README.md` follows the teacher's list of sections: Project Overview, Architecture, Project Structure, System Requirements, Installation, How the Loader Demonstration Works, Command-Line Interface, Python argparse, Verified Benign Usage Examples, Testing, Security Considerations, Limitations and Licensing. It has a table of every argument and flag, and the actual help text of `--help`. `README.sv.md` is its Swedish mirror.
- The repository was published on 2026-12-15: `northdetect-loader`, public, with release `v0.2.0`.
- The ready-built program is in the repository, in the folder `windows/`: `Anteckningar-endpoint.exe`, `endpoint.txt`, `Readme.txt` and `SHA256SUMS`, the same four files as the package of the release. The ZIP under **Code → Download ZIP** holds them, so nothing else is needed to run the program. The README files start with that way of downloading.

### Added

- A menu bar for every skin, with commands that work: **Ny**, **Avsluta**, **Ångra**, **Klipp ut**, **Kopiera**, **Klistra in**, **Ta bort**, **Markera allt**, **Kopiera rad** (spreadsheet), **Statusrad** and **Om**.
- Keyboard shortcuts: Ctrl+N, Ctrl+Z, Ctrl+X, Ctrl+C, Ctrl+V, Ctrl+A and Delete.
- A status bar with two parts: line, column and number of characters in the notepad; the selected row in the spreadsheet.
- An icon for every skin in `src/icons/`. It is used unless you give an icon of your own.
- The About box, which says that the program is a training demo from NorthDetect Loader.
- Reference programs: `build_loader.py --reference` builds the same window without shellcode and without the payload thread. The file properties say `Reference build: no payload`.
- A reference package: `make_release.py --reference` packs the two reference programs with the interface test, a `Readme.txt` and `SHA256SUMS`.
- `endpoint.txt` next to the endpoint program: the address it asks, one line. The program reads it at every start; when the file is missing or holds anything else than one `http://` or `https://` address of ASCII characters (at most 2047 characters), it uses the address from the build. So any endpoint can be used without a new build.
- The interface test `tests/ui_probe.c`, built as `ui_probe.exe`. It starts a reference program and checks title, menu bar, status bar, commands, shortcuts, icon, layout and DPI. It refuses to start a program that contains the demo payload.
- Automated tests for the reference programs, the reference package, the interface test build and the interface test itself. The last three are skipped outside Windows.
- Tests for the manifest and for the default icon.
- A test that each program built without `--payload` holds the 296 bytes of `src/payload_demo.h` plus the closing zero exactly once.
- `docs/test-matrix.md`, with every check for Linux and Windows, and `docs/release-notes.md`, with the repository description and the release notes in English.
- A workflow for GitHub Actions, `.github/workflows/windows-reference.yml`. On a Windows runner it runs the tests that build nothing with a payload, builds the reference package and compares its checksums, and runs the interface test against the two reference programs. It starts only by hand, uses no secret, changes nothing in Defender, and is pinned: one runner image, three actions at the commit of their version, and one version of pytest.
- The results of the workflow on a GitHub Windows runner (Windows Server 2025) on 2026-12-15: 21 of the 29 tests, the reference package and the interface test for both reference programs passed. The two earlier runs of the same day failed in the interface test's own way of reading the other program: `SetWindowText` and `EM_GETSEL` from another process did not work on the notepad's rich edit control there. The test was corrected in `tests/ui_probe.c` (`put_text`, and the selection read through the status bar); `src/decoy_loader.c` was not changed.
- The pytest marker `payload` on the tests that build a program with a payload, registered in `tests/conftest.py`. `python -m pytest -m "not payload"` runs the others.
- The interface test reports checks that the session cannot do as `SKIP`: Ctrl+A and Ctrl+N through the keyboard without an interactive desktop, and the copy of a row in the spreadsheet without a clipboard. Its last line is `SUMMARY passed=<n> failed=<n> skipped=<n>`.
- A comparison before the release: the programs of version 0.2.0 and a build of the source of the original school project were compiled with the same compiler and the same options. Every section of the four programs is byte for byte the same.
- `handover/toolkit-maintainer-instruction.md`: for the maintainer of NorthDetect Toolkit, what to change in the ten Toolkit tests that fail with the catalogue entry, and what must not change. The entry proposes the phase `manual-testing` and carries four lines of a normal workflow, as the other entries of the catalogue have since 2026-12-07.
- `handover/northdetect-loader.toolkit-tests.patch`: those changes to three test files of the Toolkit, as a patch. Checked in an isolated copy of the Toolkit: both patches together give 164 passed, and nine wrong states of the entry or the catalogue are still caught by the tests.
- The visual identity in the terminal. `build_loader.py` and `make_release.py` print a banner with a compass rose (alternative E, 13 lines) and the product name, the version and the author. It is coloured when the terminal allows it and never in redirected output; in a narrow terminal it is one line. The help menu has English as the main language and Swedish with `--lang sv`: the usage line, the banner, two sentences, the options and four examples. The status lines are `[INFO ]`, `[ OK  ]` (Swedish `[KLART]`) and `[FAIL ]` (Swedish `[FEL  ]`); after a build the file, its size and its SHA-256 are printed.
- Tests for it: `test_banner_is_the_approved_art` (the banner is exactly the approved 13-line art, 62 characters wide, ASCII except the author's name), `test_banner_is_one_line_in_a_narrow_terminal` (width 60 and width 40), `test_colour_only_in_a_terminal_that_allows_it` (16 colours, true colour, none with `NO_COLOR` or `TERM=dumb`), and `test_version_has_no_banner_and_the_help_menu_has_it` (`--version` prints one line; both help menus contain the banner and end with 0; `--lang de` ends with 2).

### Known limitations

- Microsoft Defender detects the demo payload as `Trojan:Win64/Meterpreter.E`. The tool does not try to evade antivirus.
- The builder does not inspect a payload. With `--payload` it embeds the bytes of any file unchanged, and the program runs them. With `--endpoint` the program runs whatever the endpoint answers, at every start.
- The demonstration programs ran once on Windows, by the owner on 2026-12-15: both opened Calculator. The window after the start and Defender's reaction were not written down. The seven tests with the marker `payload` have not been run on Windows. What passed on the GitHub Windows runner is the reference programs, the interface test and 67 tests, on Windows Server 2025, not on a Windows 10 or 11 desktop.
- The endpoint program (`--endpoint`) has not been run on Windows, and not on Linux. In the owner's test of the previous build on 2026-12-15 the window opened and Calculator did not; the cause is not established, because the program says nothing when the fetch fails. Reading `endpoint.txt` has not run on Windows either. The owner tests it in the lab VM. The workflow `windows-endpoint.yml` for it is prepared and has not run.
- The workflow for GitHub Actions has run: eight runs on 2026-12-15, the eighth with the reading of `endpoint.txt` and the new package. It starts only by hand, and it cannot check the demonstration programs. A session without an interactive desktop skips the keyboard checks of the interface test; they then have to be made by hand.
- Building on macOS is untested. Building on Windows has passed only on a GitHub Windows runner (Windows Server 2025), with the runner's MinGW-w64 15.2.0.
- The program in `windows/` is a copy of the package of the release. A new version must replace it by hand, or the ZIP under **Code** holds the old program. A `git clone` on a Windows machine with Defender active loses them: Defender removes the files.
- No licence has been chosen.

### Added on 2026-12-15, same version number

- A requirement added by the teacher on 2026-12-15. The owner's report of the teacher's words (Swedish): "inlämnings uppgift ett är requests lib för att interaktera med en endpunkt tidigare var det en exakt port och ip nu kan den ju göras med arbiträrt så länge du kan få ut json från den. Loadern ska köra shellcode som är en calc inte starta calc.exe för det finns shellcode för det som klr ett program bara för att förtydliga". In English: the first assignment is the `requests` library for interacting with an endpoint. Earlier the endpoint was an exact port and IP; now it can be any endpoint, as long as JSON can be got from it. The loader shall run shellcode that is a calc, not start `calc.exe`. The version number stays 0.2.0 on the owner's decision.
- The argument `--endpoint URL` of `build_loader.py`. The program built with it holds no payload. Every time it starts, its payload thread reads the address from `endpoint.txt` next to itself, or the address from the build when that file is missing or invalid, and sends one `GET` to it with Windows' own WinHTTP; it wants HTTP status 200 and a JSON document `{"payload": "<shellcode in base64>"}`, takes the field `payload`, decodes it from base64 (`src/endpoint_decode.h`) and runs the bytes through the same five memory steps (`run_payload()` in `src/decoy_loader.c`). Timeouts: 5 seconds for the name, 5 for the connection, 10 for the request, 10 for the answer; at most 16 MiB is read; the User-Agent is `NorthDetect Loader/0.2.0`. The builder checks the address before anything is built (`http://` or `https://`, a host, a port that is a number, ASCII only, no whitespace, quotation marks or backslashes, at most 2048 characters) and that `--endpoint` is not combined with `--payload` (`Välj antingen --payload eller --endpoint.`) or `--reference` (`En referensversion har ingen last. Välj antingen --reference, --payload eller --endpoint.`), then prints an `[INFO ]` line that names the address as the fallback for a missing or invalid `endpoint.txt`, in English and in Swedish, and builds as usual.
- History: the fetch was first made the same day in the builder, with the Python package `requests`, and moved into the built program later the same day at the owner's decision. The package `requests` is gone: the builder needs no package beyond the standard library and Tk.
- When the endpoint fails (no answer, another status, no JSON, no field, not base64, empty), the program says nothing: the window stays and no code runs. `https` with a certificate the machine does not trust fails, and there is no option that ignores certificate errors. The endpoint program is the only program of the tool that opens a connection; the programs built without `--endpoint` are unchanged, section for section. The builder's window is unchanged: it has no field for an endpoint.
- `Anteckningar-endpoint.exe`, the only program of the normal package since the evening of 2026-12-15: a notepad window that asks the address in `endpoint.txt` when it starts, by default `http://127.0.0.1:8000/payload`. `Readme.txt` in the package explains it: start `python endpoint_server.py` on the same machine first, then the program; without the endpoint the window opens and nothing else happens. An endpoint on another machine is started with `python endpoint_server.py --host <that machine's address>` and named in `endpoint.txt`; no new build. The folder `windows/` holds the same four files as the package.
- `endpoint_server.py`, a reference endpoint on Python's standard library only, for the lab. `GET /payload` answers with `{"payload": "<the payload in base64>"}`, by default the 296 bytes of the demo payload; `GET /` tells the size and the SHA-256 of the payload; any other path is status 404. Arguments: `--host` (default `127.0.0.1`), `--port` (default 8000), `--payload file.bin` and `--lang en|sv`.
- Tests for it: the JSON field and base64 reader in plain C, compiled with the machine's own compiler (`tests/decode_probe.c`), 20 tests; the address check, 2 tests; the check of `endpoint.txt`, `test_endpoint_file_holds_one_address` with 14 answers; the build of an endpoint program, 1 test with the marker `payload` (it checks the file name `endpoint.txt`, the four file functions and that `WriteFile` is absent); the normal package with one program and `endpoint.txt`, 1 test without a marker, because the package holds no payload. 74 tests in all: 72 passed and 2 skipped on Linux on 2026-12-15, and `65 passed, 2 skipped, 7 deselected` without payload. On the GitHub Windows runner 67 passed and 7 deselected in run 49632413266 on 2026-12-15; the 20 tests of the reader passed there too, compiled with the runner's MinGW.
- The endpoint program has not been run on Windows; Defender was not run on it either. The workflow `.github/workflows/windows-endpoint.yml`, which would start it on a GitHub Windows runner against two harmless answers, is prepared and has not run.
- The message for `--reference` combined with a payload: it was `... --reference eller --payload.` and is now `En referensversion har ingen last. Välj antingen --reference, --payload eller --endpoint.` (the constant `REFERENCE_WITH_PAYLOAD`).
- The limits: `--endpoint` is on the command line only; the endpoint decides what runs, at every start, and nothing checks it; a certificate the machine does not trust fails and there is no option to switch that off. Whoever can write in the program's folder can point it at another endpoint through `endpoint.txt`. Endpoints on another machine and `https` were not tested.

## [0.1.0] - 2026-12-06

The first version. It was first published under the project's earlier name, **Decoy Loader Lab**, as release `v0.1.0` in the repository `decoy-loader-lab`.

### Added

- Builder `build_loader.py` with a Tkinter window and a command line: three skins (notepad, text editor, spreadsheet), validation of the file name, an optional custom payload and an optional icon.
- The built program `src/decoy_loader.c`: a working window for every skin, and a payload thread that allocates memory, copies the payload, makes it executable and runs it.
- Demo payload `src/payload_demo.h`: Metasploit `windows/x64/exec` that opens Calculator and ends its own thread.
- Release packaging `make_release.py`: a ZIP with three programs, `Readme.txt` and `SHA256SUMS`.
- Automated tests in `tests/test_build_loader.py`.
- Step 1 for comparison: the console loader `loader.c` with `payload.h`.

### Changed on 2026-12-06, same version number

- The project was renamed from Decoy Loader Lab to **NorthDetect Loader**: the name in the builder window and in the documentation, the ZIP name `northdetect-loader-<version>-win64.zip`, the title of `Readme.txt`, and the catalogue entry for NorthDetect Toolkit (`handover/northdetect-external-tools.json`, also prepared as a patch in `handover/northdetect-loader.catalogue.patch`). The C program, its behaviour and the payload are unchanged; two builds of the same source differ only in the header fields for build time and checksum.
- `Readme.txt` in the ZIP says that Defender found `Trojan:Win64/Meterpreter.E` in a build with this demo payload, instead of stating it as a fact for every file in the package.
- Documentation added: `README.md` in English, `README.sv.md` in Swedish, `docs/architecture.md`, `docs/code-walkthrough.md`, `docs/detection-analysis.md`, `docs/user-guide.md`, `docs/test-results.md`, `docs/assignment-requirements.md`, `SECURITY.md` and this changelog.
- One test added: `test_builds_with_an_icon` checks that an icon is embedded in the built program.
