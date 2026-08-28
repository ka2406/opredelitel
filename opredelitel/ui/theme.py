"""Темы оформления и шрифты / Themes and fonts.

Три темы: тёмный «Графит» по умолчанию, светлая «Бумага» и синий «Чертёж».
Цифры везде набираются моноширинным шрифтом — числа в этой игре важнее слов,
и в моноширинном наборе они стоят ровным столбиком, как в тетради.
"""

from __future__ import annotations

import subprocess
import sys
from tkinter import font as tkfont

THEMES: dict[str, dict[str, str]] = {
    "graphite": {
        "bg": "#14161A",
        "panel": "#1B1F26",
        "panel_alt": "#22262F",
        "line": "#2F3641",
        "text": "#E6E9EF",
        "muted": "#8A93A3",
        "accent": "#E3B23C",
        "plus": "#3FA796",
        "minus": "#D0576B",
        "cell": "#1E232B",
        "cell_hover": "#2A313C",
        "cell_ready": "#2C3A3A",
        "chip": "#242A34",
        "chip_active": "#3A4453",
    },
    "paper": {
        "bg": "#E9EDF2",
        "panel": "#FFFFFF",
        "panel_alt": "#E7EDF4",
        "line": "#CBD4DF",
        "text": "#1A2029",
        "muted": "#5E6978",
        "accent": "#B8860B",
        "plus": "#1F7A6C",
        "minus": "#B23A54",
        "cell": "#FFFFFF",
        "cell_hover": "#E4EBF3",
        "cell_ready": "#DCEFE9",
        "chip": "#EDF1F6",
        "chip_active": "#D3DEEB",
    },
    "blueprint": {
        "bg": "#0C2032",
        "panel": "#112C44",
        "panel_alt": "#16374F",
        "line": "#1F4E71",
        "text": "#DCEAF7",
        "muted": "#7FA6C4",
        "accent": "#F2C14E",
        "plus": "#6FD3C7",
        "minus": "#FF8F8F",
        "cell": "#0F2A40",
        "cell_hover": "#17415F",
        "cell_ready": "#15455A",
        "chip": "#14344D",
        "chip_active": "#1E5077",
    },
}

# «Системная» — не палитра, а правило: спросить у ОС, светлое сейчас
# оформление или тёмное, и взять «Бумагу» или «Графит».
SYSTEM = "system"
THEME_KEYS: tuple[str, ...] = tuple(THEMES) + (SYSTEM,)


def detect_system_theme() -> str:
    """Что выбрано в оформлении системы. При любой заминке — тёмная тема.

    Опрос ОС намеренно обёрнут широким except: способ узнать тему свой в каждой
    системе и в каждой версии, и ни один из них не стоит того, чтобы из-за него
    не открылось окно.
    """
    try:
        if sys.platform.startswith("win"):
            import winreg

            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
            )
            light, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
            return "paper" if light else "graphite"

        if sys.platform == "darwin":
            answer = subprocess.run(
                ["defaults", "read", "-g", "AppleInterfaceStyle"],
                capture_output=True,
                text=True,
                timeout=2,
            )
            # ключа нет вовсе -> в macOS это означает светлое оформление
            return "graphite" if "Dark" in answer.stdout else "paper"

        answer = subprocess.run(
            ["gsettings", "get", "org.gnome.desktop.interface", "color-scheme"],
            capture_output=True,
            text=True,
            timeout=2,
        )
        text = answer.stdout.strip().strip("'")
        if text in ("prefer-light", "default"):
            return "paper"
        if text == "prefer-dark":
            return "graphite"
    except Exception:
        pass
    return "graphite"


def resolve(key: str) -> str:
    """Ключ из настроек -> ключ настоящей палитры."""
    return detect_system_theme() if key == SYSTEM else key

_MONO_CANDIDATES = (
    "JetBrains Mono",
    "Cascadia Mono",
    "Consolas",
    "SF Mono",
    "DejaVu Sans Mono",
    "Menlo",
    "Courier New",
)
_UI_CANDIDATES = (
    "Segoe UI",
    "Inter",
    "SF Pro Text",
    "Ubuntu",
    "Noto Sans",
    "DejaVu Sans",
    "Helvetica",
    "Arial",
)


def _first_available(candidates: tuple[str, ...], installed: set[str], fallback: str) -> str:
    for name in candidates:
        if name in installed:
            return name
    return fallback


def build_fonts(root) -> dict[str, tuple]:
    """Подобрать шрифты, которые реально стоят в системе."""
    installed = set(tkfont.families(root))
    mono = _first_available(_MONO_CANDIDATES, installed, "TkFixedFont")
    ui = _first_available(_UI_CANDIDATES, installed, "TkDefaultFont")
    return {
        "title": (mono, 26, "bold"),
        "subtitle": (ui, 11),
        "section": (ui, 10, "bold"),
        "ui": (ui, 11),
        "ui_bold": (ui, 11, "bold"),
        "small": (ui, 9),
        "cell": (mono, 34, "bold"),
        "chip": (mono, 15, "bold"),
        "mono": (mono, 11),
        "mono_bold": (mono, 13, "bold"),
        "readout": (mono, 22, "bold"),
    }


def palette(key: str) -> dict[str, str]:
    return THEMES.get(resolve(key), THEMES["graphite"])
