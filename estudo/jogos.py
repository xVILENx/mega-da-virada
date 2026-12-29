"""Gera 10 jogos para a Mega da Virada. Uso: python3 jogos.py -> jogos.csv

Jogo 1: as 6 dezenas mais frequentes. Desempate: aparição mais recente; se persistir,
a penúltima aparição mais recente, e assim por diante. Os filtros não alteram este jogo.
Jogos 2 a 10: sorteio com peso igual à frequência, dentro do conjunto de dezenas com 3+
aparições, aceitando só jogos que passam nos filtros de perfil e de diversidade.
Os filtros não aumentam a chance de nenhum jogo: toda combinação tem 1 em 50.063.860.
"""
import csv
import random
from collections import defaultdict
from itertools import combinations
from math import comb
from pathlib import Path

PASTA = Path(__file__).resolve().parent
SEMENTE = 20261228
N_JOGOS, MAX_COMUM, PRECO = 10, 3, 6
TOTAL = comb(60, 6)

with open(PASTA / "resultados.csv", encoding="utf-8") as f:
    passados = {int(r["ano"]): frozenset(int(r[f"d{i}"]) for i in range(1, 7))
                for r in csv.DictReader(f)}
anos = defaultdict(list)
for ano in sorted(passados, reverse=True):
    for d in passados[ano]:
        anos[d].append(ano)  # do mais recente ao mais antigo
freq = {d: len(a) for d, a in anos.items()}
POOL = sorted(d for d in freq if freq[d] >= 3)


def quantil(contagem, q):
    """Menor valor cuja probabilidade acumulada chega a q."""
    acum = 0
    for v in sorted(contagem):
        acum += contagem[v]
        if acum >= q * TOTAL:
            return v


# Distribuição exata da soma em um sorteio justo
dp = [defaultdict(int) for _ in range(7)]
dp[0][0] = 1
for d in range(1, 61):
    for k in range(6, 0, -1):
        for s, c in list(dp[k - 1].items()):
            dp[k][s + d] += c
SOMA_MIN, SOMA_MAX = quantil(dp[6], 0.10), quantil(dp[6], 0.90)
# Distribuição exata da amplitude (maior menos menor)
AMPL_MIN = quantil({a: (60 - a) * comb(a - 1, 4) for a in range(5, 60)}, 0.10)


def falhas(jogo):
    j = sorted(jogo)
    f = []
    if not SOMA_MIN <= sum(j) <= SOMA_MAX:
        f.append("soma")
    if not 2 <= sum(d % 2 == 0 for d in j) <= 4:
        f.append("pares")
    if not 2 <= sum(d <= 30 for d in j) <= 4:
        f.append("baixos")
    if j[-1] - j[0] < AMPL_MIN:
        f.append("amplitude")
    if any(j[i + 2] - j[i] == 2 for i in range(4)):
        f.append("tres_seguidos")
    return f


def gerar():
    principal = frozenset(sorted(anos, key=lambda d: (freq[d], anos[d]), reverse=True)[:6])
    rng = random.Random(SEMENTE)
    while True:
        jogos = [principal]
        for _ in range(5000):
            # amostragem ponderada sem reposição (Efraimidis-Spirakis)
            j = frozenset(sorted(POOL, key=lambda d: rng.random() ** (1 / freq[d]))[-6:])
            if (not falhas(j) and j not in passados.values()
                    and all(len(j & o) <= MAX_COMUM for o in jogos)):
                jogos.append(j)
                if len(jogos) == N_JOGOS:
                    break
        if len(jogos) == N_JOGOS and set().union(*jogos) == set(POOL):
            return jogos


def prob_exata(jogos, minimo):
    """P(algum jogo acertar >= minimo): soma exata pela parte do sorteio que cai no POOL."""
    fora = 60 - len(POOL)
    casos = sum(comb(fora, 6 - k) for k in range(minimo, 7) for s in combinations(POOL, k)
                if any(len(j.intersection(s)) >= minimo for j in jogos))
    return casos, casos / TOTAL


if __name__ == "__main__":
    jogos = gerar()
    with open(PASTA / "jogos.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("jogo,d1,d2,d3,d4,d5,d6,soma,pares,baixos_1a30,amplitude,tipo,filtros_violados".split(","))
        for i, j in enumerate(jogos, 1):
            s = sorted(j)
            w.writerow([i, *s, sum(s), sum(d % 2 == 0 for d in s), sum(d <= 30 for d in s),
                        s[-1] - s[0], "principal" if i == 1 else "ponderado", ";".join(falhas(j))])
    print(f"soma {SOMA_MIN} a {SOMA_MAX}; amplitude minima {AMPL_MIN}; custo R$ {N_JOGOS * PRECO}")
    for nome, m in (("sena", 6), ("quina+", 5), ("quadra+", 4)):
        c, p = prob_exata(jogos, m)
        c1, p1 = prob_exata(jogos[:1], m)
        print(f"{nome}: {c} casos, 1 em {1 / p:,.1f} ({p:.6%}); um jogo so: 1 em {1 / p1:,.1f}")
