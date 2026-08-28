"""Проверки движков / Engine tests."""

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from opredelitel.core import rules
from opredelitel.core.engine import LEVELS, create_engine
from opredelitel.core.engine.evaluation import evaluate, projected_sums
from opredelitel.core.engine.master import OPENING_BOOK, MasterEngine


def play_out(first_engine, second_engine, first_sign="+"):
    """Сыграть партию до конца и вернуть определитель."""
    cells = [None] * 9
    turn = first_sign
    engines = {first_sign: first_engine, rules.opposite(first_sign): second_engine}
    while rules.available_digits(cells):
        index, digit = engines[turn].choose(cells, turn)
        assert cells[index] is None and digit in rules.available_digits(cells)
        cells[index] = digit
        turn = rules.opposite(turn)
    return rules.determinant(cells)


class EngineTests(unittest.TestCase):
    def test_every_level_plays_a_legal_game(self):
        rng = random.Random(1)
        for level in LEVELS:
            det = play_out(create_engine(level, rng), create_engine("novice", rng))
            self.assertIsInstance(det, int)

    def test_master_beats_novice_from_either_side(self):
        rng = random.Random(2)
        self.assertGreater(
            play_out(create_engine("master", rng), create_engine("novice", rng), "+"), 0
        )
        self.assertLess(
            play_out(create_engine("novice", rng), create_engine("master", rng), "+"), 0
        )

    def test_master_closes_a_position_with_one_cell_left(self):
        board = [5, 7, 2, 1, 8, 3, 4, 6, None]
        engine = MasterEngine(random.Random(0))
        self.assertEqual(engine.choose(board, "+"), (8, 9))
        self.assertTrue(engine.last_exact)

    def test_opening_book_matches_the_exact_search(self):
        engine = MasterEngine(random.Random(0))
        _, digit = engine.choose([None] * 9, "+")
        self.assertEqual(digit, 5)
        self.assertEqual(OPENING_BOOK[5], max(OPENING_BOOK.values()))
        self.assertEqual(engine.last_value, 40.0)


class EvaluationTests(unittest.TestCase):
    def test_forecast_equals_the_real_determinant_when_full(self):
        board = [5, 7, 2, 1, 8, 3, 4, 6, 9]
        a, b = projected_sums(board)
        self.assertAlmostEqual(a - b, rules.determinant(board), places=6)
        self.assertAlmostEqual(evaluate(board), rules.determinant(board), places=6)

    def test_spread_triples_beat_balanced_ones(self):
        spread = 7 * 8 * 9 + 4 * 5 * 6 + 1 * 2 * 3
        balanced = 3 * 6 * 4 + 2 * 9 * 5 + 1 * 8 * 7  # каждая тройка около 72
        self.assertGreater(spread, balanced)
        self.assertGreater(rules.deviation(504), rules.deviation(72))


if __name__ == "__main__":
    unittest.main()
