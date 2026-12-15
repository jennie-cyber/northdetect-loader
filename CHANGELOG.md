# Changelog

All notable changes to **NorthDetect Loader** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2026-12-15

The distribution version. A new look for the two programs, reference programs without payload and an interface test. The builder takes the demo payload or a payload file of one's own, as in 0.1.0, and there are two programs instead of three. The payload, the payload thread and the five memory steps are unchanged. Published on 2026-12-15; what has run on Windows is in `docs/test-results.md`, sections 0.9 and 0.10.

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
- The two packages hold two programs: `Anteckningar.exe` and `Kalkylark.exe` in the normal package; `Anteckningar-reference.exe`, `Kalkylark-reference.exe` and `ui_probe.exe` in the reference package.
- `Readme.txt` in the release package is written in English. English is the main language of the project on GitHub.
- `make_release.py` takes an argument, `--reference`.
- The texts of the command line are English by default and Swedish with `--lang sv`. The builder's window, its dialogs and the error messages are still Swedish.
- `README.md` follows the teacher's list of sections: Project Overview, Architecture, Project Structure, System Requirements, Installation, How the Loader Demonstration Works, Command-Line Interface, Python argparse, Verified Benign Usage Examples, Testing, Security Considerations, Limitations and Licensing. It has a table of every argument and flag, and the actual help text of `--help`. `README.sv.md` is its Swedish mirror.
- The repository was published on 2026-12-15: `northdetect-loader`, public, with release `v0.2.0`.
- The two ready-built programs are in the repository, in the folder `windows/`: `Anteckningar.exe`, `Kalkylark.exe`, `Readme.txt` and `SHA256SUMS`, the same four files as the package of the release. The ZIP under **Code → Download ZIP** holds them, so nothing else is needed to run the programs. The README files start with that way of downloading.

### Added

- A menu bar for every skin, with commands that work: **Ny**, **Avsluta**, **Ångra**, **Klipp ut**, **Kopiera**, **Klistra in**, **Ta bort**, **Markera allt**, **Kopiera rad** (spreadsheet), **Statusrad** and **Om**.
- Keyboard shortcuts: Ctrl+N, Ctrl+Z, Ctrl+X, Ctrl+C, Ctrl+V, Ctrl+A and Delete.
- A status bar with two parts: line, column and number of characters in the notepad; the selected row in the spreadsheet.
- An icon for every skin in `src/icons/`. It is used unless you give an icon of your own.
- The About box, which says that the program is a training demo from NorthDetect Loader.
- Reference programs: `build_loader.py --reference` builds the same window without shellcode and without the payload thread. The file properties say `Reference build: no payload`.
- A reference package: `make_release.py --reference` packs the two reference programs with the interface test, a `Readme.txt` and `SHA256SUMS`.
- The interface test `tests/ui_probe.c`, built as `ui_probe.exe`. It starts a reference program and checks title, menu bar, status bar, commands, shortcuts, icon, layout and DPI. It refuses to start a program that contains the demo payload.
- Automated tests for the reference programs, the reference package, the interface test build and the interface test itself. The last three are skipped outside Windows.
- Tests for the manifest and for the default icon.
- A test that each program built without `--payload` holds the 296 bytes of `src/payload_demo.h` plus the closing zero exactly once.
- `docs/test-matrix.md`, with every check for Linux and Windows, and `docs/release-notes.md`, with the repository description and the release notes in English.
- A workflow for GitHub Actions, `.github/workflows/windows-reference.yml`. On a Windows runner it runs the tests that build nothing with a payload, builds the reference package and compares its checksums, and runs the interface test against the two reference programs. It starts only by hand, uses no secret, changes nothing in Defender, and is pinned: one runner image, three actions at the commit of their version, and one version of pytest.
- The results of the workflow on a GitHub Windows runner (Windows Server 2025) on 2026-12-15: 21 of the 29 tests, the reference package and the interface test for both reference programs passed. The two earlier runs of the same day failed in the interface test's own way of reading the other program: `SetWindowText` and `EM_GETSEL` from another process did not work on the notepad's rich edit control there. The test was corrected in `tests/ui_probe.c` (`put_text`, and the selection read through the status bar); `src/decoy_loader.c` was not changed.
- The pytest marker `payload` on the eight tests that build a program with a payload, registered in `tests/conftest.py`. `python -m pytest -m "not payload"` runs the other 21.
- The interface test reports checks that the session cannot do as `SKIP`: Ctrl+A and Ctrl+N through the keyboard without an interactive desktop, and the copy of a row in the spreadsheet without a clipboard. Its last line is `SUMMARY passed=<n> failed=<n> skipped=<n>`.
- A comparison before the release: the programs of version 0.2.0 and a build of the source of the original school project were compiled with the same compiler and the same options. Every section of the four programs is byte for byte the same.
- `handover/toolkit-maintainer-instruction.md`: for the maintainer of NorthDetect Toolkit, what to change in the ten Toolkit tests that fail with the catalogue entry, and what must not change. The entry proposes the phase `manual-testing` and carries four lines of a normal workflow, as the other entries of the catalogue have since 2026-12-07.
- `handover/northdetect-loader.toolkit-tests.patch`: those changes to three test files of the Toolkit, as a patch. Checked in an isolated copy of the Toolkit: both patches together give 164 passed, and nine wrong states of the entry or the catalogue are still caught by the tests.
- The visual identity in the terminal. `build_loader.py` and `make_release.py` print a banner with a compass rose (alternative E, 13 lines) and the product name, the version and the author. It is coloured when the terminal allows it and never in redirected output; in a narrow terminal it is one line. The help menu has English as the main language and Swedish with `--lang sv`: the usage line, the banner, two sentences, the options and four examples. The status lines are `[INFO ]`, `[ OK  ]` (Swedish `[KLART]`) and `[FAIL ]` (Swedish `[FEL  ]`); after a build the file, its size and its SHA-256 are printed.
- Tests for it: `test_banner_is_the_approved_art` (the banner is exactly the approved 13-line art, 62 characters wide, ASCII except the author's name), `test_banner_is_one_line_in_a_narrow_terminal` (width 60 and width 40), `test_colour_only_in_a_terminal_that_allows_it` (16 colours, true colour, none with `NO_COLOR` or `TERM=dumb`), and `test_version_has_no_banner_and_the_help_menu_has_it` (`--version` prints one line; both help menus contain the banner and end with 0; `--lang de` ends with 2).

### Known limitations

- Microsoft Defender detects the demo payload as `Trojan:Win64/Meterpreter.E`. The tool does not try to evade antivirus.
- The builder does not inspect a payload. With `--payload` it embeds the bytes of any file unchanged, and the program runs them.
- The demonstration programs ran once on Windows, by the owner on 2026-12-15: both opened Calculator. The window after the start and Defender's reaction were not written down. The eight tests with the marker `payload` have not been run on Windows. What passed on the GitHub Windows runner is the reference programs, the interface test and 21 tests, on Windows Server 2025, not on a Windows 10 or 11 desktop.
- The workflow for GitHub Actions has run: three runs on 2026-12-15. It starts only by hand, and it cannot check the demonstration programs. A session without an interactive desktop skips the keyboard checks of the interface test; they then have to be made by hand.
- Building on macOS is untested. Building on Windows has passed only on a GitHub Windows runner (Windows Server 2025), with the runner's MinGW-w64 15.2.0.
- The programs in `windows/` are a copy of the package of the release. A new version must replace them by hand, or the ZIP under **Code** holds the old programs. A `git clone` on a Windows machine with Defender active loses them: Defender removes the files.
- No licence has been chosen.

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
