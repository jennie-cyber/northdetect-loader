# Security Policy

## Scope and intended use

**NorthDetect Loader** is an educational tool for an isolated lab. It is **one program, written in Python** (`loader.py`), that serves the demo payload on an endpoint inside the program, fetches shellcode from there, or from any endpoint whose address is given, with the library `requests`, and runs the bytes in its own memory on 64-bit Windows. It is built with PyInstaller into one Windows program, `Kalkylator.exe`. The included demo payload only opens Calculator.

**The program is published and not signed.** `Kalkylator.exe` was built on a GitHub Windows runner from the published source (commit `4178437c78`) on 2026-12-17, and is in the release `v0.2.0`. Whoever holds the file can check it against `SHA256SUMS` in the package. **The owner's test, a manual test in Windows on 2026-12-17, verified that the program starts and works as it should**: the window shows its lines, and Calculator opens, started by the shellcode. The owner did not report the version of Windows or what Defender did, so that is not verified. Defender has not been tested on the Python loader, on the program or on the package. This policy describes the state of 2026-12-17. From the source, `run()` is verified on Windows with six harmless bytes, not the demo payload: the demo payload has never run through the Python loader from the source.

The tool demonstrates the technique that trojans use. It is built to be studied, detected and cleaned up, not to be deployed.

- **Intended use:** your own isolated lab, a course with the teacher's approval, or systems whose owner has given you written permission.
- **Not intended, and not supported:** running a program on a system you do not own or have permission for, sending it to anyone, using it to get past a security control, or serving the loader a payload that harms.

## What the loader does and does not do

**The loader** (`loader.py`, built as `Kalkylator.exe`):

- makes **one `GET`** with `requests` (`loader.py:147`) to the address of the argument, or of `endpoint.txt` next to the program when that file exists, or else of the endpoint inside the program: five seconds for the connection, ten for the answer. No body, no cookie, no name, nothing of the computer is sent. `requests` reads the proxy settings of the environment (`HTTP_PROXY`, `HTTPS_PROXY`, `NO_PROXY`);
- **serves its payload on an endpoint inside the program**, on `127.0.0.1`, port `8000`, in a thread of its own, from the start of the program until it ends (`start_endpoint()`, `loader.py:102`). While the program runs, anything on the same machine can fetch the payload there. That follows from the code;
- runs the bytes of the answer in its **own process and thread**. The memory is first readable and writable, then readable and executable, never both at once. It does not write into another process and does not inject into one;
- **starts no program of its own**: `loader.py` has no `subprocess` and no `startfile`, and no code of it starts a program. Calculator is started by the shellcode, from inside the loader's process;
- **writes no file and changes no registry**. It reads `endpoint.txt` if that file exists, and the file of `--payload` if one is given; what it writes are lines on the screen;
- installs **nothing** that survives a restart: no persistence. The endpoint listens only while the program runs;
- has **no fallback**: without an answer it writes one `[FAIL ]` line with the reason and ends with exit code 1. It is never silent;
- has **no command channel and no remote access**: the endpoint answers, the loader does not report back;
- is **not signed**.

**The payload.** Without `--payload` the endpoint inside the program serves the demo payload, which `loader.py` holds as hex text (`loader.py:55`). With `--payload <file>` it serves the raw bytes of a file of one's own, unchanged.

**What the loader does that is inherently risky:**

- it **executes the answer without checking it**. Nothing looks at what the bytes do. The loader is only as harmless as its payload: the demo payload is harmless, the tool is not;
- it **changes its own memory to executable and starts a thread in it**. This is the loader technique, the same that malicious loaders use, and a security product is right to flag it;
- it **opens a listening port** on the machine while it runs, and gives the payload to anyone who asks there.

## Supported versions

| Version | Supported |
| --- | --- |
| `0.2.x` | Yes. Version 0.2.0 is the Python loader, published on 2026-12-17; the C programs were removed from the repository on 2026-12-16 |
| `0.1.x` | No. The C programs remain in the git history (commit `830290c` and earlier) and in the release `v0.1.0` |

## Trust boundaries

Everything the loader takes from outside goes through these points. **The answer of the endpoint is run without any check. So whoever controls the endpoint that is asked, or can write `endpoint.txt` next to the program, decides what runs on the computer. And when no address is given, whoever listens on `127.0.0.1:8000` first decides.**

| Input | Who gives it | What the code does with it | Risk that remains |
| --- | --- | --- | --- |
| Address argument | The user | Must start with `http://` or `https://`, else the loader ends with `[FAIL ] Not a valid http:// or https:// address: <address>`. It wins over `endpoint.txt` | None of its own. It names the endpoint |
| `endpoint.txt` (optional; the project ships none) | Whoever can write in the program's folder | `endpoint_file()` (`loader.py:124`) finds the file next to the program, and it is read at every start without an argument: the first line, as UTF-8 with or without the mark of Notepad. The lookup next to a real exe file has never run: the owner's test did not report using one | **Whoever can write in that folder points the loader at another endpoint**, without changing the program file |
| `127.0.0.1:8000`, when no address is given | Whoever listens there first | The loader starts its own endpoint there and asks it. Is the address already taken by another program, the endpoint does not start, nothing is written about it, and the loader asks `http://127.0.0.1:8000/payload` there all the same | **Whoever listens on `127.0.0.1:8000` first decides what the loader runs when no address is given.** This is by the code: the refusal is observed in a test, a fetch from another program there is not tested |
| The answer of the endpoint | Whoever runs the endpoint that is asked | One `GET` (`loader.py:147`). The status must be 200, the answer JSON, the field `payload` text in base64 and not empty. Then the bytes run at once, in the loader's own process | **The endpoint decides what runs, at every start at which it answers.** Nothing checks what the bytes do |
| Requests to the endpoint inside the program | Whoever runs a program on the same machine | `127.0.0.1:8000` answers `GET /payload` with the payload as JSON, to anyone who asks there | While the loader runs, the payload it serves can be read by any program on the machine. With `--payload`, a private payload too |
| The way to the endpoint | The network between the two | `http://` gives no protection on the way. `https://` with a certificate the computer trusts is the only protection. One the computer does not trust ends the loader with `[FAIL ] The certificate of <address> is not trusted by this computer`; the loader has no option to accept it | `https` is not tested |
| Proxy settings of the environment | Whoever sets `HTTP_PROXY`, `HTTPS_PROXY` and `NO_PROXY` | `requests` reads them | Not tested with a proxy |
| `--payload <file>` | The one who starts the loader | The raw bytes of the file are served by the endpoint inside the program, unchanged, and run by the loader byte for byte | For the isolated lab only. Nothing checks the file |
| The build | Python, `requests`, PyInstaller, on a runner of GitHub or on the owner's machine | Packed into the program by PyInstaller (`build-exe.yml`, or `build_exe.py`) | The program is not signed. Whoever holds the file can check it against `SHA256SUMS`: the SHA-256 of `Kalkylator.exe` is `9ed9db79a5ce0403960c10134b477a28a12337beb3c477ab3d30d3f4c6f97652`. That shows that the file is the one built from commit `4178437c78`, not who built it |
| Test bytes | The tests | Six harmless bytes, `mov eax, 42; ret`. The demo payload is never run by a test | None |

## Known security detections

Microsoft Defender's **only observation in this project** is from the C programs: **`Trojan:Win64/Meterpreter.E`**, on 2026-12-06, on `loader.exe` and on the release of 0.1.0. They hold the demo payload as plain bytes. **That says nothing about the Python loader: Defender has not been tested on `loader.py`, on `Kalkylator.exe` or on the package.** What Defender did with the program in the owner's test was not reported.

The detection of the C programs is expected and correct: the file contained shellcode from Metasploit and used the loader technique. It is not a bug and it will not be "fixed". The project does not attempt to evade Defender or any other security product.

Treat every file built with this tool as a detection: keep it in the lab, remove it afterwards, and do not upload it to a public multi-engine scanning service, which publishes the file.

The full analysis, with what is observed and what is not verified, is in [docs/detection-analysis.md](docs/detection-analysis.md).

## GitHub Actions workflows

`.github/workflows/tests.yml` runs `python -m pytest -q -rA` on `ubuntu-latest` and `windows-2025`. It starts on a push of code to `main` and by hand; a push that changes documents only starts nothing. On 2026-12-17, run `50021005106`, both jobs passed: Linux `41 passed, 1 skipped`, Windows `39 passed, 3 skipped`, with the four tests that run six harmless bytes in memory, `mov eax, 42; ret`. The demo payload is never run by a test: on Windows one test skips itself for that reason. Defender on the runner is not read by this workflow.

`.github/workflows/build-exe.yml` builds `Kalkylator.exe` on `windows-2025`, only by hand. It runs `build_exe.py`; the program is not started on the runner. What leaves the runner is the exe file, as the artifact `kalkylator`, and the run log. Both workflows use no secret and may only read the repository.

## What this project will not do

- Evade antivirus or another security control, or help anyone to.
- Build remote access, data collection, persistence or a command channel. The loader asks an endpoint and runs what it answers; it does not report back.
- Add a fallback or run a payload without an answer: the payload comes only from the endpoint that is asked.
- Imitate a specific company's product, icon or document format.
- Hide that it is a training tool. The banner names the tool at every start.
- Run a program on a system without the owner's written permission.

## Licence

No licence has been chosen for the repository. Until one is, all rights are reserved.

## Handling and cleanup

- Build on GitHub, or on a Windows machine that is not the lab machine; test in an isolated virtual machine on an isolated network, with a snapshot.
- Before you start the loader without an address, know what listens on `127.0.0.1:8000` in the lab machine: whatever is there is what it runs.
- Keep the folder of the loader closed to others: whoever can write `endpoint.txt` there chooses the endpoint.
- Run only an endpoint you run yourself, and keep it on the lab machine. The loader runs what the endpoint answers without checking it.
- Use `--payload` in the isolated lab only: while the loader runs, the payload can be fetched from `127.0.0.1:8000` by any program on the machine.
- Add the lab folder to Defender's exclusions before the files arrive, and remove the exclusion afterwards. The steps are in [docs/user-guide.md](docs/user-guide.md#7-test-safely-in-the-lab).
- Remove the unpacked ZIP and any crash dumps when the test is over.

## Responsible use and the law

Running a payload on a computer without permission is unauthorized access. In Sweden that is the crime of dataintrång (Brottsbalken 4 kap. 9 c §), also when the payload is harmless and the purpose is to learn. Other provisions can apply to the use or spreading of malicious code. A school's, an employer's or another person's environment is never a lab.

## Reporting a vulnerability

Please report a security problem in this project privately, and not as a public issue. Open a private security advisory in the repository, or contact the project owner directly.

Examples of what to report:

- an answer of an endpoint, or a line in `endpoint.txt`, that gets past the checks with something other than the bytes of the field `payload`;
- a file that `--payload` reads although it should not;
- a crash, or a build that reports success but produces a broken file;
- a statement in the documentation that claims more than the code does.

Include the version, the operating system, the smallest steps to reproduce the problem with harmless input, and what you expected instead. Do not publish a proof of concept that embeds a real payload.

