#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
\U0001F441\uFE0F  TERMINAL EYES  \U0001F441\uFE0F   v2.0

Iki detayli goz. Fareyi ANLIK takip eder, kirpisir, kaslarini kaldirir.
Harici paket gerekmez. Python 3.7+

DESTEKLENEN TERMINALLER
  Windows : cmd.exe, PowerShell (conhost), Windows Terminal, ConEmu/Cmder,
            Git Bash / MSYS2 / Cygwin (mintty), VS Code terminali
  macOS   : Terminal.app, iTerm2, kitty, WezTerm, Alacritty
  Linux   : GNOME Terminal, Konsole, xfce4-terminal, xterm, urxvt, foot,
            Alacritty, kitty, WezTerm, Linux konsolu (framebuffer)
  Diger   : tmux, screen, SSH oturumlari, VS Code, JetBrains

KULLANIM
  python eyes.py                 # otomatik: terminale en uygun mod
  python eyes.py --help          # tum secenekler
  python eyes.py --diag          # terminal teshisi
"""

import atexit
import math
import os
import random
import shutil
import signal
import sys
import threading
import time
from collections import OrderedDict

VERSION = "2.0"
IS_WIN = os.name == "nt"


# ============================================================================
#  CLI
# ============================================================================

USAGE = """\
\U0001F441  TERMINAL EYES v{v}

  python eyes.py [secenekler]

GORUNUM
  --braille          Braille modu (hucre basina 2x4 nokta) - en detayli
  --blocks           Yarim blok modu (block glyphs) - cmd/PowerShell icin ideal
  --ascii            Duz ASCII modu - kesinlikle her yerde calisir
  --stack            Gozleri ust uste diz
  --side             Gozleri yan yana diz (zorla)
  --size N           Goz genisligi (hucre). auto|small|normal|big veya sayi
  --color [ad]       Renkli iris: green blue brown hazel amber cyan
                     purple pink red gray ice fire
  --no-color         Rengi kapat            --truecolor  24-bit rengi zorla

DAVRANIS
  --fps N            Kare hizi siniri (varsayilan 60)
  --no-mouse         Fare takibi kapali; gozler kendiliginden gezinir
  --calm | --wild    Bakis hareketliligi
  --no-alt           Alternatif ekran tamponunu kullanma

TESHIS
  --diag             Terminal yeteneklerini yazdir ve cik
  --once             Tek kare cizip cik (boru hatti / test icin)
  --bench            Cizim hizini olc ve cik
  -h, --help         Bu yardim

TUSLAR
  q / e    sol / sag kasi kaldir     (Windows konsolu: basili tut)
  a / d    sol / sag gozu kapat
  w        iki kas birden            s   iki goz birden
  space    bilerek kirp              c   renk temasini degistir
  m        fare takibini ac / kapat  r   modu degistir (braille/blok/ascii)
  +  /  -  gozleri buyut / kucult
  ESC veya Ctrl+C ile cikis

ORNEKLER
  python eyes.py --color amber            # kehribar iris
  python eyes.py --blocks --no-color      # eski cmd icin en guvenli
  python eyes.py --ascii --no-mouse       # SSH / dumb terminal
""".format(v=VERSION)


SIZE_PRESETS = {"tiny": 14, "small": 18, "normal": 26, "big": 34, "huge": 44}


class Options(object):
    def __init__(self):
        self.mode = None          # "braille" | "blocks" | "ascii" | None(auto)
        self.plan = None          # "side" | "stack" | None(auto)
        self.size = None          # int | None(auto)
        self.color_name = None    # tema adi
        self.color_mode = None    # "off" | "on" | "truecolor" | None(auto)
        self.fps = 60.0
        self.mouse = True
        self.jitter = 1.0
        self.alt_screen = True
        self.once = False
        self.diag = False
        self.bench = False
        self.help = False
        self.unknown = []


def parse_args(argv):
    o = Options()
    i, n = 0, len(argv)

    def peek_value(idx, inline):
        if inline is not None:
            return inline, idx
        if idx + 1 < n and not argv[idx + 1].startswith("-"):
            return argv[idx + 1], idx + 1
        return None, idx

    while i < n:
        a, inline = argv[i], None
        if a.startswith("--") and "=" in a:
            a, inline = a.split("=", 1)

        if a in ("-h", "--help", "/?"):
            o.help = True
        elif a in ("--braille", "--unicode"):
            o.mode = "braille"
        elif a in ("--blocks", "--block", "--half"):
            o.mode = "blocks"
        elif a == "--ascii":
            o.mode = "ascii"
        elif a == "--stack":
            o.plan = "stack"
        elif a == "--side":
            o.plan = "side"
        elif a == "--once":
            o.once = True
        elif a == "--diag":
            o.diag = True
        elif a == "--bench":
            o.bench = True
        elif a in ("--no-mouse", "--nomouse"):
            o.mouse = False
        elif a in ("--no-alt", "--noalt"):
            o.alt_screen = False
        elif a in ("--no-color", "--nocolor", "--mono"):
            o.color_mode = "off"
        elif a in ("--truecolor", "--24bit"):
            o.color_mode = "truecolor"
        elif a == "--calm":
            o.jitter = 0.35
        elif a == "--wild":
            o.jitter = 2.0
        elif a == "--color":
            v, i = peek_value(i, inline)
            o.color_name = (v or "green").lower()
            if o.color_mode is None:
                o.color_mode = "on"
        elif a == "--fps":
            v, i = peek_value(i, inline)
            try:
                o.fps = max(5.0, min(240.0, float(v)))
            except (TypeError, ValueError):
                pass
        elif a == "--size":
            v, i = peek_value(i, inline)
            if v in SIZE_PRESETS:
                o.size = SIZE_PRESETS[v]
            elif v == "auto":
                o.size = None
            else:
                try:
                    o.size = max(10, min(80, int(v)))
                except (TypeError, ValueError):
                    pass
        else:
            o.unknown.append(a)
        i += 1

    # Ortam degiskenleri (yaygin standartlar)
    if os.environ.get("NO_COLOR") is not None and o.color_mode is None:
        o.color_mode = "off"
    env_theme = os.environ.get("EYES_COLOR")
    if env_theme and o.color_name is None:
        o.color_name = env_theme.lower()
        if o.color_mode is None:
            o.color_mode = "on"
    if os.environ.get("EYES_MODE") in ("braille", "blocks", "ascii") and o.mode is None:
        o.mode = os.environ["EYES_MODE"]
    return o


# ============================================================================
#  Windows konsol katmani (ctypes)
# ============================================================================

STD_INPUT, STD_OUTPUT = -10, -11

# Cikis modu bayraklari
ENABLE_PROCESSED_OUTPUT = 0x0001
ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004
DISABLE_NEWLINE_AUTO_RETURN = 0x0008

# Giris modu bayraklari
ENABLE_PROCESSED_INPUT = 0x0001
ENABLE_LINE_INPUT = 0x0002
ENABLE_ECHO_INPUT = 0x0004
ENABLE_WINDOW_INPUT = 0x0008
ENABLE_MOUSE_INPUT = 0x0010
ENABLE_QUICK_EDIT_MODE = 0x0040
ENABLE_EXTENDED_FLAGS = 0x0080
ENABLE_VIRTUAL_TERMINAL_INPUT = 0x0200

KEY_EVENT, MOUSE_EVENT, WINDOW_BUFFER_SIZE_EVENT = 0x0001, 0x0002, 0x0004
MOUSE_MOVED, MOUSE_WHEELED = 0x0001, 0x0004


class Win(object):
    """Windows konsol API sarmalayicisi. Konsol yoksa ok=False kalir."""

    def __init__(self):
        self.ok = False
        self.k32 = None
        self.hout = None
        self.hin = None
        self.old_out_mode = None
        self.old_in_mode = None
        self.old_cp = None
        self.structs = None
        if not IS_WIN:
            return
        try:
            import ctypes
            from ctypes import wintypes
        except Exception:
            return
        try:
            self.ctypes = ctypes
            self.wintypes = wintypes
            self.k32 = ctypes.WinDLL("kernel32", use_last_error=True)
            self.u32 = ctypes.WinDLL("user32", use_last_error=True)
            self._build_structs()
            self.hout = self.k32.GetStdHandle(STD_OUTPUT)
            self.hin = self.k32.GetStdHandle(STD_INPUT)
            m = ctypes.c_uint32()
            self.has_out_console = bool(
                self.hout not in (0, -1)
                and self.k32.GetConsoleMode(self.hout, ctypes.byref(m))
            )
            if self.has_out_console:
                self.old_out_mode = m.value
            m2 = ctypes.c_uint32()
            self.has_in_console = bool(
                self.hin not in (0, -1)
                and self.k32.GetConsoleMode(self.hin, ctypes.byref(m2))
            )
            if self.has_in_console:
                self.old_in_mode = m2.value
            self.ok = self.has_out_console or self.has_in_console
        except Exception:
            self.ok = False

    def _build_structs(self):
        ctypes = self.ctypes

        class COORD(ctypes.Structure):
            _fields_ = [("X", ctypes.c_short), ("Y", ctypes.c_short)]

        class SMALL_RECT(ctypes.Structure):
            _fields_ = [("Left", ctypes.c_short), ("Top", ctypes.c_short),
                        ("Right", ctypes.c_short), ("Bottom", ctypes.c_short)]

        class CSBI(ctypes.Structure):
            _fields_ = [("dwSize", COORD), ("dwCursorPosition", COORD),
                        ("wAttributes", ctypes.c_ushort),
                        ("srWindow", SMALL_RECT),
                        ("dwMaximumWindowSize", COORD)]

        class KEY_EVENT_RECORD(ctypes.Structure):
            _fields_ = [("bKeyDown", ctypes.c_int),
                        ("wRepeatCount", ctypes.c_ushort),
                        ("wVirtualKeyCode", ctypes.c_ushort),
                        ("wVirtualScanCode", ctypes.c_ushort),
                        ("UnicodeChar", ctypes.c_wchar),
                        ("dwControlKeyState", ctypes.c_uint32)]

        class MOUSE_EVENT_RECORD(ctypes.Structure):
            _fields_ = [("dwMousePosition", COORD),
                        ("dwButtonState", ctypes.c_uint32),
                        ("dwControlKeyState", ctypes.c_uint32),
                        ("dwEventFlags", ctypes.c_uint32)]

        class WINDOW_BUFFER_SIZE_RECORD(ctypes.Structure):
            _fields_ = [("dwSize", COORD)]

        class MENU_EVENT_RECORD(ctypes.Structure):
            _fields_ = [("dwCommandId", ctypes.c_uint32)]

        class FOCUS_EVENT_RECORD(ctypes.Structure):
            _fields_ = [("bSetFocus", ctypes.c_int)]

        class EVENT_UNION(ctypes.Union):
            _fields_ = [("KeyEvent", KEY_EVENT_RECORD),
                        ("MouseEvent", MOUSE_EVENT_RECORD),
                        ("WindowBufferSizeEvent", WINDOW_BUFFER_SIZE_RECORD),
                        ("MenuEvent", MENU_EVENT_RECORD),
                        ("FocusEvent", FOCUS_EVENT_RECORD)]

        class INPUT_RECORD(ctypes.Structure):
            _fields_ = [("EventType", ctypes.c_ushort), ("Event", EVENT_UNION)]

        self.COORD = COORD
        self.CSBI = CSBI
        self.INPUT_RECORD = INPUT_RECORD

    # -- cikis ------------------------------------------------------------
    def enable_vt_output(self):
        """VT islemeyi ac ve GERCEKTEN acildi mi diye geri okuyarak dogrula."""
        if not self.has_out_console:
            return False
        ctypes = self.ctypes
        want = self.old_out_mode | ENABLE_VIRTUAL_TERMINAL_PROCESSING
        if not self.k32.SetConsoleMode(self.hout, want):
            # DISABLE_NEWLINE_AUTO_RETURN olmadan tekrar dene
            if not self.k32.SetConsoleMode(self.hout, want):
                return False
        got = ctypes.c_uint32()
        if not self.k32.GetConsoleMode(self.hout, ctypes.byref(got)):
            return False
        return bool(got.value & ENABLE_VIRTUAL_TERMINAL_PROCESSING)

    def set_utf8(self):
        try:
            self.old_cp = self.k32.GetConsoleOutputCP()
            self.k32.SetConsoleOutputCP(65001)
        except Exception:
            self.old_cp = None

    def write(self, text):
        """WriteConsoleW: kod sayfasindan bagimsiz, Unicode guvenli cikis."""
        ctypes = self.ctypes
        written = ctypes.c_uint32()
        # 32k'lik parcalar halinde yaz (buyuk yazmalar bazi konsollarda kirilir)
        step = 16000
        for k in range(0, len(text), step):
            chunk = text[k:k + step]
            self.k32.WriteConsoleW(self.hout, chunk, len(chunk),
                                   ctypes.byref(written), None)

    def csbi(self):
        ctypes = self.ctypes
        ci = self.CSBI()
        if not self.k32.GetConsoleScreenBufferInfo(self.hout, ctypes.byref(ci)):
            return None
        return ci

    def viewport(self):
        """(cols, rows, left, top) - gorunur pencere, tampon degil."""
        ci = self.csbi()
        if ci is None:
            return None
        w = ci.srWindow
        return (w.Right - w.Left + 1, w.Bottom - w.Top + 1, w.Left, w.Top)

    def set_cursor(self, x, y):
        ci = self.csbi()
        top, left = (ci.srWindow.Top, ci.srWindow.Left) if ci else (0, 0)
        c = self.COORD(int(left + x), int(top + y))
        self.k32.SetConsoleCursorPosition(self.hout, c)

    def show_cursor(self, visible):
        ctypes = self.ctypes

        class CCI(ctypes.Structure):
            _fields_ = [("dwSize", ctypes.c_uint32), ("bVisible", ctypes.c_int)]

        info = CCI()
        if self.k32.GetConsoleCursorInfo(self.hout, ctypes.byref(info)):
            info.bVisible = 1 if visible else 0
            self.k32.SetConsoleCursorInfo(self.hout, ctypes.byref(info))

    def set_attr(self, attr):
        self.k32.SetConsoleTextAttribute(self.hout, attr)

    # -- giris ------------------------------------------------------------
    def enable_raw_input(self):
        """Fare + pencere olaylari acilir, QuickEdit kapatilir.

        QuickEdit acikken konsol fare olaylarini uygulamaya HIC vermez;
        bu yuzden ENABLE_EXTENDED_FLAGS ile birlikte kapatmak sart.
        """
        if not self.has_in_console:
            return False
        mode = (ENABLE_EXTENDED_FLAGS | ENABLE_MOUSE_INPUT
                | ENABLE_WINDOW_INPUT | ENABLE_PROCESSED_INPUT)
        return bool(self.k32.SetConsoleMode(self.hin, mode))

    def restore(self):
        try:
            if self.old_out_mode is not None:
                self.k32.SetConsoleMode(self.hout, self.old_out_mode)
            if self.old_in_mode is not None:
                self.k32.SetConsoleMode(self.hin, self.old_in_mode)
            if self.old_cp:
                self.k32.SetConsoleOutputCP(self.old_cp)
        except Exception:
            pass

    def cursor_pos_cells(self, cols, rows):
        """Yedek yol: global fare imlecini terminal hucresine esle."""
        try:
            ctypes, wintypes = self.ctypes, self.wintypes
            pt = wintypes.POINT()
            if not self.u32.GetCursorPos(ctypes.byref(pt)):
                return None
            hwnd = self.k32.GetConsoleWindow()
            if hwnd:
                r = wintypes.RECT()
                if self.u32.GetClientRect(hwnd, ctypes.byref(r)):
                    origin = wintypes.POINT(0, 0)
                    self.u32.ClientToScreen(hwnd, ctypes.byref(origin))
                    w, h = r.right - r.left, r.bottom - r.top
                    if w > 50 and h > 50:
                        return ((pt.x - origin.x) * cols / float(w),
                                (pt.y - origin.y) * rows / float(h))
            sw = self.u32.GetSystemMetrics(0)
            sh = self.u32.GetSystemMetrics(1)
            if sw > 1 and sh > 1:
                return (pt.x * cols / float(sw), pt.y * rows / float(sh))
        except Exception:
            pass
        return None


WIN = Win() if IS_WIN else None


# ============================================================================
#  Terminal yetenek teshisi
# ============================================================================

def _isatty(stream):
    try:
        return bool(stream) and stream.isatty()
    except Exception:
        return False


def terminal_size(default=(80, 24)):
    """Gercek gorunur boyut. Windows'ta tampon degil PENCERE olculur."""
    if IS_WIN and WIN and WIN.ok and WIN.has_out_console:
        vp = WIN.viewport()
        if vp and vp[0] > 1 and vp[1] > 1:
            return vp[0], vp[1]
    for stream in (sys.__stdout__, sys.__stderr__, sys.__stdin__):
        try:
            sz = os.get_terminal_size(stream.fileno())
            if sz.columns > 1 and sz.lines > 1:
                return sz.columns, sz.lines
        except Exception:
            continue
    try:
        sz = shutil.get_terminal_size(default)
        return max(sz.columns, 20), max(sz.lines, 6)
    except Exception:
        return default


class Caps(object):
    def __init__(self):
        self.stdout_tty = _isatty(sys.stdout)
        self.stdin_tty = _isatty(sys.stdin)
        self.term = os.environ.get("TERM", "") or ""
        self.colorterm = os.environ.get("COLORTERM", "") or ""
        self.term_program = os.environ.get("TERM_PROGRAM", "") or ""
        self.wt = bool(os.environ.get("WT_SESSION"))
        self.vscode = self.term_program == "vscode"
        self.inside_mux = bool(os.environ.get("TMUX")) or self.term.startswith("screen")
        self.ssh = bool(os.environ.get("SSH_TTY") or os.environ.get("SSH_CONNECTION"))
        self.win_console = bool(IS_WIN and WIN and WIN.ok and WIN.has_out_console)
        self.win_input = bool(IS_WIN and WIN and WIN.ok and WIN.has_in_console)
        self.legacy_conhost = False
        self.vt = False
        self.colors = 0
        self.unicode = False
        self.braille = False
        self.blocks = False
        self.mouse = False
        self.notes = []


def detect_caps(opts):
    c = Caps()
    dumb = c.term in ("dumb", "") and not IS_WIN and not c.stdout_tty

    # ---- VT / ANSI destegi
    if IS_WIN and c.win_console:
        c.vt = WIN.enable_vt_output()
        WIN.set_utf8()
        c.legacy_conhost = not c.vt
        if not c.vt:
            c.notes.append("VT yok -> dogrudan konsol API'si kullanilacak")
    else:
        c.vt = c.stdout_tty and not dumb

    # ---- renk derinligi
    if opts.color_mode == "off":
        c.colors = 0
    elif not c.vt and not c.legacy_conhost:
        c.colors = 0
    elif opts.color_mode == "truecolor":
        c.colors = 1 << 24
    elif c.legacy_conhost:
        c.colors = 16                       # SetConsoleTextAttribute
    elif self_truecolor(c):
        c.colors = 1 << 24
    elif "256" in c.term or c.wt or IS_WIN or c.vscode or c.term_program:
        c.colors = 256
    elif c.term and c.term != "dumb":
        c.colors = 16
    else:
        c.colors = 0
    if opts.color_mode is None and c.colors:
        # renk istenmediyse sadece gri tonlari kullan (iris temasi kapali)
        pass

    # ---- Unicode / glyph destegi
    if IS_WIN and c.win_console:
        # WriteConsoleW kullaniyoruz: kod sayfasi sorun degil.
        # Ama conhost varsayilan yazi tipleri (Consolas/Lucida) BRAILLE icermez.
        c.unicode = True
        c.blocks = True                     # block glyphs CP437'de bile var
        c.braille = bool(c.wt or os.environ.get("WT_PROFILE_ID"))
        if not c.braille:
            c.notes.append("conhost yazi tipi braille icermeyebilir -> blok modu")
    else:
        enc = (getattr(sys.stdout, "encoding", None) or "utf-8").lower()
        try:
            "\u28ff\u2580".encode(enc)
            c.unicode = True
        except Exception:
            c.unicode = False
        c.blocks = c.unicode
        c.braille = c.unicode and c.term not in ("linux", "dumb")
        if c.term == "linux":
            c.notes.append("Linux konsolu: braille yok -> blok modu")

    # ---- fare
    if not opts.mouse:
        c.mouse = False
    elif IS_WIN and c.win_input:
        c.mouse = True
    elif c.stdin_tty and c.vt and c.term not in ("dumb", "linux", ""):
        c.mouse = True
    else:
        c.mouse = False
        if opts.mouse:
            c.notes.append("fare olaylari yok -> gozler kendiliginden gezinir")

    # ---- kullanici hatalarini sessizce yutma
    if opts.unknown:
        c.notes.append("bilinmeyen secenek yoksayildi: " + " ".join(opts.unknown))
    if opts.color_name and opts.color_name not in IRIS_THEMES:
        c.notes.append("bilinmeyen renk '%s' -> green kullanilacak" % opts.color_name)
        opts.color_name = "green"
    return c


def self_truecolor(c):
    if c.colorterm.lower() in ("truecolor", "24bit"):
        return True
    if c.wt or c.vscode:
        return True
    if c.term_program in ("iTerm.app", "WezTerm", "Hyper", "ghostty"):
        return True
    if "kitty" in c.term or "direct" in c.term or "alacritty" in c.term:
        return True
    return False


def pick_mode(opts, caps):
    if opts.mode:
        return opts.mode
    if caps.braille:
        return "braille"
    if caps.blocks:
        return "blocks"
    return "ascii"


# ============================================================================
#  Renk
# ============================================================================

# Bolge kodlari (hem yogunluk hem renk icin kullanilir)
Z_OUT, Z_HALO, Z_LID, Z_SHADOW, Z_SCLERA = 0, 1, 2, 3, 4
Z_IRIS, Z_IRIS_EDGE, Z_RING, Z_PUPIL, Z_GLINT = 5, 6, 7, 8, 9
Z_BLINK, Z_BROW = 10, 11
ZONE_COUNT = 12

IRIS_THEMES = OrderedDict([
    ("green",  (0x3E, 0x8E, 0x4F)),
    ("blue",   (0x35, 0x77, 0xC8)),
    ("brown",  (0x8A, 0x5A, 0x2B)),
    ("hazel",  (0x9A, 0x7B, 0x3A)),
    ("amber",  (0xD0, 0x8A, 0x1E)),
    ("cyan",   (0x22, 0xA0, 0xA8)),
    ("purple", (0x8A, 0x4F, 0xC4)),
    ("pink",   (0xD8, 0x5C, 0x9A)),
    ("red",    (0xB8, 0x38, 0x38)),
    ("gray",   (0x7A, 0x80, 0x8C)),
    ("ice",    (0x8F, 0xC7, 0xE8)),
    ("fire",   (0xE0, 0x5A, 0x1B)),
])
THEME_NAMES = list(IRIS_THEMES.keys())


def _mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def zone_palette(theme_name):
    """Bolge -> RGB haritasi."""
    iris = IRIS_THEMES.get(theme_name, IRIS_THEMES["green"])
    dark = _mix(iris, (0, 0, 0), 0.55)
    light = _mix(iris, (255, 255, 255), 0.30)
    return {
        Z_OUT: None,
        Z_HALO: (60, 62, 70),
        Z_LID: (150, 156, 170),
        Z_SHADOW: (198, 204, 216),
        Z_SCLERA: (238, 241, 246),
        Z_IRIS: iris,
        Z_IRIS_EDGE: dark,
        Z_RING: light,
        Z_PUPIL: (14, 14, 20),
        Z_GLINT: (255, 255, 255),
        Z_BLINK: (168, 174, 188),
        Z_BROW: (118, 122, 136),
    }


def rgb_to_256(r, g, b):
    """RGB -> xterm-256 indeksi (gri rampasi dahil)."""
    if abs(r - g) < 12 and abs(g - b) < 12 and abs(r - b) < 12:
        if r < 8:
            return 16
        if r > 248:
            return 231
        return 232 + int(round((r - 8) / 247.0 * 23))
    q = lambda v: int(round(v / 255.0 * 5))
    return 16 + 36 * q(r) + 6 * q(g) + q(b)


# Windows conhost 16-renk oznitelikleri (FOREGROUND_* bayraklari)
W_BLUE, W_GREEN, W_RED, W_INT = 0x01, 0x02, 0x04, 0x08


def rgb_to_win16(r, g, b):
    attr = 0
    hi = max(r, g, b)
    thr = max(64, hi * 0.55)
    if r >= thr:
        attr |= W_RED
    if g >= thr:
        attr |= W_GREEN
    if b >= thr:
        attr |= W_BLUE
    if attr == 0:
        attr = W_RED | W_GREEN | W_BLUE if hi > 90 else 0
    if hi > 165:
        attr |= W_INT
    return attr


def rgb_to_basic16(r, g, b):
    """RGB -> (kirmizi, yesil, mavi, parlak) bit demeti."""
    mx = max(r, g, b)
    if mx < 45:
        return (0, 0, 0, 0)
    thr = max(60.0, mx * 0.60)
    R = 1 if r >= thr else 0
    G = 1 if g >= thr else 0
    B = 1 if b >= thr else 0
    if not (R or G or B):
        R = G = B = 1
    return (R, G, B, 1 if mx > 170 else 0)


def rgb_to_ansi16(r, g, b):
    """RGB -> ANSI 16 renk kacis dizisi (TERM=xterm gibi eski terminaller)."""
    R, G, B, bright = rgb_to_basic16(r, g, b)
    n = R | (G << 1) | (B << 2)
    return "\x1b[%dm" % ((90 + n) if bright else (30 + n))


def build_color_table(colors, theme_name, legacy=False):
    """Bolge -> hazir kacis dizisi (legacy ise conhost oznitelik sayisi)."""
    if not colors:
        return None
    pal = zone_palette(theme_name)
    # Rengi olmayan bolgeler icin varsayilan on plan (asla None birakma!)
    default = 7 if legacy else "\x1b[39m"
    table = [default] * ZONE_COUNT
    for z in range(ZONE_COUNT):
        rgb = pal.get(z)
        if rgb is None:
            table[z] = default
        elif legacy:
            # Windows eski konsolu: SetConsoleTextAttribute sayisi
            table[z] = rgb_to_win16(*rgb)
        elif colors == 16:
            table[z] = rgb_to_ansi16(*rgb)
        elif colors >= (1 << 24):
            table[z] = "\x1b[38;2;%d;%d;%dm" % rgb
        else:
            table[z] = "\x1b[38;5;%dm" % rgb_to_256(*rgb)
    return table


# ============================================================================
#  Geometri + rasterlestirici
# ============================================================================

# Tum sekil sabitleri NORMALIZE edilmistir (yari-genislik/yari-yukseklik orani).
# Boylece herhangi bir goz boyutunda ve herhangi bir alt-izgara cozunurlugunde
# (braille 2x4, blok 1x2, ascii 2x4) ayni goz sekli elde edilir.
SC_RX, SC_RY = 0.977, 0.967        # sklera elipsi
IR_RX, IR_RY = 0.2885, 0.625       # iris
PU_RX, PU_RY = 0.100, 0.2167       # goz bebegi
SH_RX, SH_RY = 0.373, 0.808        # iris cevresi golge
GL_DX, GL_DY = 0.0846, -0.1875     # parlama noktasi merkezi
GL_RX, GL_RY = 0.075, 0.080        # parlama noktasi yaricapi
MAX_OFF = 0.245                    # irisin merkezden azami kaymasi
E_HALO, E_LID, E_SHADOW = 1.10, 0.925, 0.72
ASPECT = 0.4615                    # eye_h / eye_w (hucre orani ~1:2 varsayimi)

RAMP = " .:-=+*#%@"
BRL_LEFT = (0x01, 0x02, 0x04, 0x40)
BRL_RIGHT = (0x08, 0x10, 0x20, 0x80)
BLOCK_CHARS = (" ", "\u2580", "\u2584", "\u2588")   # bos, ust, alt, tam

MODE_SUB = {"braille": (2, 4), "blocks": (1, 2), "ascii": (2, 4)}


def _hash01(x, y):
    h = (x * 374761393 + y * 668265263) & 0x7FFFFFFF
    return (h % 10000) / 10000.0


class EyeRaster(object):
    """Tek bir gozu hucre matrisine cevirir.

    Hiz icin:
      * iristen bagimsiz katman (sklera dokusu, kapak, golge) BIR KEZ hesaplanir
      * her karede sadece iris kutusu ve kirpma bandi yeniden hesaplanir
      * sonuclar nicelenmis bakis konumuna gore LRU onbellekte tutulur
    """

    CACHE_MAX = 384

    def __init__(self, eye_w, eye_h, brow_h, mode, colored):
        self.eye_w, self.eye_h, self.brow_h = eye_w, eye_h, brow_h
        self.mode = mode
        self.colored = colored
        self.sx, self.sy = MODE_SUB[mode]
        self.dw, self.dh = eye_w * self.sx, eye_h * self.sy
        self.cx, self.cy = self.dw / 2.0, self.dh / 2.0
        self.hx, self.hy = self.dw / 2.0, self.dh / 2.0
        self.max_off_x = MAX_OFF * self.hx
        self.max_off_y = MAX_OFF * self.hy
        # Kapak/golge bantlarini cozunurluge gore olcekle: kucuk gozlerde ve
        # dusuk cozunurluklu kiplerde (blok/ascii) cizgi kopmasin.
        ref = max(8.0, (self.hx + self.hy) / 2.0)
        self.e_lid = max(0.78, 1.0 - (1.0 - E_LID) * (25.0 / ref))
        self.e_shadow = min(self.e_lid - 0.06,
                            1.0 - (1.0 - E_SHADOW) * (25.0 / ref))
        self._cache = OrderedDict()
        self._build_base()
        self._build_brl_table()

    # -- statik katman -----------------------------------------------------
    def _build_base(self):
        dw, dh, cx, cy, hx, hy = self.dw, self.dh, self.cx, self.cy, self.hx, self.hy
        base_d = []
        base_z = []
        spans = []
        for fy in range(dh):
            ny = (fy + 0.5 - cy) / hy
            rowd = bytearray(dw)
            rowz = bytearray(dw)
            lo, hi = dw, -1
            eyq = (ny / SC_RY) ** 2
            for fx in range(dw):
                nx = (fx + 0.5 - cx) / hx
                e = (nx / SC_RX) ** 2 + eyq
                if e > 1.0:
                    if e < E_HALO:
                        rowz[fx] = Z_HALO
                        rowd[fx] = 13
                    else:
                        rowz[fx] = Z_OUT
                        rowd[fx] = 0
                    continue
                if lo > fx:
                    lo = fx
                if hi < fx:
                    hi = fx
                if e > self.e_lid:
                    rowz[fx] = Z_LID
                    rowd[fx] = 224
                elif e > self.e_shadow:
                    rowz[fx] = Z_SHADOW
                    rowd[fx] = 61
                else:
                    rowz[fx] = Z_SCLERA
                    rowd[fx] = int(76 * _hash01(fx, fy))
            base_d.append(rowd)
            base_z.append(rowz)
            spans.append((lo, hi) if hi >= lo else (0, -1))
        self.base_d, self.base_z, self.spans = base_d, base_z, spans

        # kirpma icin: her sutunun ust elips sinirini onceden hesapla
        self.col_top = []
        for fx in range(dw):
            nx = (fx + 0.5 - cx) / hx
            v = 1.0 - min(1.0, (nx / SC_RX) ** 2)
            self.col_top.append(math.sqrt(max(0.0, v)) * SC_RY * hy)

    def _build_brl_table(self):
        self.brl = [chr(0x2800 + i) for i in range(256)]

    # -- dinamik katman ----------------------------------------------------
    def _raster_dots(self, ox, oy, lid):
        """Nokta izgarasini (yogunluk + bolge) uretir."""
        dw, dh, cx, cy, hx, hy = self.dw, self.dh, self.cx, self.cy, self.hx, self.hy
        dens = [bytearray(r) for r in self.base_d]
        zone = [bytearray(r) for r in self.base_z]

        ix, iy = cx + ox, cy + oy
        irx, iry = IR_RX * hx, IR_RY * hy
        prx, pry = PU_RX * hx, PU_RY * hy
        shx, shy = SH_RX * hx, SH_RY * hy
        glx, gly = ix + GL_DX * hx, iy + GL_DY * hy
        grx, gry = max(0.9, GL_RX * hx), max(0.9, GL_RY * hy)

        y0 = max(0, int(iy - shy) - 1)
        y1 = min(dh - 1, int(iy + shy) + 1)
        x0 = max(0, int(ix - shx) - 1)
        x1 = min(dw - 1, int(ix + shx) + 1)

        for fy in range(y0, y1 + 1):
            rz, rd = zone[fy], dens[fy]
            gy = fy + 0.5 - iy
            iy_q = (gy / iry) ** 2
            py_q = (gy / pry) ** 2
            sy_q = (gy / shy) ** 2
            gy_q = ((fy + 0.5 - gly) / gry) ** 2
            if sy_q > 1.0:
                continue
            for fx in range(x0, x1 + 1):
                z = rz[fx]
                if z != Z_SCLERA and z != Z_SHADOW:
                    continue                        # kapak/halo/disari korunur
                gx = fx + 0.5 - ix
                d = (gx / irx) ** 2 + iy_q
                if d < 1.0:
                    if d > 0.81:                    # iris kenar halkasi
                        rz[fx] = Z_IRIS_EDGE
                        rd[fx] = 242
                        continue
                    p = (gx / prx) ** 2 + py_q
                    if p < 1.0:
                        if ((fx + 0.5 - glx) / grx) ** 2 + gy_q < 1.0:
                            rz[fx] = Z_GLINT
                            rd[fx] = 255 if self.colored else 0
                        else:
                            rz[fx] = Z_PUPIL
                            rd[fx] = 255
                        continue
                    if p < 1.25:
                        rz[fx] = Z_RING
                        rd[fx] = 89
                        continue
                    rz[fx] = Z_IRIS
                    rd[fx] = int(102 + 64 * (1.0 - math.sqrt(d)) + 31 * _hash01(fx, fy))
                    continue
                if (gx / shx) ** 2 + sy_q < 1.0:
                    rz[fx] = Z_SHADOW
                    rd[fx] = 61

        # ---- kirpma / goz kapama
        if lid > 0.001:
            t = 1.0 - 2.0 * min(1.0, lid)
            for fx in range(dw):
                top = self.col_top[fx]
                if top <= 0.0:
                    continue
                yb = cy - top * t
                fy_end = min(dh, int(yb))
                for fy in range(0, fy_end):
                    if zone[fy][fx] != Z_OUT and zone[fy][fx] != Z_HALO:
                        zone[fy][fx] = Z_BLINK
                        dens[fy][fx] = 247
        return dens, zone

    # -- hucre paketleme ---------------------------------------------------
    def _pack(self, dens, zone):
        rows = []
        sx, sy, w = self.sx, self.sy, self.eye_w
        colored = self.colored
        if self.mode == "blocks":
            for cy_ in range(self.eye_h):
                top, bot = dens[cy_ * 2], dens[cy_ * 2 + 1]
                ztop, zbot = zone[cy_ * 2], zone[cy_ * 2 + 1]
                row = []
                for cx_ in range(w):
                    b = (1 if top[cx_] >= 128 else 0) | (2 if bot[cx_] >= 128 else 0)
                    if colored:
                        z = ztop[cx_] if top[cx_] >= bot[cx_] else zbot[cx_]
                        row.append((BLOCK_CHARS[b], z if b else None))
                    else:
                        row.append((BLOCK_CHARS[b], None))
                rows.append(row)
            return rows

        braille = self.mode == "braille"
        brl = self.brl
        for cy_ in range(self.eye_h):
            r0 = cy_ * sy
            d0, d1, d2, d3 = dens[r0], dens[r0 + 1], dens[r0 + 2], dens[r0 + 3]
            zc = zone[r0 + 1]
            row = []
            for cx_ in range(w):
                a, b = cx_ * 2, cx_ * 2 + 1
                if braille:
                    bits = 0
                    if d0[a] >= 128:
                        bits |= 0x01
                    if d1[a] >= 128:
                        bits |= 0x02
                    if d2[a] >= 128:
                        bits |= 0x04
                    if d3[a] >= 128:
                        bits |= 0x40
                    if d0[b] >= 128:
                        bits |= 0x08
                    if d1[b] >= 128:
                        bits |= 0x10
                    if d2[b] >= 128:
                        bits |= 0x20
                    if d3[b] >= 128:
                        bits |= 0x80
                    ch = brl[bits]
                    empty = bits == 0
                else:
                    s = (d0[a] + d1[a] + d2[a] + d3[a]
                         + d0[b] + d1[b] + d2[b] + d3[b])
                    idx = (s * 9) // 2040
                    ch = RAMP[idx if idx < 10 else 9]
                    empty = idx == 0
                if colored and not empty:
                    row.append((ch, zc[a]))
                else:
                    row.append((ch, None))
            rows.append(row)
        return rows

    # -- kas ---------------------------------------------------------------
    def brow_rows(self, raise_amt, flip):
        """Kas bandini cizer. raise_amt 0..1 arasi SUREKLI (alt-hucre yumusak)."""
        h_cells = self.brow_h
        if h_cells <= 0:
            return []
        sx, sy = self.sx, self.sy
        dh = h_cells * sy
        dw = self.dw
        cx, hx = self.cx, self.hx
        # Bant icinde SUREKLI dikey konum -> kas kaldirma alt-hucre yumusakliginda
        centre = 0.74 - 0.52 * raise_amt
        base_thick = max(0.11, 1.6 / dh)        # ~1.6 nokta kalinlik
        sign = -1.0 if flip else 1.0
        dens = [bytearray(dw) for _ in range(dh)]
        for fy in range(dh):
            t = (fy + 0.5) / dh
            rd = dens[fy]
            for fx in range(dw):
                nx = (fx + 0.5 - cx) / hx
                if abs(nx) > 0.94:
                    continue                      # uclarda kirp
                # dis uc hafif yukarida (dogal/sakin ifade), ic uc asagida
                tc = centre + 0.15 * nx * sign - 0.10 * nx * nx
                thick = base_thick * (1.0 - 0.55 * nx * nx)   # uclara dogru incel
                if abs(t - tc) < thick:
                    rd[fx] = 230
        zone = [bytearray([Z_BROW]) * dw for _ in range(dh)]
        saved_h = self.eye_h
        self.eye_h = h_cells
        try:
            rows = self._pack(dens, zone)
        finally:
            self.eye_h = saved_h
        if not self.colored:
            return rows
        return [[(ch, Z_BROW if ch != " " and ch != BLOCK_CHARS[0] else None)
                 for ch, _ in r] for r in rows]

    # -- onbellekli genel giris -------------------------------------------
    def render(self, ox, oy, lid, raise_amt, flip):
        key = (int(round(ox * 2)), int(round(oy * 2)),
               int(round(min(1.0, max(0.0, lid)) * 24)),
               int(round(min(1.0, max(0.0, raise_amt)) * 12)), flip)
        hit = self._cache.get(key)
        if hit is not None:
            self._cache.move_to_end(key)
            return hit
        dens, zone = self._raster_dots(key[0] / 2.0, key[1] / 2.0, key[2] / 24.0)
        rows = self.brow_rows(key[3] / 12.0, flip) + self._pack(dens, zone)
        self._cache[key] = rows
        if len(self._cache) > self.CACHE_MAX:
            self._cache.popitem(last=False)
        return rows

    @property
    def total_h(self):
        return self.eye_h + self.brow_h


# ============================================================================
#  Cikis katmani (VT ve VT'siz Windows konsolu)
# ============================================================================

class Terminal(object):
    """Ekrani hazirlar, farki boyar, cikista her seyi eski haline getirir."""

    def __init__(self, caps, opts):
        self.caps = caps
        self.opts = opts
        self.color_table = None
        self.win_out = bool(IS_WIN and WIN and WIN.has_out_console)
        self.legacy = bool(caps.legacy_conhost)
        self.alt = bool(opts.alt_screen and caps.vt and caps.stdout_tty)
        self.default_attr = 7
        self._origin = (0, 0)
        self._entered = False
        self._buf = []

    # -- dusuk seviye yazma -----------------------------------------------
    def write(self, s):
        if not s:
            return
        if self.win_out:
            WIN.write(s)
            return
        try:
            sys.stdout.write(s)
        except UnicodeEncodeError:
            sys.stdout.write(s.encode("ascii", "replace").decode("ascii"))

    def flush(self):
        if not self.win_out:
            try:
                sys.stdout.flush()
            except Exception:
                pass

    # -- kurulum / geri alma ----------------------------------------------
    def enter(self):
        if self._entered:
            return
        self._entered = True
        if self.legacy:
            if WIN:
                ci = WIN.csbi()
                if ci:
                    self.default_attr = ci.wAttributes & 0xFF
                    self._origin = (ci.srWindow.Left, ci.srWindow.Top)
                WIN.show_cursor(False)
                self._clear_legacy()
            return
        seq = []
        if self.alt:
            seq.append("\x1b[?1049h")
        seq.append("\x1b[?25l")        # imleci gizle
        seq.append("\x1b[2J\x1b[H")    # temizle
        self.write("".join(seq))
        self.flush()

    def leave(self):
        if not self._entered:
            return
        self._entered = False
        try:
            if self.legacy:
                if WIN:
                    WIN.set_attr(self.default_attr)
                    self._clear_legacy()
                    WIN.set_cursor(0, 0)
                    WIN.show_cursor(True)
                return
            seq = ["\x1b[0m", "\x1b[?25h"]
            if self.alt:
                seq.append("\x1b[?1049l")
            else:
                seq.append("\x1b[2J\x1b[H")
            self.write("".join(seq))
            self.flush()
        except Exception:
            pass

    def _clear_legacy(self):
        cols, rows = terminal_size()
        blank = " " * cols
        for y in range(rows):
            WIN.set_cursor(0, y)
            WIN.write(blank)

    def refresh_origin(self):
        if self.legacy and WIN:
            ci = WIN.csbi()
            if ci:
                self._origin = (ci.srWindow.Left, ci.srWindow.Top)

    # -- boyama ------------------------------------------------------------
    def paint(self, cur, prev, cols, rows):
        if self.legacy:
            self._paint_legacy(cur, prev, cols, rows)
        else:
            self._paint_vt(cur, prev, cols, rows)

    @staticmethod
    def _span(row, prow, cols):
        if prow is None:
            return 0, cols
        if row == prow:
            return -1, -1
        a = 0
        while a < cols and row[a] == prow[a]:
            a += 1
        b = cols
        while b > a and row[b - 1] == prow[b - 1]:
            b -= 1
        return a, b

    def _paint_vt(self, cur, prev, cols, rows):
        tbl = self.color_table
        out = []
        ap = out.append
        last = "\x00"
        for y in range(rows):
            row = cur[y]
            prow = prev[y] if prev is not None else None
            a, b = self._span(row, prow, cols)
            if a < 0:
                continue
            ap("\x1b[%d;%dH" % (y + 1, a + 1))
            if tbl is None:
                ap("".join([c[0] for c in row[a:b]]))
            else:
                for ch, z in row[a:b]:
                    seq = "\x1b[39m" if z is None else (tbl[z] or "\x1b[39m")
                    if seq != last:
                        ap(seq)
                        last = seq
                    ap(ch)
        if out:
            if tbl is not None:
                ap("\x1b[0m")
            self.write("".join(out))
            self.flush()

    def _paint_legacy(self, cur, prev, cols, rows):
        tbl = self.color_table
        ox, oy = self._origin
        base = self.default_attr
        for y in range(rows):
            row = cur[y]
            prow = prev[y] if prev is not None else None
            a, b = self._span(row, prow, cols)
            if a < 0:
                continue
            x = a
            while x < b:
                z = row[x][1]
                attr = (tbl[z] if tbl[z] is not None else base) \
                    if (tbl and z is not None) else base
                chars = [row[x][0]]
                x2 = x + 1
                while x2 < b:
                    z2 = row[x2][1]
                    a2 = (tbl[z2] if tbl[z2] is not None else base) \
                        if (tbl and z2 is not None) else base
                    if a2 != attr:
                        break
                    chars.append(row[x2][0])
                    x2 += 1
                WIN.k32.SetConsoleCursorPosition(
                    WIN.hout, WIN.COORD(ox + x, oy + y))
                WIN.set_attr(attr)
                WIN.write("".join(chars))
                x = x2


class Screen(object):
    """Cift tamponlu hucre matrisi; sadece DEGISEN hucreler yeniden cizilir."""

    BLANK = (" ", None)

    def __init__(self, term):
        self.term = term
        self.cols = self.rows = 0
        self.cur = None
        self.prev = None

    def resize(self, cols, rows):
        if cols == self.cols and rows == self.rows:
            return False
        self.cols, self.rows = cols, rows
        self.prev = None
        self.term.refresh_origin()
        return True

    def begin(self):
        blank = self.BLANK
        self.cur = [[blank] * self.cols for _ in range(self.rows)]

    def blit(self, x, y, rows):
        H, W = self.rows, self.cols
        for i, r in enumerate(rows):
            ty = y + i
            if ty < 0 or ty >= H:
                continue
            n = len(r)
            if x >= 0 and x + n <= W:
                self.cur[ty][x:x + n] = r          # hizli yol
            else:
                dest = self.cur[ty]
                for j in range(n):
                    tx = x + j
                    if 0 <= tx < W:
                        dest[tx] = r[j]

    def text(self, x, y, s, zone=None):
        if y < 0 or y >= self.rows:
            return
        dest = self.cur[y]
        for j, ch in enumerate(s):
            tx = x + j
            if 0 <= tx < self.cols:
                dest[tx] = (ch, zone)

    def flush(self):
        self.term.paint(self.cur, self.prev, self.cols, self.rows)
        self.prev = self.cur


# ============================================================================
#  Girdi
# ============================================================================

WATCH_KEYS = ("q", "e", "a", "d", "w", "s", "c", "m", "r", " ", "+", "-")
VK_MAP = {0x51: "q", 0x45: "e", 0x41: "a", 0x44: "d", 0x57: "w", 0x53: "s",
          0x43: "c", 0x4D: "m", 0x52: "r", 0x20: " ", 0x1B: "\x1b",
          0xBB: "+", 0x6B: "+", 0xBD: "-", 0x6D: "-"}


class InputState(object):
    def __init__(self):
        self.lock = threading.Lock()
        self.wake = threading.Event()
        self.mouse = None
        self.mouse_ts = 0.0
        self.mouse_seen = False
        self.down = set()
        self.presses = []
        self.resized = False
        self.quit = False
        self.hold_capable = False

    def push_press(self, key):
        with self.lock:
            self.presses.append(key)
        self.wake.set()

    def set_down(self, key, is_down):
        with self.lock:
            if is_down:
                self.down.add(key)
            else:
                self.down.discard(key)
        self.wake.set()

    def set_mouse(self, x, y):
        with self.lock:
            self.mouse = (x, y)
            self.mouse_ts = time.monotonic()
            self.mouse_seen = True
        self.wake.set()

    def drain(self):
        with self.lock:
            p = self.presses
            self.presses = []
            return p, set(self.down), self.mouse, self.mouse_seen


class NullInput(object):
    def start(self):
        return False

    def stop(self):
        pass


class WindowsConsoleInput(object):
    """ReadConsoleInputW: cmd, PowerShell ve Windows Terminal'de
    gercek HUCRE koordinatli fare + gercek tus BAS/BIRAK olaylari."""

    def __init__(self, state, want_mouse):
        self.state = state
        self.want_mouse = want_mouse
        self.thread = None
        self.running = False

    def start(self):
        if not (WIN and WIN.has_in_console):
            return False
        if not WIN.enable_raw_input():
            return False
        self.state.hold_capable = True
        self.running = True
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()
        return True

    def stop(self):
        self.running = False

    def _loop(self):
        ctypes = WIN.ctypes
        n = 64
        buf = (WIN.INPUT_RECORD * n)()
        read = ctypes.c_uint32()
        st = self.state
        while self.running and not st.quit:
            rc = WIN.k32.WaitForSingleObject(WIN.hin, 40)
            if rc != 0:
                continue
            if not WIN.k32.ReadConsoleInputW(WIN.hin, buf, n, ctypes.byref(read)):
                time.sleep(0.05)
                continue
            vp = None
            for i in range(read.value):
                rec = buf[i]
                et = rec.EventType
                if et == KEY_EVENT:
                    ke = rec.Event.KeyEvent
                    key = VK_MAP.get(ke.wVirtualKeyCode)
                    if key is None:
                        ch = ke.UnicodeChar
                        if ch:
                            key = ch.lower()
                    if key is None:
                        continue
                    if key == "\x1b":
                        if ke.bKeyDown:
                            st.quit = True
                            st.wake.set()
                        continue
                    if ke.bKeyDown:
                        st.set_down(key, True)
                        st.push_press(key)
                    else:
                        st.set_down(key, False)
                elif et == MOUSE_EVENT and self.want_mouse:
                    me = rec.Event.MouseEvent
                    if vp is None:
                        vp = WIN.viewport() or (0, 0, 0, 0)
                    st.set_mouse(me.dwMousePosition.X - vp[2],
                                 me.dwMousePosition.Y - vp[3])
                elif et == WINDOW_BUFFER_SIZE_EVENT:
                    st.resized = True
                    st.wake.set()


class WindowsCursorPoller(object):
    """Konsol fare olayi hic gelmezse (bazi ConPTY/uzak durumlar) global
    imleci pencereye esleyerek yine de takip saglar."""

    def __init__(self, state):
        self.state = state
        self.running = False
        self.thread = None

    def start(self):
        if not (WIN and WIN.ok):
            return False
        self.running = True
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()
        return True

    def stop(self):
        self.running = False

    def _loop(self):
        st = self.state
        start = time.monotonic()
        while self.running and not st.quit:
            time.sleep(0.05)
            if st.mouse_seen:
                if time.monotonic() - st.mouse_ts < 2.0:
                    continue
            elif time.monotonic() - start < 1.2:
                continue
            cols, rows = terminal_size()
            pos = WIN.cursor_pos_cells(cols, rows)
            if pos is not None:
                with st.lock:
                    st.mouse = pos
                    st.mouse_ts = time.monotonic()
                st.wake.set()


class VTInput(object):
    """POSIX / mintty: ham stdin okuyucu. Fare (SGR 1006 + X10) ve tuslar
    TEK bir yerde ayristirilir; boylece iki okuyucu birbirinin verisini
    yutmaz (v1'deki en buyuk hata buydu)."""

    def __init__(self, state, want_mouse, term):
        self.state = state
        self.want_mouse = want_mouse
        self.term = term
        self.fd = None
        self.old = None
        self.buf = b""
        self.running = False
        self.mouse_on = False

    def start(self):
        try:
            import termios
            import tty
        except ImportError:
            return False
        if not _isatty(sys.stdin):
            return False
        try:
            self.fd = sys.stdin.fileno()
            self.old = termios.tcgetattr(self.fd)   # ORIJINALI SAKLA
            tty.setcbreak(self.fd)                  # ISIG acik -> Ctrl+C calisir
        except Exception:
            return False
        if self.want_mouse:
            self.term.write("\x1b[?1000h\x1b[?1002h\x1b[?1003h\x1b[?1006h")
            self.term.flush()
            self.mouse_on = True
        self.running = True
        t = threading.Thread(target=self._loop, daemon=True)
        t.start()
        return True

    def stop(self):
        self.running = False
        try:
            if self.mouse_on:
                self.term.write("\x1b[?1003l\x1b[?1002l\x1b[?1000l\x1b[?1006l")
                self.term.flush()
        except Exception:
            pass
        try:
            import termios
            if self.old is not None:
                termios.tcsetattr(self.fd, termios.TCSADRAIN, self.old)
        except Exception:
            pass

    def _loop(self):
        st = self.state
        while self.running and not st.quit:
            try:
                data = os.read(self.fd, 4096)
            except (OSError, ValueError):
                break
            if not data:
                break
            if data == b"\x1b" and not self.buf:
                st.quit = True
                st.wake.set()
                break
            self._feed(data)

    def _feed(self, data):
        st = self.state
        buf = self.buf + data
        i, n = 0, len(buf)
        while i < n:
            b = buf[i]
            if b == 0x1B:
                if i + 1 >= n:
                    break
                if buf[i + 1] != 0x5B:              # '['
                    i += 2
                    continue
                j = i + 2
                if j < n and buf[j] == 0x3C:        # '<' -> SGR 1006
                    k = j + 1
                    while k < n and buf[k] not in (0x4D, 0x6D):
                        k += 1
                    if k >= n:
                        break
                    self._sgr(buf[j + 1:k])
                    i = k + 1
                    continue
                if j < n and buf[j] == 0x4D:        # 'M' -> X10
                    if j + 3 >= n:
                        break
                    st.set_mouse(buf[j + 2] - 33, buf[j + 3] - 33)
                    i = j + 4
                    continue
                k = j
                while k < n and not (0x40 <= buf[k] <= 0x7E):
                    k += 1
                if k >= n:
                    break
                i = k + 1
                continue
            if b == 0x03:                            # Ctrl+C
                st.quit = True
                st.wake.set()
                i += 1
                continue
            ch = chr(b).lower()
            if ch in WATCH_KEYS:
                st.push_press(ch)
            i += 1
        self.buf = buf[i:] if i < n else b""

    def _sgr(self, raw):
        try:
            parts = raw.decode("ascii", "ignore").split(";")
            if len(parts) >= 3:
                self.state.set_mouse(int(parts[1]) - 1, int(parts[2]) - 1)
        except Exception:
            pass


# ============================================================================
#  Yerlesim
# ============================================================================

def _fit(max_w, max_h, cap):
    w = min(cap, max_w)
    while w >= 9:
        h = max(4, int(round(w * ASPECT)))
        b = max(2, min(4, int(round(h * 0.22))))
        if h + b <= max_h:
            return w, h, b
        w -= 1
    return None


class Layout(object):
    __slots__ = ("plan", "eye_w", "eye_h", "brow_h", "gap", "pos",
                 "cols", "rows", "hint_y", "ok")

    def __init__(self):
        self.ok = False


def compute_layout(cols, rows, opts):
    lay = Layout()
    lay.cols, lay.rows = cols, rows
    hint = 1 if rows >= 10 else 0
    avail_h = rows - hint
    cap = opts.size or SIZE_PRESETS["big"]

    want = opts.plan
    side = None
    if want != "stack":
        gap = 3
        side = _fit((cols - gap - 1) // 2, avail_h, cap)
        if side:
            gap = max(2, side[0] // 8)
            side2 = _fit((cols - gap - 1) // 2, avail_h, cap)
            if side2:
                side = side2

    stack = None
    if want != "side" and (side is None or want == "stack"):
        stack = _fit(cols - 1, (avail_h - 1) // 2, cap)

    if want == "stack" and stack:
        chosen, plan = stack, "stack"
    elif side:
        chosen, plan = side, "side"
    elif stack:
        chosen, plan = stack, "stack"
    else:
        return lay

    w, h, b = chosen
    lay.plan, lay.eye_w, lay.eye_h, lay.brow_h = plan, w, h, b
    total_h = h + b
    if plan == "side":
        lay.gap = max(2, w // 8)
        x0 = max(0, (cols - (w * 2 + lay.gap)) // 2)
        y0 = max(0, (avail_h - total_h) // 2)
        lay.pos = [(x0, y0), (x0 + w + lay.gap, y0)]
    else:
        lay.gap = 1
        x0 = max(0, (cols - w) // 2)
        y0 = max(0, (avail_h - (total_h * 2 + 1)) // 2)
        lay.pos = [(x0, y0), (x0, y0 + total_h + 1)]
    lay.hint_y = rows - 1 if hint else -1
    lay.ok = True
    return lay


# ============================================================================
#  Animasyon
# ============================================================================

class Eyes(object):
    def __init__(self, opts):
        self.opts = opts
        self.off = [[0.0, 0.0], [0.0, 0.0]]
        self.raise_t = [0.0, 0.0]
        self.raise_s = [0.0, 0.0]
        self.closed = [False, False]
        self.lid = [0.0, 0.0]
        self.blink = 0.0
        self.blink_start = None
        self.blink_dur = 0.17
        now = time.monotonic()
        self.next_blink = now + random.uniform(2.0, 5.0)
        self.wander = [0.0, 0.0]
        self.wander_to = [0.0, 0.0]
        self.next_wander = now
        self.micro = [0.0, 0.0]
        self.next_micro = now

    # -- girdi olaylari ----------------------------------------------------
    def apply_events(self, presses, down, hold_capable):
        for k in presses:
            if k == "a":
                self.closed[0] = not self.closed[0]
            elif k == "d":
                self.closed[1] = not self.closed[1]
            elif k == "s":
                v = not (self.closed[0] and self.closed[1])
                self.closed[0] = self.closed[1] = v
            elif k == " ":
                self.force_blink()
            elif not hold_capable:
                if k == "q":
                    self.raise_t[0] = 0.0 if self.raise_t[0] > 0.5 else 1.0
                elif k == "e":
                    self.raise_t[1] = 0.0 if self.raise_t[1] > 0.5 else 1.0
                elif k == "w":
                    v = 0.0 if (self.raise_t[0] > 0.5 and self.raise_t[1] > 0.5) else 1.0
                    self.raise_t[0] = self.raise_t[1] = v
        if hold_capable:
            both = 1.0 if "w" in down else 0.0
            self.raise_t[0] = max(both, 1.0 if "q" in down else 0.0)
            self.raise_t[1] = max(both, 1.0 if "e" in down else 0.0)

    def force_blink(self):
        if self.blink_start is None:
            self.blink_start = time.monotonic()

    # -- zaman guncellemesi -------------------------------------------------
    def update(self, dt, now, raster, centers, mouse):
        changed = False

        # kirpma
        if self.blink_start is None and now >= self.next_blink:
            self.blink_start = now
        if self.blink_start is not None:
            p = (now - self.blink_start) / self.blink_dur
            if p >= 1.0:
                self.blink = 0.0
                self.blink_start = None
                self.next_blink = now + random.uniform(2.2, 6.5)
                if random.random() < 0.16:          # ara sira cift kirpma
                    self.next_blink = now + random.uniform(0.18, 0.32)
            else:
                self.blink = math.sin(p * math.pi)
            changed = True

        # kas + goz kapagi yumusatma
        ka = 1.0 - math.exp(-dt * 14.0)
        kb = 1.0 - math.exp(-dt * 11.0)
        for i in range(2):
            d = (self.raise_t[i] - self.raise_s[i]) * ka
            if abs(d) > 1e-4:
                self.raise_s[i] += d
                changed = True
            tgt = 1.0 if self.closed[i] else 0.0
            d2 = (tgt - self.lid[i]) * kb
            if abs(d2) > 1e-4:
                self.lid[i] += d2
                changed = True

        # mikro titresim (goz asla tam durmaz -> canli gorunur)
        if now >= self.next_micro:
            amp = 0.05 * self.opts.jitter
            self.micro = [random.uniform(-amp, amp), random.uniform(-amp, amp)]
            self.next_micro = now + random.uniform(0.10, 0.35)

        # bakis hedefi
        if mouse is None:
            if now >= self.next_wander:
                ang = random.uniform(0, math.tau)
                rad = random.uniform(0.15, 1.0) ** 0.7
                self.wander_to = [math.cos(ang) * rad, math.sin(ang) * rad * 0.8]
                self.next_wander = now + random.uniform(0.8, 2.8) / max(0.2, self.opts.jitter)
            sa = 1.0 - math.exp(-dt * 16.0)
            self.wander[0] += (self.wander_to[0] - self.wander[0]) * sa
            self.wander[1] += (self.wander_to[1] - self.wander[1]) * sa

        mx = raster.max_off_x
        my = raster.max_off_y
        follow = 1.0 - math.exp(-dt * 16.0)
        for i in range(2):
            if mouse is None:
                tx = (self.wander[0] + self.micro[0]) * mx
                ty = (self.wander[1] + self.micro[1]) * my
            else:
                cxp, cyp = centers[i]
                dx = (mouse[0] - cxp) * raster.sx
                dy = (mouse[1] - cyp) * raster.sy
                dist = math.hypot(dx, dy)
                if dist < 0.001:
                    tx = ty = 0.0
                else:
                    mag = min(1.0, dist * 0.22 / max(1.0, mx))
                    ux, uy = dx / dist, dy / dist
                    tx = ux * mag * mx + self.micro[0] * mx * 0.5
                    ty = uy * mag * my + self.micro[1] * my * 0.5
            o = self.off[i]
            ndx, ndy = (tx - o[0]) * follow, (ty - o[1]) * follow
            if abs(ndx) > 0.01 or abs(ndy) > 0.01:
                changed = True
            o[0] += ndx
            o[1] += ndy
        return changed

    def eye_lid(self, i):
        return max(self.blink, self.lid[i])


# ============================================================================
#  Cerceve olusturma
# ============================================================================

def make_raster(lay, mode, colored, cache={}):
    key = (lay.eye_w, lay.eye_h, lay.brow_h, mode, colored)
    r = cache.get(key)
    if r is None:
        if len(cache) > 6:
            cache.clear()
        r = EyeRaster(lay.eye_w, lay.eye_h, lay.brow_h, mode, colored)
        cache[key] = r
    return r


def eye_centers(lay, raster):
    out = []
    for i in range(2):
        x, y = lay.pos[i]
        out.append((x + lay.eye_w / 2.0, y + lay.brow_h + lay.eye_h / 2.0))
    return out


def draw(screen, lay, raster, eyes):
    screen.begin()
    for i in range(2):
        rows = raster.render(eyes.off[i][0], eyes.off[i][1],
                             eyes.eye_lid(i), eyes.raise_s[i], i)
        screen.blit(lay.pos[i][0], lay.pos[i][1], rows)
    return screen


def hint_text(caps, mouse_on, mode, theme):
    sep = "\u00b7" if caps.unicode else "|"
    bits = ["q/e kas", "a/d goz", "space kirp",
            "c renk:%s" % (theme or "yok"),
            "m fare:%s" % ("acik" if mouse_on else "kapali"),
            "r mod:%s" % mode, "ESC cikis"]
    return (" %s " % sep).join(bits)


# ============================================================================
#  Ana dongu
# ============================================================================

class App(object):
    def __init__(self, opts):
        self.opts = opts
        self.caps = detect_caps(opts)
        self.mode = pick_mode(opts, self.caps)
        self.theme = opts.color_name
        if self.caps.colors and self.theme is None and opts.color_mode in ("on", "truecolor"):
            self.theme = "green"
        self.colored = bool(self.caps.colors and self.theme)
        self.term = Terminal(self.caps, opts)
        self.term.color_table = build_color_table(
            self.caps.colors, self.theme,
            self.caps.legacy_conhost) if self.colored else None
        self.screen = Screen(self.term)
        self.state = InputState()
        self.eyes = Eyes(opts)
        self.inputs = []
        self.mouse_on = self.caps.mouse
        self._closed = False

    # -- yasam dongusu -----------------------------------------------------
    def setup(self):
        self.term.enter()
        atexit.register(self.teardown)
        for sig in ("SIGINT", "SIGTERM", "SIGHUP", "SIGBREAK"):
            s = getattr(signal, sig, None)
            if s is None:
                continue
            try:
                signal.signal(s, self._on_signal)
            except (ValueError, OSError, RuntimeError):
                pass
        ws = getattr(signal, "SIGWINCH", None)
        if ws is not None:
            try:
                signal.signal(ws, self._on_winch)
            except Exception:
                pass

        if IS_WIN and self.caps.win_input:
            wi = WindowsConsoleInput(self.state, self.mouse_on)
            if wi.start():
                self.inputs.append(wi)
            if self.mouse_on:
                cp = WindowsCursorPoller(self.state)
                if cp.start():
                    self.inputs.append(cp)
        if not self.inputs:
            vi = VTInput(self.state, self.mouse_on, self.term)
            if vi.start():
                self.inputs.append(vi)
        if not self.inputs:
            self.mouse_on = False

    def teardown(self):
        if self._closed:
            return
        self._closed = True
        for i in self.inputs:
            try:
                i.stop()
            except Exception:
                pass
        try:
            self.term.leave()
        finally:
            if IS_WIN and WIN:
                WIN.restore()

    def _on_signal(self, signum, frame):
        self.state.quit = True
        self.state.wake.set()

    def _on_winch(self, signum, frame):
        self.state.resized = True
        self.state.wake.set()

    # -- tuslara tepki -----------------------------------------------------
    def _global_keys(self, presses):
        redraw = False
        for k in presses:
            if k == "c":
                if not self.caps.colors:
                    continue
                if self.theme is None:
                    self.theme = THEME_NAMES[0]
                else:
                    idx = THEME_NAMES.index(self.theme) if self.theme in THEME_NAMES else -1
                    idx += 1
                    self.theme = None if idx >= len(THEME_NAMES) else THEME_NAMES[idx]
                self.colored = bool(self.theme)
                self.term.color_table = (
                    build_color_table(self.caps.colors, self.theme,
                                      self.caps.legacy_conhost)
                    if self.colored else None)
                redraw = True
            elif k == "m":
                self.mouse_on = not self.mouse_on
                if not self.mouse_on:
                    with self.state.lock:
                        self.state.mouse = None
                        self.state.mouse_seen = False
                redraw = True
            elif k == "r":
                order = [m for m in ("braille", "blocks", "ascii")
                         if m == "ascii" or (m == "blocks" and self.caps.blocks)
                         or (m == "braille" and self.caps.braille)]
                if not order:
                    order = ["ascii"]
                i = order.index(self.mode) if self.mode in order else -1
                self.mode = order[(i + 1) % len(order)]
                redraw = True
            elif k in ("+", "-"):
                cur = self.opts.size or SIZE_PRESETS["normal"]
                self.opts.size = max(10, min(80, cur + (4 if k == "+" else -4)))
                redraw = True
        return redraw

    # -- dongu -------------------------------------------------------------
    def run(self):
        self.setup()
        st = self.state
        opts = self.opts
        cols, rows = terminal_size()
        lay = compute_layout(cols, rows, opts)
        last = time.monotonic()
        last_change = last
        next_size_poll = last
        frame_min = 1.0 / opts.fps
        next_frame = last
        hard_next = last          # fps tavani: bundan once asla cizme
        small_msg = None

        while not st.quit:
            now = time.monotonic()
            if now < hard_next:
                # fps tavanina kadar kisa uyku (girdi bayragi KORUNUR)
                time.sleep(min(hard_next - now, 0.05))
                continue
            if now < next_frame and not st.wake.is_set():
                # bosta: uzun bekle ama girdi gelirse ANINDA uyan
                st.wake.wait(min(next_frame - now, 0.2))
                continue
            st.wake.clear()
            dt = min(now - last, 0.12)
            last = now

            presses, down, mouse, mouse_seen = st.drain()
            forced = False
            if presses:
                forced = self._global_keys(presses)
                self.eyes.apply_events(presses, down, st.hold_capable)
                last_change = now
            elif st.hold_capable:
                self.eyes.apply_events((), down, True)

            # yeniden boyutlandirma (SIGWINCH / konsol olayi / periyodik yoklama)
            if st.resized or now >= next_size_poll or forced:
                st.resized = False
                next_size_poll = now + 0.4
                nc, nr = terminal_size()
                if (nc, nr) != (cols, rows) or forced:
                    cols, rows = nc, nr
                    lay = compute_layout(cols, rows, opts)
                    self.screen.resize(cols, rows)
                    small_msg = None
                    last_change = now

            self.screen.resize(cols, rows)

            if not lay.ok:
                msg = "terminali buyut - gozler sigmiyor (%dx%d)" % (cols, rows)
                if msg != small_msg:
                    self.screen.begin()
                    self.screen.text(max(0, (cols - len(msg)) // 2),
                                     max(0, rows // 2), msg[:cols])
                    self.screen.flush()
                    small_msg = msg
                next_frame = now + 0.25
                continue

            raster = make_raster(lay, self.mode, self.colored)
            centers = eye_centers(lay, raster)
            use_mouse = mouse if (self.mouse_on and mouse is not None) else None
            changed = self.eyes.update(dt, now, raster, centers, use_mouse)
            if changed or forced:
                last_change = now

            draw(self.screen, lay, raster, self.eyes)
            if lay.hint_y >= 0:
                h = hint_text(self.caps, self.mouse_on, self.mode, self.theme)
                self.screen.text(0, lay.hint_y, h[:cols], Z_HALO if self.colored else None)
            self.screen.flush()

            # bos zamanda kare hizini dusur; girdi gelince ANINDA uyanilir
            idle = now - last_change
            interval = frame_min if idle < 0.6 else (1.0 / 20.0 if idle < 6.0 else 1.0 / 10.0)
            hard_next = now + frame_min
            next_frame = now + interval

        self.teardown()


# ============================================================================
#  Yardimci kipler: --once / --diag / --bench
# ============================================================================

def render_static(opts, caps, mode, theme, cols, rows):
    lay = compute_layout(cols, rows, opts)
    if not lay.ok:
        return None, None
    colored = bool(caps.colors and theme)
    raster = EyeRaster(lay.eye_w, lay.eye_h, lay.brow_h, mode, colored)
    eyes = Eyes(opts)
    lines = []
    grid = [[(" ", None)] * cols for _ in range(rows)]
    for i in range(2):
        r = raster.render(0.0, 0.0, 0.0, 0.0, i)
        x, y = lay.pos[i]
        for k, row in enumerate(r):
            ty = y + k
            if 0 <= ty < rows and 0 <= x and x + len(row) <= cols:
                grid[ty][x:x + len(row)] = row
    for row in grid:
        lines.append("".join(c[0] for c in row).rstrip())
    return lines, lay


def cmd_once(opts):
    caps = detect_caps(opts)
    mode = pick_mode(opts, caps)
    cols, rows = terminal_size()
    lines, lay = render_static(opts, caps, mode, None, cols, rows)
    if lines is None:
        print("terminal cok kucuk (%dx%d)" % (cols, rows))
        return 1
    out = "\n".join(lines).strip("\n")
    try:
        print(out)
    except UnicodeEncodeError:
        print(out.encode("ascii", "replace").decode("ascii"))
    return 0


def cmd_diag(opts):
    caps = detect_caps(opts)
    mode = pick_mode(opts, caps)
    cols, rows = terminal_size()
    lay = compute_layout(cols, rows, opts)
    col_name = {0: "yok", 16: "16 renk", 256: "256 renk",
                1 << 24: "truecolor (24-bit)"}.get(caps.colors, str(caps.colors))
    rowsout = [
        ("eyes.py surumu", VERSION),
        ("python", "%d.%d.%d" % sys.version_info[:3]),
        ("platform", "windows" if IS_WIN else sys.platform),
        ("TERM", caps.term or "-"),
        ("TERM_PROGRAM", caps.term_program or "-"),
        ("COLORTERM", caps.colorterm or "-"),
        ("Windows Terminal", "evet" if caps.wt else "hayir"),
        ("tmux/screen", "evet" if caps.inside_mux else "hayir"),
        ("SSH", "evet" if caps.ssh else "hayir"),
        ("stdout tty", "evet" if caps.stdout_tty else "hayir"),
        ("stdin tty", "evet" if caps.stdin_tty else "hayir"),
        ("konsol API (win)", "evet" if caps.win_console else "hayir"),
        ("ANSI/VT", "acik" if caps.vt else "KAPALI (dogrudan konsol API)"),
        ("renk", col_name),
        ("unicode", "evet" if caps.unicode else "hayir"),
        ("braille", "evet" if caps.braille else "hayir"),
        ("blok karakter", "evet" if caps.blocks else "hayir"),
        ("fare", "evet" if caps.mouse else "hayir"),
        ("terminal boyutu", "%dx%d" % (cols, rows)),
        ("secilen mod", mode),
        ("yerlesim", ("%s  goz=%dx%d kas=%d" % (lay.plan, lay.eye_w, lay.eye_h, lay.brow_h))
         if lay.ok else "SIGMIYOR - terminali buyut"),
    ]
    print("\n\U0001F441  TERMINAL EYES - teshis\n")
    for k, v in rowsout:
        print("  %-18s %s" % (k, v))
    if caps.notes:
        print("\n  notlar:")
        for nline in caps.notes:
            print("    - " + nline)
    print("")
    return 0


def cmd_bench(opts):
    caps = detect_caps(opts)
    mode = pick_mode(opts, caps)
    cols, rows = terminal_size()
    lay = compute_layout(cols, rows, opts)
    if not lay.ok:
        print("terminal cok kucuk")
        return 1
    for colored in (False, True):
        r = EyeRaster(lay.eye_w, lay.eye_h, lay.brow_h, mode, colored)
        n = 200
        t0 = time.perf_counter()
        for i in range(n):
            ang = i * 0.11
            r.render(math.cos(ang) * r.max_off_x, math.sin(ang) * r.max_off_y,
                     0.0, 0.0, 0)
        dt = (time.perf_counter() - t0) / n
        t1 = time.perf_counter()
        for i in range(n):
            r.render(0.0, 0.0, 0.0, 0.0, 0)
        dtc = (time.perf_counter() - t1) / n
        print("mod=%-8s renk=%-5s  onbelleksiz %6.2f ms  onbellekli %6.3f ms"
              % (mode, colored, dt * 1000, dtc * 1000))
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    opts = parse_args(argv)
    if opts.help:
        try:
            print(USAGE)
        except UnicodeEncodeError:
            print(USAGE.encode("ascii", "replace").decode("ascii"))
        return 0
    if opts.diag:
        return cmd_diag(opts)
    if opts.bench:
        return cmd_bench(opts)
    if opts.once or not _isatty(sys.stdout):
        return cmd_once(opts)
    app = App(opts)
    try:
        app.run()
    except KeyboardInterrupt:
        pass
    finally:
        app.teardown()
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
