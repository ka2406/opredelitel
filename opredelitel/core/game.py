"""Состояние партии и правила ходов / Game state and turn handling."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from . import rules
from .rules import MINUS, PLUS


@dataclass(frozen=True)
class Move:
    """Один ход: игрок player поставил число digit в клетку index."""

    player: int
    index: int
    digit: int


@dataclass
class Player:
    """Участник партии. engine is None -> ходит человек."""

    title: str
    sign: str
    engine: object | None = None

    @property
    def is_ai(self) -> bool:
        return self.engine is not None


@dataclass
class Result:
    determinant: int
    sign: Optional[str]
    winner: Optional[int]  # индекс игрока или None при ничьей


@dataclass
class Game:
    players: tuple[Player, Player]
    current: int = 0
    cells: list[Optional[int]] = field(
        default_factory=lambda: [None] * rules.CELLS
    )
    history: list[Move] = field(default_factory=list)

    # ---------------------------------------------------------------- helpers
    @property
    def player(self) -> Player:
        return self.players[self.current]

    @property
    def finished(self) -> bool:
        return rules.is_full(self.cells)

    def available_digits(self) -> list[int]:
        return rules.available_digits(self.cells)

    def empty_cells(self) -> list[int]:
        return rules.empty_cells(self.cells)

    def player_with_sign(self, sign: str) -> int:
        return 0 if self.players[0].sign == sign else 1

    # ------------------------------------------------------------------ moves
    def is_legal(self, index: int, digit: int) -> bool:
        return (
            0 <= index < rules.CELLS
            and self.cells[index] is None
            and digit in self.available_digits()
        )

    def play(self, index: int, digit: int) -> Move:
        if self.finished:
            raise RuntimeError("game is already finished")
        if not self.is_legal(index, digit):
            raise ValueError(f"illegal move: {digit} -> {index}")
        move = Move(self.current, index, digit)
        self.cells[index] = digit
        self.history.append(move)
        self.current ^= 1
        return move

    def undo(self) -> Optional[Move]:
        if not self.history:
            return None
        move = self.history.pop()
        self.cells[move.index] = None
        self.current = move.player
        return move

    def undo_to_human(self) -> int:
        """Откатить ходы, пока право хода не вернётся живому игроку."""
        undone = 0
        while self.history:
            self.undo()
            undone += 1
            if not self.player.is_ai:
                break
        return undone

    # ----------------------------------------------------------------- result
    def result(self) -> Optional[Result]:
        if not self.finished:
            return None
        det = rules.determinant(self.cells)
        sign = rules.sign_of(det)
        winner = None if sign is None else self.player_with_sign(sign)
        return Result(det, sign, winner)


def new_game(
    human_sign: str,
    human_moves_first: bool,
    engine: object | None,
    human_title: str = "Player",
    ai_title: str = "Computer",
) -> Game:
    """Собрать партию: человек против движка (или против человека, engine=None)."""
    human = Player(human_title, human_sign)
    other_sign = MINUS if human_sign == PLUS else PLUS
    other = Player(ai_title, other_sign, engine)
    players = (human, other) if human_moves_first else (other, human)
    return Game(players=players, current=0)
