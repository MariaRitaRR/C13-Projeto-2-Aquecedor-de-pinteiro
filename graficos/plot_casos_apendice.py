"""
Gráficos do Apêndice A.1 — um para cada caso do cálculo do centroide contínuo
Gera: caso1.png, caso2.png, caso3.png, caso4.png

Cada caso é desenhado pelos vértices do conjunto de saída agregado (x, μ).
A área sombreada é o conjunto; a linha vermelha é o centroide u* calculado
à mão no apêndice. No caso 2, os triângulos M e A inteiros aparecem
tracejados para mostrar onde foram cortados em 0,5.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

# Caminhos montados a partir da localização do script (funciona de qualquer pasta)
PASTA_IMAGENS = Path(__file__).resolve().parent.parent / "imagens"
PASTA_IMAGENS.mkdir(exist_ok=True)

# caso: (vértices do conjunto agregado, centroide u*, triângulos "fantasma")
CASOS = {
    # Caso 1: e = 0 -> M inteiro
    1: ([(25, 0), (50, 1), (75, 0)], 50, []),
    # Caso 2: e = 0,5 -> M e A cortados em 0,5 (patamar de 37,5 a 87,5)
    2: ([(25, 0), (37.5, 0.5), (87.5, 0.5), (100, 0)], 62.5,
        [[(25, 0), (50, 1), (75, 0)],      # M inteiro
         [(50, 0), (75, 1), (100, 0)]]),   # A inteiro
    # Caso 3: e = 20 (saturado em 15) -> MA inteiro (ombro até 100)
    3: ([(75, 0), (100, 1), (100, 0)], 91.67, []),
    # Caso 4: e = −20 (saturado em −11) -> MB inteiro (ombro desde 0)
    4: ([(0, 0), (0, 1), (25, 0)], 8.33, []),
}

for n, (vertices, centroide, fantasmas) in CASOS.items():
    fig, ax = plt.subplots(figsize=(4.2, 1.9))

    # triângulos originais tracejados (só no caso 2)
    for tri in fantasmas:
        ax.plot(*zip(*tri), color="#9a9a9a", lw=1, ls="--")

    # conjunto agregado: preenchido + contorno fechado
    xs, ys = zip(*vertices)
    ax.fill(xs, ys, color="#257de0", alpha=0.18)
    ax.plot(list(xs) + [xs[0]], list(ys) + [ys[0]], color="#257de0", lw=1.8)

    # centroide: linha vertical + rótulo (à esquerda da linha quando está perto de 100)
    ax.axvline(centroide, color="#c0392b", lw=1.4)
    perto_do_fim = centroide >= 80
    ax.text(centroide - 1.5 if perto_do_fim else centroide + 1.5, 1.02,
            f"u* = {centroide:g} %".replace(".", ","), color="#c0392b", fontsize=8,
            ha="right" if perto_do_fim else "left")

    # eixos
    ax.set_xlim(0, 105)
    ax.set_ylim(0, 1.15)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_yticks([0, 0.5, 1])
    ax.set_xlabel("u (%)", fontsize=8)
    ax.set_ylabel("μ", fontsize=8)
    ax.tick_params(labelsize=7)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    ax.grid(color="#eee", lw=0.6)

    fig.tight_layout()
    fig.savefig(PASTA_IMAGENS / f"caso{n}.png", dpi=170)
    plt.close()

print("caso1.png a caso4.png gerados.")
