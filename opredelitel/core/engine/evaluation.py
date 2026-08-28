"""Оценка позиции / Position evaluation.

Всё построено на наблюдении автора игры:

* внутри группы (три «плюсовые» или три «минусовые» тройки) произведение
  трёх произведений всегда равно 9! = 362880;
* значит сумма группы минимальна (215.4), когда каждая тройка равна
  MAGIC = 9!^(1/3) ~= 72, и растёт тем быстрее, чем сильнее тройки разбросаны.

Отсюда план игры за знак S: разогнать свои тройки как можно дальше от 72
(в любую сторону) и придавить чужие как можно ближе к 72.

Оценка всегда считается «глазами плюса»: чем больше, тем лучше для «+».
"""

from __future__ import annotations

import math
from typing import Optional, Sequence

from .. import rules
from ..rules import MAGIC, NEGATIVE_TRIPLES, PLUS, POSITIVE_TRIPLES

Cells = Sequence[Optional[int]]

# Во сколько «единиц определителя» оценивается единица логарифмического
# разброса троек. Подобрано турнирами движков друг против друга.
SHAPE_WEIGHT = 260.0


def geometric_mean(digits: Sequence[int]) -> float:
    """Среднее геометрическое оставшихся цифр — прогноз на пустую клетку."""
    if not digits:
        return 1.0
    return math.exp(sum(math.log(d) for d in digits) / len(digits))


def projected_products(cells: Cells, available: Optional[Sequence[int]] = None) -> list[float]:
    """Шесть прогнозных произведений: сначала три «+», потом три «-».

    Пустые клетки заменяются средним геометрическим неразыгранных цифр,
    поэтому у заполненной матрицы прогноз совпадает с настоящими числами.
    """
    if available is None:
        available = rules.available_digits(cells)
    filler = geometric_mean(available)
    projected = []
    for triple in rules.ALL_TRIPLES:
        product, empties = rules.partial_product(cells, triple)
        projected.append(product * filler**empties)
    return projected


def projected_sums(cells: Cells, available: Optional[Sequence[int]] = None) -> tuple[float, float]:
    """Прогноз (A, B) — сумм положительной и отрицательной групп."""
    products = projected_products(cells, available)
    return sum(products[:3]), sum(products[3:])


def shape_score(cells: Cells, available: Optional[Sequence[int]] = None) -> float:
    """Разброс троек глазами «плюса».

    Положительное значение = плюсовые тройки разогнаны сильнее минусовых.
    """
    products = projected_products(cells, available)
    plus_spread = sum(rules.deviation(p) for p in products[:3])
    minus_spread = sum(rules.deviation(p) for p in products[3:])
    return plus_spread - minus_spread


def evaluate(cells: Cells, available: Optional[Sequence[int]] = None) -> float:
    """Оценка позиции глазами «плюса».

    Пока клеток много, надёжнее ориентироваться на форму позиции (разброс),
    ближе к концу — на сам прогноз определителя. Поэтому веса плавают.
    """
    if available is None:
        available = rules.available_digits(cells)
    if not available:
        return float(rules.determinant(cells))
    a, b = projected_sums(cells, available)
    weight = len(available) / rules.CELLS  # 1.0 на пустой доске -> 0.0 в конце
    return (1.0 - weight) * (a - b) + weight * SHAPE_WEIGHT * shape_score(cells, available)


def evaluate_for(sign: str, cells: Cells, available: Optional[Sequence[int]] = None) -> float:
    """Та же оценка, но «чем больше, тем лучше» для указанного знака."""
    score = evaluate(cells, available)
    return score if sign == PLUS else -score


def triple_report(cells: Cells) -> list[dict]:
    """Данные для панели анализа: по одной строке на каждую из шести троек."""
    available = rules.available_digits(cells)
    projected = projected_products(cells, available)
    report = []
    for position, triple in enumerate(rules.ALL_TRIPLES):
        product, empties = rules.partial_product(cells, triple)
        report.append(
            {
                "triple": triple,
                "sign": PLUS if triple in POSITIVE_TRIPLES else rules.MINUS,
                "cells": [rules.cell_name(i) for i in triple],
                "values": [cells[i] for i in triple],
                "filled_product": product,
                "empties": empties,
                "projected": projected[position],
                "deviation": rules.deviation(projected[position]),
                "complete": empties == 0,
            }
        )
    return report


assert len(POSITIVE_TRIPLES) == len(NEGATIVE_TRIPLES) == 3
