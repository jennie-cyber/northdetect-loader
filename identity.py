#!/usr/bin/env python3
"""NorthDetect Loaders visuella identitet i terminalen: alternativ E, kompassrosen.

Bannern, färgerna och statusraderna [INFO ], [ OK  ] och [FAIL ]. Samma bild i
loader.py, endpoint_server.py, build_exe.py och make_release.py.
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
import textwrap

VERSION = "0.2.0"

AUTHOR = "Jennie Söderlund Lärkfors"

# Rollernas färger: äkta RGB där terminalen klarar det, annars 16-färgarskoden.
PALETTE = {"green": ("#2ea043", "32"), "cyan": ("#35d8bc", "36"), "white": ("#eef5ff", "97"),
           "grey": ("#8ba3bb", "90"), "red": ("#ff8f8f", "91")}

# Bannern är 13 rader: kompassrosen till vänster (19 tecken) och namnet till höger.
ROSE = ["       N", "       |", "   \\   |   /", "    \\  |  /", "     \\ | /", "   ---\\|/---",
        "       o", "   ---/|\\---", "     / | \\", "    /  |  \\", "   /   |   \\", "       |",
        "       S"]
NAME = ["", "", "N  O  R  T  H  D  E  T  E  C  T", "",
        "#      ###   ###  ####  ##### ####",
        "#     #   # #   # #   # #     #   #",
        "#     #   # ##### #   # ####  ####",
        "#     #   # #   # #   # #     #  #",
        "#####  ###  #   # ####  ##### #   #", "", "{tagline}", "",
        "v{version} | (c) 2026 " + AUTHOR]
ROSE_COLOUR = {"N": "cyan", "S": "grey", "o": "white"}  # allt annat i rosen är mörkgrönt
NAME_COLOUR = {2: "white", 4: "cyan", 5: "cyan", 6: "cyan", 7: "cyan", 8: "cyan", 10: "grey"}
TAGLINE = "Windows loader - isolated lab only"
NARROW = "isolated lab only"

LABELS = {"ok": "[ OK  ]", "info": "[INFO ]", "fail": "[FAIL ]"}
COLOUR_OF = {"ok": "green", "info": "cyan", "fail": "red"}


def _enable_vt() -> bool:
    """Slår på ANSI-färger i Windows konsol. False om det inte går."""
    import ctypes

    try:
        kernel32 = ctypes.windll.kernel32
        for handle in (-11, -12):  # standardutdata och felutdata
            mode = ctypes.c_uint32()
            if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                kernel32.SetConsoleMode(handle, mode.value | 0x0004)  # virtual terminal processing
    except (AttributeError, OSError):
        return False
    return True


def paint_mode() -> str | None:
    """'truecolor', 'basic' eller None.

    None utan terminal (fil, rör, tester), med NO_COLOR eller med TERM=dumb, så att
    omdirigerad utdata aldrig får färgkoder.
    """
    if os.environ.get("NO_COLOR") is not None or os.environ.get("TERM") == "dumb":
        return None
    if not getattr(sys.stdout, "isatty", lambda: False)():
        return None
    if sys.platform == "win32" and not _enable_vt():
        return None
    if sys.platform == "win32" or os.environ.get("COLORTERM") in ("truecolor", "24bit"):
        return "truecolor"
    return "basic"


def paint(text: str, role: str, mode: str | None) -> str:
    """Texten i rollens färg. Utan färgläge lämnas texten som den är."""
    if not mode:
        return text
    rgb, basic = PALETTE[role]
    if mode == "basic":
        return f"\x1b[{basic}m{text}\x1b[0m"
    red, green, blue = (int(rgb[at:at + 2], 16) for at in (1, 3, 5))
    return f"\x1b[38;2;{red};{green};{blue}m{text}\x1b[0m"


def banner() -> str:
    """Bannern som text: kompassrosen, namnet, taglinen, versionen och upphovspersonen.

    Under 72 tecken terminalbredd blir den en rad, under 50 bara namnet och versionen.
    Omdirigerad utdata räknas som 80 tecken och får ingen färg.
    """
    mode = paint_mode()
    head = paint("NorthDetect Loader ", "white", mode) + paint(f"v{VERSION}", "cyan", mode)
    width = shutil.get_terminal_size().columns
    if width < 50:
        return head
    if width < 72:
        return f"{head} | {paint(NARROW, 'grey', mode)}"
    rows = []
    for index, (rose, name) in enumerate(zip(ROSE, NAME)):
        runs = []  # intilliggande tecken i rosen med samma färg samlas
        for char in rose.ljust(19):
            role = ROSE_COLOUR.get(char, "green") if char != " " else ""
            if role and runs and runs[-1][0] == role:
                runs[-1][1] += char
            else:
                runs.append([role, char])
        name = name.format(version=VERSION, tagline=TAGLINE)
        if index == 12:
            version, _, author = name.partition(" | ")
            name = paint(version, "cyan", mode) + " | " + paint(author, "green", mode)
        elif name:
            name = paint(name, NAME_COLOUR.get(index, "white"), mode)
        rows.append("".join(text if not role else paint(text, role, mode)
                            for role, text in runs) + name)
    return "\n".join(row.rstrip() for row in rows)


def help_text(about: str) -> str:
    """Beskrivningen i hjälpmenyn: bannern och meningarna om programmet."""
    width = shutil.get_terminal_size().columns - 2
    return banner() + "\n\n" + textwrap.fill(about, width)


class MenuFormatter(argparse.HelpFormatter):
    """Hjälpmeny som behåller bannerns och exempelens rader som de är skrivna."""

    def _fill_text(self, text: str, width: int, indent: str) -> str:
        return "\n\n".join(indent + paragraph for paragraph in text.split("\n\n"))


def report(kind: str, message: str) -> None:
    """Skriver en statusrad: [INFO ], [ OK  ] eller [FAIL ].

    Fel går till felutdata, allt annat till standardutdata.
    """
    label = paint(LABELS[kind], COLOUR_OF[kind], paint_mode())
    print(f"{label} {message}", file=sys.stderr if kind == "fail" else sys.stdout)
