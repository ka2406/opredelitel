"""Виджеты интерфейса / Custom widgets.

Всё нарисовано на tk.Canvas и tk.Label вручную: стандартные ttk-виджеты
подставляют системные цвета и рушат тему на первой же смене оформления.
"""

from __future__ import annotations

import math
import tkinter as tk
from typing import Callable, Optional, Sequence

from ..core import rules
from ..core.rules import MAGIC, PLUS

# Насколько далеко от 72 упирается шкала барометра (натуральный логарифм).
BAR_RANGE = 2.6


def sign_label(sign: str) -> str:
    """Типографский минус вместо дефиса — в интерфейсе это разные символы."""
    return "+" if sign == PLUS else "\u2212"


class FlatButton(tk.Label):
    """Кнопка без системного вида: только цвет, текст и реакция на курсор."""

    def __init__(
        self,
        master,
        colors: dict,
        fonts: dict,
        text: str,
        command: Callable[[], None],
        kind: str = "ghost",
        width: Optional[int] = None,
    ) -> None:
        self.colors, self.kind, self.command = colors, kind, command
        self._enabled = True
        super().__init__(
            master,
            text=text,
            font=fonts["ui_bold"] if kind == "primary" else fonts["ui"],
            padx=16,
            pady=9,
            cursor="hand2",
            width=width or 0,
        )
        self._paint()
        self.bind("<Button-1>", self._click)
        self.bind("<Enter>", lambda _e: self._paint(hover=True))
        self.bind("<Leave>", lambda _e: self._paint())

    def _palette(self, hover: bool) -> tuple[str, str]:
        c = self.colors
        if not self._enabled:
            return c["panel_alt"], c["muted"]
        if self.kind == "primary":
            return (c["accent"], c["bg"]) if not hover else (c["text"], c["bg"])
        if self.kind == "danger":
            return (c["panel_alt"] if not hover else c["chip_active"], c["minus"])
        return (c["chip"] if not hover else c["chip_active"], c["text"])

    def _paint(self, hover: bool = False) -> None:
        bg, fg = self._palette(hover)
        self.configure(bg=bg, fg=fg)

    def _click(self, _event) -> None:
        if self._enabled:
            self.command()

    def set_enabled(self, enabled: bool) -> None:
        self._enabled = enabled
        self.configure(cursor="hand2" if enabled else "arrow")
        self._paint()

    def set_text(self, text: str) -> None:
        self.configure(text=text)

    def set_kind(self, kind: str) -> None:
        self.kind = kind
        self._paint()


class Segmented(tk.Frame):
    """Переключатель на две-четыре позиции.

    columns ограничивает число кнопок в строке: длинные наборы (например темы)
    иначе вылезают за края карточки.
    """

    def __init__(
        self,
        master,
        colors: dict,
        fonts: dict,
        options: Sequence[tuple[str, str]],
        value: str,
        on_change: Callable[[str], None],
        columns: Optional[int] = None,
    ) -> None:
        super().__init__(master, bg=colors["panel"])
        self.colors, self.on_change, self.value = colors, on_change, value
        self.cells: dict[str, tk.Label] = {}
        per_row = columns or len(options)
        for position, (key, title) in enumerate(options):
            row, column = divmod(position, per_row)
            label = tk.Label(
                self,
                text=title,
                font=fonts["ui"],
                padx=14,
                pady=7,
                cursor="hand2",
            )
            label.grid(row=row, column=column, padx=(0, 4), pady=(0, 4), sticky="ew")
            label.bind("<Button-1>", lambda _e, k=key: self._select(k))
            self.cells[key] = label
        for column in range(min(per_row, len(options))):
            self.columnconfigure(column, weight=1, uniform="seg")
        self._paint()

    def _select(self, key: str) -> None:
        if key == self.value:
            return
        self.value = key
        self._paint()
        self.on_change(key)

    def set_value(self, key: str) -> None:
        self.value = key
        self._paint()

    def _paint(self) -> None:
        for key, label in self.cells.items():
            active = key == self.value
            label.configure(
                bg=self.colors["chip_active"] if active else self.colors["chip"],
                fg=self.colors["text"] if active else self.colors["muted"],
            )


class BoardView(tk.Canvas):
    """Матрица 3×3."""

    def __init__(
        self,
        master,
        colors: dict,
        fonts: dict,
        on_click: Callable[[int], None],
        size: int = 336,
    ) -> None:
        super().__init__(
            master, width=size, height=size, bg=colors["panel"], highlightthickness=0
        )
        self.colors, self.fonts, self.on_click = colors, fonts, on_click
        self.size = size
        self.gap = 6
        self.cell = (size - 4 * self.gap) // 3
        self.cells: list[Optional[int]] = [None] * rules.CELLS
        self.hover: Optional[int] = None
        self.last_move: Optional[int] = None
        self.hint: Optional[int] = None
        self.armed = False  # выбрана цифра — клетки подсвечиваются
        self.bind("<Button-1>", self._on_click)
        self.bind("<Motion>", self._on_motion)
        self.bind("<Leave>", lambda _e: self._set_hover(None))

    # ------------------------------------------------------------- геометрия
    def _bounds(self, index: int) -> tuple[int, int, int, int]:
        row, column = divmod(index, rules.SIZE)
        x = self.gap + column * (self.cell + self.gap)
        y = self.gap + row * (self.cell + self.gap)
        return x, y, x + self.cell, y + self.cell

    def _index_at(self, x: int, y: int) -> Optional[int]:
        for index in range(rules.CELLS):
            x0, y0, x1, y1 = self._bounds(index)
            if x0 <= x <= x1 and y0 <= y <= y1:
                return index
        return None

    # -------------------------------------------------------------- события
    def _on_click(self, event) -> None:
        index = self._index_at(event.x, event.y)
        if index is not None:
            self.on_click(index)

    def _on_motion(self, event) -> None:
        self._set_hover(self._index_at(event.x, event.y))

    def _set_hover(self, index: Optional[int]) -> None:
        if index != self.hover:
            self.hover = index
            self.render()

    # -------------------------------------------------------------- рисование
    def update_state(
        self,
        cells: Sequence[Optional[int]],
        armed: bool,
        last_move: Optional[int],
        hint: Optional[int],
    ) -> None:
        self.cells = list(cells)
        self.armed = armed
        self.last_move = last_move
        self.hint = hint
        self.render()

    def render(self) -> None:
        c = self.colors
        self.delete("all")
        self.configure(bg=c["panel"])
        for index in range(rules.CELLS):
            x0, y0, x1, y1 = self._bounds(index)
            value = self.cells[index]
            empty = value is None
            fill = c["cell"]
            outline = c["line"]
            width = 1
            if empty and self.armed:
                fill = c["cell_ready"]
            if empty and self.hover == index:
                fill = c["cell_hover"]
            if index == self.hint:
                outline, width = c["accent"], 3
            elif index == self.last_move:
                outline, width = c["muted"], 2
            self.create_rectangle(x0, y0, x1, y1, fill=fill, outline=outline, width=width)
            self.create_text(
                x0 + 8,
                y0 + 8,
                text=f"{index // 3 + 1}{index % 3 + 1}",
                anchor="nw",
                fill=c["muted"],
                font=self.fonts["small"],
            )
            if not empty:
                self.create_text(
                    (x0 + x1) / 2,
                    (y0 + y1) / 2 + 4,
                    text=str(value),
                    fill=c["text"],
                    font=self.fonts["cell"],
                )


class TrayView(tk.Canvas):
    """Полоса из девяти цифр, которые ещё не разыграны."""

    def __init__(
        self,
        master,
        colors: dict,
        fonts: dict,
        on_click: Callable[[int], None],
        width: int = 336,
    ) -> None:
        self.chip = (width - 8 * 5) // 9
        super().__init__(
            master,
            width=width,
            height=self.chip + 4,
            bg=colors["panel"],
            highlightthickness=0,
        )
        self.colors, self.fonts, self.on_click = colors, fonts, on_click
        self.available: list[int] = list(rules.DIGITS)
        self.selected: Optional[int] = None
        self.hint: Optional[int] = None
        self.bind("<Button-1>", self._on_click)

    def _bounds(self, position: int) -> tuple[int, int, int, int]:
        x = position * (self.chip + 5)
        return x, 2, x + self.chip, 2 + self.chip

    def _on_click(self, event) -> None:
        for position, digit in enumerate(rules.DIGITS):
            x0, y0, x1, y1 = self._bounds(position)
            if x0 <= event.x <= x1 and y0 <= event.y <= y1 and digit in self.available:
                self.on_click(digit)
                return

    def update_state(
        self,
        available: Sequence[int],
        selected: Optional[int],
        hint: Optional[int] = None,
    ) -> None:
        self.available = list(available)
        self.selected = selected
        self.hint = hint
        self.render()

    def render(self) -> None:
        c = self.colors
        self.delete("all")
        self.configure(bg=c["panel"])
        for position, digit in enumerate(rules.DIGITS):
            x0, y0, x1, y1 = self._bounds(position)
            used = digit not in self.available
            fill = c["panel_alt"] if used else c["chip"]
            outline = c["panel_alt"] if used else c["line"]
            width = 1
            if digit == self.selected:
                fill, outline, width = c["chip_active"], c["accent"], 2
            elif digit == self.hint:
                outline, width = c["accent"], 2
            self.create_rectangle(x0, y0, x1, y1, fill=fill, outline=outline, width=width)
            self.create_text(
                (x0 + x1) / 2,
                (y0 + y1) / 2 + 1,
                text=str(digit),
                fill=c["muted"] if used else c["text"],
                font=self.fonts["chip"],
            )


class Barometer(tk.Canvas):
    """Шесть троек Саррюса и их произведения.

    По умолчанию это просто список: тройка, её числа, произведение (у незакрытой
    троек — прогноз). Со шкалой (show_scale=True) панель превращается в
    инструмент разбора и подсказывает тактику, поэтому включается она только
    режимом анализа в настройках, а рядовому игроку не показывается.
    """

    ROW = 40

    def __init__(
        self, master, colors: dict, fonts: dict, width: int = 360, show_scale: bool = False
    ) -> None:
        super().__init__(
            master,
            width=width,
            height=self.ROW * 6 + 24,
            bg=colors["panel"],
            highlightthickness=0,
        )
        self.colors, self.fonts, self.width = colors, fonts, width
        self.show_scale = show_scale
        self.report: list[dict] = []
        self.human_sign: str = PLUS
        self.labels = ("mine", "theirs")

    def update_state(self, report: list[dict], human_sign: str, mine: str, theirs: str) -> None:
        self.report = report
        self.human_sign = human_sign
        self.labels = (mine, theirs)
        self.render()

    def render(self) -> None:
        c = self.colors
        self.delete("all")
        self.configure(bg=c["panel"])
        left = 84
        right = self.width - 46
        middle = (left + right) / 2
        if self.show_scale:
            self.create_text(
                middle, 10, text=f"{MAGIC:.0f}", fill=c["accent"], font=self.fonts["small"]
            )

        for position, row in enumerate(self.report):
            y = 26 + position * self.ROW + self.ROW / 2
            color = c["plus"] if row["sign"] == PLUS else c["minus"]
            mine = row["sign"] == self.human_sign
            values = "·".join("_" if v is None else str(v) for v in row["values"])

            self.create_text(
                0, y - 4, text=sign_label(row["sign"]), anchor="w", fill=color,
                font=self.fonts["mono_bold"],
            )
            self.create_text(
                16, y - 4, text=values, anchor="w", fill=c["text"], font=self.fonts["mono"]
            )
            if self.show_scale:
                self.create_line(left, y, right, y, fill=c["line"])
                self.create_line(middle, y - 8, middle, y + 8, fill=c["accent"])
                offset = max(-1.0, min(1.0, math.log(row["projected"] / MAGIC) / BAR_RANGE))
                x = middle + offset * (right - left) / 2
                radius = 6 if row["complete"] else 4
                self.create_oval(
                    x - radius,
                    y - radius,
                    x + radius,
                    y + radius,
                    fill=color if row["complete"] else c["panel"],
                    outline=color,
                    width=2,
                )
            self.create_text(
                self.width - 4,
                y,
                text=f"{row['projected']:.0f}",
                anchor="e",
                fill=c["text"] if row["complete"] else c["muted"],
                font=self.fonts["mono"],
            )
            self.create_text(
                16,
                y + 12,
                text=self.labels[0] if mine else self.labels[1],
                anchor="w",
                fill=c["muted"],
                font=self.fonts["small"],
            )
