# Changelog

All notable changes to **NorthDetect Loader** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2026-12-17

One loader, written in Python: `loader.py`, with the endpoint inside. With the library `requests` it fetches the shellcode from that endpoint, or from any REST endpoint whose address is given (the answer is JSON), and runs the bytes in its own memory on 64-bit Windows. The demo payload opens Windows' Calculator and nothing else. The owner's decisions of 2026-12-16 and 2026-12-17: one loader with all of the teacher's requirements and nothing else, without a window of its own, and the teacher only clicks. Tested by the owner by hand in Windows on 2026-12-17: the program starts and works as it should.

How it came here:

- **0.1.0 (2026-12-06):** the C loader with a window, three window programs, the simple console loader.
- **2026-12-15 to 2026-12-16:** the C programs of 0.2.0 with reference programs, an interface test, three skins and an endpoint program that fetched with WinHTTP. They were published in release `v0.2.0`.
- **2026-12-16:** the owner decided on one loader in Python with `requests`. The C programs were removed from the repository. That day the release was prepared with two programs, `Kalkylator.exe` and `Endpoint.exe`, and an `endpoint.txt` next to the loader.
- **2026-12-17:** the two-program shape of that day was replaced by one program. The endpoint sits inside the loader: `endpoint_server.py` is removed, its code is in `loader.py`, and no `endpoint.txt` is shipped.
- **2026-12-17, published**, with the owner's approval: the source, the tests and the documents on the branch `main`; the program `Kalkylator.exe` in the folder `windows/`; and the package `northdetect-loader-0.2.0-win64.zip` on the release `v0.2.0`. The C package and the reference package were removed from the release; the release `v0.1.0` stays as it is.
- **2026-12-17, tested**, by the owner, by hand, in Windows: `Kalkylator.exe` starts and works as it should, and Calculator opens.

### Added

- `loader.py`, the whole program: the loader with the endpoint and the demo payload inside. The endpoint serves the payload as JSON on `127.0.0.1:8000`, in a thread of the program. `fetch()` sends one `GET` with `requests`: five seconds for the connection, ten for the answer. It wants status 200 and a JSON document `{"payload": "<shellcode in base64>"}`. `run()` executes the bytes through `ctypes` and `kernel32.dll` in five memory steps: `VirtualAlloc`, copy, `VirtualProtect`, `CreateThread`, `VirtualFree`. The address is the argument, else the first line of `endpoint.txt` next to the program if that file exists, else the endpoint inside the program. `--payload <file>` makes the endpoint inside serve a file of one's own, for the isolated lab only. Every failure gives one line `[FAIL ] <reason>` and exit code 1. The loader starts no program of its own: it has no `subprocess` and no `startfile`, and the text `calc.exe` occurs once, in a comment above the demo payload.
- `identity.py`: the visual identity in the terminal (alternative E, the compass rose): the banner, the colours, the lines `[INFO ]`, `[ OK  ]`, `[FAIL ]`, and `VERSION`.
- `build_exe.py`: builds `Kalkylator.exe` on 64-bit Windows with PyInstaller, so that the teacher needs no Python.
- `.github/workflows/build-exe.yml`: builds the program by hand on a GitHub Windows runner. Run `50016209004` built `Kalkylator.exe` on 2026-12-17 in eleven seconds, with Python 3.14.11, PyInstaller 6.22.3 and requests 2.34.2.
- `windows/Kalkylator.exe` and `windows/SHA256SUMS`: the program built on GitHub, 13 194 016 bytes, a console program, not signed.
- `make_release.py`: writes `windows/SHA256SUMS` and the package `dist/northdetect-loader-0.2.0-win64.zip` from the files of `windows/`.
- `windows/Readme.txt`: the text for the one who downloads the package.
- Automated tests in four files: 33 test functions, 42 tests. On Linux on 2026-12-17: `41 passed, 1 skipped`. On Windows, on the GitHub runner: `39 passed, 3 skipped`.
- `.github/workflows/tests.yml`: `python -m pytest -q -rA` on a Linux and a Windows runner, on a push of code and by hand. On 2026-12-17, run `50021005106`, both jobs passed: Linux `41 passed, 1 skipped`, Windows `39 passed, 3 skipped`; the four tests that run six harmless bytes in memory passed on Windows.

### Changed

- The release holds one Windows program built with PyInstaller, `Kalkylator.exe`, in the place of the C programs. It was built on GitHub by the workflow `build-exe.yml`. The package holds `Kalkylator.exe`, `Readme.txt` and `SHA256SUMS`.
- The loader has no window of its own and no language option; every text is English. The Calculator that opens is the shellcode's: Windows' own Calculator, started by the shellcode the loader runs.
- The command line is `python loader.py [address]`, with `--payload <file>`, `--version` and `--help`. There is no builder's window.

### Removed

- The C builder `build_loader.py` and its three window programs (a notepad, a spreadsheet and a calculator), the reference programs, the interface test, their tests and workflows, and the C `Kalkylator.exe` in `windows/`. They remain in the git history (commit `830290c` and earlier).
- The fallback. No payload sits in the loader as a reserve: the payload is served by the endpoint and comes only from there, and without an answer the loader writes one line with the reason and ends. The C endpoint program ran the demo payload that was in its file when no endpoint answered.

### Known limitations

- `Kalkylator.exe` was tested once, by hand, by the owner, in Windows on 2026-12-17: it starts and works as it should, and Calculator opens. The owner did not report the version of Windows, what Defender did, the lines of the window, the colours of the banner or the time the program took to start. The automated tests executed six harmless bytes on the GitHub Windows runner. `python loader.py` with the demo payload from the source has not run on Windows.
- `Kalkylator.exe` is not signed, and it is expected to need Windows 10 or later, because Python 3.14 needs it. The Windows version of the owner's test was not reported.
- What Defender does with the Python loader, with `Kalkylator.exe` or with the package is not reported and not tested. The only Defender observation of the project is from the C programs: `Trojan:Win64/Meterpreter.E`, on 2026-12-06.
- The loader has no window of its own and does not look like another program. That requirement of the assignment is not fulfilled, by the owner's decision, and must be discussed with the teacher.
- Nothing enters the computer of the person who clicked: that part of the assignment's example is not built, on purpose.
- The endpoint decides what runs. By default it is the endpoint inside the program, which serves the demo payload; an address given leads to another endpoint, and then that endpoint decides. The loader executes the bytes it gets, at every start, and checks nothing but their form. When another program already listens on `127.0.0.1:8000`, the loader asks whatever answers there. A certificate the computer does not trust fails, and there is no option that ignores certificate errors. Whoever can write in the program's folder can point the loader at another endpoint through `endpoint.txt`.
- Not run: `https`, an endpoint on another machine, a proxy, and the lookup of `endpoint.txt` next to a real exe file. Not reported: the colours of the banner in Windows Terminal, PowerShell and cmd.
- The scripts need Python 3.10 or later. They ran with 3.14.10 on Linux, and the program was built with 3.14.11; no older version was tried.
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
