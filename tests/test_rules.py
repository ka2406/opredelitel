"""Проверки правил / Rules tests.

Запуск:  python -m unittest discover -s tests
"""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from opredelitel.core import rules
from opredelitel.core.game import new_game


class DeterminantTests(unittest.TestCase):
    def test_examples_from_the_rulebook(self):
        # обе матрицы взяты из разбора автора игры
        self.assertEqual(rules.determinant([2, 6, 3, 7, 5, 9, 4, 1, 8]), -97)
        self.assertEqual(rules.determinant([5, 7, 2, 1, 8, 3, 4, 6, 9]), 239)

    def test_zero_determinant_is_a_draw(self):
        self.assertEqual(rules.determinant([1, 2, 3, 4, 5, 6, 7, 8, 9]), 0)
        self.assertIsNone(rules.sign_of(0))

    def test_each_group_covers_every_cell_once(self):
        for group in (rules.POSITIVE_TRIPLES, rules.NEGATIVE_TRIPLES):
            covered = sorted(index for triple in group for index in triple)
            self.assertEqual(covered, list(range(rules.CELLS)))

    def test_magic_number_is_the_cube_root_of_nine_factorial(self):
        self.assertAlmostEqual(rules.MAGIC**3, math.factorial(9), places=6)
        self.assertAlmostEqual(rules.MAGIC, 71.3, places=1)

    def test_group_product_is_always_nine_factorial(self):
        board = [5, 7, 2, 1, 8, 3, 4, 6, 9]
        for group in (rules.POSITIVE_TRIPLES, rules.NEGATIVE_TRIPLES):
            product = 1
            for triple in group:
                product *= rules.triple_product(board, triple)
            self.assertEqual(product, math.factorial(9))


class GameFlowTests(unittest.TestCase):
    def test_signs_are_opposite_and_turns_alternate(self):
        game = new_game("+", True, None)
        self.assertEqual({player.sign for player in game.players}, {"+", "-"})
        game.play(0, 5)
        self.assertEqual(game.current, 1)
        self.assertEqual(game.cells[0], 5)

    def test_digits_and_cells_cannot_be_reused(self):
        game = new_game("+", True, None)
        game.play(0, 5)
        with self.assertRaises(ValueError):
            game.play(1, 5)
        with self.assertRaises(ValueError):
            game.play(0, 3)

    def test_undo_restores_the_previous_position(self):
        game = new_game("-", True, None)
        game.play(4, 9)
        game.undo()
        self.assertEqual(game.cells, [None] * 9)
        self.assertEqual(game.current, 0)
        self.assertIsNone(game.result())

    def test_winner_is_the_player_whose_sign_matches(self):
        game = new_game("+", True, None)
        for index, digit in enumerate([5, 7, 2, 1, 8, 3, 4, 6, 9]):
            game.play(index, digit)
        result = game.result()
        self.assertEqual(result.determinant, 239)
        self.assertEqual(game.players[result.winner].sign, "+")


if __name__ == "__main__":
    unittest.main()
