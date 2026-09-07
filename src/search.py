from collections.abc import Callable

from .models import SearchResult, Node
from .problem import WeightedGrid



Heuristic = Callable[[tuple[int, int], tuple[int, int]], float]


def bfs(problem: WeightedGrid) -> SearchResult:
    """Busca em Largura. Implemente conforme a especificação do trabalho."""
    raise NotImplementedError("Implemente BFS.")


def dfs(problem: WeightedGrid) -> SearchResult:
    node: Node = Node(problem.start, fronteira=[]) # instancia o nó inicial em S. Assim, nosso node.state == problem.starte, ou seja, o estado onde o nó está e onde está S. A estrutura de dados foi definida como uma pilha.
    if problem.goal == node.state: # se nosso estado atual for o mesmo que o objetivo, achamos a solução
        return node #retorno do objeto completo
    

    print(node.state)


def uniform_cost(problem: WeightedGrid) -> SearchResult:
    """Busca de Custo Uniforme. Implemente conforme a especificação do trabalho."""
    raise NotImplementedError("Implemente UCS.")


def greedy(problem: WeightedGrid, heuristic: Heuristic) -> SearchResult:
    """Busca Gulosa pelo melhor primeiro."""
    raise NotImplementedError("Implemente Busca Gulosa.")


def astar(problem: WeightedGrid, heuristic: Heuristic) -> SearchResult:
    """Busca A*."""
    raise NotImplementedError("Implemente A*.")
