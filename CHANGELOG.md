# Changelog

All notable changes to **NorthDetect Loader** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2026-12-16

One loader, written in Python: `loader.py`. With the library `requests` it fetches shellcode from a REST endpoint of any address (the answer is JSON) and runs the bytes in its own memory on 64-bit Windows. The demo payload opens Windows' Calculator and nothing else. This is the owner's decision of 2026-12-16: one loader with all of the teacher's requirements and nothing else, without a window of its own.

How it came here:

- **0.1.0 (2026-12-06):** the C loader with a window, three window programs, the simple console loader.
- **2026-12-15 to 2026-12-16:** the C programs of 0.2.0 with reference programs, an interface test, three skins and an endpoint program that fetched with WinHTTP. They were published in release `v0.2.0`.
- **2026-12-16:** the owner decided on one loader in Python with `requests`. The C programs were removed from the repository. The release `v0.2.0` on GitHub still holds the C package and the reference package until the owner approves the push; then the package is replaced.

Nothing of this version is published yet. Everything is prepared locally, and the owner tests it in the Windows VM first.

### Added

- `loader.py`, the whole loader. `fetch()` sends one `GET` with `requests`: five seconds for the connection, ten for the answer. It wants status 200 and a JSON document `{"payload": "<shellcode in base64>"}`. `run()` executes the bytes through `ctypes` and `kernel32.dll` in five memory steps: `VirtualAlloc`, copy, `VirtualProtect`, `CreateThread`, `VirtualFree`. The address of the endpoint is the argument, or the first line of `endpoint.txt` next to the program. Every failure gives one line `[FAIL ] <reason>` and exit code 1. The loader starts no program of its own: it has no `subprocess`, and the text `calc.exe` is not in it.
- `identity.py`: the visual identity in the terminal (alternative E, the compass rose): the banner, the colours, the lines `[INFO ]`, `[ OK  ]`, `[FAIL ]`, and `VERSION`.
- `endpoint_server.py`: the reference endpoint, on Python's standard library only. `GET /payload` answers the demo payload as JSON, `GET /` tells its size and its SHA-256, any other path is 404. Arguments `--host`, `--port` and `--payload <file>`. Every request is logged before the answer is sent.
- `build_exe.py`: builds `Kalkylator.exe` (the loader) and `Endpoint.exe` (the reference endpoint) on 64-bit Windows with PyInstaller, so that the teacher needs no Python.
- `make_release.py`: writes `windows/SHA256SUMS` and the package `dist/northdetect-loader-0.2.0-win64.zip` from the four files of `windows/`.
- `endpoint.txt` in the root of the project, with the address `http://127.0.0.1:8000/payload`, so that `python loader.py` works without an argument. `windows/endpoint.txt` holds the same bytes for the two exe files, and `windows/Readme.txt` is the text for the one who downloads the package.
- Automated tests in five files: 31 test functions, 41 tests. On Linux on 2026-12-16: `40 passed, 1 skipped`.
- `.github/workflows/tests.yml`: `python -m pytest -q -rA` on `ubuntu-2025` and `windows-2025`, on a push to `main` and by hand. Not run yet.

### Changed

- The release holds two Windows programs built with PyInstaller, `Kalkylator.exe` and `Endpoint.exe`, in the place of the C programs. Neither is built yet: the owner builds them on Windows with `python build_exe.py`, copies them into `windows/` and runs `python make_release.py`.
- The loader has no window of its own and no language option; every text is English. The Calculator that opens is the shellcode's: Windows' own Calculator, started by the shellcode the loader runs.
- The command line is `python loader.py [address]`, with `--version` and `--help`. There is no builder's window.

### Removed

- The C builder `build_loader.py` and its three window programs (a notepad, a spreadsheet and a calculator), the reference programs, the interface test, their tests and workflows, and the C `Kalkylator.exe` in `windows/`. They remain in the git history (commit `830290c` and earlier).
- The fallback. No payload sits in the loader: it comes only from the endpoint, and without an answer the loader writes one line with the reason and ends. The C endpoint program ran the demo payload that was in its file when no endpoint answered.

### Known limitations

- `run()` on Windows is not verified: the five memory steps through `ctypes` have never executed anywhere, so it is not verified that the loader opens Calculator. The owner's test of 2026-12-15 with the two C demonstration programs, which both opened Calculator, is an argument for the payload and for the five calls, not a test of `run()`.
- `Kalkylator.exe` and `Endpoint.exe` are not built. PyInstaller has not run, and the size, the start time and the behaviour of the two programs are unknown.
- Defender has not been run on the Python loader, on the two exe files or on `Endpoint.exe`, which holds the demo payload as hex text. The only Defender observation of the project is from the C programs: `Trojan:Win64/Meterpreter.E`, on 2026-12-06.
- The loader has no window of its own and does not look like another program. That requirement of the assignment is not fulfilled, by the owner's decision, and must be discussed with the teacher.
- Nothing enters the computer of the person who clicked: that part of the assignment's example is not built, on purpose.
- The endpoint decides what runs. The loader executes the bytes the endpoint answers, at every start, and checks nothing but their form. A certificate the computer does not trust fails, and there is no option that ignores certificate errors. Whoever can write in the program's folder can point the loader at another endpoint through `endpoint.txt`.
- Not tested: `https`, an endpoint on another machine, a proxy, and the colours of the banner in Windows Terminal, PowerShell and cmd. The workflow `.github/workflows/tests.yml` has not run.
- The scripts need Python 3.10 or later and were verified with 3.14.10 only. The two exe files are expected to need Windows 10 or later, because Python 3.14 needs it: not tested.
- No licence has been chosen. Until one is, all rights are reserved.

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
