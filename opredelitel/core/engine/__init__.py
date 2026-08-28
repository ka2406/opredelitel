"""Движки разной силы / Engines.

Уровни сложности перечислены от слабого к сильному; ключи используются
и в настройках, и в переводах интерфейса.
"""

from __future__ import annotations

import random
from typing import Optional

from .base import Engine, Move, legal_moves
from .heuristic import AmateurEngine, NoviceEngine, StrategistEngine
from .master import MasterEngine

LEVELS: tuple[str, ...] = ("novice", "amateur", "strategist", "master")

_FACTORIES = {
    "novice": lambda rng: NoviceEngine(rng),
    "amateur": lambda rng: AmateurEngine(rng),
    "strategist": lambda rng: StrategistEngine(rng),
    "master": lambda rng: MasterEngine(rng, depth=4, exact_empties=8),
}


def create_engine(level: str, rng: Optional[random.Random] = None) -> Engine:
    """Собрать движок по ключу уровня сложности."""
    if level not in _FACTORIES:
        raise KeyError(f"unknown level: {level}")
    return _FACTORIES[level](rng or random.Random())


def analyst(rng: Optional[random.Random] = None) -> MasterEngine:
    """Движок для подсказок игроку — всегда самый сильный."""
    return MasterEngine(rng or random.Random(), depth=4, exact_empties=8)


__all__ = [
    "Engine",
    "Move",
    "legal_moves",
    "LEVELS",
    "create_engine",
    "analyst",
    "NoviceEngine",
    "AmateurEngine",
    "StrategistEngine",
    "MasterEngine",
]
