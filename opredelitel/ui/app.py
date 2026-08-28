"""Окно приложения / Application shell.

Держит настройки, переводчик и палитру и переключает два экрана: меню и партию.
Смена языка или темы пересобирает текущий экран целиком — это дешевле и надёжнее,
чем обходить дерево виджетов и перекрашивать каждый по отдельности.
"""

from __future__ import annotations

import random
import time
import tkinter as tk

from .. import APP_NAME, __version__
from ..config import Settings
from ..i18n import Translator
from . import theme


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.settings = Settings.load()
        self.translator = Translator(self.settings.language)
        self.colors = theme.palette(self.settings.theme)
        self.fonts = theme.build_fonts(self)
        self.rng = random.Random()

        self.title(f"{APP_NAME} {__version__}")
        self.minsize(960, 660)
        self.geometry("1040x700")
        self.configure(bg=self.colors["bg"])

        self.container = tk.Frame(self, bg=self.colors["bg"])
        self.container.pack(fill="both", expand=True)
        self.screen: tk.Frame | None = None
        self._resolved_theme = theme.resolve(self.settings.theme)
        self._theme_checked_at = 0.0
        self.bind("<FocusIn>", self._recheck_system_theme)
        self.show_menu()

    # ------------------------------------------------------------- переводы
    @property
    def t(self):
        return self.translator.t

    def set_language(self, language: str) -> None:
        self.settings.language = language
        self.settings.save()
        self.translator.set_language(language)
        self.refresh()

    def set_theme(self, key: str) -> None:
        self.settings.theme = key
        self.settings.save()
        self._apply_palette(theme.resolve(key))

    def _apply_palette(self, resolved: str) -> None:
        self._resolved_theme = resolved
        self.colors = theme.palette(resolved)
        self.configure(bg=self.colors["bg"])
        self.container.configure(bg=self.colors["bg"])
        self.refresh()

    def _recheck_system_theme(self, _event=None) -> None:
        """Пользователь мог переключить оформление системы, пока окно было
        свёрнуто. Спрашиваем ОС при возврате фокуса, а не по таймеру."""
        if self.settings.theme != theme.SYSTEM:
            return
        now = time.monotonic()
        if now - self._theme_checked_at < 3.0:  # <FocusIn> прилетает и от детей
            return
        self._theme_checked_at = now
        resolved = theme.detect_system_theme()
        if resolved != self._resolved_theme:
            self._apply_palette(resolved)

    # -------------------------------------------------------------- экраны
    def _swap(self, factory) -> None:
        if self.screen is not None:
            self.screen.destroy()
        self.screen = factory()
        self.screen.pack(fill="both", expand=True)

    def show_menu(self) -> None:
        from .menu_screen import MenuScreen

        self._current = ("menu", None)
        self._swap(lambda: MenuScreen(self.container, self))

    def show_game(self, setup: dict) -> None:
        from .game_screen import GameScreen

        self._current = ("game", setup)
        self._swap(lambda: GameScreen(self.container, self, setup))

    def refresh(self) -> None:
        """Перерисовать текущий экран после смены языка или темы.

        Экран партии отдаёт своё состояние перед пересборкой, поэтому смена
        темы посреди игры не стоит игроку позиции.
        """
        where, payload = getattr(self, "_current", ("menu", None))
        if where == "game" and payload is not None:
            state = payload
            if self.screen is not None and hasattr(self.screen, "export_state"):
                state = self.screen.export_state()
            self.show_game(state)
        else:
            self.show_menu()


def run() -> None:
    App().mainloop()
