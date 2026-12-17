# Repository texts and release notes

Prepared for version 0.2.0. The state of the project described here is that of 2026-12-17, after the owner's decisions of 2026-12-16 and 2026-12-17: one loader in Python, with the endpoint inside the program. English is the main language of the project on GitHub, so the repository description and the release notes are written in English. Each text comes with the command that applies it.

**Nothing of this is applied.** Everything waits for the owner's approval: the owner tests the program in the Windows VM first and approves the push after that. **The program, `Kalkylator.exe`, is not built yet, and the package does not exist yet.** The release text describes the package as it will be when it is made, as described in the [release process](user-guide.md#11-release-process). Until then the release `v0.2.0` on GitHub holds the C package and the reference package of 2026-12-15.

- [Release notes for v0.2.0](#release-notes-for-v020)
- [Repository description](#repository-description)
- [Topics](#topics)
- [Commands for the owner](#commands-for-the-owner)

## Release notes for v0.2.0

The text of the release `v0.2.0`, to be used as it is with `--notes-file`. After the test in the Windows VM, the section **Verification status** and the lines the window is said to show must be brought up to date with what was observed, before the text is published.

````markdown
Version 0.2.0 holds **one program, written in Python: `Kalkylator.exe`.** It serves the demo payload on an endpoint inside the program, fetches it from there with the library `requests`, and runs the bytes in its own memory on 64-bit Windows. The demo payload opens Windows' own Calculator and nothing else. **This release replaces the C programs published on 2026-12-15.** They were written in C and had a window of their own. The Python loader has no window and **no fallback**: the payload comes only from the endpoint that is asked, and without an answer the loader writes one line with the reason and ends.

## The package

`northdetect-loader-0.2.0-win64.zip` holds three files:

| File | What it is |
| --- | --- |
| `Kalkylator.exe` | The loader, with the endpoint and the demo payload inside |
| `Readme.txt` | English text for the one who downloads the package |
| `SHA256SUMS` | The checksums of the other two files |

You need no Python: the program carries what it needs. Check the files against `SHA256SUMS` before you run them.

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

- Observed on Linux on 2026-12-17: the tests give `41 passed, 1 skipped`; the program serves the demo payload on its own endpoint, fetches it (296 bytes) and ends before the memory steps.
- Expected, not observed: that the program opens Calculator on Windows. The memory steps have never executed on Windows.
- Not tested: Defender on the Python loader and on the program; a fetch from another program that has taken `127.0.0.1:8000`; `https`; an endpoint on another machine; a proxy.
- Licence: none has been chosen for the repository. Until one is, all rights are reserved.
````

## Repository description

What GitHub shows under **About**. It replaces the description of the C version and stays under GitHub's limit of 350 characters (260 characters):

> Educational loader for an isolated lab: a Python loader (Kalkylator.exe) serves a demo payload on an endpoint inside the program, fetches it with the requests library and runs it in its own memory on 64-bit Windows. The demo payload opens Calculator. Lab only.

The command that sets it is under [Commands for the owner](#commands-for-the-owner).

## Topics

Suggested topics for the repository: `security`, `education`, `red-team`, `malware-analysis`, `loader`, `shellcode`, `windows`, `python`, `requests`.

## Commands for the owner

To run after the push, in the project folder, each one with the owner's approval. The program is not built yet; the steps before these commands are in the [release process](user-guide.md#11-release-process).

The release `v0.2.0` holds the C package and the reference package. The upload replaces the first, `northdetect-loader-0.2.0-win64.zip`, because the new package has the same name. The second command deletes the other, `northdetect-loader-0.2.0-reference-win64.zip`.

```bash
gh release upload v0.2.0 dist/northdetect-loader-0.2.0-win64.zip --clobber
gh release delete-asset v0.2.0 northdetect-loader-0.2.0-reference-win64.zip -y
gh release edit v0.2.0 --notes-file <file with the text above>
gh repo edit jennie-cyber/northdetect-loader --description "Educational loader for an isolated lab: a Python loader (Kalkylator.exe) serves a demo payload on an endpoint inside the program, fetches it with the requests library and runs it in its own memory on 64-bit Windows. The demo payload opens Calculator. Lab only."
```
