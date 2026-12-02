"""
Exemplo da 4.7: e = 0,5 °C e Δe = 0
Regras ativadas: (Z, Z) -> M  e  (PP, Z) -> A, ambas com força 0,5
Mostra os termos de saída inteiros, o conjunto cortado/unido e o centroide.
"""
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# Caminhos montados a partir da localização do script (funciona de qualquer pasta)
PASTA_IMAGENS = Path(__file__).resolve().parent.parent / "imagens"
PASTA_IMAGENS.mkdir(exist_ok=True)

# Universo da saída: mesmo passo de 0,5 % usado no ESP32
u = np.arange(0, 100.5, 0.5)

# Termos de saída
TERMOS = {
    "MB": ([0, 25],       [1, 0]),
    "B":  ([0, 25, 50],   [0, 1, 0]),
    "M":  ([25, 50, 75],  [0, 1, 0]),
    "A":  ([50, 75, 100], [0, 1, 0]),
    "MA": ([75, 100],     [0, 1]),
}

def pertinencia(x, pontos, alturas):
    return np.interp(x, pontos, alturas)

# Forças de ativação do exemplo
forca = {"MB": 0, "B": 0, "M": 0.5, "A": 0.5, "MA": 0}

# Corte (mínimo) de cada termo pela sua força e união (máximo)
cortados = {nome: np.minimum(forca[nome], pertinencia(u, *TERMOS[nome])) for nome in TERMOS}
conjunto = np.max(np.vstack(list(cortados.values())), axis=0)

# Centroide discreto
centroide = np.sum(u * conjunto) / np.sum(conjunto)
print(f"Centroide: u = {centroide:.2f} %")

# ---------------- Gráfico ----------------
fig, ax = plt.subplots(figsize=(9, 4.5))

# Termos inteiros (só como referência)
cores = {"MB": "#1f4e79", "B": "#4a90c2", "M": "#555555", "A": "#e08a3c", "MA": "#b03a2e"}
for nome, (pts, alt) in TERMOS.items():
    destaque = nome in ("M", "A")
    ax.plot(u, pertinencia(u, pts, alt), color=cores[nome],
            lw=1.6 if destaque else 1.0, ls="--", alpha=0.9 if destaque else 0.35, label=nome)

# Linha da força de ativação
ax.axhline(0.5, color="gray", lw=0.8, ls=":")
ax.text(1, 0.52, "força de ativação = 0,5", color="gray", fontsize=9)

# Conjunto resultante (cortado e unido)
ax.fill_between(u, conjunto, color="#2c7fb8", alpha=0.3, label="conjunto de saída")
ax.plot(u, conjunto, color="#2c7fb8", lw=2.2)

# Centroide
ax.axvline(centroide, color="#c0392b", lw=2)
ax.annotate(f"centroide\nu = {centroide:.1f} %".replace(".", ","),
            xy=(centroide, 0.25), xytext=(centroide + 9, 0.72),
            color="#c0392b", fontsize=10, fontweight="bold",
            arrowprops=dict(arrowstyle="->", color="#c0392b"))

ax.set_title("Defuzzificação pelo centroide — e = 0,5 °C e Δe = 0")
ax.set_xlabel("Potência da lâmpada  u  [%]")
ax.set_ylabel("μ")
ax.set_xlim(0, 100)
ax.set_ylim(0, 1.08)
ticks = [0, 25, 37.5, 50, 62.5, 75, 87.5, 100]
ax.set_xticks(ticks)
ax.set_xticklabels([f"{t:g}".replace(".", ",") for t in ticks])
ax.grid(alpha=0.3)
ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1), frameon=False)

plt.tight_layout()
plt.savefig(PASTA_IMAGENS / "exemplo_centroide.png", dpi=150)
plt.show()