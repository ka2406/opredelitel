"""Движки без глубокого перебора / Shallow engines.

* Novice — случайный ход;
* Amateur — жадный ход по прогнозу определителя, без идеи «72»;
* Strategist — стратегия автора игры: разгоняем свои тройки от 72,
  придавливаем чужие к 72; смотрит на один ответ соперника вперёд.
"""

from __future__ import annotations

from .. import rules
from ..rules import PLUS
from . import evaluation
from .base import Cells, Engine, Move, legal_moves


class NoviceEngine(Engine):
    """Ставит случайную цифру в случайную клетку."""

    key = "novice"

    def choose(self, cells: Cells, sign: str) -> Move:
        return self.rng.choice(legal_moves(cells))


class AmateurEngine(Engine):
    """Жадность в лоб: максимизировать прогноз A - B, не думая про разброс.

    Иногда выбирает не лучший, а второй-третий ход — чтобы партии не
    повторялись и с ним было приятно разминаться.
    """

    key = "amateur"
    noise = 0.25

    def choose(self, cells: Cells, sign: str) -> Move:
        scored = []
        for index, digit in legal_moves(cells):
            trial = list(cells)
            trial[index] = digit
            a, b = evaluation.projected_sums(trial)
            score = (a - b) if sign == PLUS else (b - a)
            scored.append((score, index, digit))
        scored.sort(key=lambda item: item[0], reverse=True)
        top = max(1, int(len(scored) * self.noise))
        _, index, digit = self.rng.choice(scored[:top])
        return index, digit


class StrategistEngine(Engine):
    """Стратегия из разбора автора: правило 72 плюс один ответ соперника."""

    key = "strategist"

    def choose(self, cells: Cells, sign: str) -> Move:
        best_score = float("-inf")
        best_moves: list[Move] = []
        for index, digit in legal_moves(cells):
            trial = list(cells)
            trial[index] = digit
            score = self._reply_score(trial, sign)
            if score > best_score + 1e-9:
                best_score, best_moves = score, [(index, digit)]
            elif abs(score - best_score) <= 1e-9:
                best_moves.append((index, digit))
        return self.rng.choice(best_moves)

    def _reply_score(self, cells: Cells, sign: str) -> float:
        """Оценка позиции после нашего хода с учётом лучшего ответа соперника.

        Оценка нулевой суммы: то, что хорошо для соперника, ровно настолько же
        плохо для нас, поэтому достаточно взять его лучший ответ со знаком минус.
        """
        available = rules.available_digits(cells)
        if not available:
            return evaluation.evaluate_for(sign, cells, available)
        opponent = rules.opposite(sign)
        best_for_opponent = float("-inf")
        for index, digit in legal_moves(cells):
            trial = list(cells)
            trial[index] = digit
            best_for_opponent = max(
                best_for_opponent, evaluation.evaluate_for(opponent, trial)
            )
        return -best_for_opponent

    def explain(self, cells: Cells, sign: str) -> str:
        report = evaluation.triple_report(cells)
        mine = [row for row in report if row["sign"] == sign]
        theirs = [row for row in report if row["sign"] != sign]
        my_spread = sum(row["deviation"] for row in mine)
        their_spread = sum(row["deviation"] for row in theirs)
        return f"spread(mine)={my_spread:.2f} spread(theirs)={their_spread:.2f}"
