"""Tester för identity.py: bannern enligt alternativ E och färgerna."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import identity  # noqa: E402

BANNER = """       N
       |
   \\   |   /       N  O  R  T  H  D  E  T  E  C  T
    \\  |  /
     \\ | /         #      ###   ###  ####  ##### ####
   ---\\|/---       #     #   # #   # #   # #     #   #
       o           #     #   # ##### #   # ####  ####
   ---/|\\---       #     #   # #   # #   # #     #  #
     / | \\         #####  ###  #   # ####  ##### #   #
    /  |  \\
   /   |   \\       Windows loader - isolated lab only
       |
       S           v0.2.0 | (c) 2026 Jennie Söderlund Lärkfors
"""


def test_banner_is_the_approved_art(monkeypatch):
    monkeypatch.delenv("COLUMNS", raising=False)  # okänd bredd räknas som 80 tecken
    assert identity.banner() == BANNER.rstrip("\n")  # utan terminal: hel och utan färgkod
    assert len(BANNER.splitlines()) == 13 and max(map(len, BANNER.splitlines())) == 62
    assert all(line.isascii() for line in BANNER.splitlines()[:-1])  # bara namnet har Å, Ä och Ö


def test_banner_is_one_line_in_a_narrow_terminal(monkeypatch):
    monkeypatch.setenv("COLUMNS", "60")
    assert identity.banner() == "NorthDetect Loader v0.2.0 | isolated lab only"
    monkeypatch.setenv("COLUMNS", "40")
    assert identity.banner() == "NorthDetect Loader v0.2.0"


def test_colour_only_in_a_terminal_that_allows_it(monkeypatch):
    class Terminal:
        @staticmethod
        def isatty():
            return True

    monkeypatch.setattr(sys, "stdout", Terminal)
    monkeypatch.delenv("COLUMNS", raising=False)
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.delenv("COLORTERM", raising=False)
    monkeypatch.setenv("TERM", "xterm-256color")
    assert identity.paint_mode() == ("truecolor" if sys.platform == "win32" else "basic")
    assert re.sub(r"\x1b\[[0-9;]*m", "", identity.banner()) == BANNER.rstrip("\n")
    monkeypatch.setenv("COLORTERM", "truecolor")
    assert identity.paint_mode() == "truecolor"
    assert identity.paint("LOADER", "cyan", "truecolor") == "\x1b[38;2;53;216;188mLOADER\x1b[0m"
    monkeypatch.setenv("NO_COLOR", "1")
    assert identity.paint_mode() is None and "\x1b" not in identity.banner()
    monkeypatch.delenv("NO_COLOR")
    monkeypatch.setenv("TERM", "dumb")
    assert identity.paint_mode() is None


def test_report_goes_to_the_right_stream(capsys):
    identity.report("info", "one")
    identity.report("ok", "two")
    identity.report("fail", "three")
    out, err = capsys.readouterr()
    assert out == "[INFO ] one\n[ OK  ] two\n" and err == "[FAIL ] three\n"
