# Repository texts and release notes

Prepared for version 0.2.0 on 2026-12-15 and applied the same day, after the owner's approval: the repository description, the topics and the release notes of `v0.2.0`. English is the main language of the project on GitHub, so the repository description and the release notes are written in English. Each text comes with the command that applies it.

- [Repository description](#repository-description)
- [Topics](#topics)
- [Release notes for v0.2.0](#release-notes-for-v020)
- [Release notes for v0.1.0](#release-notes-for-v010)

## Repository description

What GitHub shows under **About**. The description was in Swedish and described version 0.1.0. It was replaced by this text on 2026-12-15 (English, under GitHub's limit of 350 characters):

> Educational loader for an isolated lab: a builder that creates 64-bit Windows programs looking like a notepad or a spreadsheet, while the demo payload opens Calculator in the background. The builder also takes a payload file of one's own, for the lab only. Reference builds without payload are included. Isolated lab only.

The command that set it:

```bash
gh repo edit jennie-cyber/northdetect-loader --description "Educational loader for an isolated lab: a builder that creates 64-bit Windows programs looking like a notepad or a spreadsheet, while the demo payload opens Calculator in the background. The builder also takes a payload file of one's own, for the lab only. Reference builds without payload are included. Isolated lab only."
```

## Topics

Suggested topics for the repository: `security`, `education`, `red-team`, `malware-analysis`, `loader`, `shellcode`, `windows`, `pe-format`, `mingw-w64`, `python`, `c`.

## Release notes for v0.2.0

Text of the release of version 0.2.0, published on 2026-12-15 with the title `NorthDetect Loader v0.2.0`. The notes say what is new since 0.1.0, because version 0.2.0 had not been published before.

````markdown
Version 0.2.0 is the distribution version: the builder takes the demo payload that opens Calculator, or a payload file of one's own with `--payload`, for the lab only. There are two programs. The payload and the way it is started are unchanged since 0.1.0.

## Before you download on Windows

Microsoft Defender detects the demo payload as `Trojan:Win64/Meterpreter.E` and removes the files. The tool does not try to evade antivirus. Exclude an empty lab folder first, download into it, and remove the exclusion when you are done:

```powershell
Add-MpPreference -ExclusionPath C:\labb
Remove-MpPreference -ExclusionPath C:\labb   # when you are done
```

## Packages

- **`northdetect-loader-0.2.0-win64.zip`**: `Anteckningar.exe` and `Kalkylark.exe`, `Readme.txt` and `SHA256SUMS`. Unpack it and double-click a program: its window opens, and Calculator starts.
- `northdetect-loader-0.2.0-reference-win64.zip`: the same two windows without payload, the interface test `ui_probe.exe`, `Readme.txt` and `SHA256SUMS`. It contains no shellcode and needs no exclusion.

Check every file against `SHA256SUMS` in the package before you run it. GitHub shows the SHA-256 of each package next to its name.

## Linux

```bash
wget https://github.com/jennie-cyber/northdetect-loader/releases/download/v0.2.0/northdetect-loader-0.2.0-win64.zip
git clone https://github.com/jennie-cyber/northdetect-loader.git   # the builder and its source, to build on Linux
```

While the repository is private, use the GitHub CLI instead: `gh release download v0.2.0 -R jennie-cyber/northdetect-loader` and `gh repo clone jennie-cyber/northdetect-loader`.

## What is new since 0.1.0

- The programs have the look of a current Windows program: Windows theme, system font, an icon of their own, a menu bar whose commands work, and a status bar. Sharp at every display scale.
- Reference programs without payload, for looking at and testing the interface.
- An automated interface test, `ui_probe.exe`.
- A README with the sections Project Overview, Architecture, Project Structure, System Requirements, Installation, How the Loader Demonstration Works, Command-Line Interface, Python argparse, Verified Benign Usage Examples, Testing, Security Considerations, Limitations and Licensing, with a table of every argument and the actual help text.
- A banner with a compass rose, colours and a help menu in English and Swedish (`--lang sv`) on the command line of the builder and the packaging script.

## Safety

Isolated lab environment only, or systems you have written permission to test. The payload is harmless; the loader technique is not. The tool does not try to evade antivirus.

## Verification status

Building and the automated tests are verified on Linux: 27 passed, 2 skipped. The two programs are byte for byte the same as before the builder was simplified. On Windows, neither the programs nor the interface test has been run yet. The results are in `docs/test-matrix.md` and `docs/test-results.md`.
````

Copy the text into a file first: the command names that file.

After approval:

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
