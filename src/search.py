from collections.abc import Callable

from .models import SearchResult, Node
from .problem import WeightedGrid

from collections import deque

import heapq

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

    return SearchResult(
        found=False,
        algorithm="bfs",
        peak_frontier=pico_fronteira,
        peak_stored_states=len(explorados) + len(node.fronteira)
    )

def uniform_cost(problem: WeightedGrid) -> SearchResult:
    """Busca de Custo Uniforme."""
    
    counter = 0
    # a tupla da fronteira guarda: (custo_acumulado, contador, posicao_atual, caminho_atual, acoes_atuais)
    node_inicial = (0, counter, problem.start, [problem.start], [])
    
    fronteira = [node_inicial]
    heapq.heapify(fronteira) # a fronteira do UCS e uma FILA DE PRIORIDADE (Min-Heap) ordenada pelo custo acumulado g(n)
    
    custos_g = {problem.start: 0} # dicionario para rastrear o menor custo g acumulado ate cada posicao
    
    explorados = set()
    pico_fronteira = len(fronteira)

    while fronteira:
        pico_fronteira = max(pico_fronteira, len(fronteira))
        
        # pop retira o elemento com o MENOR custo acumulado g(n) da fronteira
        custo_acumulado, _, posicao_atual, caminho_atual, acoes_atuais = heapq.heappop(fronteira)
        
        if posicao_atual in explorados:
            continue
            
        explorados.add(posicao_atual)

        if problem.goal == posicao_atual: # se nosso estado atual for o mesmo que o objetivo, achamos a solução
            return SearchResult(
                found=True,
                algorithm="ucs",
                path=caminho_atual,
                actions=acoes_atuais,
                cost=float(custo_acumulado),
                peak_frontier=pico_fronteira,
                peak_stored_states=len(explorados) + len(fronteira)
            ) # retorno do objeto completo

        for acao, nxt, step_cost in problem.successors(posicao_atual):
            novo_custo = custo_acumulado + step_cost
            
            if nxt not in explorados:
                # se o no nao esta na fronteira OU achamos um caminho com menor custo g
                if nxt not in custos_g or novo_custo < custos_g[nxt]:
                    custos_g[nxt] = novo_custo
                    counter += 1
                    # a fronteira recebe o novo estado com seu custo acumulado atualizado
                    heapq.heappush(
                        fronteira, 
                        (novo_custo, counter, nxt, caminho_atual + [nxt], acoes_atuais + [acao])
                    )

    return SearchResult(
        found=False,
        algorithm="ucs",
        peak_frontier=pico_fronteira,
        peak_stored_states=len(explorados) + len(fronteira)
    )


def greedy(problem: WeightedGrid, heuristic: Heuristic) -> SearchResult:
    """Busca Gulosa pelo melhor primeiro."""
    
    # calcula a heuristica inicial do ponto de partida ate o objetivo
    h_inicial = heuristic(problem.start, problem.goal)
    
    counter = 0
    # a tupla da fronteira guarda: (heuristica, contador, posicao_atual, caminho_atual, acoes_atuais, custo_acumulado)
    node_inicial = (h_inicial, counter, problem.start, [problem.start], [], 0)
    
    fronteira = [node_inicial]
    heapq.heapify(fronteira) # a fronteira do Greedy e uma FILA DE PRIORIDADE (Min-Heap) ordenada por h(n)
    
    explorados = set()
    pico_fronteira = len(fronteira)

    while fronteira:
        pico_fronteira = max(pico_fronteira, len(fronteira))
        
        # pop retira o elemento com a MENOR heuristica h(n) da fronteira
        h_val, _, posicao_atual, caminho_atual, acoes_atuais, custo_acumulado = heapq.heappop(fronteira)
        
        if posicao_atual in explorados:
            continue
            
        explorados.add(posicao_atual)

        if problem.goal == posicao_atual: # se nosso estado atual for o mesmo que o objetivo, achamos a solução
            return SearchResult(
                found=True,
                algorithm="greedy",
                path=caminho_atual,
                actions=acoes_atuais,
                cost=float(custo_acumulado),
                peak_frontier=pico_fronteira,
                peak_stored_states=len(explorados) + len(fronteira)
            ) # retorno do objeto completo

        for acao, nxt, step_cost in problem.successors(posicao_atual):
            if nxt not in explorados:
                h_nxt = heuristic(nxt, problem.goal) # calcula a heuristica do sucessor ate o objetivo
                counter += 1
                # a fronteira recebe os sucessores ordenados pela heuristica h(n)
                heapq.heappush(
                    fronteira, 
                    (h_nxt, counter, nxt, caminho_atual + [nxt], acoes_atuais + [acao], custo_acumulado + step_cost)
                )

    return SearchResult(
        found=False,
        algorithm="greedy",
        peak_frontier=pico_fronteira,
        peak_stored_states=len(explorados) + len(fronteira)
    )

def astar(problem: WeightedGrid, heuristic: Heuristic) -> SearchResult:
    """Busca A*."""
    
    # calcula f(n) inicial = g(n) + h(n), onde g(start) = 0
    h_inicial = heuristic(problem.start, problem.goal)
    f_inicial = 0 + h_inicial
    
    counter = 0
    # a tupla da fronteira guarda: (f_valor, contador, posicao_atual, caminho_atual, acoes_atuais, custo_acumulado)
    node_inicial = (f_inicial, counter, problem.start, [problem.start], [], 0)
    
    fronteira = [node_inicial]
    heapq.heapify(fronteira) # a fronteira do A* e uma FILA DE PRIORIDADE (Min-Heap) ordenada por f(n) = g(n) + h(n)
    
    custos_g = {problem.start: 0} # dicionario para rastrear o menor custo g acumulado ate cada posicao
    
    explorados = set()
    pico_fronteira = len(fronteira)

    while fronteira:
        pico_fronteira = max(pico_fronteira, len(fronteira))
        
        # pop retira o elemento com o MENOR f(n) = g(n) + h(n) da fronteira
        f_val, _, posicao_atual, caminho_atual, acoes_atuais, custo_acumulado = heapq.heappop(fronteira)
        
        if posicao_atual in explorados:
            continue
            
        explorados.add(posicao_atual)

        if problem.goal == posicao_atual: # se nosso estado atual for o mesmo que o objetivo, achamos a solução
            return SearchResult(
                found=True,
                algorithm="astar",
                path=caminho_atual,
                actions=acoes_atuais,
                cost=float(custo_acumulado),
                peak_frontier=pico_fronteira,
                peak_stored_states=len(explorados) + len(fronteira)
            ) # retorno do objeto completo

        for acao, nxt, step_cost in problem.successors(posicao_atual):
            novo_custo_g = custo_acumulado + step_cost
            
            if nxt not in explorados:
                # se o no nao esta na fronteira OU achamos um caminho com menor custo g
                if nxt not in custos_g or novo_custo_g < custos_g[nxt]:
                    custos_g[nxt] = novo_custo_g
                    h_nxt = heuristic(nxt, problem.goal) # calcula a heuristica do sucessor ate o objetivo
                    f_nxt = novo_custo_g + h_nxt # f(n) = g(n) + h(n)
                    counter += 1
                    # a fronteira recebe os sucessores ordenados por f(n) = g(n) + h(n)
                    heapq.heappush(
                        fronteira, 
                        (f_nxt, counter, nxt, caminho_atual + [nxt], acoes_atuais + [acao], novo_custo_g)
                    )

    return SearchResult(
        found=False,
        algorithm="astar",
        peak_frontier=pico_fronteira,
        peak_stored_states=len(explorados) + len(fronteira)
    )
