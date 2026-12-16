# Security Policy

## Scope and intended use

**NorthDetect Loader** is an educational tool for an isolated lab. It is **one loader, written in Python** (`loader.py`), that fetches shellcode from a REST endpoint with the library `requests` and runs the bytes in its own memory on 64-bit Windows. For the release it is built with PyInstaller into two Windows programs: `Kalkylator.exe`, the loader, and `Endpoint.exe`, the reference endpoint. The included demo payload only opens Calculator.

**The two programs are not built yet, and nothing is published yet.** The owner tests them in the Windows VM first and approves the push after that. This policy describes the code as it is on 2026-12-16: `run()`, the part that runs the payload, has never executed anywhere, and Defender has not been run on the Python loader.

The tool demonstrates the technique that trojans use. It is built to be studied, detected and cleaned up, not to be deployed.

- **Intended use:** your own isolated lab, a course with the teacher's approval, or systems whose owner has given you written permission.
- **Not intended, and not supported:** running a program on a system you do not own or have permission for, sending it to anyone, using it to get past a security control, or serving the loader a payload that harms.

## What the loader does and does not do

**The loader** (`loader.py`, built as `Kalkylator.exe`):

- makes **one `GET`** with `requests` to the address of the argument, or of `endpoint.txt` next to the program (`loader.py:72`): five seconds for the connection, ten for the answer. No body, no cookie, no name, nothing of the computer is sent. `requests` reads the proxy settings of the environment (`HTTP_PROXY`, `HTTPS_PROXY`, `NO_PROXY`);
- runs the bytes of the answer in its **own process and thread**. The memory is first readable and writable, then readable and executable, never both at once. It does not write into another process and does not inject into one;
- **starts no program of its own**: `loader.py` has no `subprocess` and no `startfile`, and the text `calc.exe` is not in it. Calculator is started by the shellcode, from inside the loader's process;
- **writes no file and changes no registry**. It reads one file, `endpoint.txt`; what it writes are lines on the screen;
- installs **nothing** that survives a restart: no persistence;
- has **no fallback**: without an answer it writes one `[FAIL ]` line with the reason and ends with exit code 1. It is never silent;
- has **no command channel and no remote access**: the endpoint answers, the loader does not report back;
- is **not signed**.

**The reference endpoint** (`endpoint_server.py`, built as `Endpoint.exe`) needs no third-party module. It answers a payload as JSON on `/payload`, logs every request before it answers, and holds the demo payload as hex text (`endpoint_server.py:32`). With `--payload <file>` it serves the raw bytes of a file of one's own, unchanged.

**What the loader does that is inherently risky:**

- it **executes the answer without checking it**. Nothing looks at what the bytes do. The loader is only as harmless as its payload: the demo payload is harmless, the tool is not;
- it **changes its own memory to executable and starts a thread in it**. This is the loader technique, the same that malicious loaders use, and a security product is right to flag it.

## Supported versions

| Version | Supported |
| --- | --- |
| `0.2.x` | Yes. Version 0.2.0 is being rebuilt as the Python loader; the C programs were removed from the repository on 2026-12-16 |
| `0.1.x` | No. The C programs remain in the git history (commit `830290c` and earlier) |

## Trust boundaries

Everything the loader takes from outside goes through these points. **The answer of the endpoint is run without any check. So whoever controls the endpoint, or can write `endpoint.txt` next to the program, decides what runs on the computer.**

| Input | Who gives it | What the code does with it | Risk that remains |
| --- | --- | --- | --- |
| Address argument | The user | Must start with `http://` or `https://`, else the loader ends with `[FAIL ] Not a valid http:// or https:// address: <address>`. It wins over `endpoint.txt` | None of its own. It names the endpoint |
| `endpoint.txt` | Whoever can write in the program's folder | `endpoint_file()` (`loader.py:48`) finds the file next to the program, and it is read at every start without an argument: the first line, as UTF-8 with or without the mark of Notepad | **Whoever can write in that folder points the loader at another endpoint**, without changing the program file |
| The answer of the endpoint | Whoever runs the endpoint | One `GET` (`loader.py:72`). The status must be 200, the answer JSON, the field `payload` text in base64 and not empty. Then the bytes run at once, in the loader's own process | **The endpoint decides what runs, at every start at which it answers.** Nothing checks what the bytes do |
| The way to the endpoint | The network between the two | `http://` gives no protection on the way. `https://` with a certificate the computer trusts is the only protection. One the computer does not trust ends the loader with `[FAIL ] The certificate of <address> is not trusted by this computer`; the loader has no option to accept it | `https` is not tested |
| Proxy settings of the environment | Whoever sets `HTTP_PROXY`, `HTTPS_PROXY` and `NO_PROXY` | `requests` reads them | Not tested with a proxy |
| `--payload <file>` of the reference endpoint | The one who starts the endpoint | The raw bytes of the file are served as the payload, unchanged, and run by the loader byte for byte | For the isolated lab only. Nothing checks the file |
| Python, `requests`, PyInstaller | The build machine | Packed into the two programs by PyInstaller | The programs are unsigned and not built yet. Nothing checks what is packed into them |
| Test bytes | The tests | Six bytes, `mov eax, 42; ret`. The demo payload is fetched over HTTP on the loopback address and compared as bytes, never run | None |

## Known security detections

Microsoft Defender's **only observation in this project** is from the C programs: **`Trojan:Win64/Meterpreter.E`**, on 2026-12-06, on `loader.exe` and on the release of 0.1.0. They hold the demo payload as plain bytes. **That says nothing about the Python loader: Defender has not been run on `loader.py`, on `Kalkylator.exe` or on `Endpoint.exe`.**

The detection of the C programs is expected and correct: the file contained shellcode from Metasploit and used the loader technique. It is not a bug and it will not be "fixed". The project does not attempt to evade Defender or any other security product.

Treat every file built with this tool as a detection: keep it in the lab, remove it afterwards, and do not upload it to a public multi-engine scanning service, which publishes the file.

The full analysis, with what is observed and what is not verified, is in [docs/detection-analysis.md](docs/detection-analysis.md).

## GitHub Actions workflow

`.github/workflows/tests.yml` runs `python -m pytest -q -rA` on `ubuntu-2025` and `windows-2025`. It starts on a push to `main` and by hand, and it has not run yet: it runs when the owner pushes. Nothing is built with PyInstaller there. The two tests that run bytes in memory use six harmless bytes, `mov eax, 42; ret`. The demo payload is never run by a test: it is fetched over HTTP on the loopback address and compared as bytes. On Windows three tests skip themselves, so that the demo payload is not run there.

## What this project will not do

- Evade antivirus or another security control, or help anyone to.
- Build remote access, data collection, persistence or a command channel. The loader asks an endpoint and runs what it answers; it does not report back.
- Add a fallback or a payload in the program file: the payload comes only from the endpoint.
- Imitate a specific company's product, icon or document format.
- Hide that it is a training tool. The banner names the tool at every start.
- Run a program on a system without the owner's written permission.

## Licence

No licence has been chosen for the repository. Until one is, all rights are reserved.

## Handling and cleanup

- Build the two programs on a Windows machine that is not the lab machine; test in an isolated virtual machine on an isolated network, with a snapshot.
- Keep the folder of the loader closed to others: whoever can write `endpoint.txt` there chooses the endpoint.
- Run only an endpoint you run yourself, and keep it on the lab machine. The loader runs what the endpoint answers without checking it.
- Use `--payload` on the reference endpoint in the isolated lab only.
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

