from random import Random
import unittest

from src.eight_queens import conflicts, initial_board, moves, N
from src.hill_climbing import hill_climbing, random_restart


class EightQueensTests(unittest.TestCase):
    def test_conflicts_solution(self):
        # Uma solução clássica conhecida para as 8 rainhas
        solution = [0, 4, 7, 5, 2, 6, 1, 3]
        self.assertEqual(conflicts(solution), 0)

    def test_conflicts_all_same_row(self):
        # 8 rainhas na mesma linha devem ter C(8, 2) = 28 conflitos
        board = [0] * 8
        self.assertEqual(conflicts(board), 28)

    def test_moves_count(self):
        # Cada rainha pode ir para 7 outras posições na sua coluna: 8 * 7 = 56 vizinhos
        board = [0, 1, 2, 3, 4, 5, 6, 7]
        all_moves = list(moves(board))
        self.assertEqual(len(all_moves), 56)

    def test_hill_climbing(self):
        rng = Random(42)
        board = initial_board(rng)
        result = hill_climbing(board)
        self.assertEqual(result.initial, board)
        self.assertGreaterEqual(result.evaluated_states, 1)
        self.assertLessEqual(result.final_conflicts, result.initial_conflicts)

    def test_random_restart_finds_solution(self):
        rng = Random(42)
        result = random_restart(rng, max_restarts=50)
        self.assertTrue(result.success)
        self.assertEqual(result.final_conflicts, 0)
        self.assertGreaterEqual(result.restarts, 0)
        self.assertGreaterEqual(result.iterations, 0)
        self.assertGreaterEqual(result.evaluated_states, 1)

    def test_random_restart_zero_max_restarts(self):
        # Com max_restarts=0, deve realizar apenas a primeira tentativa
        rng = Random(42)  # sabemos que na seed 42 a 1ª tentativa para em conflito 1
        result = random_restart(rng, max_restarts=0)
        self.assertFalse(result.success)
        self.assertEqual(result.restarts, 0)
        self.assertEqual(result.final_conflicts, 1)


if __name__ == "__main__":
    unittest.main()
