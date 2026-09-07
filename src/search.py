from collections.abc import Callable

from .models import SearchResult, Node
from .problem import WeightedGrid

from collections import deque


Heuristic = Callable[[tuple[int, int], tuple[int, int]], float]


def dfs(problem: WeightedGrid) -> SearchResult:
    
    node_inicial = (problem.start, [problem.start], [], 0)
    node: Node = Node(problem.start, fronteira=[node_inicial]) # instancia o nó inicial em S. A estrutura de dados foi definida como uma fila .
    
    explorados = set()
    pico_fronteira = len(node.fronteira)

    while True:
        if not node.fronteira: # se a fronteira estiver vazia
            break
            
        pico_fronteira = max(pico_fronteira, len(node.fronteira))
        posicao_atual, caminho_atual, acoes_atuais, custo_acumulado = node.fronteira.pop()
        
        if posicao_atual in explorados:
            continue
            
        explorados.add(posicao_atual)
        
        node.state = posicao_atual
        node.custo_atual = problem.step_cost(posicao_atual) # atualização do custo
        node.custo_total = custo_acumulado

        if problem.goal == node.state: # se nosso estado atual for o mesmo que o objetivo, achamos a solução
            return SearchResult(
                found=True,
                algorithm="dfs",
                path=caminho_atual,
                actions=acoes_atuais,
                cost=float(node.custo_total),
                peak_frontier=pico_fronteira,
                peak_stored_states=len(explorados) + len(node.fronteira)
            ) # retorno do objeto completo

        novos_sucessores = []
        for acao, nxt, step_cost in problem.successors(posicao_atual):
            if nxt not in explorados:
                novos_sucessores.append((nxt, caminho_atual + [nxt], acoes_atuais + [acao], custo_acumulado + step_cost))
        
        # inverte a ordem [N, L, S, O] -> [O, S, L, N], o Norte (N) fica no final da pilha e é removido PRIMEIRO pelo .pop()
        
        node.fronteira.extend(reversed(novos_sucessores)) # a fronteira recebe as posições em volta respeitando a prioridade na pilha

    
    return SearchResult(
        found=False,
        algorithm="dfs",
        peak_frontier=pico_fronteira,
        peak_stored_states=len(explorados) + len(node.fronteira)
    )


def bfs(problem: WeightedGrid) -> SearchResult:
    node_inicial = (problem.start, [problem.start], [], 0)
    
  
    fronteira = deque([node_inicial])   # a fronteira do BFS é uma FILA (FIFO) usando deque
    node: Node = Node(problem.start, fronteira=fronteira) # instancia o nó inicial em S. A estrutura de dados foi definida como uma fila.
    
    explorados = set()
    pico_fronteira = len(node.fronteira)

    while True:
        if not node.fronteira: # se a fronteira estiver vazia
            break
            
        pico_fronteira = max(pico_fronteira, len(node.fronteira))
        
        
        posicao_atual, caminho_atual, acoes_atuais, custo_acumulado = node.fronteira.popleft() # popleft() remove o elemento MAIS ANTIGO da fila
        
        if posicao_atual in explorados:
            continue
            
        explorados.add(posicao_atual)
        
        node.state = posicao_atual
        node.custo_atual = problem.step_cost(posicao_atual) # atualização do custo
        node.custo_total = custo_acumulado

        if problem.goal == node.state: # se nosso estado atual for o mesmo que o objetivo, achamos a solução
            return SearchResult(
                found=True,
                algorithm="bfs",
                path=caminho_atual,
                actions=acoes_atuais,
                cost=float(node.custo_total),
                peak_frontier=pico_fronteira,
                peak_stored_states=len(explorados) + len(node.fronteira)
            ) # retorno do objeto completo

        novos_sucessores = []
        for acao, nxt, step_cost in problem.successors(posicao_atual):
            if nxt not in explorados:
                novos_sucessores.append((nxt, caminho_atual + [nxt], acoes_atuais + [acao], custo_acumulado + step_cost))
        
   
        # como o .popleft() pega do início, a ordem natural N -> L -> S -> O é respeitada!
        node.fronteira.extend(novos_sucessores) # a fronteira recebe as posições em volta na ordem N -> L -> S -> O

    print(node.state)
    
    return SearchResult(
        found=False,
        algorithm="bfs",
        peak_frontier=pico_fronteira,
        peak_stored_states=len(explorados) + len(node.fronteira)
    )

def uniform_cost(problem: WeightedGrid) -> SearchResult:
    """Busca de Custo Uniforme. Implemente conforme a especificação do trabalho."""
    raise NotImplementedError("Implemente UCS.")


def greedy(problem: WeightedGrid, heuristic: Heuristic) -> SearchResult:
    """Busca Gulosa pelo melhor primeiro."""
    raise NotImplementedError("Implemente Busca Gulosa.")


def astar(problem: WeightedGrid, heuristic: Heuristic) -> SearchResult:
    """Busca A*."""
    raise NotImplementedError("Implemente A*.")
