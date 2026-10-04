from pathlib import Path
import unittest

from src.heuristics import manhattan
from src.problem import WeightedGrid
from src.search import astar, bfs, dfs, greedy, uniform_cost


class WeightedGridTests(unittest.TestCase):
    def setUp(self):
        self.problem = WeightedGrid.from_file("data/mapa_teste.txt")

    def test_dimensions(self):
        self.assertEqual((self.problem.height, self.problem.width), (8, 16))

    def test_start_and_goal(self):
        self.assertEqual(self.problem.start, (0, 0))
        self.assertEqual(self.problem.goal, (0, 15))

    def test_terrain_costs(self):
        self.assertEqual(self.problem.step_cost((0, 3)), 6)  # M
        self.assertEqual(self.problem.step_cost((6, 9)), 3)  # R
        self.assertEqual(self.problem.step_cost((0, 1)), 1)  # .

    def test_successor_order(self):
        successors = list(self.problem.successors((0, 2)))
        self.assertEqual([a for a, _, _ in successors], ["L", "S", "O"])

    # testes para validação do formato do mapa de entrada

    def test_missing_goal(self):
        # verifica se acusa erro quando o mapa não tem o objetivo G
        raw = "S...\n....\n...."
        with self.assertRaises(ValueError) as ctx:
            WeightedGrid.from_text(raw)
        self.assertIn("G", str(ctx.exception))

    def test_missing_start(self):
        # verifica se acusa erro quando o mapa não tem o ponto de partida S
        raw = "G...\n....\n...."
        with self.assertRaises(ValueError) as ctx:
            WeightedGrid.from_text(raw)
        self.assertIn("S", str(ctx.exception))

    def test_multiple_goals(self):
        # não pode ter mais de um objetivo G no mapa
        raw = "S..G\n...G"
        with self.assertRaises(ValueError) as ctx:
            WeightedGrid.from_text(raw)
        self.assertIn("G", str(ctx.exception))

    def test_multiple_starts(self):
        # não pode ter mais de um ponto de partida S no mapa
        raw = "S..G\nS..."
        with self.assertRaises(ValueError) as ctx:
            WeightedGrid.from_text(raw)
        self.assertIn("S", str(ctx.exception))

    def test_empty_map(self):
        # mapa vazio deve disparar exceção
        with self.assertRaises(ValueError):
            WeightedGrid.from_text("")

    def test_ragged_rows(self):
        # linhas com tamanhos desiguais não formam uma grade retangular
        raw = "S..\n...G"
        with self.assertRaises(ValueError) as ctx:
            WeightedGrid.from_text(raw)
        self.assertIn("mesmo tamanho", str(ctx.exception))

    def test_invalid_characters(self):
        # símbolos fora dos permitidos devem ser rejeitados
        raw = "S..G\n.X.."
        with self.assertRaises(ValueError) as ctx:
            WeightedGrid.from_text(raw)
        self.assertIn("inválidos", str(ctx.exception).lower())

    def test_file_not_found(self):
        # arquivo inexistente deve lançar FileNotFoundError
        with self.assertRaises(FileNotFoundError):
            WeightedGrid.from_file("data/arquivo_inexistente_123.txt")

    # testes para casos onde o objetivo é inacessível (não há saída)

    def test_no_solution_walled_goal(self):
        # mapa onde o objetivo G está totalmente cercado por paredes #
        raw = (
            "S.#.\n"
            "..#.\n"
            "..#G\n"
            "..##\n"
        )
        problem = WeightedGrid.from_text(raw)

        # testa se o BFS retorna found=False e caminho vazio quando não há saída
        res_bfs = bfs(problem)
        self.assertFalse(res_bfs.found)
        self.assertEqual(res_bfs.path, [])
        self.assertEqual(res_bfs.actions, [])
        self.assertEqual(res_bfs.steps, 0)

        # testa se o DFS retorna found=False e caminho vazio quando não há saída
        res_dfs = dfs(problem)
        self.assertFalse(res_dfs.found)
        self.assertEqual(res_dfs.path, [])
        self.assertEqual(res_dfs.actions, [])
        self.assertEqual(res_dfs.steps, 0)

        # testa se o UCS retorna found=False e caminho vazio quando não há saída
        res_ucs = uniform_cost(problem)
        self.assertFalse(res_ucs.found)
        self.assertEqual(res_ucs.path, [])
        self.assertEqual(res_ucs.actions, [])
        self.assertEqual(res_ucs.steps, 0)

        # testa se a busca gulosa retorna found=False e caminho vazio quando não há saída
        res_greedy = greedy(problem, manhattan)
        self.assertFalse(res_greedy.found)
        self.assertEqual(res_greedy.path, [])
        self.assertEqual(res_greedy.actions, [])
        self.assertEqual(res_greedy.steps, 0)

        # testa se o A* retorna found=False e caminho vazio quando não há saída
        res_astar = astar(problem, manhattan)
        self.assertFalse(res_astar.found)
        self.assertEqual(res_astar.path, [])
        self.assertEqual(res_astar.actions, [])
        self.assertEqual(res_astar.steps, 0)

if __name__ == "__main__":
    unittest.main()
