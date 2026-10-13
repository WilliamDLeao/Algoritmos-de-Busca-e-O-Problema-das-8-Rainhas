from dataclasses import dataclass, field
from random import Random
from typing import List

from .eight_queens import Board, apply_move, conflicts, initial_board, moves


@dataclass
class HillResult:
    success: bool
    initial: Board
    final: Board
    initial_conflicts: int
    final_conflicts: int
    iterations: int
    evaluated_states: int
    restarts: int = 0
    history: List[int] = field(default_factory=list)


def hill_climbing(initial: Board) -> HillResult:
    """
    Hill Climbing básico, sem movimentos laterais.
    Deve escolher o primeiro melhor vizinho conforme a ordem de vizinhança definida.
    """
    current_board = initial.copy()
    current_h = conflicts(current_board)
    initial_h = current_h
    evaluated_states = 1  # conta o estado inicial
    iterations = 0
    history = [current_h]

    while True:
        if current_h == 0:
            break

        best_neighbor = None
        best_h = float("inf")

        # Avalia todos os 56 vizinhos na ordem obrigatória (coluna 0..7, linha 0..7)
        for move in moves(current_board):
            neighbor = apply_move(current_board, move)
            h_neighbor = conflicts(neighbor)
            evaluated_states += 1

            # Primeiro vizinho com o menor valor de h entre os melhores encontrados
            if h_neighbor < best_h:
                best_h = h_neighbor
                best_neighbor = neighbor

        # O movimento só é realizado se houver melhora estrita (sem movimentos laterais)
        if best_h < current_h:
            current_board = best_neighbor
            current_h = best_h
            iterations += 1
            history.append(current_h)
        else:
            # Mínimo local ou platô encontrado
            break

    return HillResult(
        success=(current_h == 0),
        initial=initial,
        final=current_board,
        initial_conflicts=initial_h,
        final_conflicts=current_h,
        iterations=iterations,
        evaluated_states=evaluated_states,
        restarts=0,
        history=history,
    )


def random_restart(rng: Random, max_restarts: int = 50) -> HillResult:
    """
    Execute Hill Climbing com reinícios aleatórios até encontrar solução
    ou atingir max_restarts.
    """
    restarts = 0
    total_iterations = 0
    total_evaluated_states = 0
    total_history: List[int] = []

    initial_board_state = None
    initial_conflicts_val = 0
    last_result = None

    # O limite de max_restarts reinícios permite no máximo max_restarts + 1 tentativas
    for attempt in range(max_restarts + 1):
        board = initial_board(rng)
        if attempt == 0:
            initial_board_state = board
            initial_conflicts_val = conflicts(board)

        result = hill_climbing(board)
        last_result = result

        # Acumula as métricas de todas as tentativas
        total_iterations += result.iterations
        total_evaluated_states += result.evaluated_states
        total_history.extend(result.history)

        # Encontrou uma solução (sem conflitos)
        if result.success:
            return HillResult(
                success=True,
                initial=initial_board_state,
                final=result.final,
                initial_conflicts=initial_conflicts_val,
                final_conflicts=result.final_conflicts,
                iterations=total_iterations,
                evaluated_states=total_evaluated_states,
                restarts=restarts,
                history=total_history,
            )

        # Contabiliza um reinício se for realizar uma nova tentativa
        if attempt < max_restarts:
            restarts += 1

    # Limite de reinícios atingido sem encontrar solução
    return HillResult(
        success=False,
        initial=initial_board_state,
        final=last_result.final,
        initial_conflicts=initial_conflicts_val,
        final_conflicts=last_result.final_conflicts,
        iterations=total_iterations,
        evaluated_states=total_evaluated_states,
        restarts=restarts,
        history=total_history,
    )

