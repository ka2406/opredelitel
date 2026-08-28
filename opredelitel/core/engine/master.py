"""Сильнейший движок / Master engine.

Альфа-бета перебор с таблицей транспозиций. Все оценки — глазами «плюса»:
«плюс» максимизирует, «минус» минимизирует.

Когда пустых клеток остаётся мало, дерево целиком помещается в перебор
(r пустых клеток -> r! партий), и движок считает точно, без всякой эвристики.
До этого момента работает ограниченная глубина с оценкой по правилу 72.
"""

from __future__ import annotations

import random
from typing import Optional

from .. import rules
from ..rules import PLUS
from . import evaluation
from .base import Cells, Engine, Move, legal_moves

EXACT = 0
LOWER = 1
UPPER = 2
TABLE_LIMIT = 400_000

# Точные значения первого хода, посчитанные полным перебором (9! партий):
# цифра в любой клетке пустой доски -> определитель при идеальной игре обеих
# сторон, глазами «плюса». Клетка не важна: циклические сдвиги строк и столбцов
# не меняют определитель и переводят любую клетку в любую другую.
# Отсюда видно, что при точной игре первый ход выигрывает, но только серединой
# набора: 5 даёт +40, а 1 или 2 проигрывают партию (-33).
OPENING_BOOK: dict[int, float] = {
    1: -33.0, 2: -33.0, 3: -9.0, 4: 39.0, 5: 40.0,
    6: 37.0, 7: 14.0, 8: 9.0, 9: -1.0,
}
OPENING_CELL = 4


class MasterEngine(Engine):
    """Перебор с отсечениями плюс оценка по правилу 72."""

    key = "master"

    def __init__(
        self,
        rng: Optional[random.Random] = None,
        depth: int = 4,
        exact_empties: int = 8,
    ) -> None:
        super().__init__(rng)
        self.depth = depth
        self.exact_empties = exact_empties
        self.nodes = 0
        self.last_value = 0.0
        self.last_exact = False
        self._table: dict[tuple, tuple[int, int, float]] = {}

    # ------------------------------------------------------------------ выбор
    def choose(self, cells: Cells, sign: str) -> Move:
        board = list(cells)
        available = rules.available_digits(board)
        maximizing = sign == PLUS
        exact = len(available) <= self.exact_empties
        depth = len(available) if exact else self.depth

        self.nodes = 0
        self.last_exact = exact
        self._table.clear()

        if len(available) == rules.CELLS:
            digit = max(OPENING_BOOK, key=OPENING_BOOK.get)
            self.last_value = OPENING_BOOK[digit] if maximizing else -OPENING_BOOK[digit]
            self.last_exact = True
            return OPENING_CELL, digit

        best_value = float("-inf") if maximizing else float("inf")
        best_moves: list[Move] = []
        alpha, beta = float("-inf"), float("inf")

        for index, digit in self._ordered_moves(board, available, maximizing):
            board[index] = digit
            available.remove(digit)
            value = self._search(board, available, depth - 1, alpha, beta, not maximizing)
            available.append(digit)
            available.sort()
            board[index] = None

            if maximizing:
                if value > best_value + 1e-9:
                    best_value, best_moves = value, [(index, digit)]
                elif abs(value - best_value) <= 1e-9:
                    best_moves.append((index, digit))
                alpha = max(alpha, best_value)
            else:
                if value < best_value - 1e-9:
                    best_value, best_moves = value, [(index, digit)]
                elif abs(value - best_value) <= 1e-9:
                    best_moves.append((index, digit))
                beta = min(beta, best_value)

        self.last_value = best_value
        return self.rng.choice(best_moves)

    # --------------------------------------------------------------- перебор
    def _search(
        self,
        board: list[Optional[int]],
        available: list[int],
        depth: int,
        alpha: float,
        beta: float,
        maximizing: bool,
    ) -> float:
        self.nodes += 1
        if not available:
            return float(rules.determinant(board))
        if depth <= 0:
            return evaluation.evaluate(board, available)
        if len(available) == 2 and depth >= 2:
            return self._solve_last_two(board, available, maximizing)

        key = tuple(board)
        cached = self._table.get(key)
        if cached is not None:
            cached_depth, flag, value = cached
            if cached_depth >= depth:
                if flag == EXACT:
                    return value
                if flag == LOWER:
                    alpha = max(alpha, value)
                elif flag == UPPER:
                    beta = min(beta, value)
                if alpha >= beta:
                    return value

        alpha_original, beta_original = alpha, beta
        best = float("-inf") if maximizing else float("inf")

        for index, digit in self._ordered_moves(board, available, maximizing):
            board[index] = digit
            available.remove(digit)
            value = self._search(board, available, depth - 1, alpha, beta, not maximizing)
            available.append(digit)
            available.sort()
            board[index] = None

            if maximizing:
                best = max(best, value)
                alpha = max(alpha, best)
            else:
                best = min(best, value)
                beta = min(beta, best)
            if alpha >= beta:
                break

        if best <= alpha_original:
            flag = UPPER
        elif best >= beta_original:
            flag = LOWER
        else:
            flag = EXACT
        if len(self._table) < TABLE_LIMIT:
            self._table[key] = (depth, flag, best)
        return best

    # -------------------------------------------------------- порядок ходов
    def _ordered_moves(
        self, board: list[Optional[int]], available: list[int], maximizing: bool
    ) -> list[Move]:
        """Сначала ходы, которые эвристика считает лучшими: так альфа-бета
        отсекает больше веток. У нижних узлов сортировка не окупается."""
        moves = legal_moves(board)
        if len(available) <= 4:
            return moves
        scored = []
        for index, digit in moves:
            board[index] = digit
            available.remove(digit)
            scored.append((evaluation.evaluate(board, available), index, digit))
            available.append(digit)
            available.sort()
            board[index] = None
        scored.sort(key=lambda item: item[0], reverse=maximizing)
        return [(index, digit) for _, index, digit in scored]

    def _solve_last_two(
        self, board: list[Optional[int]], available: list[int], maximizing: bool
    ) -> float:
        """Две пустые клетки — вариантов всего два, рекурсия тут только мешает."""
        (first, second), (x, y) = rules.empty_cells(board), available
        results = []
        for a, b in ((x, y), (y, x)):
            board[first], board[second] = a, b
            results.append(float(rules.determinant(board)))
        board[first] = board[second] = None
        return max(results) if maximizing else min(results)
