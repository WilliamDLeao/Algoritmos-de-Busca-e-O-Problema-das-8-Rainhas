import json
from pathlib import Path
from random import Random
import statistics
import sys
import time

# Adiciona a raiz do projeto ao sys.path para permitir execução direta do script
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.eight_queens import initial_board
from src.heuristics import euclidean, manhattan
from src.hill_climbing import hill_climbing, random_restart
from src.problem import WeightedGrid
from src.search import astar, bfs, dfs, greedy, uniform_cost

MAP_PATH = Path("data/mapa_teste.txt")
FIG_DIR = Path("figures")
FIG_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# PARTE 1 - EXPERIMENTOS DE BUSCA EM GRADE
# ==========================================
def run_part1_experiments(num_runs: int = 50):
    print("=" * 70)
    print("EXECUTANDO EXPERIMENTOS DA PARTE 1 (BUSCA EM GRADE PONDERADA)")
    print("=" * 70)

    problem = WeightedGrid.from_file(MAP_PATH)

    configs = [
        ("BFS", "-", lambda: bfs(problem)),
        ("DFS", "-", lambda: dfs(problem)),
        ("UCS", "-", lambda: uniform_cost(problem)),
        ("Gulosa", "Manhattan", lambda: greedy(problem, manhattan)),
        ("Gulosa", "Euclidiana", lambda: greedy(problem, euclidean)),
        ("A*", "Manhattan", lambda: astar(problem, manhattan)),
        ("A*", "Euclidiana", lambda: astar(problem, euclidean)),
    ]

    results = []

    for name, heur, runner in configs:
        # Execução inicial para extrair métricas de estado e caminho
        res = runner()

        # Medição de tempo (mediana de pelo menos 30 execuções, sem I/O)
        times_ms = []
        for _ in range(num_runs):
            t0 = time.perf_counter()
            runner()
            t1 = time.perf_counter()
            times_ms.append((t1 - t0) * 1000.0)

        med_time = statistics.median(times_ms)

        results.append({
            "Algoritmo": name,
            "Heurística": heur,
            "Passos": res.steps,
            "Custo": f"{res.cost:.1f}",
            "Gerados": res.nodes_generated,      # Corrigido para usar o nome do modelo
            "Expandidos": res.nodes_expanded,    # Corrigido para usar o nome do modelo
            "Pico F.": res.peak_frontier,
            "Memória": res.peak_stored_states,
            "Tempo (ms)": f"{med_time:.3f}",
            "result_obj": res,
        })

    df = pd.DataFrame(
        [
            {k: v for k, v in r.items() if k != "result_obj"}
            for r in results
        ]
    )
    print("\n--- TABELA DA PARTE 1 ---")
    print(df.to_markdown(index=False))

    return results, df


# ==========================================
# GERAÇÃO DE GRÁFICOS E VISUALIZAÇÕES
# ==========================================
def generate_plots(p1_results):
    print("\n" + "=" * 70)
    print("GERANDO GRÁFICOS E ILUSTRAÇÕES PARA O RELATÓRIO")
    print("=" * 70)

    problem = WeightedGrid.from_file(MAP_PATH)

    # Estilo geral dos gráficos
    plt.rcParams.update({
        "font.size": 11,
        "font.family": "sans-serif",
        "axes.grid": True,
        "grid.alpha": 0.3,
        "figure.autolayout": True,
    })

    # 1. Visualização do Mapa e Caminhos
    char_map = {
        ".": 0,  # Terreno normal
        "R": 1,  # Irregular
        "M": 2,  # Alto custo
        "#": 3,  # Obstáculo
        "S": 4,  # Início
        "G": 5,  # Objetivo
    }

    grid_matrix = np.zeros((problem.height, problem.width), dtype=int)
    for r in range(problem.height):
        for c in range(problem.width):
            grid_matrix[r, c] = char_map[problem.grid[r][c]]

    cmap_colors = ["#f8fafc", "#fde047", "#f97316", "#334155", "#22c55e", "#3b82f6"]
    from matplotlib.colors import ListedColormap
    custom_cmap = ListedColormap(cmap_colors)

    fig, axes = plt.subplots(3, 2, figsize=(14, 12))
    fig.suptitle("Comparação dos Caminhos Encontrados no Mapa de Teste", fontsize=16, fontweight="bold")

    plot_configs = [
        ("BFS (Não ponderado, ótimo em passos)", p1_results[0]["result_obj"], axes[0, 0], "#ef4444"),
        ("DFS (Busca em profundidade)", p1_results[1]["result_obj"], axes[0, 1], "#8b5cf6"),
        ("UCS (Ótimo em custo ponderado)", p1_results[2]["result_obj"], axes[1, 0], "#059669"),
        ("Gulosa (Manhattan)", p1_results[3]["result_obj"], axes[1, 1], "#d97706"),
        ("A* (Manhattan - Ótimo e eficiente)", p1_results[5]["result_obj"], axes[2, 0], "#2563eb"),
        ("A* (Euclidiana - Ótimo)", p1_results[6]["result_obj"], axes[2, 1], "#0284c7"),
    ]

    for title, res, ax, path_color in plot_configs:
        ax.imshow(grid_matrix, cmap=custom_cmap, vmin=0, vmax=5)
        ax.set_xticks(np.arange(-0.5, problem.width, 1), minor=True)
        ax.set_yticks(np.arange(-0.5, problem.height, 1), minor=True)
        ax.grid(which="minor", color="#cbd5e1", linestyle="-", linewidth=1)
        ax.tick_params(which="minor", size=0)
        ax.set_xticks(range(problem.width))
        ax.set_yticks(range(problem.height))

        if res.found and res.path:
            rows = [p[0] for p in res.path]
            cols = [p[1] for p in res.path]
            ax.plot(cols, rows, color=path_color, linewidth=3, marker="o", markersize=6, label=f"Passos: {res.steps}, Custo: {res.cost:.0f}")

        ax.text(problem.start[1], problem.start[0], "S", ha="center", va="center", color="white", fontweight="bold", fontsize=12, bbox=dict(boxstyle="circle", facecolor="#16a34a", edgecolor="none"))
        ax.text(problem.goal[1], problem.goal[0], "G", ha="center", va="center", color="white", fontweight="bold", fontsize=12, bbox=dict(boxstyle="circle", facecolor="#2563eb", edgecolor="none"))

        ax.set_title(title, fontsize=12, fontweight="bold")
        ax.legend(loc="lower right", framealpha=0.9)

    plt.tight_layout()
    fig_path1 = FIG_DIR / "mapa_caminhos_comparacao.png"
    plt.savefig(fig_path1, dpi=300)
    plt.close()
    print(f"Salvo: {fig_path1}")

    # 2. Métricas Comparativas da Parte 1
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

    alg_labels = [f"{r['Algoritmo']}\n({r['Heurística']})" if r['Heurística'] != '-' else r['Algoritmo'] for r in p1_results]
    generated = [r["Gerados"] for r in p1_results]
    expanded = [r["Expandidos"] for r in p1_results]
    costs = [float(r["Custo"]) for r in p1_results]
    steps = [r["Passos"] for r in p1_results]

    x = np.arange(len(alg_labels))
    width = 0.35

    ax1.bar(x - width/2, generated, width, label="Nós Gerados", color="#60a5fa")
    ax1.bar(x + width/2, expanded, width, label="Nós Expandidos", color="#3b82f6")
    ax1.set_ylabel("Quantidade de Nós")
    ax1.set_title("Nós Gerados vs Nós Expandidos", fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(alg_labels, rotation=30, ha="right")
    ax1.legend()
    for i in x:
        ax1.text(i - width/2, generated[i] + 1, str(generated[i]), ha="center", va="bottom", fontsize=8)
        ax1.text(i + width/2, expanded[i] + 1, str(expanded[i]), ha="center", va="bottom", fontsize=8)

    ax2.bar(x - width/2, steps, width, label="Passos (Ações)", color="#34d399")
    ax2.bar(x + width/2, costs, width, label="Custo Total", color="#f87171")
    ax2.set_ylabel("Valor")
    ax2.set_title("Número de Passos vs Custo Total do Caminho", fontweight="bold")
    ax2.set_xticks(x)
    ax2.set_xticklabels(alg_labels, rotation=30, ha="right")
    ax2.legend()
    for i in x:
        ax2.text(i - width/2, steps[i] + 0.5, str(steps[i]), ha="center", va="bottom", fontsize=8)
        ax2.text(i + width/2, costs[i] + 0.5, f"{costs[i]:.0f}", ha="center", va="bottom", fontsize=8)

    plt.tight_layout()
    fig_path2 = FIG_DIR / "parte1_metricas_comparativas.png"
    plt.savefig(fig_path2, dpi=300)
    plt.close()
    print(f"Salvo: {fig_path2}")


# ==========================================
# PARTE 2 - EXPERIMENTOS DE BUSCA LOCAL (8 RAINHAS)
# ==========================================
def run_part2_experiments(num_seeds: int = 100):
    print("\n" + "=" * 70)
    print("EXECUTANDO EXPERIMENTOS DA PARTE 2 (8 RAINHAS: HILL CLIMBING & RANDOM RESTART)")
    print("=" * 70)

    # 1. Hill Climbing
    hc_results = []
    for seed in range(num_seeds):
        rng = Random(seed)
        board = initial_board(rng)
        hc_results.append(hill_climbing(board))

    # 2. Random-Restart Hill Climbing
    rr_results = []
    for seed in range(num_seeds):
        rng = Random(seed)
        rr_results.append(random_restart(rng, max_restarts=50))

    hc_successes = sum(1 for r in hc_results if r.success)
    rr_successes = sum(1 for r in rr_results if r.success)

    data_p2 = [
        {"Métrica": "Execuções", "Hill Climbing": str(num_seeds), "Random Restart": str(num_seeds)},
        {"Métrica": "Soluções encontradas", "Hill Climbing": str(hc_successes), "Random Restart": str(rr_successes)},
        {"Métrica": "Taxa de sucesso (%)", "Hill Climbing": f"{(hc_successes / num_seeds) * 100:.1f}", "Random Restart": f"{(rr_successes / num_seeds) * 100:.1f}"},
        {"Métrica": "Média de iterações", "Hill Climbing": f"{statistics.mean(r.iterations for r in hc_results):.2f}", "Random Restart": f"{statistics.mean(r.iterations for r in rr_results):.2f}"},
        {"Métrica": "Mediana de iterações", "Hill Climbing": f"{statistics.median(r.iterations for r in hc_results):.1f}", "Random Restart": f"{statistics.median(r.iterations for r in rr_results):.1f}"},
        {"Métrica": "Média de estados avaliados", "Hill Climbing": f"{statistics.mean(r.evaluated_states for r in hc_results):.2f}", "Random Restart": f"{statistics.mean(r.evaluated_states for r in rr_results):.2f}"},
        {"Métrica": "Média de reinícios", "Hill Climbing": "N/A", "Random Restart": f"{statistics.mean(r.restarts for r in rr_results):.2f}"},
        {"Métrica": "Máximo de reinícios", "Hill Climbing": "N/A", "Random Restart": str(max(r.restarts for r in rr_results))},
    ]

    df_p2 = pd.DataFrame(data_p2)
    print("\n--- TABELA DA PARTE 2 ---")
    print(df_p2.to_markdown(index=False))

    # Exemplo de falha do Hill Climbing para a discussão do relatório
    first_failure_idx = next((i for i, r in enumerate(hc_results) if not r.success), None)
    if first_failure_idx is not None:
        fail = hc_results[first_failure_idx]
        print(f"\n[Exemplo de Falha do Hill Climbing - Semente {first_failure_idx}]")
        print(f"Estado Inicial: {fail.initial} (h = {fail.initial_conflicts})")
        print(f"Estado Final:   {fail.final} (h = {fail.final_conflicts})")
        print(f"Iterações: {fail.iterations}, Estados Avaliados: {fail.evaluated_states}")

    return hc_results, rr_results, df_p2


# ==========================================
# GERAÇÃO DO CÓDIGO LATEX DAS TABELAS
# ==========================================
def print_latex_tables(df_p1, df_p2):
    print("\n" + "=" * 70)
    print("CÓDIGO LATEX PARA O RELATÓRIO (TABELAS 1 E 2)")
    print("=" * 70)

    print("\n% --- TABELA 1: PARTE 1 ---")
    print(r"""\begin{table}[H]
\centering
\caption{Resultados dos algoritmos de busca no mapa de teste.}
\label{tab:grid}
\resizebox{\textwidth}{!}{%
\begin{tabular}{llrrrrrrr}
\toprule
Algoritmo & Heurística & Passos & Custo & Gerados & Expandidos & Pico fronteira & Memória & Tempo (ms) \\
\midrule""")
    for _, row in df_p1.iterrows():
        print(f"{row['Algoritmo']:<10} & {row['Heurística']:<11} & {row['Passos']:>6} & {row['Custo']:>6} & {row['Gerados']:>7} & {row['Expandidos']:>10} & {row['Pico F.']:>14} & {row['Memória']:>7} & {row['Tempo (ms)']:>10} \\\\")
    print(r"""\bottomrule
\end{tabular}}
\end{table}""")

    print("\n% --- TABELA 2: PARTE 2 ---")
    print(r"""\begin{table}[H]
\centering
\caption{Resultados dos métodos de busca local no problema das 8 rainhas.}
\label{tab:queens}
\begin{tabularx}{\textwidth}{Xrr}
\toprule
Métrica & Hill Climbing & Random Restart \\
\midrule""")
    for _, row in df_p2.iterrows():
        print(f"{row['Métrica']:<30} & {row['Hill Climbing']:>13} & {row['Random Restart']:>14} \\\\")
    print(r"""\bottomrule
\end{tabularx}
\end{table}""")


def main():
    p1_results, df_p1 = run_part1_experiments(num_runs=50)
    generate_plots(p1_results)
    _, _, df_p2 = run_part2_experiments(num_seeds=100)
    print_latex_tables(df_p1, df_p2)


if __name__ == "__main__":
    main()

