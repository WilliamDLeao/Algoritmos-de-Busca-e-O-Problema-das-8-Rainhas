# Explicação do Código

Este documento serve como um guia adicional dos principais módulos e algoritmos implementados no projeto, destacando a lógica central, as estruturas de dados adotadas e os detalhes de implementação mais críticos.

---

## 1. Visão Geral da Arquitetura

O projeto divide-se em duas partes principais, unificadas pela interface de linha de comando em [src/main.py](file:///c:/Users/wdsbl/OneDrive/Documentos/Code/IA_trabalho_final/src/main.py):

```text
src/
├── models.py         # Estruturas de dados de saída (SearchResult, Node)
├── problem.py        # Modelagem do grid ponderado (Parte 1)
├── heuristics.py     # Heurísticas Manhattan e Euclidiana (Parte 1)
├── search.py         # Algoritmos de busca não informada e informada (Parte 1)
├── eight_queens.py   # Modelagem do estado e conflitos das 8 Rainhas (Parte 2)
└── hill_climbing.py  # Algoritmos de busca local (Parte 2)
```

---

## 2. Parte 1: Busca em Espaço de Estados (Grid Ponderado)

### 2.1 Modelagem do Ambiente ([src/problem.py](file:///c:/Users/wdsbl/OneDrive/Documentos/Code/IA_trabalho_final/src/problem.py))

A classe `WeightedGrid` encapsula o estado do mapa:
- **Representação do Estado:** Tupla `(linha, coluna)` indexada a partir do canto superior esquerdo `(0, 0)`.
- **Custos de Terreno:** Mapeados no dicionário `CELL_COST`:
  - Livre (`.`): custo 1
  - Ruínas (`R`): custo 3
  - Montanha (`M`): custo 6
  - Início (`S`) e Objetivo (`G`): custo 1
- **Ordem Estrita de Movimentação:** Definida pela constante `DIRECTIONS = (("N", (-1, 0)), ("L", (0, 1)), ("S", (1, 0)), ("O", (0, -1)))`.
- **Geração de Sucessores (`successors`):** Gera apenas nós dentro dos limites do grid (`in_bounds`) e transitáveis (`passable`, ou seja, diferente de `#`), fornecendo `(ação, próximo_estado, custo_do_passo)`.

---

### 2.2 Estruturas da Fronteira e Algoritmos ([src/search.py](file:///c:/Users/wdsbl/OneDrive/Documentos/Code/IA_trabalho_final/src/search.py))

O comportamento de cada algoritmo é determinado pela estrutura de dados usada em sua fronteira e pelo momento em que os nós são marcados como visitados:

#### A. Busca em Profundidade (DFS)
- **Fronteira:** Pilha (LIFO) implementada com `list`.
- **Controle de Nós:** Conjunto `explorados` atualizado na **remoção** (`pop`).
- **Ordem de Expansão:** Como o Norte (N) deve ser expandido primeiro, a lista de sucessores gerados na ordem `[N, L, S, O]` é invertida com `reversed(novos_sucessores)` antes do empilhamento, posicionando o Norte no topo da pilha.

#### B. Busca em Largura (BFS)
- **Fronteira:** Fila (FIFO) de alta eficiência implementada com `collections.deque`.
- **Controle de Nós:** Conjunto `descobertos` marcado **no momento da inserção na fronteira**. Isso evita a inserção redundante do mesmo estado na fila, minimizando o pico de memória.

#### C. Busca de Custo Uniforme (UCS)
- **Fronteira:** Fila de Prioridade (*Min-Heap*) via biblioteca padrão `heapq`.
- **Função de Avaliação:** $f(n) = g(n)$ (custo acumulado real desde o início).
- **Rastreamento de Custos:** Dicionário `custos_g` armazena o menor custo conhecido até cada coordenada. Se um caminho mais barato for encontrado para um nó já visto, ele é reinserido no heap com seu novo custo.

#### D. Busca Gulosa (Greedy Best-First)
- **Fronteira:** Fila de Prioridade (*Min-Heap*).
- **Função de Avaliação:** $f(n) = h(n)$ (estimativa heurística até o objetivo).
- Não considera o custo acumulado $g(n)$, priorizando os nós que aparentam estar mais próximos geometricamente da meta.

#### E. Busca A\* (A-Star)
- **Fronteira:** Fila de Prioridade (*Min-Heap*).
- **Função de Avaliação:** $f(n) = g(n) + h(n)$.
- **Critério de Desempate Obrigatório:** Modelado como tupla no heap:
  ```python
  (f_val, h_val, counter, posicao_atual, caminho_atual, acoes_atuais, custo_acumulado_g)
  ```
  1. Menor valor de $f(n)$;
  2. Menor valor de $h(n)$ (desempate entre nós com mesmo $f$);
  3. `counter` (ordem de inserção, garantindo determinismo e a ordem `N, L, S, O`).

---

### 2.3 Heurísticas ([src/heuristics.py](file:///c:/Users/wdsbl/OneDrive/Documentos/Code/IA_trabalho_final/src/heuristics.py))

- **Distância de Manhattan ($L_1$):**
  $$h(n) = |x_1 - x_2| + |y_1 - y_2|$$
  Admissível e consistente para movimentação ortogonal em grade com custo unitário mínimo.
- **Distância Euclidiana ($L_2$):**
  $$h(n) = \sqrt{(x_1 - x_2)^2 + (y_1 - y_2)^2}$$
  Representa o menor caminho geométrico contínuo em linha reta.

---

## 3. Parte 2: Busca Local no Problema das 8 Rainhas

### 3.1 Modelagem e Conflitos ([src/eight_queens.py](file:///c:/Users/wdsbl/OneDrive/Documentos/Code/IA_trabalho_final/src/eight_queens.py))

- **Representação do Tabuleiro:** Lista de 8 inteiros: `Board = List[int]`.
  - O índice representa a **coluna** (0 a 7).
  - O valor armazenado representa a **linha** (0 a 7) onde a rainha daquela coluna está posicionada.
  - Elimina nativamente qualquer conflito de coluna.
- **Cálculo de Conflitos (`conflicts`):**
  Varre todos os pares únicos $(i, j)$ com $i < j$:
  ```python
  if board[i] == board[j] or abs(board[i] - board[j]) == abs(i - j):
      total_conflicts += 1
  ```
  - `board[i] == board[j]`: conflito na mesma linha horizontal;
  - `abs(board[i] - board[j]) == abs(i - j)`: conflito na mesma diagonal.
- **Espaço de Vizinhança (`moves`):**
  Cada rainha pode ser movida para qualquer uma das outras 7 linhas em sua coluna, totalizando exatamente $8 \times 7 = 56$ vizinhos gerados na ordem canônica: coluna 0 a 7; linha 0 a 7.

---

### 3.2 Algoritmos de Otimização ([src/hill_climbing.py](file:///c:/Users/wdsbl/OneDrive/Documentos/Code/IA_trabalho_final/src/hill_climbing.py))

#### A. Hill Climbing Padrão
1. Avalia sistematicamente todos os 56 vizinhos do estado atual.
2. Identifica o menor valor de conflitos ($h$). Em caso de empate entre vizinhos com a mesma melhora mínima, seleciona o primeiro gerado pela ordem de varredura.
3. **Condição de Parada:** Interrompe a execução se não houver **melhora estrita** (`best_h < current_h`). Movimentos laterais (platôs) não são permitidos.
4. Sujeito a estagnação em mínimos locais onde $h > 0$.

#### B. Random-Restart Hill Climbing
1. Executa o Hill Climbing a partir de um estado gerado pseudo-aleatoriamente (`initial_board(rng)`).
2. Se a busca local convergir para uma solução ótima ($h = 0$), retorna imediatamente com sucesso.
3. Caso pare em um mínimo local ($h > 0$), reinicia o processo a partir de uma nova configuração aleatória até encontrar uma solução ou esgotar `max_restarts` (geralmente 50 reinícios).
4. Acumula o histórico completo de iterações e estados avaliados ao longo de todas as tentativas.

---

## 4. Métricas Coletadas

Ambas as partes contêm contadores padronizados para análise comparativa:

| Métrica | Significado no Projeto |
| :--- | :--- |
| `nodes_generated` | Total de nós instanciados e colocados na fronteira. |
| `nodes_expanded` | Total de nós retirados da fronteira que tiveram seus sucessores gerados. |
| `peak_frontier` | Número máximo simultâneo de estados mantidos na fronteira. |
| `peak_stored_states` | Tamanho máximo da união entre fronteira e conjunto de explorados. |
| `evaluated_states` | Número de tabuleiros cujo custo de conflitos foi calculado na busca local. |
| `restarts` | Quantidade de vezes que o tabuleiro foi reinicializado no Random Restart. |
