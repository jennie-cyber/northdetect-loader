# Security Policy

## Scope and intended use

**NorthDetect Loader** is an educational tool for an isolated lab. It builds a 64-bit Windows program that shows a working window while a shellcode payload runs in a thread of the same process. The included demo payload only opens Calculator.

The tool demonstrates the technique that trojans use. It is built to be studied, detected and cleaned up, not to be deployed.

- **Intended use:** your own isolated lab, a course with the teacher's approval, or systems whose owner has given you written permission.
- **Not intended, and not supported:** running a program on a system you do not own or have permission for, sending it to anyone, using it to get past a security control, or building it with a payload that harms.

## What the tool does and does not do

**The built program:**

- runs the payload it is built with in its **own process and thread**. The builder embeds `src/payload_demo.h` or the bytes of a payload file given with `--payload`. A program built with `--endpoint` runs shellcode every time too: its payload thread fetches the bytes from the endpoint when the program starts, and when no endpoint answers it runs the demo payload that is in the file. It does not write into another process and does not inject into one;
- allocates memory as **read-and-write**, copies the payload, then changes it to **read-and-execute**. The memory is never writable and executable at the same time;
- imports **no function for writing files or for the registry**. A program built without `--endpoint` also imports no file function for reading and no function for networking, and it opens no connection. A program built with `--endpoint` imports `WINHTTP.dll`, makes one connection, to the endpoint, each time it starts (see the next section), and imports four file functions to read `endpoint.txt`: `GetModuleFileNameW`, `CreateFileW`, `ReadFile` and `CloseHandle`. `WriteFile` is not in its import table. The program writes no file and changes no setting. The only thing that leaves the window is text on the clipboard: the spreadsheet's **Kopiera rad** puts the selected row there, and the calculator's **Kopiera resultat** puts what the display shows, through the same `copy_text_to_clipboard()`;
- installs **nothing** that survives a restart, and asks for **no administrator rights**;
- is **not signed**;
- carries an **application manifest** that turns on the Windows theme and declares that the program scales its window itself. It declares no execution level, so the program runs with the rights of the user, as before;
- says in **Hjälp → Om** that it is a training demo from NorthDetect Loader.

A **reference build** (`build_loader.py --reference`) has no payload at all: no shellcode, no payload thread, and none of the loader's memory and thread functions among the imports of its own code. It is used for the examples and for the interface test.

**The tool itself** (`build_loader.py`) makes no network traffic. It needs no Python package beyond the standard library and Tk. With `--endpoint` it checks the address and writes it into the program; nothing is fetched at build time.

**The endpoint program.** A program built with `--endpoint URL` always runs shellcode: what the endpoint answers when something answers, otherwise the demo payload in the file. The address of the command line is the fallback for when `endpoint.txt` is missing or invalid. Every time it starts, its payload thread reads `endpoint.txt` in the program's own folder: one line with an `http://` or `https://` address of ASCII characters, at most 2047 characters. The thread sends one `GET` to that address with Windows' own WinHTTP, reads the JSON answer, takes the field `payload` as base64 and runs the bytes, unchecked, through the same five memory steps. When no endpoint answers, the program says nothing and runs the demo payload from the file instead; the only sign of a fetched payload is the line in the endpoint's own window. `https` with a certificate the machine does not trust fails, and there is no option that ignores certificate errors. The request carries the User-Agent `NorthDetect Loader/0.2.0` and nothing of the computer. There is still no command channel, no remote access to the computer and nothing that sends data from it: the endpoint answers, the program does not report back.

**What it does that is inherently risky:**

- it **executes the payload** without checking it. Nothing in the builder or the program looks at what the payload does. The builder embeds the bytes of a file given with `--payload` unchanged, whatever they are, and the endpoint program runs whatever the endpoint answers, every time it starts, or the demo payload in the file when nothing answers;
- it **hides** that execution behind a window that looks like another program.

## Supported versions

| Version | Supported |
| --- | --- |
| `0.2.x` | Yes |
| `0.1.x` | No new changes. The payload and the payload thread are the same in 0.2.0 |

## Known security detections

Microsoft Defender detects the demo payload as **`Trojan:Win64/Meterpreter.E`**. This is expected and correct: the file contains shellcode from Metasploit and uses the loader technique. It is not a bug and it will not be "fixed". The project does not attempt to evade Defender or any other security product.

The detection was observed on the simple console loader of step 1, which holds the same payload apart from four bytes, and by the owner on the release of version 0.1.0. The programs of 0.2.0 contain the same payload bytes and were never scanned on Windows.

Treat every file built with this tool as a detection: keep it in the lab, remove it afterwards, and do not upload it to a public multi-engine scanning service, which publishes the file. Defender was not run on the endpoint program `Kalkylator.exe` either. It holds the same payload bytes as the programs in which Defender reported `Trojan:Win64/Meterpreter.E`, so the same detection is expected; it is not tested on this file.

The full analysis, with what is observed and what is not verified, is in [docs/detection-analysis.md](docs/detection-analysis.md).

## GitHub Actions workflow

`.github/workflows/windows-reference.yml` builds and starts only programs without payload: the reference programs and `ui_probe.exe`. No test with a payload runs there, nothing with a payload is uploaded, and nothing in the workflow changes Defender or another protection; it only reads Defender's status. The tests of `--endpoint` that run there need no package beyond `pytest`: they compile the JSON and base64 reader and the check of `endpoint.txt` in plain C, and check the address. The tests that build a program with the payload, the endpoint program of the package included, carry the marker `payload` and are deselected there. The workflow ran ten times on 2026-12-15 and twice on 2026-12-16; the last one, [run 49767184399](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49767184399), passed every step.

`.github/workflows/windows-endpoint.yml` would build and start an endpoint program on the runner with two harmless one- and two-byte answers. It is prepared and has not run. Since the program holds the demo payload as a fallback, it would run that payload on the runner if the fetch failed, so the workflow needs the owner's explicit acceptance before it runs.

## Trust boundaries

Everything the builder and the program take from outside goes through these points.

| Input | Who gives it | What the code does with it | Risk that remains |
| --- | --- | --- | --- |
| Skin (`--skin`) | The user | Must be one of three names (`notes`, `sheet`, `calc`), else the build stops | None |
| File name (`--out`) | The user | Must end in `.exe`, 1 to 40 characters from a fixed set of characters, no Windows device name. The same name goes into the version information and the manifest | The folder is not restricted. The command line overwrites an existing file without asking |
| Icon (`--icon`) | The user | Must exist. Without one, the skin's own icon is used. Compiled by `windres` into the resource section | An invalid file stops the build with the compiler's message |
| Payload (`--payload`) | The user | Must exist and must not be empty. The bytes are embedded unchanged and run when the program starts | The content is never checked. This is arbitrary code execution by design. A wrong file puts its bytes into the program |
| REST endpoint (`--endpoint`) | The user | The address is checked before anything is built: `http://` or `https://`, a host, a port that is a number, ASCII only, no whitespace, quotation marks or backslashes, at most 2048 characters. It cannot be combined with `--payload` or `--reference`. The address is written into the program as the fallback; nothing is fetched at build time | None open. To change the address, edit `endpoint.txt`; no new build is needed |
| `endpoint.txt` | Whoever can write in the program's folder | `endpoint_from_file()` reads the file next to the program at every start. `endpoint_address()` in `src/endpoint_decode.h` accepts one line with an `http://` or `https://` address of ASCII characters from `!` to `~`, at most 2047 characters; a UTF-8 byte order mark, and spaces and line breaks around the address, are allowed. Anything else, or no file: the address from the build is used | **Whoever can write in that folder can point the program at another endpoint**, without changing the program file. A wrong address looks like no endpoint: the fetch fails silently and the demo payload in the file runs instead. The program reads this one file and writes nothing |
| The answer of the endpoint (`--endpoint`) | Whoever runs the endpoint | The built program contacts the endpoint every time it starts: one `GET` with WinHTTP (timeouts 5, 5, 10 and 10 seconds, at most 16 MiB read, status 200 required), the first key `payload` of the JSON read as a string, the base64 decoded, and the bytes run at once, unchecked, in the program's own process. When anything fails the program says nothing and runs the demo payload in the file instead | **The endpoint decides what runs on the computer, at every start at which it answers.** Nothing checks the bytes. `https` with a certificate the machine does not trust fails; there is no option that ignores certificate errors, on purpose. The request carries the User-Agent `NorthDetect Loader/0.2.0` and nothing of the computer. No command channel, no remote access and nothing that sends data from the computer is built. The endpoint program `Kalkylator.exe` has not been run on Windows, and the fallback has not run anywhere |
| Manifest | The builder, from the file name and the version | Written as a resource | No input of its own |
| Compiler | The `PATH` of the build machine | The first `x86_64-w64-mingw32-gcc` and `windres`, then `gcc` and `windres`, found on the `PATH` | A replaced tool on the `PATH` would be run |
| Compiler output | The tool chain | Captured; the last 1 500 characters are shown on error | May contain paths of the temporary folder. No secrets are involved |
| Menu commands, text, clipboard | The user of the built program | Act on the text in the window and on the clipboard | No command reads or writes a file |
| `--reference` | The user | Builds the window without payload. It cannot be combined with `--payload` or `--endpoint` | None open |
| Interface test (`ui_probe.exe`) | The user who tests | Reads the program file first and refuses to start one that contains the demo payload | Starts only reference programs |
| GitHub workflow | The project owner, who starts it by hand | Runs the tests without payload, the reference package and the interface test | Nothing with a payload is built or uploaded. The keyboard checks can be skipped where there is no interactive desktop |

## Security-relevant decisions in the code

| Decision | Where | Why |
| --- | --- | --- |
| Memory is first writable, then executable, never both | `payload_thread` | A basic rule for code that must be executable |
| The compiler is started with an argument list, without a shell | `_run()` | A file name cannot be read as a shell command |
| The build runs in a private temporary folder that is removed afterwards | `build()` | The payload header does not stay on disk |
| Errors that the user can fix stop with a plain message | `BuildError` | No traceback, no partial file to guess about |
| The payload is never executed by the builder | `build()` | Building a program is not running it |
| `--endpoint` is refused together with `--payload` or `--reference`, and a bad address is refused, before anything is built | `main()`, `endpoint_url()` | Nothing is built for a command line that cannot be right |
| The endpoint program ignores certificate errors never | `endpoint_payload()` | A program that runs what an endpoint answers must at least know whom it asks |
| Version number and package name come from one place | `__version__` | Documentation, file, manifest and package cannot disagree |
| No menu command opens or saves a file | `create_menu` | The program writes nothing to disk |
| The endpoint program reads one file, `endpoint.txt` in its own folder, and writes none | `endpoint_from_file()` in `src/decoy_loader.c`; `WriteFile` is not in the import table | The address can be changed without a new build; the program leaves nothing on disk |
| The manifest declares no execution level | `MANIFEST` | The program runs with the user's rights |
| The About box names the tool | `show_about` | Anyone who looks can see that it is a training demo |
| Reference builds compile without the payload thread | `#ifdef DECOY_NO_PAYLOAD` | The interface can be studied and tested without any shellcode |
| The interface test reads the program file before it starts it | `tests/ui_probe.c` | It refuses to start a program that contains the demo payload |

## What this project will not do

- Evade antivirus or another security control, or help anyone to.
- Build remote access, data collection, persistence or a command channel. The endpoint program asks an endpoint and runs what it answers; it does not report back.
- Imitate a specific company's product, icon or document format.
- Hide that it is a training tool. The About box says what the program is.
- Run a program on a system without the owner's written permission.

## Handling and cleanup

- Build on a machine that is not the lab machine; test in an isolated virtual machine with a snapshot.
- Keep the folder of the endpoint program closed to others: whoever can write `endpoint.txt` there chooses the endpoint.
- Run only an endpoint you run yourself, and keep it on the lab machine. The endpoint program runs what the endpoint answers without checking it, and the demo payload in the file when nothing answers.
- Add the lab folder to Defender's exclusions only for the test, and remove the exclusion afterwards. The steps are in [docs/user-guide.md](docs/user-guide.md).
- Remove built programs, the unpacked ZIP and any crash dumps when the test is over.
- Test the interface with the reference package (`python3 make_release.py --reference`). It contains no shellcode and needs no antivirus exclusion.

## Responsible use and the law

Running a hidden payload on a computer without permission is unauthorized access. In Sweden that is the crime of dataintrång (Brottsbalken 4 kap. 9 c §), also when the payload is harmless and the purpose is to learn. Other provisions can apply to the use or spreading of malicious code. A school's, an employer's or another person's environment is never a lab.

## Reporting a vulnerability

Please report a security problem in this project privately, and not as a public issue. Open a private security advisory in the repository, or contact the project owner directly.

Examples of what to report:

- a file name or path that gets past the validation, or writes outside the chosen folder;
- data that ends up in a built program that should not be there, for example through the icon or the resource script;
- a crash, or a build that reports success but produces a broken file;
- a statement in the documentation that claims more than the code does.

Include the version, the operating system, the smallest steps to reproduce the problem with harmless input, and what you expected instead. Do not publish a proof of concept that embeds a real payload.

