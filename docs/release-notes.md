# Repository texts and release notes

Prepared for version 0.2.0 on 2026-12-15 and applied the same day, after the owner's approval: the repository description, the topics and the release notes of `v0.2.0`. The release notes describe the package as it is on 2026-12-16: the calculator `Kalkylator.exe` with `endpoint.txt`. English is the main language of the project on GitHub, so the repository description and the release notes are written in English. Each text comes with the command that applies it.

- [Repository description](#repository-description)
- [Topics](#topics)
- [Release notes for v0.2.0](#release-notes-for-v020)
- [Release notes for v0.1.0](#release-notes-for-v010)

## Repository description

What GitHub shows under **About**. The description was in Swedish and described version 0.1.0. It was replaced by an English text on 2026-12-15. This text replaced that one on 2026-12-16 (under GitHub's limit of 350 characters):

> Educational loader for an isolated lab: a builder makes a Windows program that looks like a notepad, a spreadsheet or a calculator and runs shellcode in the background. The release holds a working calculator, Kalkylator.exe, that asks a REST endpoint for its payload and otherwise runs the demo payload; both open Calculator. Lab only. (335 characters.)

The command that sets it:

```bash
gh repo edit jennie-cyber/northdetect-loader --description "Educational loader for an isolated lab: a builder makes a Windows program that looks like a notepad, a spreadsheet or a calculator and runs shellcode in the background. The release holds a working calculator, Kalkylator.exe, that asks a REST endpoint for its payload and otherwise runs the demo payload; both open Calculator. Lab only."
```

## Topics

Suggested topics for the repository: `security`, `education`, `red-team`, `malware-analysis`, `loader`, `shellcode`, `windows`, `pe-format`, `mingw-w64`, `python`, `c`.

## Release notes for v0.2.0

Text of the release of version 0.2.0, published on 2026-12-15 with the title `NorthDetect Loader v0.2.0`. The notes say what is new since 0.1.0, because version 0.2.0 had not been published before.

````markdown
Version 0.2.0 is the distribution version. **The program of the package is `Kalkylator.exe`.** It opens its calculator window and **Windows' own Calculator opens every time**: with an endpoint answering, the payload comes from the endpoint; without one, the demo payload in the file runs. To see the fetch, start the reference endpoint first, then the program; the two steps are under Payload from a REST endpoint below. The only sign that the payload came from the endpoint is the line in the endpoint's own window: the program says nothing about which of the two ran. Microsoft Defender detects the demo payload, which this program holds. The builder takes the demo payload that opens Calculator, or a payload file of one's own with `--payload`, for the lab only, or the address of a REST endpoint with `--endpoint`: the program built that way asks the endpoint first and runs the demo payload in the file when nothing answers. The payload and the way it is started are unchanged since 0.1.0.

## Before you download on Windows

Microsoft Defender has detected the demo payload as `Trojan:Win64/Meterpreter.E` in programs that hold it, and removed them. The program of this package holds the demo payload, so the same detection is expected; it was not tested on this file. The tool does not try to evade antivirus. Exclude an empty lab folder first, download into it, and remove the exclusion when you are done:

```powershell
Add-MpPreference -ExclusionPath C:\labb
Remove-MpPreference -ExclusionPath C:\labb   # when you are done
```

## Packages

- **`northdetect-loader-0.2.0-win64.zip`** (56 013 B): `Kalkylator.exe` (the calculator; it asks a REST endpoint for its payload when it starts and otherwise runs the demo payload), `endpoint.txt` (the address it asks), `Readme.txt` and `SHA256SUMS`. The two demonstration programs with the embedded demo payload, `Anteckningar.exe` and `Kalkylark.exe`, are not in the package any more; the builder still makes them.
- `northdetect-loader-0.2.0-reference-win64.zip`: the same three windows without payload, the interface test `ui_probe.exe`, `Readme.txt` and `SHA256SUMS`. It contains no shellcode and needs no exclusion. It is unchanged since 2026-12-15.

| File in the first package | Size | SHA-256 |
| --- | --- | --- |
| `Kalkylator.exe` | 107 520 B | `9ec005ca7ca16c983b1ec9b6f3e30afcca23cef9c5e5670ef9ad1ea33d780d3e` |
| `endpoint.txt` | 30 B | `0117b46ade1a1f83e3e9fea7e03333d8c1fd7bce0a15a497ae7291a011a13cca` |
| `Readme.txt` | 2 794 B | `3a7923097bcf5b98a676cd43aa585d2942605628ba7de3741ea2419d9a635670` |
| `SHA256SUMS` | 160 B | `6f3e6c7e3959fe8265413161c4c0060c6642047ff1af83dea707758fe5df6cc5` |

Check every file against `SHA256SUMS` in the package before you run it. GitHub shows the SHA-256 of each package next to its name; for the packages of this release they are `cd3ee5f6066b042441457e1d4cb54294610e392a48e05c98249c7c230a2cfe26` (`northdetect-loader-0.2.0-win64.zip`) and `82b2a1eef351f99c8badb708fdcdcc5f83b3cbf10f6a9099183c8ed09b151fa8` (`northdetect-loader-0.2.0-reference-win64.zip`).

**The package is also in the repository itself.** On the page of the repository, click **Code** and then **Download ZIP**. The folder `windows` in it holds four files: `Kalkylator.exe`, `endpoint.txt`, `Readme.txt` and `SHA256SUMS`, the same files as the first package.

## Payload from a REST endpoint

The builder takes the address of any REST endpoint that answers with JSON, with `--endpoint`. The program built that way holds the demo payload as a fallback: **every time it starts, it reads the address from `endpoint.txt` in its own folder and asks the endpoint itself**, with one `GET`, expects HTTP status 200 and the document `{"payload": "<shellcode in base64>"}`, and runs the bytes it gets. When no endpoint answers, it runs the demo payload in the file. The window, the calculator, opens first. When `endpoint.txt` is missing or does not hold one valid address, the program uses the address from the build, `http://127.0.0.1:8000/payload`. So any endpoint can be used without a new build: the address goes into `endpoint.txt`.

The program works without the endpoint, but the assignment is about the endpoint, so start the reference endpoint to see the fetch. It needs Python 3 and nothing else. In a terminal in the unpacked folder:

```text
python endpoint_server.py          (the window stays open; close it with Ctrl+C)
```

Then double-click `Kalkylator.exe` in the same folder. Its own calculator window opens, and shortly after it the payload opens Windows' Calculator. That happens with and without the endpoint.

`endpoint.txt` in the package holds `http://127.0.0.1:8000/payload`. While the program runs, the endpoint's window prints one line per start: `[INFO ] <client address> GET /payload 200`. **That line is the only sign that the payload came from the endpoint**; the program says nothing about which of the two ran. Without that line the program did not reach the endpoint, and the demo payload in the file ran instead: check the address in `endpoint.txt` and that the endpoint runs.

**An endpoint on another machine:** start the endpoint there with `python3 endpoint_server.py --host <that machine's address>`, and put `http://<that address>:8000/payload` on the first line of `endpoint.txt`. No new build. Only `127.0.0.1` was used in the build and the tests, on Linux; an endpoint on another machine was not run.

Nothing checks what the endpoint answers, so run only an endpoint you run yourself, on the lab machine. Whoever can write in the program's folder can point it at another endpoint. `--endpoint` cannot be combined with `--payload` or `--reference`, and it is on the command line only.

**Not verified:** the endpoint program, `Kalkylator.exe`, has never been run, with an endpoint answering or without one, and the fallback has never run anywhere; it follows from the source code. Reading `endpoint.txt` has not run on Windows either. In the owner's two tests of the previous build on 2026-12-15, which had no fallback, the window opened and Calculator did not; the second time the endpoint was not running.

## Linux

```bash
wget https://github.com/jennie-cyber/northdetect-loader/releases/download/v0.2.0/northdetect-loader-0.2.0-win64.zip
wget https://github.com/jennie-cyber/northdetect-loader/archive/refs/heads/main.zip   # the ZIP under Code: the program in windows/, the builder and its source
git clone https://github.com/jennie-cyber/northdetect-loader.git   # the builder and its source, to build on Linux
```

The repository is public, so the links work without an account. The GitHub CLI works too: `gh release download v0.2.0 -R jennie-cyber/northdetect-loader`.

## What is new since 0.1.0

- The programs have the look of a current Windows program: Windows theme, system font, an icon of their own, a menu bar whose commands work, and a status bar. Sharp at every display scale.
- Reference programs without payload, for looking at and testing the interface.
- The payload from a REST endpoint, with `--endpoint`: the built program fetches it when it starts and runs it; the builder needs no package beyond Python's standard library.
- An automated interface test, `ui_probe.exe`.
- A third skin, a calculator (`--skin calc`), with a display, twenty keys, the four operations and **Kopiera resultat**. It is the window of the program in the package.
- A README with the sections Project Overview, Architecture, Project Structure, System Requirements, Installation, How the Loader Demonstration Works, Command-Line Interface, Python argparse, Verified Benign Usage Examples, Testing, Security Considerations, Limitations and Licensing, with a table of every argument and the actual help text.
- A banner with a compass rose, colours and a help menu in English and Swedish (`--lang sv`) on the command line of the builder and the packaging script.

## Safety

Isolated lab environment only, or systems you have written permission to test. The payload is harmless; the loader technique is not. The tool does not try to evade antivirus.

## Verification status

Building and the automated tests are verified on Linux (2026-12-16): 76 passed, 3 skipped; without the tests with a payload (`-m "not payload"`): 66 passed, 3 skipped, 10 deselected. On a GitHub Windows runner (Windows Server 2025), 69 passed and 10 were deselected in [run 49767184399](https://github.com/jennie-cyber/northdetect-loader/actions/runs/49767184399) on 2026-12-16, the reference package's four checksums matched, and the interface test passed for the three reference programs: 24, 21 and 30 checks, 0 failed. The workflow ran ten times on 2026-12-15 and twice on 2026-12-16; the last run passed every step. On 2026-12-15 the owner started both demonstration programs on a Windows machine: both opened Calculator. The builder still makes these two programs, but they are not in the package any more, and that test is not a test of the endpoint program: it has not been run on Windows. The loader runs shellcode; the program's own code starts no program. The results are in `docs/test-matrix.md` and `docs/test-results.md`.

## Questions for the teacher

The open questions are listed in `docs/assignment-requirements.md`. One more for this release: the endpoint program has not been run on Windows. Is a run by the owner in the lab VM enough, or shall the prepared workflow `windows-endpoint.yml` run on GitHub's Windows runner? The demo payload in the program would run on the runner if the fetch failed, so that needs the owner's explicit acceptance.
````

The text above was published with the release on 2026-12-15 and updated the same day with the results of the GitHub Windows runner, with the folder `windows` and with the result of the owner's manual test, and with the payload from a REST endpoint. The text is published again in the evening of 2026-12-15, because the package now holds one program with `endpoint.txt` (`gh release edit v0.2.0 --notes-file <file>`), and once more late in the evening, because that program is now the calculator `Kalkylator-endpoint.exe`. The text above is published on 2026-12-16, the same way, because the program is now `Kalkylator.exe`, which holds the demo payload as a fallback; the package on the release was replaced the same day, and the description under **About** was replaced with the one above.

The command that first published the release, on 2026-12-15:

```bash
gh release create v0.2.0 dist/northdetect-loader-0.2.0-win64.zip dist/northdetect-loader-0.2.0-reference-win64.zip --title "NorthDetect Loader v0.2.0" --notes-file <file with the text above>
```

## Release notes for v0.1.0

The existing release `v0.1.0` has its notes in Swedish. English version:

```markdown
First version.

- Three skins: Anteckningar (a notepad), Textredigerare (a text editor, office-like) and Kalkylark (a spreadsheet, office-like).
- The demo payload opens Calculator and is harmless.
- The package holds three exe files for 64-bit Windows, `Readme.txt` and `SHA256SUMS`.

Isolated lab environment only. Microsoft Defender detects the demo payload as `Trojan:Win64/Meterpreter.E`.
```

One sentence differs from the Swedish original on purpose. The original says that Defender detects "the files". What was observed, on 2026-12-06, is the detection on a build with this demo payload. On 2026-12-08 the owner saw the detection on this release too. The three programs of the release were not scanned one by one. The English notes therefore say "the demo payload".

After approval:

```bash
gh release edit v0.1.0 -R jennie-cyber/northdetect-loader --notes-file <file with the English notes>
```
