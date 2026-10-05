from collections.abc import Callable

from .models import SearchResult, Node
from .problem import WeightedGrid

from collections import deque

import heapq

Heuristic = Callable[[tuple[int, int], tuple[int, int]], float]


def dfs(problem: WeightedGrid) -> SearchResult:
    node_inicial = (problem.start, [problem.start], [], 0)
    fronteira = [node_inicial] # a fronteira do DFS é uma PILHA (LIFO)
    
    explorados = set()
    nos_gerados = 1 # conta o estado inicial inserido na fronteira
    nos_expandidos = 0
    pico_fronteira = 1
    pico_armazenados = 1

    while fronteira:
        # atualiza os picos de estados distintos na fronteira e na memória (|fronteira ∪ explorados|)
        posicoes_fronteira = {item[0] for item in fronteira}
        pico_fronteira = max(pico_fronteira, len(posicoes_fronteira))
        pico_armazenados = max(pico_armazenados, len(explorados | posicoes_fronteira))

        posicao_atual, caminho_atual, acoes_atuais, custo_acumulado = fronteira.pop()
        
        if posicao_atual in explorados:
            continue

        if problem.goal == posicao_atual: # se nosso estado atual for o objetivo, achamos a solução
            return SearchResult(
                found=True,
                algorithm="dfs",
                path=caminho_atual,
                actions=acoes_atuais,
                cost=float(custo_acumulado),
                nodes_generated=nos_gerados,
                nodes_expanded=nos_expandidos,
                peak_frontier=pico_fronteira,
                peak_stored_states=pico_armazenados
            )

        explorados.add(posicao_atual)
        nos_expandidos += 1 # o nó é expandido ao chamar successors()

        novos_sucessores = []
        for acao, nxt, step_cost in problem.successors(posicao_atual):
            if nxt not in explorados:
                nos_gerados += 1
                novos_sucessores.append((nxt, caminho_atual + [nxt], acoes_atuais + [acao], custo_acumulado + step_cost))
        
        # inverte a ordem [N, L, S, O] -> [O, S, L, N] para que o Norte (N) fique no topo da pilha e saia primeiro
        fronteira.extend(reversed(novos_sucessores))
        
        posicoes_fronteira = {item[0] for item in fronteira}
        pico_fronteira = max(pico_fronteira, len(posicoes_fronteira))
        pico_armazenados = max(pico_armazenados, len(explorados | posicoes_fronteira))

    return SearchResult(
        found=False,
        algorithm="dfs",
        nodes_generated=nos_gerados,
        nodes_expanded=nos_expandidos,
        peak_frontier=pico_fronteira,
        peak_stored_states=pico_armazenados
    )


def bfs(problem: WeightedGrid) -> SearchResult:
    node_inicial = (problem.start, [problem.start], [], 0)
    fronteira = deque([node_inicial]) # a fronteira do BFS é uma FILA (FIFO) usando deque
    
    descobertos = {problem.start} # estados descobertos marcados na inserção (fronteira + explorados)
    nos_gerados = 1 # conta o estado inicial inserido na fronteira
    nos_expandidos = 0
    pico_fronteira = 1
    pico_armazenados = 1

    while fronteira:
        pico_fronteira = max(pico_fronteira, len(fronteira))
        pico_armazenados = max(pico_armazenados, len(descobertos))

        posicao_atual, caminho_atual, acoes_atuais, custo_acumulado = fronteira.popleft()

        if problem.goal == posicao_atual: # se nosso estado atual for o objetivo, achamos a solução
            return SearchResult(
                found=True,
                algorithm="bfs",
                path=caminho_atual,
                actions=acoes_atuais,
                cost=float(custo_acumulado),
                nodes_generated=nos_gerados,
                nodes_expanded=nos_expandidos,
                peak_frontier=pico_fronteira,
                peak_stored_states=pico_armazenados
            )

        nos_expandidos += 1 # o nó é expandido ao chamar successors()

        for acao, nxt, step_cost in problem.successors(posicao_atual):
            if nxt not in descobertos:
                descobertos.add(nxt) # marca como descoberto logo na inserção para evitar nós duplicados na fila
                nos_gerados += 1
                fronteira.append((nxt, caminho_atual + [nxt], acoes_atuais + [acao], custo_acumulado + step_cost))
        
        pico_fronteira = max(pico_fronteira, len(fronteira))
        pico_armazenados = max(pico_armazenados, len(descobertos))

    return SearchResult(
        found=False,
        algorithm="bfs",
        nodes_generated=nos_gerados,
        nodes_expanded=nos_expandidos,
        peak_frontier=pico_fronteira,
        peak_stored_states=pico_armazenados
    )


def uniform_cost(problem: WeightedGrid) -> SearchResult:
    """Busca de Custo Uniforme."""
    counter = 0
    # a tupla da fronteira guarda: (custo_acumulado, contador, posicao_atual, caminho_atual, acoes_atuais)
    node_inicial = (0, counter, problem.start, [problem.start], [])
    
    fronteira = [node_inicial]
    heapq.heapify(fronteira) # a fronteira do UCS é uma FILA DE PRIORIDADE (Min-Heap) ordenada por g(n)
    
    custos_g = {problem.start: 0} # dicionário para rastrear o menor custo g acumulado até cada posição
    explorados = set()
    
    nos_gerados = 1 # conta o estado inicial inserido na fronteira
    nos_expandidos = 0
    pico_fronteira = 1
    pico_armazenados = 1

    while fronteira:
        posicoes_fronteira = {item[2] for item in fronteira}
        pico_fronteira = max(pico_fronteira, len(posicoes_fronteira))
        pico_armazenados = max(pico_armazenados, len(explorados | posicoes_fronteira))
        
        custo_acumulado, _, posicao_atual, caminho_atual, acoes_atuais = heapq.heappop(fronteira)
        
        if posicao_atual in explorados:
            continue
            
        if problem.goal == posicao_atual: # se nosso estado atual for o objetivo, achamos a solução
            return SearchResult(
                found=True,
                algorithm="ucs",
                path=caminho_atual,
                actions=acoes_atuais,
                cost=float(custo_acumulado),
                nodes_generated=nos_gerados,
                nodes_expanded=nos_expandidos,
                peak_frontier=pico_fronteira,
                peak_stored_states=pico_armazenados
            )

        explorados.add(posicao_atual)
        nos_expandidos += 1 # o nó é expandido ao chamar successors()

        for acao, nxt, step_cost in problem.successors(posicao_atual):
            novo_custo = custo_acumulado + step_cost
            if nxt not in explorados:
                # se o nó não está na fronteira OU achamos um caminho com menor custo g
                if nxt not in custos_g or novo_custo < custos_g[nxt]:
                    custos_g[nxt] = novo_custo
                    counter += 1
                    nos_gerados += 1
                    # a fronteira recebe o novo estado com seu custo acumulado atualizado
                    heapq.heappush(
                        fronteira, 
                        (novo_custo, counter, nxt, caminho_atual + [nxt], acoes_atuais + [acao])
                    )

        posicoes_fronteira = {item[2] for item in fronteira}
        pico_fronteira = max(pico_fronteira, len(posicoes_fronteira))
        pico_armazenados = max(pico_armazenados, len(explorados | posicoes_fronteira))

    return SearchResult(
        found=False,
        algorithm="ucs",
        nodes_generated=nos_gerados,
        nodes_expanded=nos_expandidos,
        peak_frontier=pico_fronteira,
        peak_stored_states=pico_armazenados
    )


def greedy(problem: WeightedGrid, heuristic: Heuristic) -> SearchResult:
    """Busca Gulosa pelo melhor primeiro."""
    h_inicial = heuristic(problem.start, problem.goal)
    counter = 0
    # a tupla da fronteira guarda: (heuristica, contador, posicao_atual, caminho_atual, acoes_atuais, custo_acumulado)
    node_inicial = (h_inicial, counter, problem.start, [problem.start], [], 0)
    
    fronteira = [node_inicial]
    heapq.heapify(fronteira) # a fronteira do Greedy é uma FILA DE PRIORIDADE (Min-Heap) ordenada por h(n)
    
    explorados = set()
    nos_gerados = 1 # conta o estado inicial inserido na fronteira
    nos_expandidos = 0
    pico_fronteira = 1
    pico_armazenados = 1

    while fronteira:
        posicoes_fronteira = {item[2] for item in fronteira}
        pico_fronteira = max(pico_fronteira, len(posicoes_fronteira))
        pico_armazenados = max(pico_armazenados, len(explorados | posicoes_fronteira))
        
        h_val, _, posicao_atual, caminho_atual, acoes_atuais, custo_acumulado = heapq.heappop(fronteira)
        
        if posicao_atual in explorados:
            continue
            
        if problem.goal == posicao_atual: # se nosso estado atual for o objetivo, achamos a solução
            return SearchResult(
                found=True,
                algorithm="greedy",
                path=caminho_atual,
                actions=acoes_atuais,
                cost=float(custo_acumulado),
                nodes_generated=nos_gerados,
                nodes_expanded=nos_expandidos,
                peak_frontier=pico_fronteira,
                peak_stored_states=pico_armazenados
            )

        explorados.add(posicao_atual)
        nos_expandidos += 1 # o nó é expandido ao chamar successors()

        for acao, nxt, step_cost in problem.successors(posicao_atual):
            if nxt not in explorados:
                h_nxt = heuristic(nxt, problem.goal) # calcula a heurística do sucessor até o objetivo
                counter += 1
                nos_gerados += 1
                # a fronteira recebe os sucessores ordenados pela heurística h(n)
                heapq.heappush(
                    fronteira, 
                    (h_nxt, counter, nxt, caminho_atual + [nxt], acoes_atuais + [acao], custo_acumulado + step_cost)
                )

        posicoes_fronteira = {item[2] for item in fronteira}
        pico_fronteira = max(pico_fronteira, len(posicoes_fronteira))
        pico_armazenados = max(pico_armazenados, len(explorados | posicoes_fronteira))

    return SearchResult(
        found=False,
        algorithm="greedy",
        nodes_generated=nos_gerados,
        nodes_expanded=nos_expandidos,
        peak_frontier=pico_fronteira,
        peak_stored_states=pico_armazenados
    )


def astar(problem: WeightedGrid, heuristic: Heuristic) -> SearchResult:
    """Busca A*."""
    
    # calcula f(n) inicial = g(n) + h(n), onde g(start) = 0
    h_inicial = heuristic(problem.start, problem.goal)
    f_inicial = 0 + h_inicial
    
    counter = 0
    # a tupla da fronteira guarda: (f_valor, h_valor, contador, posicao_atual, caminho_atual, acoes_atuais, custo_acumulado_g)
    # segue a ordem do critério de desempate obrigatório: (f(n), h(n), ordem de inserção)
    node_inicial = (f_inicial, h_inicial, counter, problem.start, [problem.start], [], 0)
    
    fronteira = [node_inicial]
    heapq.heapify(fronteira) # a fronteira do A* é uma fila de prioridade ordenada por (f(n), h(n), ordem_insercao)
    
    custos_g = {problem.start: 0} # dicionário para rastrear o menor custo g acumulado até cada posição
    explorados = set()
    
    nos_gerados = 1 # conta o estado inicial inserido na fronteira
    nos_expandidos = 0
    pico_fronteira = 1
    pico_armazenados = 1

    while fronteira:
        posicoes_fronteira = {item[3] for item in fronteira}
        pico_fronteira = max(pico_fronteira, len(posicoes_fronteira))
        pico_armazenados = max(pico_armazenados, len(explorados | posicoes_fronteira))
        
        # pop retira o elemento com o menor (f(n), h(n), counter) da fronteira
        f_val, h_val, _, posicao_atual, caminho_atual, acoes_atuais, custo_acumulado = heapq.heappop(fronteira)
        
        # entradas "vazias" da fila de prioridade devem ser ignoradas e não contam como expansão
        if posicao_atual in explorados:
            continue
            
        if problem.goal == posicao_atual: # se o objetivo for reconhecido ao sair da fronteira, não conta como expandido
            return SearchResult(
                found=True,
                algorithm="astar",
                path=caminho_atual,
                actions=acoes_atuais,
                cost=float(custo_acumulado),
                nodes_generated=nos_gerados,
                nodes_expanded=nos_expandidos,
                peak_frontier=pico_fronteira,
                peak_stored_states=pico_armazenados
            )

        explorados.add(posicao_atual)
        nos_expandidos += 1 # o nó é expandido ao chamar successors()

        for acao, nxt, step_cost in problem.successors(posicao_atual):
            novo_custo_g = custo_acumulado + step_cost
            
            if nxt not in explorados:
                # se o nó não foi visitado ainda ou encontrou um caminho com menor custo g
                if nxt not in custos_g or novo_custo_g < custos_g[nxt]:
                    custos_g[nxt] = novo_custo_g
                    h_nxt = heuristic(nxt, problem.goal) # calcula a heurística do sucessor até o objetivo
                    f_nxt = novo_custo_g + h_nxt # f(n) = g(n) + h(n)
                    counter += 1
                    nos_gerados += 1 # reinserção por melhora de custo em A* conta como nova geração
                    heapq.heappush(
                        fronteira, 
                        (f_nxt, h_nxt, counter, nxt, caminho_atual + [nxt], acoes_atuais + [acao], novo_custo_g)
                    )

        posicoes_fronteira = {item[3] for item in fronteira}
        pico_fronteira = max(pico_fronteira, len(posicoes_fronteira))
        pico_armazenados = max(pico_armazenados, len(explorados | posicoes_fronteira))

    return SearchResult(
        found=False,
        algorithm="astar",
        nodes_generated=nos_gerados,
        nodes_expanded=nos_expandidos,
        peak_frontier=pico_fronteira,
        peak_stored_states=pico_armazenados
    )
