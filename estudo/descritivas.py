#!/usr/bin/env python3
"""Descritivas e gráficos (18 sorteios). Uso: python3 descritivas.py"""
import json
from collections import Counter
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

AQ = Path(__file__).resolve().parent
df = pd.read_csv(AQ / "resultados.csv").sort_values("ano")
D = df[[f"d{i}" for i in range(1, 7)]].to_numpy()
pool, soma = D.ravel(), D.sum(1)
freq = np.bincount(pool, minlength=61)[1:]
r = lambda v: round(float(v), 3)


def desc(x, rot=None):
    q1, md, q3 = np.quantile(x, [.25, .5, .75])      # método linear (tipo 7)
    li, ls = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
    dentro = x[(x >= li) & (x <= ls)]
    c = Counter(x.tolist()); mx = max(c.values())
    fora = np.flatnonzero((x < li) | (x > ls))
    return {"n": len(x), "media": r(x.mean()), "mediana": r(md),
            "moda": sorted(k for k, v in c.items() if v == mx) if mx > 1 else [], "vezes_da_moda": mx,
            "desvio_padrao_amostral": r(x.std(ddof=1)), "min": int(x.min()), "q1": r(q1), "q3": r(q3),
            "max": int(x.max()), "iiq": r(q3 - q1), "cerca_inferior": r(li), "cerca_superior": r(ls),
            "bigode_inferior": int(dentro.min()), "bigode_superior": int(dentro.max()),
            "outliers": [{"valor": int(x[i]), "rotulo": int(rot[i]) if rot is not None else None} for i in fora]}


anos = df.ano.to_numpy()
out = {
    "metodo": {"quartis": "interpolação linear (tipo 7 de Hyndman-Fan; padrão do numpy e QUARTIL.INC do Excel)",
               "bigodes": "Tukey, 1,5 x IIQ", "desvio_padrao": "amostral (n-1)", "moda_vazia": "nenhum valor se repete"},
    "dezenas_agrupadas": {**desc(pool), "teorico": {"media": 30.5, "mediana": 30.5, "desvio_padrao": r((3599 / 12) ** .5),
                                                 "q1": 15.75, "q3": 45.25}},
    "frequencia_por_dezena": {**desc(freq, np.arange(1, 61)), "teorico": {"media": 1.8, "desvio_padrao": r(1.62 ** .5)}},
    "soma_por_sorteio": {**desc(soma, anos), "teorico": {"media": 183, "desvio_padrao": r((6 * 3599 / 12 * 54 / 59) ** .5)}},
    "posicoes": {f"d{i}": {**desc(D[:, i - 1], anos), "teorico": {
        "media": r(i * 61 / 7), "desvio_padrao": r((i * (7 - i) * 61 * 54 / 392) ** .5)}} for i in range(1, 7)}}
(AQ / "descritivas.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))

AZ, CZ, TX, T2 = "#0a6b45", "#b9b8b3", "#333333", "#666666"
plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "font.size": 12, "text.color": TX, "axes.labelcolor": TX,
                     "xtick.color": T2, "ytick.color": T2, "axes.edgecolor": CZ, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white", "axes.axisbelow": True})
f1 = lambda v: f"{v:.2f}".rstrip("0").rstrip(".").replace(".", ",")
cx = dict(patch_artist=True, showfliers=False, boxprops=dict(facecolor="#d9ebe1", edgecolor=AZ, lw=1.8),
          whiskerprops=dict(color=AZ, lw=1.8), capprops=dict(color=AZ, lw=1.8), medianprops=dict(color=AZ, lw=3.5))
g = np.random.default_rng(3)


def titulo(fig, t, s):
    fig.text(.05, .95, t, size=17, weight="bold", va="top"); fig.text(.05, .885, s, size=12, color=T2, va="top")


# 1. boxplot das 108 dezenas
d = out["dezenas_agrupadas"]
fig, ax = plt.subplots(figsize=(11, 6)); fig.subplots_adjust(.05, .12, .97, .80)
titulo(fig, "Os 108 números sorteados na Mega da Virada (2008 a 2025)",
       "Metade dos números está dentro da caixa. Cada ponto cinza é um número sorteado.")
ax.boxplot(pool, orientation="horizontal", positions=[1], widths=.42, **cx)
ax.scatter(pool, .48 + g.uniform(-.11, .11, len(pool)), s=26, color="#8f8e89", alpha=.6, lw=0)
ax.scatter(d["media"], 1, marker="D", s=75, color="white", edgecolor=TX, lw=1.8, zorder=5)
for v, n, y in ((d["min"], "Mínimo", 1.13), (d["q1"], "1º quartil (Q1)", 1.24), (d["q3"], "3º quartil (Q3)", 1.24),
                (d["max"], "Máximo", 1.13)):
    ax.text(v, y, f"{n}\n{f1(v)}", ha="center", va="bottom", linespacing=1.4)
sg = 1 if d["mediana"] > d["media"] else -1
for v, n, k in ((d["mediana"], "Mediana", sg), (d["media"], "Média", -sg)):
    ax.annotate(f"{n}\n{f1(v)}", (v, 1.215 if n == "Mediana" else 1.06), (v + k * 4.5, 1.42), ha="center", va="bottom",
                linespacing=1.4, weight="bold", arrowprops=dict(arrowstyle="-", color=T2, lw=1))
ax.set(xlim=(-1.5, 62.5), ylim=(.3, 1.7), yticks=[], xticks=[1, 10, 20, 30, 40, 50, 60], xlabel="Número da cartela (1 a 60)")
ax.spines["left"].set_visible(False)
fig.savefig(AQ / "boxplot_dezenas.png", dpi=200); plt.close(fig)

# 2. posições
fig, ax = plt.subplots(figsize=(11, 7)); fig.subplots_adjust(.08, .17, .97, .81)
titulo(fig, "Do menor ao maior número de cada sorteio",
       "As caixas sobem porque os números foram postos em ordem crescente, não por haver um padrão.")
ax.boxplot([D[:, i] for i in range(6)], positions=range(1, 7), widths=.5, **cx)
for i in range(6):
    x = D[:, i]
    ax.scatter(i + 1 + g.uniform(-.13, .13, 18), x, s=22, color="#77766f", alpha=.65, lw=0, zorder=4)
    ax.text(i + 1.29, np.median(x), f1(np.median(x)), va="center", weight="bold")
    for o in out["posicoes"][f"d{i+1}"]["outliers"]:
        ax.annotate(f"{o['valor']} ({o['rotulo']})", (i + 1.15, o["valor"]), (i + 1.2, o["valor"]), va="center", size=11, color=T2)
ax.set(ylim=(0, 62), xlim=(.5, 6.6), yticks=[1, 10, 20, 30, 40, 50, 60], ylabel="Número sorteado")
ax.set_xticks(range(1, 7), ["1º (menor)", "2º", "3º", "4º", "5º", "6º (maior)"]); ax.grid(axis="y", color="#ececea")
fig.text(.08, .035, "Em negrito, a mediana. Pontos: os 18 sorteios. Entre parênteses, o ano de valores fora dos bigodes.",
         size=11, color=T2)
fig.savefig(AQ / "boxplot_posicoes.png", dpi=200); plt.close(fig)

# 3. frequência
fig, ax = plt.subplots(figsize=(15, 6.5)); fig.subplots_adjust(.05, .13, .98, .80)
titulo(fig, "Quantas vezes cada número saiu na Mega da Virada (18 sorteios)",
       "O 10 e o 33 saíram 5 vezes; o 05, 4 vezes. Diferenças desse tamanho são normais no puro acaso.")
ax.bar(range(1, 61), freq, width=.74, color=[AZ if k in (5, 10, 33) else "#a5cdb9" for k in range(1, 61)])
ax.axhline(1.8, color=T2, lw=1.5, ls=(0, (5, 3)))
ax.text(61, 1.86, "Esperado: 1,8", ha="left", va="bottom", color=TX, size=11)
for k in (5, 10, 33):
    ax.text(k, freq[k - 1] + .08, f"{k:02d}", ha="center", va="bottom", weight="bold", size=14)
for k in np.flatnonzero(freq == 0) + 1:
    ax.text(k, .05, "0", ha="center", va="bottom", color=T2, size=11)
ax.set(xlim=(.2, 65.5), ylim=(0, 5.6), yticks=range(6), xlabel="Número da cartela", ylabel="Vezes sorteado")
ax.set_xticks(range(1, 61), [f"{k:02d}" for k in range(1, 61)], size=9.5); ax.tick_params(axis="x", length=0)
ax.grid(axis="y", color="#ececea")
fig.savefig(AQ / "frequencia.png", dpi=200); plt.close(fig)
