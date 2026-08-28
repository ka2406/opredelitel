"""Правила игры «Определитель» / Core rules of the game "Determinant".

Матрица 3x3 хранится плоским списком из 9 элементов (индексы 0..8):

    0 1 2
    3 4 5
    6 7 8

Определитель раскладывается по правилу Саррюса в шесть произведений:
три со знаком «+» и три со знаком «-».

Ключевой факт, на котором держится вся стратегия:
каждая из двух троек-групп покрывает все девять клеток ровно один раз,
поэтому произведение трёх произведений внутри группы всегда равно 9! = 362880.
Следовательно, по неравенству о средних сумма группы минимальна (3 * 71.79 =
215.4), когда все три произведения равны MAGIC = 9!^(1/3), и растёт тем сильнее,
чем сильнее произведения разбросаны.
"""

from __future__ import annotations

import math
from typing import Iterable, Optional, Sequence

SIZE = 3
CELLS = SIZE * SIZE
DIGITS: tuple[int, ...] = tuple(range(1, 10))
FULL_PRODUCT = math.prod(DIGITS)  # 9! = 362880
MAGIC = FULL_PRODUCT ** (1 / 3)  # ~= 71.79 — «магическое число 72»

PLUS = "+"
MINUS = "-"

# Тройки Саррюса в плоских индексах.
POSITIVE_TRIPLES: tuple[tuple[int, int, int], ...] = (
    (0, 4, 8),  # a11*a22*a33
    (1, 5, 6),  # a12*a23*a31
    (2, 3, 7),  # a13*a21*a32
)
NEGATIVE_TRIPLES: tuple[tuple[int, int, int], ...] = (
    (2, 4, 6),  # a13*a22*a31
    (0, 5, 7),  # a11*a23*a32
    (1, 3, 8),  # a12*a21*a33
)
ALL_TRIPLES = POSITIVE_TRIPLES + NEGATIVE_TRIPLES

Cells = Sequence[Optional[int]]


def rc(index: int) -> tuple[int, int]:
    """Плоский индекс -> (строка, столбец), нумерация с единицы."""
    return index // SIZE + 1, index % SIZE + 1


def cell_name(index: int) -> str:
    row, col = rc(index)
    return f"({row} {col})"


def empty_cells(cells: Cells) -> list[int]:
    return [i for i, v in enumerate(cells) if v is None]


def used_digits(cells: Cells) -> set[int]:
    return {v for v in cells if v is not None}


def available_digits(cells: Cells) -> list[int]:
    used = used_digits(cells)
    return [d for d in DIGITS if d not in used]


def is_full(cells: Cells) -> bool:
    return all(v is not None for v in cells)


def triple_product(cells: Cells, triple: Iterable[int]) -> Optional[int]:
    """Произведение тройки или None, если тройка ещё не заполнена."""
    product = 1
    for index in triple:
        value = cells[index]
        if value is None:
            return None
        product *= value
    return product


def partial_product(cells: Cells, triple: Iterable[int]) -> tuple[int, int]:
    """Произведение уже стоящих чисел тройки и количество пустых клеток."""
    product = 1
    empties = 0
    for index in triple:
        value = cells[index]
        if value is None:
            empties += 1
        else:
            product *= value
    return product, empties


def determinant(cells: Cells) -> int:
    """Определитель полностью заполненной матрицы (правило Саррюса).

    Формула развёрнута вручную: эта функция вызывается миллионы раз из
    перебора, и цикл по тройкам обходится заметно дороже.
    Матрица должна быть заполнена целиком.
    """
    return (
        cells[0] * cells[4] * cells[8]
        + cells[1] * cells[5] * cells[6]
        + cells[2] * cells[3] * cells[7]
        - cells[2] * cells[4] * cells[6]
        - cells[0] * cells[5] * cells[7]
        - cells[1] * cells[3] * cells[8]
    )


def group_sums(cells: Cells) -> tuple[int, int]:
    """(A, B) — суммы положительных и отрицательных произведений."""
    return (
        sum(triple_product(cells, t) or 0 for t in POSITIVE_TRIPLES),
        sum(triple_product(cells, t) or 0 for t in NEGATIVE_TRIPLES),
    )


def sign_of(value: int) -> Optional[str]:
    """Знак определителя: PLUS, MINUS или None при нуле (ничья)."""
    if value > 0:
        return PLUS
    if value < 0:
        return MINUS
    return None


def opposite(sign: str) -> str:
    return MINUS if sign == PLUS else PLUS


def deviation(product: float) -> float:
    """Логарифмическое отклонение произведения от MAGIC (~72).

    Логарифм, а не разность: тройка 18 и тройка 288 одинаково «далеки» от 72
    в мультипликативном смысле, а именно мультипликативная шкала и управляет
    суммой A (или B) при фиксированном произведении 9!.
    """
    if product <= 0:
        return 0.0
    return abs(math.log(product / MAGIC))
