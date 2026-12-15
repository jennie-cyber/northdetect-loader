# Code walkthrough

A walk through every function of the project, what it does, and what is security relevant in it. Read it next to the source. Line numbers are those of version 0.2.0 and name the line where a function starts.

## What is new in version 0.2.0

- **A new look, two skins are left, and the payload option stays.** The builder embeds `src/payload_demo.h`, the demo payload that opens Calculator, or a payload file of one's own: the argument `--payload`, or the button `Välj .bin-fil…` in the builder's window. With `--payload` the bytes given are embedded and run behind the window, whatever they do. **That is the technique of a trojan.** Lab only, with payloads you generated yourself and understand.
- **The windows have the look of a current Windows program:** the Windows theme, the system font, an icon of their own, a menu bar whose commands work and a status bar.
- **The text editor is gone.** The skin `document` (`Textredigerare.exe`) of version 0.1.0 is removed with its toolbar, the B, I and U buttons, the **Format** menu, the Calibri font, the function `toggle_effect`, the macro `IS_DOCUMENT` and the shortcuts Ctrl+B, Ctrl+I and Ctrl+U.
- **Two skins are left:** `notes` (`Anteckningar.exe`) and `sheet` (`Kalkylark.exe`).
- **Unchanged since 0.1.0:** `payload_thread` with its five memory steps, the line in `WinMain` that starts the payload thread, `src/payload_demo.h`, `loader.c` and `payload.h`.

The source of the original school project and the source of version 0.2.0 were compiled with the same compiler and the same options, for both skins, normal and reference. Every section of the four programs is byte for byte the same. Removing the text editor changed no program.

## Before you start

A **loader** is a small program that puts shellcode (the **payload**) into memory and runs it from there. This project is one, for an isolated lab only.

The **decoy** is the window. While the payload runs in a thread of its own, the program shows a window that looks like a notepad or a spreadsheet. `payload_thread` (line 72 of `src/decoy_loader.c`) is the whole loader. It has five memory steps:

| Line | Step |
| --- | --- |
| (75) | `VirtualAlloc`: ask for memory, readable and writable |
| (80) | `CopyMemory`: copy the payload into it |
| (83) | `VirtualProtect`: make the memory readable and executable |
| (90) | Call the memory as a function. **The payload runs here** |
| (92) | `VirtualFree`: release the memory |

The thread starts with `CreateThread` in `WinMain`, line 577. Everything else in the C file only draws and runs the window.

- [Responsibilities](#responsibilities)
- [Part 1: `build_loader.py`](#part-1-build_loaderpy)
- [Part 2: `src/decoy_loader.c`](#part-2-srcdecoy_loaderc)
- [Part 3: `make_release.py`](#part-3-make_releasepy)
- [Part 4: `tests/ui_probe.c`](#part-4-testsui_probec)
- [Part 5: `tests/test_build_loader.py`](#part-5-teststest_build_loaderpy)
- [Security review](#security-review)
- [Weaknesses that stay in this version](#weaknesses-that-stay-in-this-version)

## Responsibilities

| File | Knows about | Does not know about |
| --- | --- | --- |
| `build_loader.py` | Skins, file names, where the compiler is, how to compile | What a payload does; how to draw a window |
| `src/decoy_loader.c` | The window, the menus, the skins, how to run a payload | Where the payload comes from; how the file was built |
| `payload.h` (`src/payload_demo.h`, or a payload file of one's own through `--payload`) | Bytes | Nothing else: it holds data, no logic |
| `src/icons/*.ico` | A picture | Nothing else |
| `make_release.py` | Which programs to build, what to put in which ZIP | How to compile (it calls the builder) |
| `tests/ui_probe.c` | How the window of a reference program should look and act | How the window is made; payloads |

The payload is only data for the C program. The C program is only source text for the builder. A skin can be swapped without touching the payload. The payload can be swapped through the builder: with `--payload` the bytes of a file are written as `payload.h`. The builder does not check what a payload does.

## Part 1: `build_loader.py`

### Constants (lines 25 to 55)

```python
__version__ = "0.2.0"
```

One place for the version number. The builder's window title, the `--version` output, the version information of every built program, the manifest and the About box of the program read it from here.

`DEMO_PAYLOAD` (line 29) is `src/payload_demo.h`: the payload the builder embeds without `--payload`. `SKINS` (line 33) is a dictionary with one entry per skin, `notes` and `sheet`. Each entry has three values that are used in three different places:

| Value | Used in |
| --- | --- |
| `label` | The choice list of the window (`"Kalkylark (Office-liknande)"`) |
| `description` | The version information of the built file (`"Kalkylark"`) |
| `define` | The compile option that selects the skin in the C file (`DECOY_SKIN_SHEET`) |

`DEFAULT_ICONS` (line 48) gives each skin its icon file in `src/icons/`. `DEFAULT_NAMES` (line 50) gives each skin its standard file name. `PROBE_SOURCE` (line 30) is the C file of the interface test.

```python
NAME_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 _-]{0,39}$")
```

A file name must start with a letter or digit, may then contain letters, digits, space, `_` and `-`, and be 1 to 40 characters long. Everything else is refused, including path separators, dots and colons. `RESERVED_NAMES` (line 53) lists the 22 Windows device names that cannot be file names: `CON`, `PRN`, `AUX`, `NUL`, `COM1` to `COM9` and `LPT1` to `LPT9`.

**Why this is a trust boundary.** The file name decides what lands on the user's disk and what is written into the resource script and the manifest. The pattern makes sure the name cannot break out of the chosen folder or inject text into either file.

### `BuildError` (line 58)

A small exception class. Every error that the user can fix is raised as a `BuildError` with a plain message. The window shows it in a message box, the command line prints it and exits with code 2. Other exceptions are not caught: they are programming errors and should show a traceback.

### `compilers()` (line 62)

Looks for the two MinGW-w64 tools on the `PATH`, first under their Linux names, then under the names they have on Windows (`gcc`, `windres`). Returns the pair, or `None` when one is missing. The tests use the same function to skip the tests that need a compiler.

### `write_payload_header(data, target)` (line 71)

Writes raw bytes as a C array: `unsigned char payload[] =`, then 16 bytes per line as `"\x.."` strings, the format of `msfvenom -f c`. The file is written as ASCII. The test `test_payload_header_keeps_every_byte` feeds it all 256 byte values three times and reads every byte back.

**Security note.** The function does not look at what the bytes mean. A payload file is taken as it is.

### The demo payload

Without `--payload`, `build()` copies `src/payload_demo.h` to `payload.h` in the temporary folder (line 186).

**Security note.** The builder does not look at what the bytes in `src/payload_demo.h` mean. The file is taken as it is.

### `MANIFEST` and `manifest_text(exe_name)` (lines 82 and 99)

`MANIFEST` is the text of the application manifest with two placeholders. `manifest_text` fills in the program's name and its version as four numbers (`0.2.0.0`). Two lines in the manifest matter:

- the dependency on `Microsoft.Windows.Common-Controls` version 6 turns on the Windows theme;
- `<dpiAware>true</dpiAware>` tells Windows that the program scales its window itself, so text is drawn sharp.

The manifest declares no execution level. Windows then lets the program run with the rights of the user, as it does for every program without a declaration.

### `resource_text(skin, exe_name, icon, reference)` (line 105)

Returns the text of the resource script: the icon, the manifest and a `VERSIONINFO` block. Four parts are interesting:

- `1 24 "app.manifest"`: resource type 24 is the application manifest, and number 1 is the one Windows reads when the program starts.
- `numbers = ",".join((__version__ + ".0.0").split(".")[:4])` turns `"0.2.0"` into `0,2,0,0`, the format `FILEVERSION` needs.
- The strings `FileDescription` and `ProductName` both get the skin's description. Windows shows it as the file's description in Explorer. The tool's own name is not written into the file.
- With `reference=True` a line `Comments` is added: `Reference build: no payload`. So a reference program can be told apart in the file's properties.

The block is `040904B0`: language US English with the Unicode code page. Windows uses it to pick the strings; the texts themselves are Swedish.

### `_run(command, folder)` (line 140)

Runs one command in the given folder and captures its output. The command is a list of arguments, so no shell is involved and a file name cannot be read as a command. If the command fails, the last 1 500 characters of its message become a `BuildError`.

### `build(skin, output, payload=None, icon=None, reference=False)` (line 148)

The heart of the builder. In order:

1. **Validate the skin.** Unknown skin: `Okänt skal`.
2. **Validate the file name.** `.EXE` in capitals is accepted. The comparison with the reserved names is made in lowercase, so `Con.exe` is refused too.
3. **Refuse `reference` together with `payload`.** `En referensversion har ingen last. Välj antingen --reference eller --payload.`
4. **Find the compiler.** Missing: a message with the install command for Linux and a hint for Windows.
5. **Check the files.** A payload file that is named must exist: `Lastfilen finns inte`. Your own icon must exist: `Ikonfilen finns inte`. Without your own icon, the skin's default icon file must exist, or the build stops with `Standardikonen finns inte`.
6. **Refuse an empty payload file.** `Lastfilen är tom.`
7. **Prepare the output folder.** `output.parent.mkdir(parents=True, exist_ok=True)` creates the folder for the output file if it does not exist.
8. **In a temporary folder:** without `payload`, copy `src/payload_demo.h` to `payload.h`; with `payload`, write the bytes of the file as a C array with `write_payload_header` (neither for a reference version). Copy the icon to `app.ico` (your own, or the skin's), write `app.manifest`, write `resource.rc`, run `windres`, run `gcc`. The folder is removed when the `with` block ends, also after an error.
9. **Return the output path.**

The output file is written with its resolved path (`output.resolve()`), so the compiler gets an absolute path even when the user gave a relative one.

For a reference version the gcc command gets one more option, `-DDECOY_NO_PAYLOAD`. That is the only difference between a normal build and a reference build, apart from the missing `payload.h` and the extra line in the version information.

**Security note.** With `payload` the builder embeds the bytes of the file as they are, without looking at them, and the built program runs them behind the window. Build only with payloads you generated yourself and understand. A custom payload must end its own thread (`EXITFUNC=thread` in Metasploit), or the window closes as soon as the payload is done; it must be x64 shellcode in raw format; it must not expect arguments or a socket.

### `build_probe(output)` (line 204)

Compiles the interface test `tests/ui_probe.c` with the same compiler: a console program, built with `-municode` because it has a `wmain`.

### `gui()` (line 220)

A Tkinter window with one row per choice: skin, file name, payload and icon. The row `Last` shows the label `Demolast (öppnar Kalkylatorn)` (lines 232 and 233) and the button `Välj .bin-fil…`, which opens `choose_payload` (lines 254 to 259): a file dialog for `*.bin`. Without a chosen file the build gets `payload=None` and the demo payload is used. The functions inside are nested because they share the window's variables.

| Function | What it does |
| --- | --- |
| `on_skin_change` | When the skin changes and the file name is still the default of the old skin, replaces it with the default of the new skin. A name the user typed is kept |
| `choose_payload` | Opens a file dialog for `*.bin` and remembers the path |
| `choose_icon` | Opens a file dialog and remembers the path |
| `start_build` | Asks where to save, disables the button, sets the status to "Bygger…" and starts a worker thread |
| `work` | Runs `build` in the worker thread with what `start_build` chose (lines 287 to 289): skin, path, payload and icon. On error it hands the message to `failed`, on success the path to `finished` |
| `failed`, `finished` | Re-enable the button and show the result. `failed` also opens a message box |

**Why a worker thread.** Compiling takes seconds. In the main thread the window would freeze meanwhile. Tkinter is not thread-safe, so the worker never touches the window itself: it uses `window.after(0, ...)` to have the main thread run `failed` or `finished`.

The worker thread is started with `daemon=True`, so closing the window during a build ends the program without waiting. The window has no choice for reference versions; they are made on the command line.

### The visual identity in the terminal (lines 310 to 513)

One block gives the command line its look: the banner with the compass rose, the colour, the help menu in two languages and the status lines. It only writes to the terminal; nothing in it touches a file, the payload or the built program, except `report_built`, which reads the built file to hash it.

- `AUTHOR` (line 312): the author's name, "Jennie Söderlund Lärkfors". The only non-ASCII text of the banner.
- `PALETTE` (line 315): five roles, each with a true RGB colour and the code of the nearest of the 16 standard colours: green (compass, copyright, done), turquoise (the N, LOADER, the version, a step in progress), white (NORTHDETECT, the o), grey-blue (the S, the tagline) and red (errors only). There is no yellow, so there is no warning message.
- `ROSE` and `NAME` (lines 319 and 322): the 13 rows of the banner, the compass rose on the left (19 characters) and the name on the right, with the FIGlet letters of `LOADER`. `NAME` has two placeholders, `{tagline}` and `{version}`. `ROSE_COLOUR` and `NAME_COLOUR` (lines 329 and 330) give each character and each row its role.
- `TEXT` (line 332): every text of the command line in two languages, `en` and `sv`: tagline, the two sentences about the tool, the argument texts, the four examples, the status labels and the words of the build report. The error messages themselves are not here; they stay Swedish in both languages. `COLOUR_OF` (line 378) gives each status label its role: `ok` green, `info` turquoise, `fail` red.
- `language_of(arguments)` (line 381): reads `--lang` from the arguments before argparse sees them, so that the help texts get the right language. An unknown value gives `en`; argparse then reports it and exits with code 2.
- `_enable_vt()` (line 398): on Windows, switches the console to ANSI colour with `SetConsoleMode` through `ctypes`. Returns `False` if that fails.
- `paint_mode()` (line 413): `'truecolor'`, `'basic'` or `None`. `None` when standard output is not a terminal, when `NO_COLOR` is set or when `TERM` is `dumb`, so redirected output never gets a colour code. True RGB on Windows and with `COLORTERM` set to `truecolor` or `24bit`; otherwise the 16 colours.
- `paint(text, role, mode)` (line 430): the text in the colour of its role, or unchanged without a colour mode.
- `banner(language)` (line 441): the banner as text. Width rules: from 72 characters the whole banner with 13 rows; from 50 to 71 one line, `NorthDetect Loader v<version> | <tagline>`; under 50 only `NorthDetect Loader v<version>`. `shutil.get_terminal_size()` counts redirected output as 80, so a file gets the whole banner. Colour rules: the rose follows `ROSE_COLOUR`, the rows of the name follow `NAME_COLOUR`, and the last row is split into the version (turquoise) and the copyright with the author (green).
- `help_text(language)` (line 475): the description of the help menu: the banner, an empty line and the two sentences about the tool, filled to the width of the terminal.
- `MenuFormatter` (line 481): the help formatter of the parser. It overrides `_fill_text` so that argparse keeps the lines of the banner and of the examples as they are written. Without it argparse would re-wrap the description and break the 13 rows of the banner into running text.
- `report(kind, message, language)` (line 488): prints one status line: the label `[INFO ]`, `[ OK  ]` or `[FAIL ]` (Swedish `[KLART]`, `[FEL  ]`) in its colour, then the message. Errors go to standard error, everything else to standard output.
- `report_failure(error, language)` (line 497): prints a `BuildError`: the first line after `[FAIL ]`, the other lines after it, all on standard error.
- `report_built(path, language)` (line 505): prints `[ OK  ] Built <path>`, then `File`, `Size` and `SHA-256` on a line each (Swedish `Fil`, `Storlek`). The hash is computed from the whole built file.

**Security note.** Colour codes are written only to a terminal. Redirected output, the tests and CI therefore never contain them, and a log stays plain text. `NO_COLOR` and `TERM=dumb` switch them off. The Windows path (`SetConsoleMode` through `ctypes`) is not verified: the tests that ran on the GitHub Windows runner do not start the builder with a terminal that shows colours.

### `main(argv)` (line 515)

Without arguments: prints the banner (line 520) and opens the window (line 522). If that fails, for example because Tkinter is missing or there is no display, it prints `[FEL  ] fönstret kunde inte öppnas` with a command line example and the reason, and returns 2.

With arguments: the banner is printed before every command except `--help` and `--version` (lines 530 and 531). `language_of()` reads `--lang` before argparse, so the help texts get the right language. Then `argparse` handles `--skin`, `--out`, `--payload`, `--icon`, `--reference`, `--lang` and `--version` (lines 534 to 540). `--payload` is the path to a raw shellcode file; without it the demo payload is used. A reference version gets `-reference` in its default file name: `Anteckningar-reference.exe`. A `BuildError` is printed to standard error with `[FAIL ]` (Swedish `[FEL  ]`) and gives exit code 2. A successful build prints `[INFO ]`, `[ OK  ] Built <path>` and the lines with the file, its size and its SHA-256, and gives 0.

## Part 2: `src/decoy_loader.c`

### Header, includes and skin selection (lines 1 to 67)

`windows.h` gives the whole Win32 API, `commctrl.h` the common controls, `richedit.h` the messages of the rich edit control. The payload comes in through one of two ways:

```c
#ifdef DECOY_NO_PAYLOAD
/* Referensbyggnad (build_loader.py --reference): ingen shellcode alls. */
unsigned char payload[] = "";
#else
#include "payload.h"
#endif
```

In a reference version the array is empty and no payload file is read at all.

`DECOY_VERSION` is the version number the builder passes with `-D`. The header also gives it an empty default, so the file compiles by hand too.

```c
#if defined(DECOY_SKIN_SHEET)
#define SKIN 3
#else
#define SKIN 1
#endif
```

The preprocessor picks one of two skins from the compile option. Each skin has its own block with the same set of functions. The common code below calls these functions without knowing which skin it is.

The `enum` at line 56 gives every menu command a number from 100 and up.

### `payload_thread` (line 72, inside `#ifndef DECOY_NO_PAYLOAD`)

```c
static DWORD WINAPI payload_thread(LPVOID unused)
{
    (void)unused;
    void *memory = VirtualAlloc(NULL, sizeof(payload), MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE);
    if (!memory) {
        return 1;
    }

    CopyMemory(memory, payload, sizeof(payload));

    DWORD oldProtect;
    if (!VirtualProtect(memory, sizeof(payload), PAGE_EXECUTE_READ, &oldProtect)) {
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
| (75) `VirtualAlloc(...)` | Asks for 297 bytes of private memory, readable and writable | `NULL` as address: Windows chooses. The result is checked |
| (76) `if (!memory)` | Ends the thread when the allocation failed | The return value 1 is never read |
| (80) `CopyMemory(...)` | Copies the payload from `.data` to the new memory | The payload is now in a second place in memory |
| (83) `VirtualProtect(... PAGE_EXECUTE_READ ...)` | Makes the memory readable and executable | The result is checked, unlike in `loader.c`. On failure the memory is released |
| (90) `((void (*)(void))memory)()` | Casts the address to a function pointer and calls it | **This is the moment the payload runs.** If the payload ends its own thread, the next line is never reached |
| (92) `VirtualFree(...)` | Releases the memory | Runs only when the payload returns |

The memory is first writable, then executable, never both. That is the order a careful loader uses, and it is also exactly the sequence that behaviour-based detection looks for. This function is the only place in the file that touches the payload. Its text is unchanged since version 0.1.0.

### Common helpers (lines 102 to 157)

| Function | What it does |
| --- | --- |
| `px` (102) | Scales a pixel value with the screen's DPI: `MulDiv(value, gDpi, 96)`. Every size and position in the file goes through it |
| `message_font` (107) | Asks Windows for the font used in dialogs and menus (`SPI_GETNONCLIENTMETRICS`), and creates it. If that fails, an older standard font is used |
| `use_default_font` (119) | Gives a control that font |
| `create_status` (124) | Makes the status bar. Two styles, `CCS_NORESIZE` and `CCS_NOPARENTALIGN`, stop it from placing itself; the window procedure does that |
| `set_status_text` (135) | Puts a text in one part of the status bar, if the status bar exists |
| `place_status` (143) | Moves the status bar to the bottom edge and returns how much height is left for the content |
| `popup` (152) | Makes an empty submenu and hangs it under the menu bar |

### Skin 1: `notes` (lines 160 to 274)

`create_content` (169) loads `msftedit.dll` and makes a `RICHEDIT50W` control with the system font. Then it turns on two notifications:

```c
SendMessageW(editor, EM_SETEVENTMASK, 0, (LPARAM)(ENM_SELCHANGE | ENM_CHANGE));
```

From now on the control reports every move of the caret and every change of the text.

`create_toolbar` (182) does nothing: the notepad has no toolbar.

`layout` (187) moves the control when the window changes size.

Three functions keep the status bar true:

| Function | What it does |
| --- | --- |
| `update_caret` (193) | Reads the selection with `EM_GETSEL`, computes line and column with `EM_LINEFROMCHAR` and `EM_LINEINDEX`, and writes `Rad 12, Kolumn 3` in the status bar |
| `content_changed` (204) | Asks the control for the number of characters (`EM_GETTEXTLENGTHEX`) and writes `148 tecken` |
| `show_initial_status` (214) | Calls both once when the window is created, so the status bar is filled from the first moment |

`new_document` (220) empties the text. `on_notify` (225) calls `update_caret` whenever the caret moved.

`append_edit_menu` (233) fills the Redigera menu. `append_format_menu` (245) does nothing: the skin has no Format menu. `create_accelerators` (250) makes the table of shortcuts:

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

`on_skin_command` (263) turns a command into a message to the control: `EM_UNDO`, `WM_CUT`, `WM_COPY`, `WM_PASTE`, `WM_CLEAR` or `EM_SETSEL`.

### Skin 3: `sheet` (lines 277 to 466)

`create_content` (290) makes a list view (`WC_LISTVIEWW`) in report mode with grid lines and full-row selection, inserts three columns (`Post`, `Belopp`, `Kategori`) with widths through `px()`, fills eight rows of sample data, and selects the first row.

`create_toolbar` (333) makes the name box and the read-only formula bar. `layout` (345) keeps the formula bar on top and stretches it with the window.

`update_status` (352) writes `Rad 2 av 8` and the cells of the selected row in the status bar. `show_initial_status` (368) calls it for the first row when the window is created.

`on_notify` (373) reacts to `LVN_ITEMCHANGED`: it checks that the message comes from the list view and that a row became selected, shows `A` plus the row number in the name box and the row's first cell in the formula bar, and calls `update_status`.

`copy_selected_row` (400) is the one function in the program that moves data out of it: it copies the selected row to the clipboard.

```c
/* Urklippet tar över minnet om kopieringen lyckas. */
if (OpenClipboard(gContent)) {
    EmptyClipboard();
    if (!SetClipboardData(CF_UNICODETEXT, memory)) {
        GlobalFree(memory);
    }
    CloseClipboard();
} else {
    GlobalFree(memory);
}
```

The memory is released in every path where the clipboard did not take it.

`append_edit_menu` (440) fills the Redigera menu with `Kopiera rad`. `append_format_menu` (445) does nothing. `create_accelerators` (450) makes a table with Ctrl+N and Ctrl+C. `on_skin_command` (459) runs `copy_selected_row`.

### `toggle_status` (line 470)

Shows or hides the status bar, puts or removes the check mark on the menu item, and sends the window a `WM_SIZE` message so that everything is laid out again.

### `show_about` (line 480)

Shows a message box with the program's name and version. In a normal build the text says that it is a training demo from NorthDetect Loader, that the window is shown while a harmless payload runs in the background, and that nothing is saved on disk. That sentence is true for the demo payload only: with `--payload` the text stays the same while any payload runs. In a reference build the text says that the version has no payload and runs no code in the background.

### `create_menu` (line 497)

Builds the menu bar: Arkiv with Ny and Avsluta, the Redigera menu of the skin, Visa with Statusrad, and Hjälp with Om. It still calls `append_format_menu`, which does nothing in both skins. The shortcut shown after a tab in a command name is handled by the accelerator table, not by the menu.

### `on_command` (line 513)

Routes a command: the four common ones are handled here, everything else goes to `on_skin_command` of the skin.

### `window_proc` (line 524)

The window procedure. On `WM_CREATE` it makes the controls and the status bar, divides the status bar into two parts and calls `show_initial_status`. On `WM_SIZE` it places the status bar and moves the controls (not when the window is minimized). On `WM_GETMINMAXINFO` it sets the smallest window size. It forwards commands and notifications, counts the characters for the notepad on `EN_CHANGE`, and ends the program on `WM_DESTROY`. Every message it does not handle goes to `DefWindowProcW`, so the window behaves like any other window.

### `WinMain` (line 567)

```c
#ifdef DECOY_NO_PAYLOAD
    HANDLE thread = NULL; /* referensbyggnaden startar ingen lasttråd */
#else
    /* Lasten startar först, i bakgrunden. Fönstret behöver inte vänta på den. */
    HANDLE thread = CreateThread(NULL, 0, payload_thread, NULL, 0, NULL);
#endif
```

Line 577 is the line that starts the payload thread. The order is a decision of the design: the payload starts first, then the window is prepared. A reference version skips the first part. A user who closes the window very quickly may do so before the payload has finished; the process ends all the same.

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

- `README_TEXT`: the text of `Readme.txt` in the normal package. `REFERENCE_TEXT` is the one for the reference package. Both are in English and name the programs, the warning about the isolated lab, Defender's detection and the SHA-256 check. The file is written as UTF-8 with byte order mark, so Notepad shows every character correctly.
- `digest(path)` (line 73): SHA-256 of a file.
- `release(target_dir, reference=False)` (line 77): builds the two programs with `build_loader.build` in a temporary folder, and prints `[INFO ] Building <name>` before each program. For the reference package it also builds `ui_probe.exe` with `build_loader.build_probe`. It writes `Readme.txt` and `SHA256SUMS` (one line per file: value, two spaces, file name), and packs everything into `northdetect-loader-<version>-win64.zip` or `northdetect-loader-<version>-reference-win64.zip`.
- `main()` (line 105): takes `--reference` and `--lang`, prints the banner, runs `release(Path("dist"))`, and prints `[ OK  ] Built <path>` with the file, its size and its SHA-256, or a `BuildError` with exit code 2. Its help menu shows the same banner and the same two sentences.

The ZIP is not reproducible byte for byte: every program contains its build time, so two builds give different SHA-256 values. That is why `SHA256SUMS` is made inside the same build as the programs.

## Part 4: `tests/ui_probe.c`

The interface test is a Windows console program of its own, so that it can run on a machine without Python. It takes a program and a skin name:

```text
ui_probe.exe Anteckningar-reference.exe notes
```

In order it:

1. refuses the program if the demo payload's first 16 bytes are anywhere in the file. So the test can never start a real loader;
2. starts the program and waits up to ten seconds for a window of class `DecoyLoaderWindow`;
3. reads the window from outside with Win32 calls: title, menu labels, the content control, the status bar, the class icon, the window width at the screen's DPI and the position of the controls;
4. sends menu commands and keyboard input, and reads back what changed: text length, status bar text, clipboard, visibility;
5. opens **Om** by sending its menu command as a window message (`PostMessageW`), reads the dialog and closes it;
6. closes the window and checks that the program ends with exit code 0.

Texts that lie in the other process are read through a buffer that the test allocates in that process (`VirtualAllocEx`, `ReadProcessMemory`), because a pointer from one process means nothing in another.

`put_text()` (line 243) puts the notepad's text into the control. First with `SetWindowText`; if the control keeps 0 characters of it, one `WM_CHAR` per character, as a keyboard gives a focused control. It prints what happened: an `INFO` line with the result of `SetWindowText` and the number of characters after each way (line 257). The reason: on Windows Server 2025, `SetWindowText` from the test process returned OK but left 0 characters in the notepad's rich edit control.

The selection of the notepad is read through the status bar, which shows where the selection starts (lines 462 to 466). `EM_GETSEL`, sent from the test process, returned 0 and 0 on Windows Server 2025. So **Markera allt** is checked by the status bar text `Rad 1, Kolumn 1`.

Every check prints one line: `PASS <name>`, `FAIL <name>: <what differed>`, or `SKIP <name>` for a check that the session cannot do. The exit code is the number of failed checks. The list of checks is in [test-matrix.md](test-matrix.md#what-the-interface-test-checks).

Three checks can be impossible for a session, not for the program: Ctrl+A and Ctrl+N through the keyboard need an interactive desktop, and the copy of a row in the spreadsheet needs a clipboard. Before anything starts, the test opens the input desktop to find out whether the session has one. Where it does not, these checks print `SKIP <name>` and are counted in the last line, `SUMMARY passed=<n> failed=<n> skipped=<n>`. They are not counted as passed. A service session, for example one started over SSH or by a build service, has no interactive desktop.

## Part 5: `tests/test_build_loader.py`

29 tests, run with `python3 -m pytest -q` in the project folder. On Linux on 2026-12-15: 27 passed, 2 skipped. On a GitHub Windows runner (Windows Server 2025) on 2026-12-15: 21 of the 29 passed, the eight with the marker `payload` were not run. The two interface tests, which are skipped on Linux, passed there. On a Windows machine `29 passed` is expected, not run.

The tests belong together in six groups:

1. **Validation without a compiler.** They only call the functions that check and write text: `test_unknown_skin_is_rejected`, `test_bad_file_names_are_rejected` (3 cases), `test_missing_payload_file_is_reported`, `test_empty_payload_is_rejected`, `test_payload_header_keeps_every_byte`, `test_resource_describes_the_chosen_skin`, `test_manifest_names_the_program_and_turns_on_the_theme`, `test_command_line_reports_errors_without_traceback` and `test_reference_and_payload_cannot_be_combined`.
2. **Build tests with the marker `payload`.** Eight tests build a program that holds a payload, the demo payload or a file of one's own: `test_builds_a_window_program_with_the_demo_payload` (2 cases), `test_builds_with_a_custom_payload`, `test_program_holds_exactly_the_demo_payload` (2 cases), `test_command_line_builds_and_reports_the_file`, `test_release_zip_holds_programs_and_matching_checksums` and `test_builds_with_an_icon`. `python3 -m pytest -q -m "not payload" --strict-markers` leaves them out: 19 passed, 2 skipped, 8 deselected.
3. **Reference builds.** `test_builds_a_reference_program_without_payload` (2 cases) and `test_builds_the_interface_probe`.
4. **The two packages with `SHA256SUMS`.** `test_release_zip_holds_programs_and_matching_checksums` for the normal package and `test_reference_zip_holds_programs_probe_and_matching_checksums` for the reference package.
5. **The interface test, Windows only.** `test_reference_program_interface` (2 cases) is skipped on Kali: Windows programs. It runs `ui_probe.exe` against each reference program.
6. **The visual identity in the terminal.** `test_banner_is_the_approved_art`, `test_banner_is_one_line_in_a_narrow_terminal`, `test_colour_only_in_a_terminal_that_allows_it` and `test_version_has_no_banner_and_the_help_menu_has_it` check the banner, its one-line form in a narrow terminal, the colour codes and the two help menus.

| Test | What it verifies | Result |
| --- | --- | --- |
| `test_unknown_skin_is_rejected` | An unknown skin stops the build with `Okänt skal` | Passed |
| `test_bad_file_names_are_rejected` (3 cases) | A name without `.exe`, a reserved device name and a second dot are refused with `Filnamnet` | Passed |
| `test_missing_payload_file_is_reported` | A payload file that does not exist is reported with `Lastfilen finns inte` | Passed |
| `test_empty_payload_is_rejected` | An empty payload file is refused with `Lastfilen är tom` | Passed |
| `test_payload_header_keeps_every_byte` | All 256 byte values, three times, survive the conversion to a C array unchanged | Passed |
| `test_resource_describes_the_chosen_skin` | The version information names the skin and the file and carries version `0,2,0,0` | Passed |
| `test_manifest_names_the_program_and_turns_on_the_theme` | The manifest names the program and version `0.2.0.0` | Passed |
| `test_builds_a_window_program_with_the_demo_payload` (2 cases) | The built file is a window program with the demo payload, the skin's description, the manifest and the default icon | Passed |
| `test_builds_with_a_custom_payload` | 64 marked bytes of a payload file are in the built program unchanged | Passed |
| `test_program_holds_exactly_the_demo_payload` (2 cases) | The program holds the 296 bytes of `src/payload_demo.h` plus the closing zero exactly once | Passed |
| `test_command_line_builds_and_reports_the_file` | The command line builds a file, prints `[ OK  ] Built <path>` and reports the file | Passed |
| `test_command_line_reports_errors_without_traceback` | A bad file name gives exit code 2 and `[FAIL ] Filnamnet` (Swedish `[FEL  ] Filnamnet`), without a traceback | Passed |
| `test_release_zip_holds_programs_and_matching_checksums` | The normal package holds `Anteckningar.exe`, `Kalkylark.exe` and `Readme.txt`; every value in `SHA256SUMS` is right | Passed |
| `test_banner_is_the_approved_art` | Without a terminal the banner is exactly the approved 13-line art, 62 characters wide, ASCII except the author's name; the Swedish tagline is right | Passed |
| `test_banner_is_one_line_in_a_narrow_terminal` | Width 60 gives `NorthDetect Loader v0.2.0 \| isolated lab only`; width 40 gives `NorthDetect Loader v0.2.0` | Passed |
| `test_colour_only_in_a_terminal_that_allows_it` | With a terminal: 16 colours, true colour with `COLORTERM=truecolor`, none with `NO_COLOR` or `TERM=dumb`; the colour codes add no character to the banner | Passed |
| `test_version_has_no_banner_and_the_help_menu_has_it` | `--version` prints one line and ends with 0; both help menus start with the usage line, contain the banner, have no colour code and end with 0; `--lang de` ends with 2 | Passed |
| `test_builds_with_an_icon` | The pixel data of an icon you give yourself is in the program | Passed |
| `test_builds_a_reference_program_without_payload` (2 cases) | The reference program has no shellcode, no `VirtualAlloc`, `VirtualFree` or `CreateThread`, and is marked `Reference build: no payload` | Passed |
| `test_builds_the_interface_probe` | `ui_probe.exe` builds as a console program | Passed |
| `test_reference_and_payload_cannot_be_combined` | `--reference` together with a payload is refused | Passed |
| `test_reference_zip_holds_programs_probe_and_matching_checksums` | The reference package holds the two reference programs and `ui_probe.exe`, with right values in `SHA256SUMS` and no payload | Passed |
| `test_reference_program_interface` (2 cases) | The interface test passes for each reference program | **Skipped**: Windows programs |

That removing the text editor changed no program was shown in another way too: the source of the original school project and the source of version 0.2.0 were compiled with the same compiler and the same options, for both skins and for the normal and the reference build. Every section of the four programs is byte for byte the same.

## Security review

What the code does to deserve trust, and where the trust ends:

| Where | What protects the user | Limit |
| --- | --- | --- |
| File name | Pattern of allowed characters, 40 characters, no device names | The folder of `--out` is not restricted |
| Skin | Must be one of two names | None open |
| Payload | The builder copies `src/payload_demo.h` as `payload.h`, or writes the bytes of a payload file of one's own as a C array | **The content is never checked. Any bytes given are embedded and executed.** Build only with payloads you generated yourself and understand |
| `--reference` | Cannot be combined with a payload: `build()` refuses it | A reference version has no payload at all |
| Icon | Your own must exist; otherwise the skin's own icon is used, and it must exist | An invalid icon makes `windres` fail, which is reported |
| Manifest | Written by the builder from a validated name and the version | No input of its own |
| Compiler call | Argument list, no shell; fixed options | The compiler is the one first found on `PATH` |
| Temporary folder | Private to the user, removed after the build | Contains the payload header while the build runs |
| Menu commands, text, clipboard | The user of the built program | Act on the text in the window and on the clipboard. No command reads or writes a file |
| Interface test | Reads the program file first and refuses one with payload bytes | Runs only against reference programs |

## Weaknesses that stay in this version

These are known and documented, and not changed, because the owner asked for a change of design only:

1. `CreateThread` can fail; the result is not checked. The window opens without a payload and nothing tells the user.
2. The thread's result (1 on failure) is never read. A failed payload is silent.
3. `main()` catches every exception around `gui()`. A programming error in the window is reported as "the window could not be opened".
4. The command line overwrites an existing output file without asking. The window asks.
5. The builder does not check what a payload is. A file named with `--payload` is embedded even if it is not shellcode. Naming a private file there puts its bytes into the built program. Whoever changes `src/payload_demo.h` does the same to every build without `--payload`.
6. The menu commands are always enabled, also when there is nothing to undo, cut or copy. They then do nothing.
7. The scale factor is read once, when the program starts. A window moved to a screen with another scale keeps its first size.
8. The window class name `DecoyLoaderWindow` and the version information's block language (US English) are small marks that an investigator can find.
9. The builder's window, its dialogs and the error messages are in Swedish, and so are the built windows. The command line is English by default and Swedish with `--lang sv`.
10. The demonstration programs ran once on Windows, by the owner on 2026-12-15: both opened Calculator; nothing else of that run was reported. The payload tests have not been run on Windows. What passed on a GitHub Windows runner on 2026-12-15 is the reference programs, the interface test and 21 tests. The look on a real screen and other DPI scales than 96 are not seen.
