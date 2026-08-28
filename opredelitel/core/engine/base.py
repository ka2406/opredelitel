"""Базовый интерфейс движка / Engine interface."""

from __future__ import annotations

import random
from abc import ABC, abstractmethod
from typing import Optional, Sequence

from .. import rules

Cells = Sequence[Optional[int]]
Move = tuple[int, int]  # (индекс клетки, цифра)


def legal_moves(cells: Cells) -> list[Move]:
    """Все допустимые ходы.

    На пустой доске возвращаются только ходы в центр: циклические сдвиги строк
    и столбцов — чётные перестановки, они не меняют определитель и переводят
    любую клетку в любую другую. Значит первым ходом важна только цифра,
    и 81 вариант честно сжимается до 9.
    """
    empties = rules.empty_cells(cells)
    digits = rules.available_digits(cells)
    if len(empties) == rules.CELLS:
        empties = [4]
    return [(index, digit) for index in empties for digit in digits]


class Engine(ABC):
    """Движок выбирает ход за игрока со знаком sign."""

    key: str = "engine"

    def __init__(self, rng: Optional[random.Random] = None) -> None:
        self.rng = rng or random.Random()

    @abstractmethod
    def choose(self, cells: Cells, sign: str) -> Move:
        """Вернуть ход (индекс клетки, цифра) для игрока со знаком sign."""

    def explain(self, cells: Cells, sign: str) -> str:
        """Короткий комментарий к последнему решению (для подсказок)."""
        return ""
