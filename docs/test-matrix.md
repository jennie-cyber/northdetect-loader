# Test matrix

Every check of the project: the automated tests, where each one runs, and the tests that remain for the owner in the Windows VM. Nothing is marked as passed unless it was run. The suite has run on Linux only, on 2026-12-17: `41 passed, 1 skipped` (42 tests), in 8.86 s. Nothing has run on Windows.

- [The automated tests](#the-automated-tests)
- [GitHub Actions workflow](#github-actions-workflow)
- [Windows checklist](#windows-checklist)

## The automated tests

"pytest" is `python3 -m pytest -q`, run in the project folder. **Runs on** tells where the test is not skipped. **Bytes in memory** tells whether the test makes the loader execute bytes: on Windows four tests do, and all four use six harmless bytes, `mov eax, 42; ret`. The demo payload is never run by a test: it is fetched over HTTP on the loopback address and compared as bytes.

Result of 2026-12-17 on Linux: every test in the table passed, except the one marked Windows only, which was skipped. Details are in [test-results.md](test-results.md).

| File | Test | What it checks | Runs on | Bytes in memory |
| --- | --- | --- | --- | --- |
| `tests/test_loader.py` | `test_demo_payload_is_the_approved_demo_payload` | The demo payload in `loader.py` is 296 bytes and has the SHA-256 `8aa47dcf594680ceb9f7e68d8468065109f4b75388d884949a1568675a9b72b2` | Both | No |
| `tests/test_loader.py` | `test_fetch_returns_the_payload_from_the_endpoint_of_the_loader` | The loader fetches the demo payload from the endpoint inside the program and gets the same 296 bytes. The endpoint logged `python-requests/`, so the request came from `requests` | Both | No |
| `tests/test_loader.py` | `test_the_endpoint_inside_the_loader_answers_with_json` | `/payload` is JSON with only the field `payload`, the base64 of the demo payload. `/` tells 296 bytes and the SHA-256. Another path is 404. All three requests are logged with the address of the one who asks | Both | No |
| `tests/test_loader.py` | `test_fetch_refuses_an_answer_without_a_payload` (8 cases) | Eight answers are refused with their own line: status 404, status 500, HTML instead of JSON, a list, JSON without the field `payload`, a number instead of text, text that is not base64, an empty field | Both | No |
| `tests/test_loader.py` | `test_fetch_refuses_an_address_that_is_not_http_or_https` (3 cases) | An address without `http://` or `https://`, an `ftp://` address and a port that is not a number: `Not a valid http:// or https:// address` | Both | No |
| `tests/test_loader.py` | `test_fetch_refuses_an_endpoint_that_does_not_answer` | A port where nothing listens: `No endpoint answers at` | Both | No |
| `tests/test_loader.py` | `test_endpoint_file_is_next_to_the_script` | `endpoint.txt` is looked up next to `loader.py` | Both | No |
| `tests/test_loader.py` | `test_endpoint_file_is_next_to_the_program_when_it_is_built` | With `sys.frozen` set, as PyInstaller sets it, `endpoint.txt` is looked up next to the exe file | Both | No |
| `tests/test_loader.py` | `test_endpoint_address_is_the_argument` | The address given as the argument is used as it is | Both | No |
| `tests/test_loader.py` | `test_endpoint_address_is_the_first_line_of_the_file_beside_the_program` | The first line of `endpoint.txt` is the address, with the mark of Notepad at the start, Windows line ends and a second line in the file | Both | No |
| `tests/test_loader.py` | `test_endpoint_address_falls_back_to_the_endpoint_inside_the_program` | Without an argument and without `endpoint.txt`: the address of the endpoint inside the program | Both | No |
| `tests/test_loader.py` | `test_endpoint_address_with_an_empty_file` | An `endpoint.txt` with blanks only: `is empty` | Both | No |
| `tests/test_loader.py` | `test_start_endpoint_serves_the_payload_on_a_free_port` | `start_endpoint()` serves 8 bytes on a free port, and `fetch()` gets the same 8 bytes back | Both | No |
| `tests/test_loader.py` | `test_start_endpoint_gives_up_when_the_address_is_taken` | Another socket already listens on the address: `start_endpoint()` gives up and starts nothing | Both | No |
| `tests/test_loader.py` | `test_run_refuses_other_systems_than_windows` | `run()` refuses Linux with `64-bit Windows only`, before the first memory step | Linux | No |
| `tests/test_loader.py` | `test_run_executes_bytes_in_memory_on_windows` | `run()` executes six bytes, `mov eax, 42; ret`, in memory and returns the exit code 42 | Windows | **Yes: six bytes.** Never run: no Windows here |
| `tests/test_loader.py` | `test_main_serves_and_fetches_on_its_own_then_says_what_stops_it` | `main()` with nothing prints the banner first, then the endpoint's line, `[INFO ] GET`, the endpoint's line for the request and `[ OK  ] Payload from the endpoint: 296 bytes`, in that order, and `[FAIL ] The loader runs on 64-bit Windows only.`; it ends with 1. Skipped on Windows on purpose: it would run the demo payload there | Linux | No: `run()` stops before the first memory step |
| `tests/test_loader.py` | `test_main_serves_a_payload_of_ones_own` | `main()` with `--payload <file>` serves that file, 6 bytes here, and fetches it: `[ OK  ] Endpoint <address> serves 6 bytes`, `[INFO ] GET <address>`, `[ OK  ] Payload from the endpoint: 6 bytes`. Windows: exit code 0 and `The payload thread has ended with code 42`. Linux: `[FAIL ] The loader runs on 64-bit Windows only.` and exit code 1 | Both | **Yes, on Windows: six bytes.** On Linux `run()` stops before the memory steps. Never run on Windows |
| `tests/test_loader.py` | `test_main_asks_the_address_it_is_given` | `main()` with an address asks that one and not the endpoint inside the program. The other endpoint answers six bytes: `[INFO ] GET <address>`, `[ OK  ] Payload from the endpoint: 6 bytes`. Windows: exit code 0 and `The payload thread has ended with code 42`. Linux: the `[FAIL ]` line and exit code 1 | Both | **Yes, on Windows: six bytes.** On Linux `run()` stops before the memory steps. Never run on Windows |
| `tests/test_loader.py` | `test_main_refuses_a_payload_file_that_does_not_exist` | `main()` with `--payload finns-inte.bin`: `[FAIL ] The payload file can not be read: finns-inte.bin`, exit code 1 | Both | No |
| `tests/test_loader.py` | `test_the_script_runs_from_any_folder` | `loader.py`, started from another folder, prints the banner without colour codes and its status lines. Windows: exit code 0 and `The payload thread has ended with code 42`. Linux: `[FAIL ] The loader runs on 64-bit Windows only.` and exit code 1 | Both | **Yes, on Windows: six bytes.** On Linux the script stops before the memory steps. Never run on Windows |
| `tests/test_loader.py` | `test_version_has_no_banner_and_the_help_menu_has_it` | `--version` prints one line, `loader.py 0.2.0`, without the banner, and ends with 0. `--help` starts with the usage line, shows the banner and the examples without colour codes, and ends with 0 | Both | No |
| `tests/test_identity.py` | `test_banner_is_the_approved_art` | Without a terminal the banner is exactly the approved art: 13 lines, 62 characters wide, ASCII except the author's name | Both | No |
| `tests/test_identity.py` | `test_banner_is_one_line_in_a_narrow_terminal` | Width 60 gives `NorthDetect Loader v0.2.0 \| isolated lab only`; width 40 gives `NorthDetect Loader v0.2.0` | Both | No |
| `tests/test_identity.py` | `test_colour_only_in_a_terminal_that_allows_it` | In a terminal: the 16 colours on Linux and true colour on Windows; true colour with `COLORTERM=truecolor`; no colour code with `NO_COLOR` or `TERM=dumb`. The colour codes add no character to the banner | Both | No |
| `tests/test_identity.py` | `test_report_goes_to_the_right_stream` | `[INFO ]` and `[ OK  ]` go to standard output, `[FAIL ]` to the error output | Both | No |
| `tests/test_make_release.py` | `test_release_holds_the_program_and_its_checksums` | The ZIP `northdetect-loader-0.2.0-win64.zip` holds `Kalkylator.exe`, `Readme.txt` and `SHA256SUMS`; every value in it is the SHA-256 of its file, in the form `sha256sum -c` reads. The exe file is only bytes in the test | Both | No |
| `tests/test_make_release.py` | `test_release_names_the_program_that_is_missing` | Without `Kalkylator.exe`: `Missing in` with the name of the file and the command `python build_exe.py`. No checksums and no package are written | Both | No |
| `tests/test_make_release.py` | `test_main_without_the_program_says_what_to_do` | The command line without the program: `[FAIL ] Missing in` with `Kalkylator.exe` and `python build_exe.py`, exit code 1 | Both | No |
| `tests/test_make_release.py` | `test_main_makes_the_package_from_windows` | The command line makes the package from `windows/`, prints `[ OK  ]` with the path and the SHA-256 of the ZIP, and ends with 0 | Both | No |
| `tests/test_build_exe.py` | `test_build_shows_the_end_of_pyinstallers_output_when_it_fails` | When PyInstaller fails, the error names the script and shows the last fifteen lines of its output. PyInstaller itself is not run | Both | No |
| `tests/test_build_exe.py` | `test_build_when_pyinstaller_leaves_no_program` | PyInstaller ends without an error but without the exe file: `Kalkylator.exe is missing` | Both | No |
| `tests/test_build_exe.py` | `test_main_refuses_other_systems_than_64_bit_windows` | On Linux the command line of `build_exe.py` prints `[FAIL ] Run this on 64-bit Windows` and ends with 1 | Linux | No |

Counting: 33 test functions. The two parametrized ones have 8 and 3 cases, so the suite collects 42 tests: 31 in `tests/test_loader.py`, 4 in `tests/test_identity.py`, 4 in `tests/test_make_release.py` and 3 in `tests/test_build_exe.py`.

In `tests/test_loader.py` an automatic fixture moves the endpoint inside the loader to a free port, so that the tests never take port 8000.

On Windows the suite has not run. The three tests marked Linux skip themselves there, and the one marked Windows runs instead. So `39 passed, 3 skipped` is expected there if everything passes: expected, not measured.

## GitHub Actions workflow

`.github/workflows/tests.yml` runs `python -m pytest -q -rA` on `ubuntu-2025` and on `windows-2025`. It starts on a push to `main` and by hand. It has not run: the first push runs it, and its Windows run would be the first run of the suite on Windows. No test runs the demo payload, so the workflow executes six harmless bytes on the Windows runner at most.

## Windows checklist

The tests that remain for the owner in the Windows VM.

`Kalkylator.exe` does not exist yet, and neither does the package. Make it on 64-bit Windows, in the project folder, with Python installed:

```
python -m pip install pyinstaller requests
python build_exe.py
```

PyInstaller has not run yet. When it fails, the last fifteen lines of its output are shown after `[FAIL ]`. Then copy `dist/Kalkylator.exe` into the folder `windows/` and run `python make_release.py`: it writes `windows/SHA256SUMS` and `dist/northdetect-loader-0.2.0-win64.zip` with `Kalkylator.exe`, `Readme.txt` and `SHA256SUMS`.

The program needs no `endpoint.txt`: it asks the endpoint inside itself. Whoever wants another endpoint gives its address as the argument, or creates `endpoint.txt` next to the program with the address on the first line.

The instructions of the project since 2026-12-06 work with an exclusion of the folder of the unpacked package, in PowerShell as administrator: `Add-MpPreference -ExclusionPath C:\labb` before unpacking and `Remove-MpPreference -ExclusionPath C:\labb` afterwards. Not re-verified today.

Nothing in the table below has been run. Write the result in the last column and move it to [test-results.md](test-results.md).

| # | Test | How | Expected | Result |
| --- | --- | --- | --- | --- |
| M1 | The suite on Windows | `python -m pytest -q`, with Python 3.10 or later, `pytest` and `requests` | `39 passed, 3 skipped` if everything passes: the four tests that run the six bytes pass, and the three marked Linux above are skipped | |
| M2 | Double-click `Kalkylator.exe` and see Calculator | Double-click it. Nothing else has to run | One window with the banner, then `[ OK  ] Endpoint http://127.0.0.1:8000/payload serves 296 bytes`, `[INFO ] GET http://127.0.0.1:8000/payload`, `[INFO ] 127.0.0.1 GET /payload 200 python-requests/<version>`, `[ OK  ] Payload from the endpoint: 296 bytes`, `[ OK  ] The payload thread has ended with code <n>`, and Windows' Calculator open. The exit code of the thread is whatever the shellcode leaves: `0` is not promised | |
| M3 | Defender: `Kalkylator.exe` | With Defender on, write down the name it gives the file when it is on the disk, and what it does when the file runs. The file holds the demo payload as hex text | Not known: Defender has not seen the Python loader | |
| M4 | The colours of the banner in Windows Terminal | Start `Kalkylator.exe` from the folder `windows/` in Windows Terminal | On Linux: the rose dark green, LOADER and the version turquoise, NORTHDETECT white and the tagline grey-blue. Never seen on Windows | |
| M5 | The colours of the banner in PowerShell | The same in PowerShell | The same | |
| M6 | The colours of the banner in cmd | The same in cmd | The same | |
| M7 | Another endpoint by address | An endpoint of one's own that answers `/payload` with JSON, on another machine of the lab. First give its address as the argument; then write it in `endpoint.txt` next to `Kalkylator.exe` | The line of the endpoint inside the program, then `[INFO ] GET <that address>` and `[ OK  ] Payload from the endpoint: <N> bytes`, without the line of the endpoint inside the program in between. Not tested. The lookup of `endpoint.txt` next to a real exe file has never run | |
| M8 | `https` | An endpoint of one's own that answers over `https`, with a certificate the Windows machine trusts; its address as the argument or in `endpoint.txt` | The same lines as in M7. A certificate the machine does not trust: `[FAIL ] The certificate of <address> is not trusted by this computer` (observed on Linux). Not tested with a working `https` | |
| M9 | Port 8000 already taken | Start another program that listens on `127.0.0.1:8000`, then `Kalkylator.exe` | No endpoint line. The loader starts no endpoint of its own and asks `http://127.0.0.1:8000/payload`, so whatever answers there decides. By the code: the refusal is tested, the fetch from another program there is not | |

The only Defender observation of the project is from the C programs: `Trojan:Win64/Meterpreter.E`, on 2026-12-06 on `loader.exe` and the release of 0.1.0. That says nothing about the Python loader. A proxy was not tested either.
