# Security Policy

## Scope and intended use

**NorthDetect Loader** is an educational tool for an isolated lab. It builds a 64-bit Windows program that shows a working window while a shellcode payload runs in a thread of the same process. The included demo payload only opens Calculator.

The tool demonstrates the technique that trojans use. It is built to be studied, detected and cleaned up, not to be deployed.

- **Intended use:** your own isolated lab, a course with the teacher's approval, or systems whose owner has given you written permission.
- **Not intended, and not supported:** running a program on a system you do not own or have permission for, sending it to anyone, using it to get past a security control, or building it with a payload that harms.

## What the tool does and does not do

**The built program:**

- runs the payload it is built with in its **own process and thread**. The builder embeds `src/payload_demo.h`, or the bytes of a payload file given with `--payload`, or the bytes that a REST endpoint answers with for `--endpoint`. It does not write into another process and does not inject into one;
- allocates memory as **read-and-write**, copies the payload, then changes it to **read-and-execute**. The memory is never writable and executable at the same time;
- imports **no function for networking, files or the registry**. It opens no connection, writes no file and changes no setting. The only thing that leaves the program is the spreadsheet's **Kopiera rad**, which puts the selected row on the clipboard;
- installs **nothing** that survives a restart, and asks for **no administrator rights**;
- is **not signed**;
- carries an **application manifest** that turns on the Windows theme and declares that the program scales its window itself. It declares no execution level, so the program runs with the rights of the user, as before;
- says in **Hjälp → Om** that it is a training demo from NorthDetect Loader.

A **reference build** (`build_loader.py --reference`) has no payload at all: no shellcode, no payload thread, and none of the loader's memory and thread functions among the imports of its own code. It is used for the examples and for the interface test.

**The tool itself** (`build_loader.py`) makes no network traffic, with one exception: with `--endpoint` it makes one `GET` request with Python's `requests` library (timeout 10 seconds), and that request is its only network traffic. It is made on the build machine, when the program is built. The built program opens no connection, also when its payload came from an endpoint. Certificates are verified, and there is no option to switch that off. Redirects are followed, as `requests` does by default.

**What it does that is inherently risky:**

- it **executes the payload** without checking it. Nothing in the builder or the program looks at what the payload does. The builder embeds the bytes of a file given with `--payload` unchanged, whatever they are, and the bytes of the field `payload` of an endpoint given with `--endpoint` in the same way;
- it **hides** that execution behind a window that looks like another program.

## Supported versions

| Version | Supported |
| --- | --- |
| `0.2.x` | Yes |
| `0.1.x` | No new changes. The payload and the payload thread are the same in 0.2.0 |

## Known security detections

Microsoft Defender detects the demo payload as **`Trojan:Win64/Meterpreter.E`**. This is expected and correct: the file contains shellcode from Metasploit and uses the loader technique. It is not a bug and it will not be "fixed". The project does not attempt to evade Defender or any other security product.

The detection was observed on the simple console loader of step 1, which holds the same payload apart from four bytes, and by the owner on the release of version 0.1.0. The programs of 0.2.0 contain the same payload bytes and were never scanned on Windows.

Treat every file built with this tool as a detection: keep it in the lab, remove it afterwards, and do not upload it to a public multi-engine scanning service, which publishes the file.

The full analysis, with what is observed and what is not verified, is in [docs/detection-analysis.md](docs/detection-analysis.md).

## GitHub Actions workflow

`.github/workflows/windows-reference.yml` builds and starts only programs without payload: the reference programs and `ui_probe.exe`. No test with a payload runs there, nothing with a payload is uploaded, and nothing in the workflow changes Defender or another protection; it only reads Defender's status. The tests of `--endpoint` that run there install `requests` and use endpoints on the loopback address of the runner. It has run: the run of 2026-12-15 after `--endpoint` was added, [run 49606290481](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49606290481), passed every step.

## Trust boundaries

Everything the builder and the program take from outside goes through these points.

| Input | Who gives it | What the code does with it | Risk that remains |
| --- | --- | --- | --- |
| Skin (`--skin`) | The user | Must be one of two names, else the build stops | None |
| File name (`--out`) | The user | Must end in `.exe`, 1 to 40 characters from a fixed set of characters, no Windows device name. The same name goes into the version information and the manifest | The folder is not restricted. The command line overwrites an existing file without asking |
| Icon (`--icon`) | The user | Must exist. Without one, the skin's own icon is used. Compiled by `windres` into the resource section | An invalid file stops the build with the compiler's message |
| Payload (`--payload`) | The user | Must exist and must not be empty. The bytes are embedded unchanged and run when the program starts | The content is never checked. This is arbitrary code execution by design. A wrong file puts its bytes into the program |
| REST endpoint (`--endpoint`) | The user | The address must start with `http://` or `https://`. It cannot be combined with `--payload` or `--reference`; that is checked before any request. One `GET` with `requests`, timeout 10 seconds. The answer must have status 200, be at most 16 MiB, be a JSON object with a string in the field `payload`, and that string must be base64 without line breaks that decodes to bytes that are not empty. The decoded bytes are embedded unchanged and run when the program starts | The content of the payload is never checked, as with `--payload`. The request is the tool's only network traffic, and it is made on the build machine; the built program opens no connection. Certificates are verified, and there is no option to switch that off. Redirects are followed, as `requests` does by default. Endpoints on another machine and `https` were not tested |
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
| `--endpoint` is refused together with `--payload` or `--reference` before any request | `main()` | No request is made for a build that cannot happen |
| Version number and package name come from one place | `__version__` | Documentation, file, manifest and package cannot disagree |
| No menu command opens or saves a file | `create_menu` | The program writes nothing to disk |
| The manifest declares no execution level | `MANIFEST` | The program runs with the user's rights |
| The About box names the tool | `show_about` | Anyone who looks can see that it is a training demo |
| Reference builds compile without the payload thread | `#ifdef DECOY_NO_PAYLOAD` | The interface can be studied and tested without any shellcode |
| The interface test reads the program file before it starts it | `tests/ui_probe.c` | It refuses to start a program that contains the demo payload |

## What this project will not do

- Evade antivirus or another security control, or help anyone to.
- Build remote access, data collection, persistence or a command channel.
- Imitate a specific company's product, icon or document format.
- Hide that it is a training tool. The About box says what the program is.
- Run a program on a system without the owner's written permission.

## Handling and cleanup

- Build on a machine that is not the lab machine; test in an isolated virtual machine with a snapshot.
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

