from dataclasses import dataclass, field
from typing import List, Tuple
from typing import Generic, TypeVar, Collection # para poder usar a mesma classe para múltiplos algorimos, utilizarei o objeto de forma genérica e definirei qual estrutura de dados será usada na hora de intanciar. Isso ocorre pois DFS e BFS, por exemplo, usam estruturas de dados diferentes e isso impacta na classe.

Pos = Tuple[int, int]

T = TypeVar("T")

@dataclass
class SearchResult:
    found: bool
    algorithm: str
    path: List[Pos] = field(default_factory=list)
    actions: List[str] = field(default_factory=list)
    cost: float = float("inf")
    nodes_generated: int = 0
    nodes_expanded: int = 0
    peak_frontier: int = 0
    peak_stored_states: int = 0

    @property
    def steps(self) -> int:
        return len(self.actions)

class Node(Generic[T]):
    state: T
    custo_total: int
    custo_atual: int
    fronteira: Collection[T]

    def __init__(self, state: T, fronteira: Collection[T] | None = None):
        self.state = state
        self.custo_total = 0
        self.custo_atual = 0
        self.fronteira = fronteira if fronteira is not None else []