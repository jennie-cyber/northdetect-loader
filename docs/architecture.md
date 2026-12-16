# Architecture

How NorthDetect Loader is built, what the built file contains, and what the program does when it runs. Every statement below was checked against the source code and against a build of version 0.2.0 made on 2026-12-15 with MinGW-w64 GCC 16 and GNU windres 2.47. Numbers taken from the file (section sizes, offsets) can shift a little with another compiler version.

- [The three parts](#the-three-parts)
- [The build pipeline](#the-build-pipeline)
- [The payload from a REST endpoint](#the-payload-from-a-rest-endpoint)
- [The PE file](#the-pe-file)
- [Runtime: process, threads and memory](#runtime-process-threads-and-memory)
- [The window and the three skins](#the-window-and-the-three-skins)
- [Menu bar, shortcuts and status bar](#menu-bar-shortcuts-and-status-bar)
- [Windows API functions used](#windows-api-functions-used)
- [The demo payload](#the-demo-payload)
- [Step 1 compared: the console loader](#step-1-compared-the-console-loader)
- [Security-relevant properties](#security-relevant-properties)

## The three parts

| Part | File | Role |
| --- | --- | --- |
| Builder | `build_loader.py` (Python, standard library and Tk only) | Turns a choice of skin, file name, payload (a file, or an address for `--endpoint`) and icon into a Windows program |
| Reference endpoint | `endpoint_server.py` (Python, standard library only) | Answers a payload as JSON on `/payload`, for the lab and the tests; a program built with `--endpoint` fetches from it when it starts |
| Program | `src/decoy_loader.c` with `src/payload_demo.h` as the payload header, and `src/endpoint_decode.h` for the endpoint program | The program that is built: the window, the skins and the payload thread |
| Packaging | `make_release.py` | Builds the calculator as the endpoint program, `Kalkylator.exe`, and packs it with `endpoint.txt`, `Readme.txt` and `SHA256SUMS`. The two demonstration programs are built by `build_loader.py` only; they are not in the package |

The builder needs two external tools: `gcc` and `windres` from MinGW-w64, which compiles Windows programs from Linux, Windows or macOS. The builder itself never runs a payload and never runs the program it builds.

The builder opens no network connection. With `--endpoint` it writes the address into the program, and the built program fetches the payload itself when it starts, or runs the demo payload in the file when no endpoint answers: see [the payload from a REST endpoint](#the-payload-from-a-rest-endpoint).

`loader.c` and `payload.h` in the project root are the older **step 1**: a console program that runs the same kind of payload without a window. It is kept for comparison; see [the last section](#step-1-compared-the-console-loader).

## The build pipeline

```mermaid
flowchart TD
    input["Input: skin, file name, payload or --endpoint, icon, output path"] --> check["1. Validate the input"]
    check --> work["2. Create a private temporary folder"]
    work -->     payload["3. Payload header: src/payload_demo.h, the file given with --payload, or the demo payload again with --endpoint"]
    payload --> files["4. Copy the icon to app.ico and write app.manifest"]
    files --> rc["5. Write resource.rc: icon, manifest, version information"]
    rc --> windres["6. windres compiles the resource file to resource.o"]
    windres --> gcc["7. gcc compiles decoy_loader.c and links it with resource.o"]
    gcc --> out["Output: one PE32+ program (GUI subsystem); with --endpoint it asks the endpoint first, else runs the demo payload"]
    out --> clean["8. Remove the temporary folder"]
```

**1. Validate.** The skin must be one of the three known names. The file name must end in `.exe`, its stem must match `^[A-Za-z0-9][A-Za-z0-9 _-]{0,39}$` and must not be a reserved Windows device name. A payload file or an icon file that is named must exist, a payload file must not be empty, and `--reference` cannot be combined with a payload. `--endpoint` cannot be combined with `--payload` or `--reference`, and its address is checked here: `http://` or `https://`, a host, a port that is a number, ASCII only, no whitespace, quotation marks or backslashes, at most 2048 characters. Without an icon of one's own, the skin's default icon file must be there. The compiler must be found. Each failed check stops the build with a `BuildError` and a message for the user.

**2. Temporary folder.** `tempfile.TemporaryDirectory(prefix="decoy-loader-")` creates a folder that only the user may read, and removes it when the build ends, also after an error.

**3. Payload header.** Without `--payload`, `src/payload_demo.h` is copied as `payload.h`: for the demonstration programs, and for an endpoint build, where it is the fallback for when no endpoint answers. With `--payload`, `write_payload_header()` writes the bytes of the given file as a C array in the format of `msfvenom -f c`. A reference build gets no `payload.h`. The C array is followed by this block:

```c
unsigned char payload[] =
"\xfc\x48\x83\xe4\xf0\xe8\xc0\x00\x00\x00\x41\x51\x41\x50\x52\x51"
"\x56\x48\x31\xd2...";
```

**4. Icon and manifest.** The icon you give is copied to `app.ico`. Without one, the skin's own icon from `src/icons/` is used. The builder also writes `app.manifest`, a small XML file with three effects:

- it turns on **common controls version 6**, which gives buttons, scroll bars and tables the Windows theme;
- it declares the program **DPI aware**, so Windows draws it sharp on a scaled screen instead of stretching a blurry picture;
- it names the program and its version.

The manifest declares no execution level, so the program asks for no administrator rights, as before.

**5. Resource script.** The builder writes a resource script with three resources: the icon (`1 ICON "app.ico"`), the manifest (`1 24 "app.manifest"`) and a `VERSIONINFO` block. The version information holds file and product version `0.2.0` (`FILEVERSION 0,2,0,0`), file description and product name equal to the skin's description, the original file name and an internal name.

**6 and 7. Compile and link.** Two commands run in the temporary folder:

```text
windres --codepage 65001 -O coff resource.rc resource.o
gcc -O2 -Wall -Wextra -s -mwindows -D<DECOY_SKIN_...> -DDECOY_VERSION=L"0.2.0" -I<temp> -Isrc src/decoy_loader.c resource.o -o <output> -lcomctl32 -lgdi32
```

| Option | Meaning |
| --- | --- |
| `-O2` | Optimise the code |
| `-Wall -Wextra` | Show all common warnings; the build is clean for every skin |
| `-s` | Strip symbols: the file contains no function names and no symbol table |
| `-mwindows` | Build a window program (GUI subsystem) and link the window libraries |
| `-D<DECOY_SKIN_...>` | Selects which skin `decoy_loader.c` compiles |
| `-DDECOY_VERSION=L"0.2.0"` | Gives the program its version number for the About box |
| `-lcomctl32` | Common controls: the list view and the status bar |
| `-lgdi32` | Graphics: fonts and screen resolution |

The endpoint program gets `-DDECOY_ENDPOINT=L"<address>"` and `-lwinhttp` in addition; a reference build gets `-DDECOY_NO_PAYLOAD`.

The compiler's output is captured. If a command fails, the last 1 500 characters of its message become the `BuildError`, so the user sees the cause and no traceback.

**Reference builds.** With `--reference` the builder leaves `payload.h` out, adds `-DDECOY_NO_PAYLOAD` to the gcc command, and writes `Reference build: no payload` as a comment in the version information. The C file then compiles without `payload_thread`, and `WinMain` does not start the thread. The result is the same window with nothing that runs in the background: no shellcode bytes, and none of `VirtualAlloc`, `VirtualFree`, `CreateThread` and `CloseHandle` in the import table. Two functions of the C runtime, `VirtualProtect` and `VirtualQuery`, stay imported in every build. Reference programs are used in the examples and by the interface test.

**The three build kinds.** One C file, `src/decoy_loader.c`, compiles in three ways:

| Build kind | What the builder adds | Payload in the file | What `payload_thread` does |
| --- | --- | --- | --- |
| Reference (`--reference`) | `-DDECOY_NO_PAYLOAD` | None, no thread | Nothing: `WinMain` starts no thread |
| Normal (without `--reference` and `--endpoint`) | `payload.h`: the demo payload or the file given with `--payload` | Yes, in `.data` | Runs the five steps on the array `payload` |
| Endpoint (`--endpoint URL`) | `-DDECOY_ENDPOINT=L"<address>"`, `-lwinhttp`, and `payload.h` with the demo payload | The demo payload once; the address as a UTF-16 string, and the file name `endpoint.txt` | `endpoint_from_file()` reads `endpoint.txt` next to the program and `endpoint_address()` checks the line; the address from the build is the fallback. Then `endpoint_payload()` fetches the bytes and `run_payload()` runs the five steps on them; when it returns `NULL`, `payload_thread()` runs `run_payload()` on the array `payload` from the file |

The four notepad and spreadsheet programs built without `--endpoint` (the two demo programs and the two reference programs) are unchanged section for section by the endpoint program. Everything below about the window, the menus, the payload bytes and the PE file describes them.

### The payload from a REST endpoint

With `--endpoint URL` the program asks the endpoint first: the built program fetches the payload when it starts, and when no endpoint answers it runs the demo payload that is in the file. The chain is:

```text
the program starts → endpoint.txt in the program's folder: one address, else the address from the build → one GET with WinHTTP to the address → JSON, field "payload" → base64 → run_payload(): the five memory steps
                                                                       ↳ no answer: run_payload() on payload, the demo payload in the file
```

**At build time** the builder checks the address (`http://` or `https://`, a host, a port that is a number, ASCII only, no whitespace, quotation marks or backslashes, at most 2048 characters), refuses `--endpoint` together with `--payload` or `--reference`, prints an `[INFO ]` line that names the address as the fallback, the one used when `endpoint.txt` is missing or invalid, and builds with `-DDECOY_ENDPOINT`. Nothing is fetched.

**At run time**, in `src/decoy_loader.c`, the window opens first as always: `WinMain` starts `payload_thread` and then creates the window. The thread does this:

1. `endpoint_from_file()` reads `endpoint.txt` in the program's own folder with `GetModuleFileNameW`, `CreateFileW`, `ReadFile` and `CloseHandle`, and hands the content to `endpoint_address()` in `src/endpoint_decode.h`, which is plain C and tested on Linux. Valid is one line with an `http://` or `https://` address of ASCII characters from `!` to `~`, at most 2047 characters; a UTF-8 byte order mark, and spaces and line breaks around the address, are allowed. Anything else, or no file: the address from the build is used. The program writes nothing: `WriteFile` is not in its import table.
2. `endpoint_payload()` splits the address with `WinHttpCrackUrl`, opens a WinHTTP session with `WinHttpOpen`, sets the timeouts with `WinHttpSetTimeouts` (5 seconds for the name, 5 for the connection, 10 for the request, 10 for the answer) and makes one `GET` (`WinHttpConnect`, `WinHttpOpenRequest`, `WinHttpSendRequest`, `WinHttpReceiveResponse`). The User-Agent is `NorthDetect Loader/0.2.0`; the proxy is the user's system proxy setting. For `https` the certificate must be trusted by the machine; a certificate it does not trust fails.
3. The status is read with `WinHttpQueryHeaders` and must be 200. The answer is read with `WinHttpQueryDataAvailable` and `WinHttpReadData`, at most 16 MiB (`ENDPOINT_LIMIT`).
4. `json_string_field()` in `src/endpoint_decode.h` finds the first key named `payload` on any level of the JSON and returns its value as a string with the escapes read; `\u` is refused.
5. `base64_decode()` in the same file decodes the string. Whitespace is skipped, padding may be absent, and the result must have at least one byte.
6. `run_payload(bytes, length)` runs the same five memory steps as the demo payload, described under [Runtime](#runtime-process-threads-and-memory).

When anything fails, `endpoint_payload()` returns `NULL`. Then `payload_thread()` (line 265) runs `run_payload(payload, sizeof(payload))` on the demo payload in the file, and the thread ends with the result of `run_payload()`. Every handle is closed with `WinHttpCloseHandle`. The program says nothing about which of the two ran: the only sign of a fetched payload is the line in the endpoint's own window.

The builder does not know what the endpoint will answer, and the program does not check it: the endpoint decides what runs, at every start at which it answers.

**The reference endpoint.** `endpoint_server.py` is a small endpoint on Python's standard library for the lab, on `127.0.0.1:8000` by default. It has two answers:

| Request | Answer |
| --- | --- |
| `GET /` | `{"name": "NorthDetect Loader reference endpoint", "payload_url": "/payload", "bytes": 296, "sha256": "8aa47dcf594680ceb9f7e68d8468065109f4b75388d884949a1568675a9b72b2"}` |
| `GET /payload` | `{"payload": "<the payload in base64>"}`; by default the 296 bytes of the demo payload |

Any other path gets status 404. Its default address is `build_loader.ENDPOINT_URL`, `http://127.0.0.1:8000/payload`. So the lab needs one machine: unpack the package, start `python3 endpoint_server.py`, then start `Kalkylator.exe`. It opens its own calculator window, and Windows' Calculator opens every time: with the endpoint answering, the payload comes from the endpoint; without one, from the file. The endpoint's window is the only place where the difference shows. `endpoint.txt` next to the program holds `http://127.0.0.1:8000/payload`. An endpoint on another machine is started with `python3 endpoint_server.py --host <that machine's address>`, and `endpoint.txt` then holds `http://<that address>:8000/payload`. No new build is needed for either; only `127.0.0.1` was tested. The endpoint program has not been run on Windows, and the fallback has never run anywhere.

## The PE file

A Windows program is a **PE file** (Portable Executable). Windows reads it to create the process. In order, the file contains:

1. **DOS header and stub.** Starts with the bytes `MZ`. Holds the offset of the PE header.
2. **PE signature and COFF header.** `PE\0\0`, then the machine type (here x64) and the number of sections.
3. **Optional header.** Despite the name, always present in a program. Describes the image base, the entry point, the alignment, the subsystem and the **data directories**: a table that says where the import table, resources and exception information are.
4. **Section table.** One row per section: where it lies in memory and in the file, and whether it is code or data.
5. **The sections**, with the code and data.

What a build of `Anteckningar.exe` contains:

| Property | Value |
| --- | --- |
| Format | PE32+ (64-bit), image base `0x140000000` |
| Subsystem | 2, Windows GUI: the program gets no console window |
| File size | 69 120 bytes (`Kalkylark.exe` 72 192). Most of it is the icon |
| Digital signature | None (security directory empty) |
| Resources | The icon in seven sizes, the version information, and the application manifest |

| Section | Size | File offset | Contents |
| --- | --- | --- | --- |
| `.text` | 0x2850 | 0x400 | Machine code of the program and of the C runtime |
| `.data` | 0x230 | 0x2e00 | Initialised variables, among them the payload array |
| `.rdata` | 0xd98 | 0x3200 | Read-only constants |
| `.pdata`, `.xdata` | 0x27c, 0x1ec | 0x4000, 0x4400 | Exception information (x64) |
| `.bss` | 0x1c0 | none | Variables that start as zero; not stored in the file |
| `.idata` | 0xbbc | 0x4600 | Import table |
| `.tls` | 0x10 | 0x5200 | Thread-local storage support of the C runtime |
| `.rsrc` | 0xb608 | 0x5400 | Resources: icon images, icon group, version information, manifest |
| `.reloc` | 0x70 | 0x10c00 | Relocation table, needed if Windows loads the program at another address |

**The import table** names every function the program takes from Windows libraries. This is the whole list for the notepad program (the spreadsheet adds a few):

| Library | Functions | Used by |
| --- | --- | --- |
| `KERNEL32.dll` (18) | `VirtualAlloc`, `VirtualProtect`, `VirtualFree`, `CreateThread`, `CloseHandle`, `LoadLibraryW`, `MulDiv`, and 11 functions of the C runtime such as `GetStartupInfoA` and `TlsGetValue` | The program: the five payload steps, the rich edit library and the scale factor. The rest: C runtime |
| `USER32.dll` (28) | `RegisterClassW`, `CreateWindowExW`, `ShowWindow`, `GetMessageW`, `TranslateMessage`, `DispatchMessageW`, `DefWindowProcW`, `PostQuitMessage`, `MoveWindow`, `SendMessageW`, `SetWindowTextW`, `LoadCursorW`, `LoadIconW`, `CreateMenu`, `CreatePopupMenu`, `AppendMenuW`, `CheckMenuItem`, `CreateAcceleratorTableW`, `TranslateAcceleratorW`, `DestroyAcceleratorTable`, `SystemParametersInfoW`, `GetDC`, `ReleaseDC`, `GetClientRect`, `IsWindowVisible`, `PostMessageW`, `MessageBoxW`, `wsprintfW` | The window, the menu bar, the shortcuts, fonts and text in the status bar |
| `GDI32.dll` (3) | `CreateFontIndirectW`, `GetStockObject`, `GetDeviceCaps` | Fonts and the screen's DPI |
| `COMCTL32.dll` (1) | `InitCommonControlsEx` | Common controls: list view and status bar |
| `msvcrt.dll` (27) | `memcpy`, `memset` and 25 C runtime functions such as `malloc`, `strlen` and `exit` | The copy step and clearing structures; the rest is C runtime |

The spreadsheet adds 11 functions: the clipboard functions (`OpenClipboard`, `EmptyClipboard`, `SetClipboardData`, `CloseClipboard`), `GlobalAlloc`, `GlobalLock`, `GlobalUnlock`, `GlobalFree`, `wcscat`, `wcslen` and `SetFocus`. The calculator reaches the same clipboard functions through `copy_text_to_clipboard()`.

There is no import for networking (no `ws2_32.dll`), none for files or the registry (`CreateFile`, `RegOpenKey`), and none for writing into another process (`WriteProcessMemory`, `CreateRemoteThread`). The program cannot do any of that. The payload, however, resolves its own functions at run time, so the import table says nothing about what a payload can do.

**The endpoint program** (`Kalkylator.exe`, 107 520 bytes, built on 2026-12-16) imports one library more: `WINHTTP.dll` (11): `WinHttpOpen`, `WinHttpConnect`, `WinHttpOpenRequest`, `WinHttpSendRequest`, `WinHttpReceiveResponse`, `WinHttpQueryHeaders`, `WinHttpQueryDataAvailable`, `WinHttpReadData`, `WinHttpCrackUrl`, `WinHttpSetTimeouts`, `WinHttpCloseHandle`. For `endpoint.txt` its `KERNEL32.dll` holds the four file functions `GetModuleFileNameW`, `CreateFileW`, `ReadFile` and `CloseHandle`; `WriteFile` is not in the import table. The file holds the demo payload at file offset 40 032, exactly once, with the `calc.exe` text inside it at 40 319; the address lies at 41 496 and the file name at 41 556, both as UTF-16LE. The certificate table is empty. Its sections: `.text` 0x9740, `.data` 0x450, `.rdata` 0x14b8, `.pdata` 0x474, `.xdata` 0x424, `.bss` 0xcf0, `.idata` 0x1154, `.tls` 0x10, `.rsrc` 0xc960, `.reloc` 0xc0.

**Where the payload lies.** The payload is a C array with initial values, so it lies in `.data`, as plain bytes. In the notepad program it starts at file offset `0x2e20`; the command string `C:\Windows\System32\calc.exe` lies 267 bytes later. In `Kalkylark.exe` the payload starts at `0x3220`. A hex editor shows the payload, and so does a signature scan. A reference program has neither.

## Runtime: process, threads and memory

```mermaid
sequenceDiagram
    participant OS as Windows
    participant Main as Main thread
    participant Load as Payload thread
    participant Calc as calc.exe
    OS->>Main: starts the program (WinMain)
    Main->>Load: CreateThread(payload_thread)
    Main->>Main: reads the DPI, creates the font, creates the window with menu and status bar
    Load->>OS: VirtualAlloc(297 bytes, read and write)
    Load->>Load: CopyMemory: payload into the new memory
    Load->>OS: VirtualProtect(read and execute)
    Load->>Load: calls the payload
    Load->>Calc: WinExec starts Calculator
    Calc-->>Load: returns
    Load->>OS: ExitThread / RtlExitUserThread(0)
    Note over Load: The thread ends here; the page stays until the process ends
    Main->>Main: message loop until the window closes
```

**Process.** Windows creates a process from the PE file: an address space with the program's sections mapped, and one thread, the main thread.

**Two threads.** A thread is a sequence of execution inside a process. `WinMain` starts the payload thread first with `CreateThread`, and only then creates the window. From that moment two threads run at the same time: the payload thread runs the payload, and the main thread handles the window.

**The five memory steps** in `payload_thread`:

1. `VirtualAlloc(NULL, sizeof(payload), MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE)`. Asks for private memory in this process. `sizeof(payload)` is 297: the 296 payload bytes and the closing zero byte that C adds to a string literal. Windows rounds the request up to one page of 4 096 bytes. `MEM_RESERVE` reserves address space, `MEM_COMMIT` makes it usable, `PAGE_READWRITE` allows reading and writing, not executing.
2. `CopyMemory(memory, payload, sizeof(payload))`. Copies the payload from `.data` to the new memory.
3. `VirtualProtect(memory, sizeof(payload), PAGE_EXECUTE_READ, &oldProtect)`. Changes the protection to reading and executing. The memory is never writable and executable at the same time.
4. `((void (*)(void))memory)()`. The address is cast to a function pointer and called. The payload now runs. When it returns, execution continues after the call.
5. `VirtualFree(memory, 0, MEM_RELEASE)`. Releases the memory. **This line runs only when the payload returns to its caller.** The demo payload ends its own thread with `ExitThread`, so with it the line is never reached: the page stays allocated until the process ends, when Windows releases everything.

`payload_thread` is the same function in versions 0.1.0 and 0.2.0 for the programs built without `--endpoint`. In the endpoint program the five steps lie in `run_payload()` (line 96), called by `payload_thread()` (line 265) with the bytes of `endpoint_payload()` (line 169), or with the array `payload` when that returns `NULL`; the steps are the same, except that the size is the decoded length and not `sizeof(payload)` for a fetched payload.

**Failure handling.** If `VirtualAlloc` returns `NULL`, the thread ends. If `VirtualProtect` fails, the memory is released and the thread ends. In both cases the thread's result is 1, but nothing reads it, so the user sees a working window and no payload. The result of `CreateThread` is not checked either.

**How the process ends.** When the user closes the window, `WM_DESTROY` makes the main thread call `PostQuitMessage`, the message loop ends and `WinMain` returns 0. The exit code is always 0, whatever the payload did. A payload that ends the whole process, for example with `ExitProcess`, closes the window at once.

## The window and the three skins

One source file contains three skins: the notepad in its own block (`#if SKIN == 1`), the spreadsheet in its own (`#elif SKIN == 3`) and the calculator in its own (`#elif SKIN == 2`). The compile option `-D` selects one. Version 0.1.0 had a text editor as third skin; version 0.2.0 removed it and added the calculator late on 2026-12-15.

| Skin | Window title | Size | Content control | What the user can do |
| --- | --- | --- | --- | --- |
| `notes` | Anteckningar | 760 × 600 | Rich edit control (`RICHEDIT50W` from `msftedit.dll`) in the system font | Type text; Enter gives a new line |
| `sheet` | Tabell1 – Kalkylark | 900 × 600 | List view in report mode with grid lines, three columns and eight sample rows | Select a row; the name box shows `A1` to `A8` and the formula bar shows the first cell of the row |
| `calc` | Kalkylator | 360 × 560 | A read-only text field as the display, and twenty buttons in five rows of four | Calculate with the four operations; `C`, `CE` and `←`; copy the result |

All sizes are scaled with the screen's DPI: `px()` multiplies every pixel value with the DPI and divides by 96. On a screen at 100 percent nothing changes.

The window has the usual frame: title bar, minimize, maximize and close buttons, and it can be resized, down to a smallest size of 520 × 360 pixels (the calculator 280 × 440). On every size change, `layout` moves the controls so that they fill the window above the status bar. The notepad has a white background; the spreadsheet and the calculator have the standard grey of dialogs.

The window is a normal Win32 window: a registered window class (`DecoyLoaderWindow`) with a window procedure that receives a message for every event. The procedure handles these and passes everything else to Windows:

| Message | When | What the procedure does |
| --- | --- | --- |
| `WM_CREATE` | The window is created | Creates the content control, the status bar and the status bar's parts |
| `WM_SIZE` | The window is resized or restored | Places the status bar and moves the controls |
| `WM_GETMINMAXINFO` | The user starts resizing | Sets the smallest window size |
| `WM_COMMAND` | A menu command, a shortcut, or a change in the text | Runs the command; for the notepad also updates the character count |
| `WM_NOTIFY` | The control reports a change | Notepad: the caret moved, so the status bar updates. Sheet: a row was selected |
| `WM_DESTROY` | The window is closed | Ends the message loop |

### The calculator skin

The calculator is the window of the endpoint program `Kalkylator.exe`. It is a calculator of the program's own that works; Windows' Calculator is started by the payload, which comes from the endpoint when it answers and otherwise from the file. Line numbers are those of `src/decoy_loader.c` of version 0.2.0.

- **Display.** `create_content` (line 725) makes a read-only text field (`EDIT` with `ES_READONLY | ES_RIGHT`, 64 pixels high) that holds the number being typed, right aligned.
- **Keys.** `create_toolbar` (line 736) makes the twenty buttons of `KEY_LABELS` (line 711): `C`, `CE`, `←`, `÷` / `7 8 9 ×` / `4 5 6 −` / `1 2 3 +` / `± 0 , =`. Each button sends its `WM_COMMAND` to `on_skin_command` (line 991), which hands it to `key_pressed` (line 849).
- **The calculation.** The entry is text, `gEntry`, with a decimal comma; `entry_value` (line 791) reads it as a number, and `number_text` (line 777) writes a number back with at most twelve significant digits and a comma. `key_pressed` appends digits and the comma, and an operation sign stores the entry in `gStored` with the sign in `gPending`. `compute` (line 815) then does the four operations `+ − × ÷` on the stored number and the entry: `7 + 8 =` gives `15`, `9 × 6 =` gives `54`, `1,5 − 1 =` gives `0,5`. Division by zero (`5 ÷ 0 =`) puts `Division med noll` on the display and in the status bar; the next key but `C` starts over through `reset` (line 803).
- **The keyboard.** `create_accelerators` (line 968) makes an accelerator table with the same keys as the buttons: the digits, `,` or `.`, `+ - * /` (also on the numeric key pad), Enter, Backspace, Esc (C) and Delete (CE). The message loop calls `TranslateAcceleratorW` first, so a key becomes a `WM_COMMAND`.
- **The status bar.** `show_expression` (line 770) puts the expression in the first part (`7 + 8 = 15`); `show_initial_status` (line 942) puts `Standard` in the second.
- **The menu.** `append_edit_menu` (line 958) adds **Kopiera resultat** (Ctrl+C) to **Redigera**; it calls `copy_text_to_clipboard` (line 355), which the spreadsheet's Kopiera rad uses too. **Arkiv → Ny** calls `reset`.
- **The layout.** `layout` (line 747) gives the display and the keys a margin of 10 pixels and a gap of 6, and puts the pixels that do not divide evenly on the last row, so the keys reach the bottom margin.

## Menu bar, shortcuts and status bar

Every skin has a menu bar that is created in `create_menu`. The commands are real: each one does what its name says.

| Menu | Command | Shortcut | What it does |
| --- | --- | --- | --- |
| **Arkiv** | Ny | Ctrl+N | Notepad: empties the text. Sheet: selects the first row. Calculator: starts over |
| **Arkiv** | Avsluta | | Closes the window |
| **Redigera** | Ångra, Klipp ut, Kopiera, Klistra in, Ta bort, Markera allt | Ctrl+Z, Ctrl+X, Ctrl+C, Ctrl+V, Delete, Ctrl+A | Notepad: sent to the text control |
| **Redigera** | Kopiera rad | Ctrl+C | Sheet: copies the selected row to the clipboard, cells separated by tabs |
| **Redigera** | Kopiera resultat | Ctrl+C | Calculator: copies what the display shows to the clipboard |
| **Visa** | Statusrad | | Shows or hides the status bar; the menu item shows a check mark |
| **Hjälp** | Om | | A message box that names the program and says that it is a training demo from NorthDetect Loader |

The shortcuts come from an accelerator table that `create_accelerators` makes for each skin. The message loop calls `TranslateAcceleratorW` before it passes a key on, so a shortcut becomes a command even when the text control has the focus.

Nothing in the menus opens or saves a file. The program still writes nothing to disk.

The **status bar** (`msctls_statusbar32`) has two parts and shows only what is true at the moment:

| Skin | Left part | Right part |
| --- | --- | --- |
| `notes` | `Rad 12, Kolumn 3`: the line and column of the caret, counted from 1 | `148 tecken`: the number of characters in the text |
| `sheet` | `Rad 2 av 8`: the selected row | The cells of the selected row, separated by a vertical bar |
| `calc` | The expression, for example `7 + 8 = 15` | `Standard` |

The text control reports every move of the caret (`EN_SELCHANGE`) and every change of the text (`EN_CHANGE`), and the list view reports every new selection (`LVN_ITEMCHANGED`); the window procedure updates the status bar on each. When the window is created, `show_initial_status` fills the status bar at once, so it is never empty.

## Windows API functions used

| Function | Library | Purpose in this program |
| --- | --- | --- |
| `VirtualAlloc`, `VirtualProtect`, `VirtualFree` | kernel32 | Manage the payload memory: reserve and commit, change the protection, release |
| `CopyMemory` | macro, becomes `memcpy` | Copy the payload bytes |
| `CreateThread`, `CloseHandle` | kernel32 | Start the payload thread; release the thread handle at the end |
| `InitCommonControlsEx` | comctl32 | Register the list view and the status bar classes |
| `RegisterClassW`, `CreateWindowExW`, `ShowWindow` | user32 | Create and show the window and its controls |
| `GetMessageW`, `TranslateMessage`, `DispatchMessageW`, `DefWindowProcW`, `PostQuitMessage` | user32 | The message loop: fetch, translate and deliver messages; end on close |
| `SendMessageW` | user32 | Send messages to controls: set a font, insert columns and rows, set status bar parts and text |
| `MoveWindow`, `GetClientRect`, `IsWindowVisible` | user32 | Place the controls and the status bar |
| `LoadCursorW`, `LoadIconW`, `GetStockObject` | user32, gdi32 | Standard cursor, the program's icon, a fallback font |
| `SystemParametersInfoW`, `CreateFontIndirectW` | user32, gdi32 | Read the system font and create fonts |
| `GetDC`, `ReleaseDC`, `GetDeviceCaps`, `MulDiv` | user32, gdi32, kernel32 | Read the screen's DPI and scale pixel values with it |
| `LoadLibraryW` | kernel32 | Loads `msftedit.dll`, which holds the rich edit control |
| `GetModuleFileNameW`, `CreateFileW`, `ReadFile`, `CloseHandle` | kernel32 | Only in the endpoint program: find and read `endpoint.txt` in the program's folder |
| `CreateMenu`, `CreatePopupMenu`, `AppendMenuW`, `CheckMenuItem` | user32 | Build the menu bar and mark the Statusrad item |
| `CreateAcceleratorTableW`, `TranslateAcceleratorW`, `DestroyAcceleratorTable` | user32 | The keyboard shortcuts |
| `SetWindowTextW`, `SetFocus` | user32 | Update the formula bar and set the focus in the spreadsheet |
| `MessageBoxW` | user32 | The About box |
| `wsprintfW` | user32 | Format the text of the status bar |
| `OpenClipboard`, `EmptyClipboard`, `SetClipboardData`, `CloseClipboard`; `GlobalAlloc`, `GlobalLock`, `GlobalUnlock`, `GlobalFree` | user32; kernel32 | The spreadsheet's Kopiera rad and the calculator's Kopiera resultat, through `copy_text_to_clipboard()` |

All names that have a wide variant end in `W`: the program is compiled with `UNICODE`, so every text function is the variant that takes UTF-16 text. `CreateMenu`, `CreatePopupMenu` and the clipboard functions take no text.

## The demo payload

`src/payload_demo.h` holds a payload generated with Metasploit:

```bash
msfvenom -p windows/x64/exec CMD='C:\Windows\System32\calc.exe' EXITFUNC=thread -f raw
```

It is 296 bytes. Four bytes of it were changed after generation, see below. SHA-256 of the 296 bytes: `8aa47dcf594680ceb9f7e68d8468065109f4b75388d884949a1568675a9b72b2`.

**What it does, in order:**

1. Aligns the stack to 16 bytes and saves the registers it will use.
2. Resolves the functions it needs **without an import table**. The stub, called `block_api` in Metasploit, reads the PEB (the process environment block, the process's own description at `gs:[0x60]`), walks the list of loaded modules to find a DLL, walks that DLL's export table, and computes a hash of every exported function name. The hash is: rotate right 13 bits, add the next byte. When the hash equals a value stored in the payload, the function's address is found.
3. Calls `WinExec("C:\Windows\System32\calc.exe", 1)`. `1` means that the window of Calculator is shown.
4. Calls `GetVersion()`. The result tells which Windows version this is.
5. Ends its own thread with `ExitThread(0)`, or on Windows 6.0 and later with `RtlExitUserThread(0)` from `ntdll.dll`.

**The four hash values** in the payload, found by computing the hash for exported names:

| Value | Function |
| --- | --- |
| `0x876F8B31` | `kernel32.dll!WinExec` |
| `0x9DBD95A6` | `kernel32.dll!GetVersion` |
| `0x0A2A1DE0` | `kernel32.dll!ExitThread` |
| `0x6F721347` | `ntdll.dll!RtlExitUserThread` |

`EXITFUNC=thread` matters for the decoy. The payload ends only its own thread, so the main thread and the window stay. With `EXITFUNC=process` the payload ends the whole process, and the window would close as soon as Calculator opens.

**The changed bytes.** Bytes 229 to 232 are `E0 1D 2A 0A`, the `ExitThread` hash above. The value `msfvenom` writes there for `EXITFUNC=thread` is computed with another algorithm (`Rex::Text.block_api_hash` in Metasploit) and does not match the hash the shellcode itself computes. Without the change the payload would not find a function to end its thread with. This was verified by computing the hashes; the behaviour at run time on Windows is not verified.

The payload touches no files, opens no network connection and collects nothing. It resolves four functions and starts one program.

## Step 1 compared: the console loader

`loader.c` with `payload.h` was built first. It shows the same five steps in their simplest form, without a window.

| | `loader.c` (step 1) | `src/decoy_loader.c` |
| --- | --- | --- |
| Program type | Console program (`main`, subsystem 3) | Window program (`WinMain`, subsystem 2) |
| What the user sees | A console window, then the prompt returns | A working window with menus and a status bar |
| Payload thread | Runs, and the main thread waits for it (`WaitForSingleObject`) | Runs; the main thread runs the window |
| End | When the payload ends, the process ends | When the user closes the window |
| `VirtualProtect` result | Not checked | Checked; on failure the memory is released |
| Errors | Printed to the console | None shown |
| Payload | 296 bytes, generated with the default `EXITFUNC=process` | The same 296 bytes apart from bytes 229 to 232 |

The two payload headers are identical except for the four bytes that hold the hash of the function used to end. In `payload.h` that value, `0x689F64CD`, was computed with Metasploit's Ruby hash and does not match the shellcode's own hash of `ExitProcess` (`0x56A2B5F0`). The likely result is that the last lookup finds nothing. This is an analysis from computing hashes, not an observation: the exit code of `loader.exe` was never read.

## Security-relevant properties

| Property | Where | Why it matters |
| --- | --- | --- |
| Memory is never writable and executable at once | `payload_thread` | A common rule for secure loaders. It does not make the program safe: executable private memory is still a detection signal |
| The payload runs in the program's own process and thread | no import for other processes | Called local execution or self-injection. The technique is the same that malicious loaders use |
| A thread starts at an address in private memory | `CreateThread(..., payload_thread, ...)`; the payload is called at an address outside every module | Classic behaviour signal: the thread's start module is empty |
| A new process is started | `WinExec` from the payload | A notepad that starts `calc.exe` is unusual; process creation events show it |
| The payload lies in the file as plain bytes | `.data` | Enough for signature-based detection |
| The file is not signed | PE header | The file cannot show who built it |
| The manifest declares only the theme and DPI awareness | `app.manifest` | No execution level is declared, so the program runs with the user's rights |
| No command opens or saves a file | `create_menu` | The program still writes nothing to disk |
| The About box names the tool | `show_about` | Anyone who opens **Hjälp → Om** sees that this is a training demo |
| Reference builds have no payload | `#ifdef DECOY_NO_PAYLOAD` | The interface can be studied and tested without any shellcode |
| The result of `CreateThread` and the thread's return value are not used | `WinMain`, `payload_thread` | A payload that fails is silent, and so is an endpoint that fails |
| Any payload given is embedded unchanged: a file with `--payload` | `build()`, `write_payload_header()` | The builder does not know what a payload does. Only use payloads you generated yourself |
| The endpoint program contacts a remote endpoint at every start and runs what it answers, unchecked; when nothing answers it runs the demo payload in the file | `endpoint_payload()`, `run_payload()` in `src/decoy_loader.c` | The endpoint decides what runs on the computer as long as it answers. `https` with a trusted certificate is the only protection on the way; there is no option that ignores certificate errors. Only use an endpoint you run yourself |
| Programs without `--endpoint` open no connection | no network import | The address is in the file only in the endpoint program |
| The endpoint program takes its address from `endpoint.txt` in its own folder; the address from the build is the fallback | `endpoint_from_file()`, `endpoint_address()` | Whoever can write in that folder chooses the endpoint. Nothing checks the answer, and a failed fetch is silent: the demo payload in the file runs instead |
| The compiler runs with an argument list, without a shell | `_run()` | File names cannot be mistaken for shell commands |
| The temporary build folder is private and removed afterwards | `build()` | No leftover `payload.h` with the payload bytes on disk |
