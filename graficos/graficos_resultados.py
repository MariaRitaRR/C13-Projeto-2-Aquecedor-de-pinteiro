"""
Gráficos da seção 4.10 (Figuras 7, 8, 9 e 10) — Trabalho Final C13 (campânula)

Lê os CSVs gravados pelo dashboard do Node-RED (um por teste) e gera:
  fig7_temperatura.png   -> temperatura x setpoint nos três testes
  fig8_potencia.png      -> saída do controlador (u) nos três testes
  fig9_erro.png          -> erro e = SP − T nos três testes
  fig10_perturbacao.png  -> teste de perturbação (Tamb 20 -> 25 °C em k = 43)

Os CSVs são procurados em dados/teste_*.csv (na raiz do repositório) e cada
teste é identificado pelo conteúdo:
  perturbação -> o arquivo em que a coluna tamb muda de valor
  SP1/SP2/SP3 -> entre os demais, o sp da última linha: 29, 32 ou 35
As figuras são salvas em imagens/ (na raiz do repositório).
Formato (separador ';'):  k;sp;temp;e;de;u;tamb
"""
import csv
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")            # gera os arquivos sem abrir janela
import matplotlib.pyplot as plt

# ------------------------------------------------------------------
# Estilo geral: fundo limpo, sem bordas de cima/direita, eixos em cinza
# ------------------------------------------------------------------
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#9a9a9a", "axes.labelcolor": "#333",
    "xtick.color": "#555", "ytick.color": "#555",
})

# Caminhos montados a partir da localização do script (funciona de qualquer pasta)
RAIZ = Path(__file__).resolve().parent.parent
PASTA_DADOS = RAIZ / "dados"
PASTA_IMAGENS = RAIZ / "imagens"
PASTA_IMAGENS.mkdir(exist_ok=True)


def load(arquivo):
    """Lê o CSV e devolve um dicionário {coluna: lista de valores}."""
    linhas = list(csv.DictReader(open(arquivo), delimiter=";"))
    return {col: [float(l[col]) for l in linhas] for col in linhas[0]}


# Uma cor fixa para cada setpoint (a mesma em todas as figuras)
COR = {"sp1": "#257de0", "sp2": "#f47230", "sp3": "#00b894"}
SP = {"sp1": 29, "sp2": 32, "sp3": 35}


def encontrar_testes():
    """Procura dados/teste_*.csv e associa cada arquivo a um teste pelo conteúdo.

    Devolve {"sp1": Path, "sp2": Path, "sp3": Path, "pert": Path}.
    Para o script com uma mensagem clara se faltar algum teste, se houver
    mais de um arquivo para o mesmo teste ou se um arquivo não for reconhecido.
    """
    NOMES = {"sp1": "SP1 (sp = 29)", "sp2": "SP2 (sp = 32)",
             "sp3": "SP3 (sp = 35)", "pert": "perturbação (tamb muda de valor)"}
    por_sp = {valor: nome for nome, valor in SP.items()}
    achados = {nome: [] for nome in NOMES}
    erros = []

    arquivos = sorted(PASTA_DADOS.glob("teste_*.csv"))
    for arq in arquivos:
        try:
            d = load(arq)
        except Exception as ex:
            erros.append(f"  {arq.name}: não foi possível ler ({ex})")
            continue
        if len(set(d["tamb"])) > 1:
            achados["pert"].append(arq)
        elif d["sp"][-1] in por_sp:
            achados[por_sp[d["sp"][-1]]].append(arq)
        else:
            erros.append(f"  {arq.name}: tamb constante e sp final = {d['sp'][-1]:g} "
                         f"(esperado 29, 32 ou 35)")

    for nome, lista in achados.items():
        if not lista:
            erros.append(f"  falta o arquivo do teste {NOMES[nome]}")
        elif len(lista) > 1:
            erros.append(f"  teste {NOMES[nome]} repetido em: "
                         + ", ".join(a.name for a in lista))

    if erros:
        sys.exit(f"Erro ao identificar os testes em {PASTA_DADOS}:\n" + "\n".join(erros))

    testes = {nome: lista[0] for nome, lista in achados.items()}
    for nome, arq in testes.items():
        print(f"{NOMES[nome]:<34} -> {arq.name}")
    return testes


TESTES = encontrar_testes()
DADOS = {nome: load(TESTES[nome]) for nome in COR}


def base(ax, ylabel):
    """Grade clara, rótulo do eixo x e limite comum de amostras."""
    ax.grid(True, color="#e6e6e6", lw=0.8)
    ax.set_axisbelow(True)
    ax.set_xlabel("Amostra k (Ts = 1 s)")
    ax.set_ylabel(ylabel)
    ax.set_xlim(0, 72)


def br(valor, fmt):
    """Formata o número com vírgula decimal (padrão brasileiro)."""
    return format(valor, fmt).replace(".", ",")


# ------------------------------------------------------------------
# Figura 7 — Temperatura x setpoint
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(9, 4.2))
for n in COR:
    d = DADOS[n]
    ax.plot(d["k"], d["temp"], color=COR[n], lw=2, label=f"T — SP{n[-1]} = {SP[n]} °C")
    ax.axhline(SP[n], color=COR[n], lw=1.2, ls=(0, (5, 3)), alpha=0.9)   # SP tracejado
    # valor final escrito na ponta direita de cada curva
    ax.text(72.5, d["temp"][-1], br(d["temp"][-1], ".2f") + " °C", color="#333", va="center", fontsize=9)
base(ax, "Temperatura (°C)")
ax.set_ylim(19, 37)
ax.legend(loc="lower right", frameon=False)
ax.set_title("Resposta da temperatura nos três setpoints (tracejado = SP)", fontsize=11, color="#222", loc="left")
fig.tight_layout()
fig.savefig(PASTA_IMAGENS / "fig7_temperatura.png", dpi=160)
plt.close()

# ------------------------------------------------------------------
# Figura 8 — Potência da lâmpada (saída do controlador)
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(9, 4.2))
for n in COR:
    d = DADOS[n]
    ax.plot(d["k"], d["u"], color=COR[n], lw=2, label=f"SP{n[-1]} = {SP[n]} °C")
base(ax, "Potência da lâmpada u (%)")
ax.set_ylim(0, 100)
ax.legend(loc="upper right", frameon=False)
ax.set_title("Saída do controlador (potência da lâmpada)", fontsize=11, color="#222", loc="left")
fig.tight_layout()
fig.savefig(PASTA_IMAGENS / "fig8_potencia.png", dpi=160)
plt.close()

# ------------------------------------------------------------------
# Figura 9 — Erro e = SP − T
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(9.6, 4.2))
# deslocamento vertical dos rótulos finais, para não ficarem um em cima do outro
DESLOC = {"sp1": -0.45, "sp2": 0.0, "sp3": 0.45}
for n in COR:
    d = DADOS[n]
    ax.plot(d["k"], d["e"], color=COR[n], lw=2, label=f"SP{n[-1]} = {SP[n]} °C")
    ax.text(72.5, d["e"][-1] + DESLOC[n], f"SP{n[-1]}: " + br(d["e"][-1], "+.2f") + " °C",
            color="#333", va="center", fontsize=9)
ax.axhline(0, color="#777", lw=1)                     # linha de erro zero
base(ax, "Erro e = SP − T (°C)")
ax.set_ylim(-1.5, 15)
ax.legend(loc="upper right", frameon=False)
ax.set_title("Erro de temperatura", fontsize=11, color="#222", loc="left")
fig.tight_layout()
fig.savefig(PASTA_IMAGENS / "fig9_erro.png", dpi=160)
plt.close()

# ------------------------------------------------------------------
# Figura 10 — Teste de perturbação (dois gráficos empilhados, mesmo eixo k)
# ------------------------------------------------------------------
d = load(TESTES["pert"])
k = d["k"]
K_PERT = 43                                            # amostra em que Tamb mudou

fig, (a1, a2) = plt.subplots(2, 1, figsize=(9, 6), sharex=True)

# em cima: temperatura e SP2
a1.plot(k, d["temp"], color=COR["sp2"], lw=2, label="Temperatura T")
a1.axhline(32, color="#777", lw=1.2, ls=(0, (5, 3)), label="SP2 = 32 °C")
a1.set_ylabel("Temperatura (°C)")
a1.set_ylim(19, 34)
a1.grid(True, color="#e6e6e6", lw=0.8)
a1.legend(loc="lower right", frameon=False)
a1.text(98.5, 32.75, "32,75 °C", va="center", fontsize=9, color="#333")
a1.text(K_PERT + 0.8, 21, f"Tamb: 20 → 25 °C (k = {K_PERT})", fontsize=9, color="#333")
a1.set_title("Teste de perturbação: aumento da temperatura ambiente com SP2 ativo",
             fontsize=11, color="#222", loc="left")

# embaixo: potência (cinza escuro para não confundir com as cores dos setpoints)
a2.plot(k, d["u"], color="#4a4a4a", lw=2, label="Potência u")
a2.set_ylabel("Potência u (%)")
a2.set_ylim(0, 100)
a2.grid(True, color="#e6e6e6", lw=0.8)
a2.set_xlabel("Amostra k (Ts = 1 s)")
a2.legend(loc="upper right", frameon=False)

# linha pontilhada marcando o instante da perturbação nos dois gráficos
for a in (a1, a2):
    a.axvline(K_PERT, color="#555", lw=1, ls=":")
    a.set_xlim(0, 100)

fig.tight_layout()
fig.savefig(PASTA_IMAGENS / "fig10_perturbacao.png", dpi=160)
plt.close()

print("Figuras 7 a 10 geradas.")
