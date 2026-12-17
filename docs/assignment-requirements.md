# Assignment requirements

The assignment's requirements compared with what the project contains, so that the teacher can assess it quickly and nothing is claimed that was not built or tested. The status is that of the Python loader of 2026-12-17: one program, with the endpoint inside. The results are in [test-results.md](test-results.md), and each test in [test-matrix.md](test-matrix.md).

## The teacher's words

These are the owner's accounts of the teacher's words, as the owner relayed them. They are not the teacher's original text, and they have not been checked against it. Nothing has been added to them. Where the texts do not say something, it is asked in [Questions for the teacher](#questions-for-the-teacher) instead of being assumed.

The original assignment (Swedish, verbatim):

> vi ska bygga en loader i utbildningssyfte som vi ska lägga ut på github så läraren kan testa den. ett exempel är då att ett program kan se ut som exempelvis en excelfil, när man klickar på den är det också det, så inget ser konstigt ut, men egentligen är det en loader, så när nån klickat på den kan man komma in och se saker från personens dator. detta är i utbildnignsyfte för redteam kursen vi kommer ha

In English: we shall build a loader for educational purposes and publish it on GitHub so that the teacher can test it. One example is a program that can look like, for example, an Excel file: when you click it, it is also that, so nothing looks strange, but really it is a loader, so when someone has clicked it you can get in and look at things from that person's computer. This is for educational purposes for the red team course we will have.

The addition of 2026-12-15 (Swedish, verbatim):

> inlämnings uppgift ett är requests lib för att interaktera med en endpunkt tidigare var det en exakt port och ip nu kan den ju göras med arbiträrt så länge du kan få ut json från den. Loadern ska köra shellcode som är en calc inte starta calc.exe för det finns shellcode för det som klr ett program bara för att förtydliga

In English: the first assignment is the `requests` library for interacting with an endpoint. Earlier the endpoint was an exact port and IP; now it can be any endpoint, as long as JSON can be got from it. The loader shall run shellcode that is a calc, not start `calc.exe`.

The two texts give seven requirements. The owner's decision of 2026-12-16 is one loader in Python with all of them and nothing else; on 2026-12-17 the endpoint moved inside the loader, so that the teacher only clicks.

## Status of each requirement

"**Fulfilled in the code**" means that the code is there and that the part which can run on Linux has run. `run()` has never executed anywhere, because it needs 64-bit Windows.

| # | Requirement | Status | Where in the code | What is verified |
| --- | --- | --- | --- | --- |
| 1 | Build a loader, for education: *we shall build a loader for educational purposes* | **Fulfilled in the code.** The memory steps are not verified on Windows | `run()` in `loader.py` (`loader.py:176`): `VirtualAlloc` (`loader.py:201`), copy (`loader.py:205`), `VirtualProtect` (`loader.py:207`), `CreateThread` (`loader.py:209`), `VirtualFree` (`loader.py:216`) | Observed on Linux: the run stops before the memory steps with `[FAIL ] The loader runs on 64-bit Windows only.` The tests that run six harmless bytes in memory have never run on Windows. That the loader opens Calculator is not verified |
| 2 | Publish it on GitHub so that the teacher can test it | **The repository exists and is public.** The release still holds the C package until the owner approves the push | `build_exe.py` builds `Kalkylator.exe`; `make_release.py` makes the package with `Kalkylator.exe`, `Readme.txt` and `SHA256SUMS`. The folder `windows/` of the repository is what the ZIP under **Code → Download ZIP** holds | Nothing of the Python loader is published: the exe file and the package do not exist yet, and the owner tests in the Windows VM first. No licence has been chosen; until one is, all rights are reserved |
| 3 | Look like another program, and be it: *a program that can look like, for example, an Excel file: when you click it, it is also that, so nothing looks strange* | **Not fulfilled, by the owner's decision of 2026-12-16.** One loader only, no window of its own. **This must be discussed with the teacher** | Nothing. The loader prints a banner and status lines in a console window. The Calculator that opens is the shellcode's, not a window of the loader | Observed on Linux: a console program, nothing else. As `Kalkylator.exe` it is not built yet |
| 4 | Really be a loader: *but really it is a loader* | **Fulfilled in the code.** `loader.py` starts no program: no `subprocess`, no `startfile`. The text `calc.exe` occurs once, in a comment above the demo payload; no code starts a program | `fetch()` (`loader.py:144`) gets the bytes; `run()` (`loader.py:176`) executes them in the loader's own memory | The fetch is verified on Linux. The run is not verified on Windows |
| 5 | Enter the computer of the person who clicked: *when someone has clicked it you can get in and look at things from that person's computer* | **Not built, on purpose.** This is a deviation from the assignment's example and must be discussed with the teacher | Nothing. The loader sends one `GET` with nothing of the computer, and runs the bytes it gets | Observed on Linux: the request as the endpoint received it. No body, no cookie, no name |
| 6 | Educational purpose for the red team course: *This is for educational purposes for the red team course we will have* | **Fulfilled** through the documents | The documents of the repository: `README.md`, `SECURITY.md` and `docs/` | Nothing to run. Every statement in the documents is marked as observed, expected or not verified |
| 7 | The addition of 2026-12-15: the `requests` library for interacting with an endpoint; any endpoint, as long as JSON can be got from it; shellcode that is a calc, not `calc.exe` | **Fulfilled in the code.** Verified on Linux for the fetch; the run is not verified on Windows | `requests.get(address, timeout=(5, 10))` at `loader.py:147`. By default the loader asks its own endpoint, which it starts at `loader.py:238` on `127.0.0.1:8000`. Any other endpoint goes by address: the argument, or the first line of `endpoint.txt` next to the program. The answer must be status 200 and JSON with the field `payload` in base64. The demo payload is Metasploit `windows/x64/exec` shellcode that opens Windows' Calculator | Observed on Linux on 2026-12-17: the loader fetches the demo payload from its own endpoint and gets the same 296 bytes; with an address it asks that one and not its own. Eight answers without a payload and three addresses are refused with their own line. Not verified: that the shellcode runs on Windows |

## Questions for the teacher

The texts do not answer these. They are asked instead of assumed.

1. Is a window of its own required? The loader of 2026-12-16 has none: it shows a console window with a banner and status lines, and the Calculator that opens is the shellcode's.
2. Is a loader without any window acceptable, or must the program look like another program or a document file, as the example of the assignment says?
3. Is a harmless payload enough to pass, or is remote access to the computer of the person who clicked required? The project does not build the latter.
4. Does the assignment require the program to pass antivirus? The project does not attempt that and will not. Defender has not been run on the Python loader.
5. How will the teacher test: on which system, with antivirus on or off, and with what access to the repository? The program comes from the repository, and Defender's reaction to it is not tested.
6. Is an endpoint inside the loader acceptable, or shall the endpoint be a server of its own? The loader brings its own endpoint and asks it by default; any other endpoint goes by address. Without an endpoint that answers, the loader writes one line and ends: the owner decided on 2026-12-16 that there is no fallback.
7. What are the grading criteria?
