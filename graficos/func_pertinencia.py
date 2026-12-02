import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# Caminhos montados a partir da localização do script (funciona de qualquer pasta)
PASTA_IMAGENS = Path(__file__).resolve().parent.parent / "imagens"
PASTA_IMAGENS.mkdir(exist_ok=True)

#função de pertinencia do erro
ERRO = {
    "universo": (-11, 15),
    "termos": [
        ("NG", [-2, -1],    [1, 0]),      
        ("NP", [-2, -1, 0], [0, 1, 0]), #parte negativa
        ("Z",  [-1, 0, 1],  [0, 1, 0]), #zero
        ("PP", [0, 1, 2],   [0, 1, 0]), #parte positiva
        ("PG", [1, 2],      [0, 1]),      
    ],
}
#função de pertinencia da variação do erro
DELTA_ERRO = {
    "universo": (-2.5, 2.5),
    "termos": [
        ("NG", [-2, -1],    [1, 0]),
        ("NP", [-2, -1, 0], [0, 1, 0]), #parte negativa
        ("Z",  [-1, 0, 1],  [0, 1, 0]), #zero
        ("PP", [0, 1, 2],   [0, 1, 0]), #parte positiva
        ("PG", [1, 2],      [0, 1]),
    ],
}
#função de pertinencia da potência da lâmpada
SAIDA = {
    "universo": (0, 100),
    "termos": [
        ("MB", [0, 25],       [1, 0]),
        ("B",  [0, 25, 50],   [0, 1, 0]), #parte baixa
        ("M",  [25, 50, 75],  [0, 1, 0]), #parte média
        ("A",  [50, 75, 100], [0, 1, 0]), #parte alta
        ("MA", [75, 100],     [0, 1]),
    ],
}

CORES = ["#1f4e79", "#4a90c2", "#555555", "#e08a3c", "#b03a2e"]


def pertinencia(x, pontos, alturas):
    """Grau de pertinência de x (escalar ou vetor) a um termo."""
    return np.interp(x, pontos, alturas)


def plotar(ax, variavel, titulo, ticks):
    x = np.linspace(*variavel["universo"], 2000)
    for cor, (nome, pts, alt) in zip(CORES, variavel["termos"]):
        ax.plot(x, pertinencia(x, pts, alt), color=cor, lw=2, label=nome)
    ax.set_title(titulo)
    ax.set_xticks(ticks)
    ax.set_xlim(*variavel["universo"])
    ax.set_ylim(-0.03, 1.08)
    ax.set_ylabel("μ")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=5, frameon=False)


fig, ax = plt.subplots(3, 1, figsize=(8, 9))

plotar(ax[0], ERRO, "Erro  e = SP − T  [°C]",
       [-11, -5, -2, -1, 0, 1, 2, 5, 10, 15])
plotar(ax[1], DELTA_ERRO, "Variação do erro  Δe = e[k] − e[k−1]  [°C/amostra]",
       [-2.5, -2, -1, 0, 1, 2, 2.5])
plotar(ax[2], SAIDA, "Potência da lâmpada  u  [%]",
       [0, 25, 50, 75, 100])


zoom = ax[0].inset_axes([0.62, 0.18, 0.35, 0.55])
xz = np.linspace(-3, 3, 600)
for cor, (nome, pts, alt) in zip(CORES, ERRO["termos"]):
    zoom.plot(xz, pertinencia(xz, pts, alt), color=cor, lw=1.8)
zoom.set_title("detalhe ±3 °C", fontsize=8)
zoom.set_xticks([-3, -2, -1, 0, 1, 2, 3])
zoom.set_yticks([])
zoom.tick_params(labelsize=7)
zoom.grid(alpha=0.3)

plt.tight_layout()
plt.savefig(PASTA_IMAGENS / "funcoes_pertinencia.png", dpi=150)
plt.show()