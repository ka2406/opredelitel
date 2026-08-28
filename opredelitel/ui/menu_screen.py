"""Экран меню / Menu screen."""

from __future__ import annotations

import tkinter as tk

from ..core.engine import LEVELS
from ..core.rules import MINUS, PLUS
from ..i18n import LANGUAGE_TITLES, LANGUAGES
from . import theme
from .dialogs import RulesWindow
from .widgets import FlatButton, Segmented, sign_label


class MenuScreen(tk.Frame):
    def __init__(self, master, app) -> None:
        self.app = app
        c = app.colors
        super().__init__(master, bg=c["bg"])
        self.columnconfigure(0, weight=1)

        self._build_header()
        body = tk.Frame(self, bg=c["bg"])
        body.pack(fill="both", expand=True, padx=48)
        body.columnconfigure(0, weight=3, uniform="col")
        body.columnconfigure(1, weight=2, uniform="col")
        self._build_setup(body)
        self._build_appearance(body)
        self._build_actions()

    # -------------------------------------------------------------- разделы
    def _card(self, master, title: str) -> tk.Frame:
        c, f, t = self.app.colors, self.app.fonts, self.app.t
        card = tk.Frame(master, bg=c["panel"], highlightbackground=c["line"], highlightthickness=1)
        tk.Label(
            card, text=t(title).upper(), bg=c["panel"], fg=c["muted"], font=f["section"]
        ).pack(anchor="w", padx=20, pady=(16, 10))
        return card

    def _row(self, card: tk.Frame, label: str) -> tk.Frame:
        c, f, t = self.app.colors, self.app.fonts, self.app.t
        row = tk.Frame(card, bg=c["panel"])
        row.pack(fill="x", padx=20, pady=(0, 12))
        tk.Label(row, text=t(label), bg=c["panel"], fg=c["text"], font=f["ui"]).pack(anchor="w")
        return row

    def _build_header(self) -> None:
        c, f, t = self.app.colors, self.app.fonts, self.app.t
        header = tk.Frame(self, bg=c["bg"])
        header.pack(fill="x", padx=48, pady=(36, 24))
        tk.Label(
            header, text=t("app.title"), bg=c["bg"], fg=c["text"], font=f["title"]
        ).pack(anchor="w")
        tk.Label(
            header, text=t("app.tagline"), bg=c["bg"], fg=c["muted"], font=f["subtitle"]
        ).pack(anchor="w", pady=(4, 0))

    def _build_setup(self, body: tk.Frame) -> None:
        app = self.app
        c, f, t = app.colors, app.fonts, app.t
        settings = app.settings
        card = self._card(body, "menu.setup")
        card.grid(row=0, column=0, sticky="nsew", padx=(0, 20))

        row = self._row(card, "menu.mode")
        Segmented(
            row, c, f,
            [("ai", t("mode.ai")), ("hotseat", t("mode.hotseat"))],
            settings.mode, self._on_mode,
        ).pack(anchor="w", pady=(6, 0))

        self.level_row = self._row(card, "menu.level")
        self.level_control = Segmented(
            self.level_row, c, f,
            [(key, t(f"level.{key}")) for key in LEVELS],
            settings.level, self._on_level,
        )
        self.level_control.pack(anchor="w", pady=(6, 0))
        self.level_about = tk.Label(
            self.level_row,
            text=t(f"level.{settings.level}.about"),
            bg=c["panel"],
            fg=c["muted"],
            font=f["small"],
            wraplength=420,
            justify="left",
        )
        self.level_about.pack(anchor="w", pady=(6, 0))

        row = self._row(card, "menu.sign")
        Segmented(
            row, c, f,
            [(PLUS, f"  {sign_label(PLUS)}  "), (MINUS, f"  {sign_label(MINUS)}  ")],
            settings.sign, self._on_sign,
        ).pack(anchor="w", pady=(6, 0))
        tk.Label(
            row, text=t("menu.sign.note"), bg=c["panel"], fg=c["muted"], font=f["small"]
        ).pack(anchor="w", pady=(6, 0))

        row = self._row(card, "menu.first")
        Segmented(
            row, c, f,
            [
                ("human", t("first.human")),
                ("opponent", t("first.opponent")),
                ("coin", t("first.coin")),
            ],
            settings.first, self._on_first,
        ).pack(anchor="w", pady=(6, 16))

        self._sync_level_state()

    def _build_appearance(self, body: tk.Frame) -> None:
        app = self.app
        c, f, t = app.colors, app.fonts, app.t
        card = self._card(body, "menu.settings")
        card.grid(row=0, column=1, sticky="nsew")

        row = self._row(card, "menu.language")
        Segmented(
            row, c, f,
            [(code, LANGUAGE_TITLES[code]) for code in LANGUAGES],
            app.settings.language, app.set_language,
        ).pack(anchor="w", pady=(6, 0))

        row = self._row(card, "menu.theme")
        Segmented(
            row, c, f,
            [(key, t(f"theme.{key}")) for key in theme.THEME_KEYS],
            app.settings.theme, app.set_theme, columns=2,
        ).pack(anchor="w", fill="x", pady=(6, 16))

    def _build_actions(self) -> None:
        c, t = self.app.colors, self.app.t
        actions = tk.Frame(self, bg=c["bg"])
        actions.pack(fill="x", padx=48, pady=28)
        FlatButton(
            actions, c, self.app.fonts, t("menu.start"), self._start, kind="primary"
        ).pack(side="left")
        FlatButton(
            actions, c, self.app.fonts, t("menu.rules"), self._show_rules
        ).pack(side="left", padx=12)
        FlatButton(
            actions, c, self.app.fonts, t("menu.quit"), self.app.destroy
        ).pack(side="right")

    # -------------------------------------------------------------- события
    def _save(self) -> None:
        self.app.settings.save()

    def _on_mode(self, value: str) -> None:
        self.app.settings.mode = value
        self._save()
        self._sync_level_state()

    def _on_level(self, value: str) -> None:
        self.app.settings.level = value
        self._save()
        self.level_about.configure(text=self.app.t(f"level.{value}.about"))

    def _on_sign(self, value: str) -> None:
        self.app.settings.sign = value
        self._save()

    def _on_first(self, value: str) -> None:
        self.app.settings.first = value
        self._save()

    def _sync_level_state(self) -> None:
        """В игре вдвоём уровень сложности ничего не значит — гасим блок."""
        hotseat = self.app.settings.mode == "hotseat"
        color = self.app.colors["muted"] if hotseat else self.app.colors["text"]
        self.level_about.configure(text="" if hotseat else self.app.t(f"level.{self.app.settings.level}.about"))
        for label in self.level_control.cells.values():
            label.configure(fg=color if label.cget("bg") == self.app.colors["chip_active"] else self.app.colors["muted"])

    def _show_rules(self) -> None:
        RulesWindow(self.app)

    def _start(self) -> None:
        settings = self.app.settings
        self.app.show_game(
            {
                "mode": settings.mode,
                "level": settings.level,
                "sign": settings.sign,
                "first": settings.first,
            }
        )
