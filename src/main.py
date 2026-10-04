import argparse
import json
from random import Random

from .eight_queens import initial_board, render
from .heuristics import euclidean, manhattan
from .hill_climbing import hill_climbing, random_restart
from .problem import WeightedGrid
from .search import astar, bfs, dfs, greedy, uniform_cost


def _search_command(args: argparse.Namespace) -> None:
    # carrega o mapa e trata erros caso o arquivo não exista ou o formato esteja inválido
    try:
        problem = WeightedGrid.from_file(args.map)
    except FileNotFoundError as e:
        print(f"Erro: {e}")
        return
    except ValueError as e:
        print(f"Erro no formato do mapa: {e}")
        return
    except Exception as e:
        print(f"Erro ao processar o mapa: {e}")
        return

    heuristics = {"manhattan": manhattan, "euclidean": euclidean}
    # executa o algoritmo de busca solicitado via linha de comando
    if args.algorithm == "bfs":
        result = bfs(problem)
    elif args.algorithm == "dfs":
        result = dfs(problem)
    elif args.algorithm == "ucs":
        result = uniform_cost(problem)
    elif args.algorithm == "greedy":
        result = greedy(problem, heuristics[args.heuristic])
    else:
        result = astar(problem, heuristics[args.heuristic])

    if result is None:
        print("\nNenhum caminho encontrado.\n")
        return

    # imprime as métricas no formato json
    print(json.dumps(result.__dict__ | {"steps": result.steps}, ensure_ascii=False, indent=2))
    
    # se achou solução, desenha o caminho percorrido, senão avisa que não há caminho
    if result.found:
        print("\nCaminho:\n")
        print(problem.render_path(result.path))
    else:
        print("\nNenhum caminho encontrado.\n")


def _queens_command(args: argparse.Namespace) -> None:
    try:
        rng = Random(args.seed)
        if args.algorithm == "hill":
            board = initial_board(rng)
            result = hill_climbing(board)
        else:
            result = random_restart(rng, max_restarts=args.max_restarts)
        print(json.dumps(result.__dict__, ensure_ascii=False, indent=2))
        print("\nEstado final:\n")
        print(render(result.final))
    except Exception as e:
        print(f"Erro na execução da busca local: {e}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Trabalho 01 - Inteligência Artificial")
    sub = parser.add_subparsers(dest="part", required=True)

    search_p = sub.add_parser("busca")
    search_p.add_argument("--map", required=True)
    search_p.add_argument(
        "--algorithm", choices=["bfs", "dfs", "ucs", "greedy", "astar"], required=True
    )
    search_p.add_argument(
        "--heuristic", choices=["manhattan", "euclidean"], default="manhattan"
    )
    search_p.set_defaults(func=_search_command)

    queens_p = sub.add_parser("rainhas")
    queens_p.add_argument("--algorithm", choices=["hill", "restart"], required=True)
    queens_p.add_argument("--seed", type=int, default=42)
    queens_p.add_argument("--max-restarts", type=int, default=50)
    queens_p.set_defaults(func=_queens_command)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
