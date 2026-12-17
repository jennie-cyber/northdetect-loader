# Repository texts and release notes

Prepared and applied for version 0.2.0 on 2026-12-17, after the owner's decisions of 2026-12-16 and 2026-12-17: one loader in Python, with the endpoint inside the program. English is the main language of the project on GitHub, so the repository description and the release notes are written in English. The commands at the end are the record of what was run.

- [Release notes for v0.2.0](#release-notes-for-v020)
- [Repository description](#repository-description)
- [Topics](#topics)
- [Commands for the owner](#commands-for-the-owner)

## Release notes for v0.2.0

The text of the release `v0.2.0` on GitHub. It was applied on 2026-12-17 with `--notes-file`, and applied again on 2026-12-17 after the owner's test, because the section **Verification status** changed.

````markdown
Version 0.2.0 holds **one program, written in Python: `Kalkylator.exe`.** It serves the demo payload on an endpoint inside the program, fetches it from there with the library `requests`, and runs the bytes in its own memory on 64-bit Windows. The demo payload opens Windows' own Calculator and nothing else. **This release replaces the C programs published on 2026-12-15.** They were written in C and had a window of their own. The Python loader has no window and **no fallback**: the payload comes only from the endpoint that is asked, and without an answer the loader writes one line with the reason and ends.

## The package

`northdetect-loader-0.2.0-win64.zip` (12 977 253 bytes, SHA-256 `63b2dea5f2c06c744956a9545866010626a2b67aa7a90399909ef9236f538542`) holds three files:

| File | Size | SHA-256 |
| --- | --- | --- |
| `Kalkylator.exe` | 13 194 016 B | `9ed9db79a5ce0403960c10134b477a28a12337beb3c477ab3d30d3f4c6f97652` |
| `Readme.txt` | 1 700 B | `a45618864a445b070578e37231f73e78affc72086091baf68186462f2780989b` |
| `SHA256SUMS` | 158 B | the checksums of the other two files |

You need no Python: the program carries what it needs. Check the files against `SHA256SUMS` before you run them. The program is not signed.

## Test it in three steps

1. **Download.** Under **Code**, click **Download ZIP**. The folder `windows` in it holds the same three files as the package.
2. **Unpack** the ZIP and open the folder `windows`.
3. **Double-click `Kalkylator.exe`.** One window opens. It shows what happens, in this order: the line of the endpoint inside the program, the request the loader sends to it, the endpoint's line for that request, and the payload it got. Then Windows' own Calculator opens. That Calculator is the shellcode's: fetched from the endpoint with `requests` and run in the loader's own memory. The loader starts no program of its own.

Any other endpoint works too, as long as JSON can be got from it: give its address as the argument, or write it on the first line of a file `endpoint.txt` next to the program. Without an answer the loader writes one `[FAIL ]` line with the reason and ends.

## Before you download on Windows

Microsoft Defender detected the demo payload as `Trojan:Win64/Meterpreter.E` in the C programs that hold it as plain bytes. **This program is built differently and has not been tested with Defender.** The tool does not try to evade antivirus. Exclude an empty lab folder first, unpack into it, and remove the exclusion when you are done. In PowerShell as administrator:

```powershell
Add-MpPreference -ExclusionPath C:\labb
Remove-MpPreference -ExclusionPath C:\labb   # when you are done
```

The program is not signed. Nothing checks what the endpoint answers: run only an endpoint you run yourself, and keep the folder of the loader closed to others. Whoever can write `endpoint.txt` there chooses the endpoint.

## The assignment

The teacher's addition of 2026-12-15, as the owner relayed it: the first assignment is the `requests` library for interacting with an endpoint. Earlier the endpoint was an exact port and IP; now it can be any endpoint, as long as JSON can be got from it. The loader shall run shellcode that is a calc, not start `calc.exe`.

How the loader meets it:

- **The `requests` library.** The loader makes one `GET` with `requests`, to the endpoint inside the program or to any endpoint whose address is given. The endpoint's log shows `python-requests` as its User-Agent.
- **Any endpoint.** The address is the argument, or the first line of `endpoint.txt` next to the loader. Any endpoint works that answers with JSON: `{"payload": "<shellcode in base64>"}`. Changing the address needs no new build.
- **Shellcode that is a calc.** The demo payload is Metasploit `windows/x64/exec` with `CMD=C:\Windows\System32\calc.exe`. It opens Calculator and ends its own thread.
- **Not `calc.exe` started by the loader.** `loader.py` has no `subprocess` and no `startfile`, and no code of it starts a program. The loader starts no program of its own.

## Source and Linux

The source is in the repository: `loader.py` (the loader, with the endpoint and the demo payload inside), `identity.py`, `build_exe.py` and `make_release.py`. It needs Python 3.10 or later and the package `requests`.

```bash
git clone https://github.com/jennie-cyber/northdetect-loader.git
cd northdetect-loader
python3 -m pip install requests
python3 loader.py
```

On Linux the program serves the payload on its own endpoint, fetches it and ends with `[FAIL ] The loader runs on 64-bit Windows only.`: the memory steps need 64-bit Windows. The tests run on Linux: `python3 -m pytest -q` gave `41 passed, 1 skipped` on 2026-12-17.

## Safety

Isolated lab environment only, or systems you have written permission to test. The demo payload is harmless; the loader technique is not. The tool does not try to evade antivirus.

## Verification status

- Observed on Linux, on the Work-VM, on 2026-12-17: the tests give `41 passed, 1 skipped` (42 tests); the program serves the demo payload on its own endpoint, fetches it (296 bytes) and ends before the memory steps, which need Windows.
- Observed on a GitHub Windows runner (Windows Server 2025), on 2026-12-17, from the source: `39 passed, 3 skipped`. The four tests that run six harmless bytes in memory passed, so the memory steps work on Windows: `run()` executes bytes in the loader's own memory and returns the exit code of the thread. The six bytes are harmless bytes, not the demo payload.
- Observed by the owner's test, a manual test in Windows, on 2026-12-17: `Kalkylator.exe` starts and works as it should. The window shows its lines, and Calculator opens, started by the shellcode. The version of Windows, the lines of the window and what Defender did were not reported.
- Not tested: Defender on the Python loader, on the program and on the package; `https` and an endpoint on another machine.
````

## Repository description

What GitHub shows under **About**. It replaced the description of the C version on 2026-12-17 and stays under GitHub's limit of 350 characters (260 characters):

> Educational loader for an isolated lab: a Python loader (Kalkylator.exe) serves a demo payload on an endpoint inside the program, fetches it with the requests library and runs it in its own memory on 64-bit Windows. The demo payload opens Calculator. Lab only.

The command that set it is under [Commands for the owner](#commands-for-the-owner).

## Topics

Suggested topics for the repository: `security`, `education`, `red-team`, `malware-analysis`, `loader`, `shellcode`, `windows`, `python`, `requests`.

## Commands for the owner

These commands did it on 2026-12-17, in the project folder, after the push of the source (commit `4178437c78`), the build of the program on GitHub (run `50016209004`) and the package. The third was run again after the owner's test, to apply the text with its section **Verification status** changed:

```bash
gh release upload v0.2.0 dist/northdetect-loader-0.2.0-win64.zip --clobber
gh release delete-asset v0.2.0 northdetect-loader-0.2.0-reference-win64.zip -y
gh release edit v0.2.0 --notes-file <file with the text above>
gh repo edit jennie-cyber/northdetect-loader --description "Educational loader for an isolated lab: a Python loader (Kalkylator.exe) serves a demo payload on an endpoint inside the program, fetches it with the requests library and runs it in its own memory on 64-bit Windows. The demo payload opens Calculator. Lab only."
```

The upload replaced the C package, `northdetect-loader-0.2.0-win64.zip`, with the new one, which has the same name. The second command removed the reference package of the C version, `northdetect-loader-0.2.0-reference-win64.zip`. The release `v0.1.0` of 2026-12-06 stays as it is: three C programs of the first version.
