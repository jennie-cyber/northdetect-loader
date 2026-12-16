# Repository texts and release notes

Prepared for version 0.2.0 on 2026-12-16, after the owner's decision of that day to rebuild the loader in Python. English is the main language of the project on GitHub, so the repository description and the release notes are written in English. Each text comes with the command that applies it.

**Nothing of this is applied.** Everything waits for the owner's approval: the owner tests the two programs in the Windows VM first and approves the push after that. **The two exe files, `Kalkylator.exe` and `Endpoint.exe`, are not built yet, and the package does not exist yet.** The release text describes the package as it will be when it is made, as described in the [release process](user-guide.md#11-release-process). Until then the release `v0.2.0` on GitHub holds the C package and the reference package of 2026-12-15.

- [Release notes for v0.2.0](#release-notes-for-v020)
- [Repository description](#repository-description)
- [Topics](#topics)
- [Commands for the owner](#commands-for-the-owner)

## Release notes for v0.2.0

The text of the release `v0.2.0`, to be used as it is with `--notes-file`. After the test in the Windows VM, the section **Verification status** must be brought up to date with what was observed, before the text is published.

````markdown
Version 0.2.0 holds **one loader, written in Python**, and a reference endpoint. **The loader is `Kalkylator.exe`.** It fetches shellcode from a REST endpoint with the library `requests` and runs the bytes in its own memory on 64-bit Windows. The demo payload opens Windows' own Calculator and nothing else. **This release replaces the C programs published on 2026-12-15.** They were written in C and had a window of their own. The Python loader has no window and **no fallback**: the payload comes only from the endpoint, and without an answer the loader writes one line with the reason and ends.

## The package

`northdetect-loader-0.2.0-win64.zip` holds five files:

| File | What it is |
| --- | --- |
| `Kalkylator.exe` | The loader: asks the endpoint and runs the shellcode |
| `Endpoint.exe` | The reference endpoint: answers the demo payload as JSON |
| `endpoint.txt` | The address the loader asks: `http://127.0.0.1:8000/payload` |
| `Readme.txt` | English text for the one who downloads the package |
| `SHA256SUMS` | The checksums of the other four files |

You need no Python: each program carries what it needs. Check the files against `SHA256SUMS` before you run them.

## Test it in four steps

1. Under **Code**, click **Download ZIP** and unpack it. The folder `windows` holds the same five files as the package.
2. Open the folder `windows`.
3. Double-click `Endpoint.exe` and leave its window open. It answers with the demo payload.
4. Double-click `Kalkylator.exe`. Its window shows the request, then Calculator opens. That Calculator is the shellcode's: fetched from the endpoint and run in the loader's own memory. The loader starts no program of its own.

The endpoint's window prints one line for every start of the loader: `[INFO ] 127.0.0.1 GET /payload 200 python-requests/<version>`. That line is the sign that the payload came from the endpoint. Without an answer the loader writes one `[FAIL ]` line with the reason and ends.

## Before you download on Windows

Microsoft Defender detected the demo payload as `Trojan:Win64/Meterpreter.E` in the C programs that hold it as plain bytes. **These programs are built differently and have not been tested with Defender.** The tool does not try to evade antivirus. Exclude an empty lab folder first, unpack into it, and remove the exclusion when you are done. In PowerShell as administrator:

```powershell
Add-MpPreference -ExclusionPath C:\labb
Remove-MpPreference -ExclusionPath C:\labb   # when you are done
```

The programs are not signed. Nothing checks what the endpoint answers: run only an endpoint you run yourself, and keep the folder of the loader closed to others. Whoever can write `endpoint.txt` there chooses the endpoint.

## The assignment

The teacher's addition of 2026-12-15, as the owner relayed it: the first assignment is the `requests` library for interacting with an endpoint. Earlier the endpoint was an exact port and IP; now it can be any endpoint, as long as JSON can be got from it. The loader shall run shellcode that is a calc, not start `calc.exe`.

How the loader meets it:

- **The `requests` library.** The loader makes one `GET` with `requests`. The endpoint's log shows `python-requests` as its User-Agent.
- **Any endpoint.** The address is the argument, or the first line of `endpoint.txt` next to the loader. Any endpoint works that answers with JSON: `{"payload": "<shellcode in base64>"}`. Changing the address needs no new build.
- **Shellcode that is a calc.** The demo payload is Metasploit `windows/x64/exec` with `CMD=C:\Windows\System32\calc.exe`. It opens Calculator and ends its own thread.
- **Not `calc.exe` started by the loader.** `loader.py` has no `subprocess` and no `startfile`, and the text `calc.exe` is not in it. The loader starts no program of its own.

## Source and Linux

The source is in the repository: `loader.py` (the loader), `endpoint_server.py` (the reference endpoint), `identity.py`, `build_exe.py` and `make_release.py`. It needs Python 3.10 or later and the package `requests`.

```bash
git clone https://github.com/jennie-cyber/northdetect-loader.git
cd northdetect-loader
python3 -m pip install requests pytest
python3 endpoint_server.py                            # let it run
python3 loader.py                                     # in another terminal; the address from endpoint.txt
```

On Linux the loader fetches the payload and ends with `[FAIL ] The loader runs on 64-bit Windows only.`: the memory steps need 64-bit Windows. The tests run on Linux: `python3 -m pytest -q` gave `40 passed, 1 skipped` on 2026-12-16.

## Safety

Isolated lab environment only, or systems you have written permission to test. The demo payload is harmless; the loader technique is not. The tool does not try to evade antivirus.

## Verification status

- Observed on Linux on 2026-12-16: the tests give `40 passed, 1 skipped`; the loader fetches the demo payload from the reference endpoint, 296 bytes, and ends before the memory steps.
- Expected, not observed: that the loader opens Calculator on Windows. The memory steps have never executed on Windows.
- Not tested: Defender on the Python loader and on the two programs; `https`; an endpoint on another machine; a proxy.
- Licence: none has been chosen for the repository. Until one is, all rights are reserved.
````

## Repository description

What GitHub shows under **About**. It replaces the description of the C version and stays under GitHub's limit of 350 characters (288 characters):

> Educational loader for an isolated lab: a Python loader (Kalkylator.exe) fetches shellcode from any REST endpoint with the requests library and runs it in its own memory on 64-bit Windows. The release holds the loader and a reference endpoint. The demo payload opens Calculator. Lab only.

The command that sets it is under [Commands for the owner](#commands-for-the-owner).

## Topics

Suggested topics for the repository: `security`, `education`, `red-team`, `malware-analysis`, `loader`, `shellcode`, `windows`, `python`, `requests`.

## Commands for the owner

To run after the push, in the project folder, each one with the owner's approval. The two programs are not built yet; the steps before these commands are in the [release process](user-guide.md#11-release-process).

The release `v0.2.0` holds the C package and the reference package. The upload replaces the first, `northdetect-loader-0.2.0-win64.zip`, because the new package has the same name. The second command deletes the other, `northdetect-loader-0.2.0-reference-win64.zip`.

```bash
gh release upload v0.2.0 dist/northdetect-loader-0.2.0-win64.zip --clobber
gh release delete-asset v0.2.0 northdetect-loader-0.2.0-reference-win64.zip -y
gh release edit v0.2.0 --notes-file <file with the text above>
gh repo edit jennie-cyber/northdetect-loader --description "Educational loader for an isolated lab: a Python loader (Kalkylator.exe) fetches shellcode from any REST endpoint with the requests library and runs it in its own memory on 64-bit Windows. The release holds the loader and a reference endpoint. The demo payload opens Calculator. Lab only."
```
