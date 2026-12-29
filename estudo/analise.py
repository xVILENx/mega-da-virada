#!/usr/bin/env python3
"""Mega da Virada: análise estatística reprodutível. Uso: python3 analise.py -> analise.json

Convenções
- H0: em cada sorteio, 6 dezenas distintas de 1..60, equiprováveis, sorteios independentes.
- p-valor Monte Carlo = (k+1)/(N+1). "superior": P(T>=obs).
  "bilateral": min(1, 2*min(p_superior, p_inferior)), empates contados nas duas caudas.
- A família de Benjamini-Hochberg (BH) reúne os testes das seções 2 e 3 que estão em "testes".
  As repetições por defasagem (1 a 5 anos) são exploratórias e ficam fora da família.
- No backtest, "frios" e "atrasados" coincidem: sempre há 6 ou mais dezenas nunca sorteadas,
  e as duas regras escolhem entre elas. Contam como uma só evidência.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from scipy.special import gammaln
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from statsmodels.stats.multitest import multipletests

AQUI = Path(__file__).resolve().parent
SEED, N_MC, N_PERM, CHUNK = 20261228, 200_000, 200_000, 5_000
IU = np.triu_indices(6, 1)


def rng(k):
    return np.random.default_rng([SEED, k])


def sortear(g, *shape):
    """Sorteios sem reposição: posições dos 6 menores de 60 uniformes, em ordem crescente."""
    return np.sort(np.argpartition(g.random((*shape, 60)), 5, axis=-1)[..., :6] + 1, axis=-1)


def onehot(d):
    m = np.zeros((*d.shape[:-1], 61), dtype=np.int16)
    np.put_along_axis(m, d, 1, axis=-1)
    return m[..., 1:]


def estatisticas(d):
    """d: (S, n, 6) ordenado -> dict de vetores (S,)."""
    S, n, _ = d.shape
    m = onehot(d)
    f = m.sum(1)
    e = n / 10
    dec = f.reshape(S, 6, 10).sum(2)
    pares = (d[..., IU[0]] * 61 + d[..., IU[1]]).reshape(S, -1)
    cont = np.bincount((pares + np.arange(S)[:, None] * 3721).ravel(),
                       minlength=S * 3721).reshape(S, 3721)
    return {
        "qui2_uniformidade": ((f - e) ** 2 / e).sum(1),
        "frequencia_maxima": f.max(1),
        "nunca_sorteados": (f == 0).sum(1),
        "repeticoes_ano_seguinte": (m[:, 1:] * m[:, :-1]).sum((1, 2)),
        "pares_de_numeros_vizinhos": (np.diff(d, axis=-1) == 1).sum((1, 2)),
        "total_de_pares_(even)": (d % 2 == 0).sum((1, 2)),
        "total_baixos_1a30": (d <= 30).sum((1, 2)),
        "qui2_dezenas_1-10..51-60": ((dec - n) ** 2 / n).sum(1),
        "soma_media": d.sum(2).mean(1),
        "amplitude_media": (d[..., -1] - d[..., 0]).mean(1),
        "dupla_mais_frequente": cont.max(1),
    }, np.stack([(f == k).sum(1) for k in range(4)] + [(f >= 4).sum(1)], 1)


CAUDA = {k: "superior" for k in ("qui2_uniformidade", "frequencia_maxima",
                                 "qui2_dezenas_1-10..51-60", "dupla_mais_frequente")}


def pval(obs, sim, cauda):
    eps = 1e-9
    sup = (np.sum(sim >= obs - eps) + 1) / (len(sim) + 1)
    inf = (np.sum(sim <= obs + eps) + 1) / (len(sim) + 1)
    return float(sup if cauda == "superior" else min(1, 2 * min(sup, inf)))


def linha(obs, sim, cauda, metodo):
    return {"observado": float(obs), "esperado": float(np.mean(sim)),
            "faixa95_acaso": [float(x) for x in np.quantile(sim, [.025, .975])],
            "cauda": cauda, "p": pval(obs, sim, cauda), "metodo": metodo}


# ---------- 3. temporal ----------
def temporais(ordem, m, somas):
    """ordem: (P, n) permutações da ordem dos anos."""
    n = m.shape[0]
    x = somas[ordem]
    t = np.arange(n) - (n - 1) / 2
    z = x - x.mean(1, keepdims=True)
    var = (z ** 2).sum(1)
    rk = stats.rankdata(somas)[ordem]
    rz = rk - rk.mean(1, keepdims=True)
    acima = x > np.median(somas)
    ov = m @ m.T
    meio = n // 2
    a = m[ordem[:, :meio]].sum(1).astype(float)
    b = m[ordem[:, meio:]].sum(1).astype(float)
    a -= a.mean(1, keepdims=True); b -= b.mean(1, keepdims=True)
    # intervalo médio entre aparições sucessivas da mesma dezena
    pos = np.argsort(ordem, axis=1)            # posição de cada sorteio na nova ordem
    ini, fim, k = np.full((len(ordem), 60), 99), np.full((len(ordem), 60), -1), m.sum(0)
    for j in range(60):
        q = np.flatnonzero(m[:, j])
        if len(q):
            ini[:, j], fim[:, j] = pos[:, q].min(1), pos[:, q].max(1)
    r = k >= 2
    out = {
        "tendencia_da_soma_por_ano": (z * t).sum(1) / (t ** 2).sum(),
        "spearman_soma_x_ano": (rz * t).sum(1) / np.sqrt((rz ** 2).sum(1) * (t ** 2).sum()),
        "autocorrelacao_lag1_da_soma": (z[:, 1:] * z[:, :-1]).sum(1) / var,
        "sequencias_(runs)_da_soma": 1 + (acima[:, 1:] != acima[:, :-1]).sum(1),
        "intervalo_medio_entre_aparicoes": (fim - ini)[:, r].sum(1) / (k[r] - 1).sum(),
        "correlacao_freq_1a_x_2a_metade": (a * b).sum(1) / np.sqrt((a**2).sum(1) * (b**2).sum(1)),
    }
    lags = {str(L): ov[ordem[:, L:], ordem[:, :-L]].sum(1) for L in range(1, 6)}
    return out, lags


# ---------- 5. backtest ----------
def cartela(score):
    """Prob. de cada dezena entrar no top 6, desempatando ao acaso (média exata dos empates)."""
    s = np.round(score, 10)
    corte = np.sort(s)[-6]
    q = (s > corte).astype(float)
    emp = s == corte
    q[emp] = (6 - q.sum()) / emp.sum()
    return q


def atributos(m, t):
    """Só usa sorteios 0..t-1."""
    h = m[:t]
    ult = np.where(h.any(0), t - (t - 1 - h[::-1].argmax(0)), t + 1)
    return np.column_stack([h.mean(0), ult, h[-5:].sum(0), h[-1]])


def backtest(m, anos, ini, semente):
    n = len(m)
    nomes = ["quentes", "frios", "atrasados", "regressao_logistica", "random_forest"]
    Q, prob = {k: [] for k in nomes}, {k: [] for k in nomes[3:]}
    for t in range(ini, n):
        h = m[:t]
        X = atributos(m, t)
        Xt = np.vstack([atributos(m, s) for s in range(1, t)])
        yt = np.concatenate([m[s] for s in range(1, t)])
        Q["quentes"].append(cartela(h.sum(0)))
        Q["frios"].append(cartela(-h.sum(0)))
        Q["atrasados"].append(cartela(X[:, 1]))
        for nome, mod in (("regressao_logistica", make_pipeline(StandardScaler(), LogisticRegression())),
                          ("random_forest", RandomForestClassifier(300, min_samples_leaf=20,
                                                                   random_state=SEED, n_jobs=1))):
            p = mod.fit(Xt, yt).predict_proba(X)[:, 1]
            prob[nome].append(p)
            Q[nome].append(cartela(p))
    y = m[ini:]
    g = rng(semente)
    # H0: as cartelas são fixas dado o passado e o sorteio seguinte é independente
    sim = onehot(sortear(g, 50_000, n - ini)).astype(float)
    res = {}
    for k in nomes:
        q = np.array(Q[k])
        ac = (q * y).sum(1)
        nulo = np.einsum("sti,ti->s", sim, q) / len(y)
        bo = ac[g.integers(0, len(ac), (50_000, len(ac)))].mean(1)
        res[k] = {"acertos_medios": float(ac.mean()), "ic95_bootstrap": np.quantile(bo, [.025, .975]).tolist(),
                  "faixa95_acaso": np.quantile(nulo, [.025, .975]).tolist(),
                  "p_bilateral": pval(ac.mean(), nulo, "bilateral"),
                  "acertos_por_ano": {str(a): round(float(v), 3) for a, v in zip(anos[ini:], ac)}}
        if k in prob:
            P = np.clip(np.array(prob[k]), 1e-6, 1 - 1e-6)
            ll = lambda p: float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))
            res[k]["log_loss"] = ll(P)
            res[k]["log_loss_constante_0.1"] = ll(np.full(P.shape, .1))
    adj = multipletests([res[k]["p_bilateral"] for k in nomes], method="fdr_bh")[1]
    for k, a in zip(nomes, adj):
        res[k]["p_bh"] = float(a)
    return {"primeiro_ano_testado": int(anos[ini]), "sorteios_testados": n - ini,
            "esperado_ao_acaso": 0.6, "estrategias": res}


# ---------- análise completa de uma amostra ----------
def analisar(df, k0):
    D = df[[f"d{i}" for i in range(1, 7)]].to_numpy()
    anos = df["ano"].to_numpy()
    n = len(D)
    m = onehot(D).astype(int)
    f = m.sum(0)
    e, cobs = estatisticas(D[None])
    g = rng(k0)
    partes, cats = [], []
    for _ in range(N_MC // CHUNK):
        s, c = estatisticas(sortear(g, CHUNK, n))
        partes.append(s); cats.append(c)
    sim = {k: np.concatenate([p[k] for p in partes]) for k in e}
    cats = np.concatenate(cats)
    testes = {k: linha(e[k][0], sim[k], CAUDA.get(k, "bilateral"), "Monte Carlo") for k in e}
    # checagem do simulador contra valores exatos
    exato = {"nunca_sorteados": 60 * .9 ** n, "repeticoes_ano_seguinte": .6 * (n - 1),
             "pares_de_numeros_vizinhos": .5 * n, "total_de_pares_(even)": 3 * n,
             "total_baixos_1a30": 3 * n, "soma_media": 183., "amplitude_media": 61 * 5 / 7,
             "qui2_uniformidade": 54.}
    for k, v in exato.items():
        assert abs(sim[k].mean() - v) < 5 * sim[k].std() / N_MC ** .5 + 1e-9, (k, sim[k].mean(), v)

    gp = rng(k0 + 1)
    ordens = gp.permuted(np.tile(np.arange(n), (N_PERM, 1)), axis=1)
    so = D.sum(1)
    pt, pl = zip(*(temporais(o, m, so) for o in np.split(ordens, N_PERM // CHUNK)))
    ot, ol = temporais(np.arange(n)[None], m, so)
    for k in ot:
        testes[k] = linha(ot[k][0], np.concatenate([p[k] for p in pt]), "bilateral", "permutação dos anos")
    lags = {L: linha(ol[L][0], np.concatenate([p[L] for p in pl]), "bilateral", "permutação dos anos") for L in ol}
    for (k, v), a in zip(testes.items(), multipletests([v["p"] for v in testes.values()], method="fdr_bh")[1]):
        v["p_bh"] = float(a)

    # 1. dezenas e 4. Bayes
    nomes = ["nunca", "1 vez", "2 vezes", "3 vezes", "4 ou mais"]
    pu = stats.binom.sf(f - 1, n, .1)
    bh = multipletests(pu, method="fdr_bh")[1]
    N = 6 * n
    bay = {}
    for al in (1, 10):
        A, B = al + f, 59 * al + N - f
        bay[al] = (A / (A + B), stats.beta.ppf(.025, A, B), stats.beta.ppf(.975, A, B),
                   stats.beta.sf(1 / 60, A, B))
    dez = []
    for i in range(60):
        q = np.flatnonzero(m[:, i])
        dez.append({"dezena": i + 1, "freq": int(f[i]), "categoria": nomes[min(f[i], 4)],
                    "anos": anos[q].tolist(), "ultimo_ano": int(anos[q[-1]]) if len(q) else None,
                    "sorteios_desde_a_ultima": int(n - 1 - q[-1]) if len(q) else None,
                    "intervalos": np.diff(q).tolist(),
                    "p_individual_superior": float(pu[i]), "p_individual_bh": float(bh[i]),
                    **{f"bayes_alfa{al}": {"prob_por_bola": float(b[0][i]),
                                           "prob_no_sorteio_aprox": float(6 * b[0][i]),
                                           "ic95_no_sorteio_aprox": [float(6 * b[1][i]), float(6 * b[2][i])],
                                           "prob_posterior_acima_do_uniforme": float(b[3][i])}
                       for al, b in bay.items()}})
    categorias = {nm: {"observado": int(cobs[0, k]), "esperado": float(cats[:, k].mean()),
                       "esperado_exato": float(60 * (stats.binom.pmf(k, n, .1) if k < 4 else stats.binom.sf(3, n, .1))),
                       "faixa95_acaso": np.quantile(cats[:, k], [.025, .975]).tolist(),
                       "dezenas": [d["dezena"] for d in dez if d["categoria"] == nm]}
                  for k, nm in enumerate(nomes)}
    # Fator de Bayes: uniforme vs Dirichlet(alfa) na aproximação multinomial
    bf = {}
    for al in (1, 10, 100):
        lm = gammaln(60 * al) - gammaln(60 * al + N) + np.sum(gammaln(al + f) - gammaln(al))
        bf[str(al)] = float(np.exp(-N * np.log(60) - lm))
    cod = pd.Series([(int(a), int(b)) for d in D for x, a in enumerate(d) for b in d[x + 1:]]).value_counts()
    return {
        "n_sorteios": n, "anos": anos.tolist(), "dezenas": dez, "categorias": categorias, "testes": testes,
        "repeticoes_por_defasagem": lags,
        "duplas_mais_frequentes": [{"dupla": list(d), "vezes": int(v)} for d, v in cod.items() if v == cod.max()],
        "repeticoes_entre_anos": {f"{anos[i]}-{anos[i+1]}": (np.flatnonzero(m[i] & m[i + 1]) + 1).tolist()
                                  for i in range(n - 1)},
        "por_ano": [{"ano": int(a), "soma": int(d.sum()), "pares": int((d % 2 == 0).sum()),
                     "baixos": int((d <= 30).sum()), "amplitude": int(d[-1] - d[0])} for a, d in zip(anos, D)],
        "bayes": {"priori": "Dirichlet simétrica, alfa=1 (principal) e alfa=10 (cética)",
                  "aproximacao": "multinomial de 6n bolas com reposição; o sorteio real é sem reposição, "
                                 "logo prob. no sorteio ~ 6*theta e intervalos levemente largos",
                  "fator_bayes_uniforme_sobre_dirichlet": bf},
        "backtest": {f"treino_minimo_{t}": backtest(m, anos, t, k0 + 10 + t) for t in (3, 5, 8)},
    }, sim


# ---------- 6. poder ----------
def poder(sim, n=18, alfa=.05):
    c1 = next(c for c in range(n + 1) if stats.binom.sf(c - 1, n, .1) <= alfa)
    c60 = next(c for c in range(n + 1) if (sim["frequencia_maxima"] >= c).mean() <= alfa)
    qcrit = float(np.quantile(sim["qui2_uniformidade"], 1 - alfa))
    grade = np.arange(.1, 1, .001)
    p80 = lambda c: float(grade[np.argmax(stats.binom.sf(c - 1, n, grade) >= .8)])
    g, tab = rng(900), []
    for p in (.1, .12, .15, .2, .25, .3, .35, .4, .45, .5, .6):
        S = 20_000
        # dezena 1 entra com prob. p; as demais completam a cartela de modo uniforme
        u = g.random((S, n, 60))
        u[..., 0] = np.where(g.random((S, n)) < p, -1, 2)
        fr = onehot(np.argpartition(u, 5, axis=-1)[..., :6] + 1).sum(1)
        tab.append({"prob_real": p, "vezes_o_normal": p / .1,
                    "poder_dezena_pre_escolhida": float((fr[:, 0] >= c1).mean()),
                    "poder_essa_dezena_corrigido_60": float((fr[:, 0] >= c60).mean()),
                    "poder_qui2_global": float((((fr - n / 10) ** 2 / (n / 10)).sum(1) > qcrit).mean())})
    z = stats.norm.ppf(1 - alfa / 60) , stats.norm.ppf(.8)
    nec = {str(p): int(np.ceil(((z[0] * .3 + z[1] * (p * (1 - p)) ** .5) / (p - .1)) ** 2)) for p in (.11, .12, .15, .2)}
    return {"alfa": alfa, "critico_dezena_pre_escolhida": c1, "critico_corrigido_60": c60,
            "prob_minima_poder80_pre_escolhida": p80(c1), "prob_minima_poder80_corrigida": p80(c60),
            "curva": tab, "sorteios_necessarios_poder80_bonferroni60": nec}


def contexto_historico():
    """Contagem da dezena 10 em toda a Mega-Sena (fontes.md, fonte única, concursos 1-3099)."""
    n, k, kv, nv = 3099, 365, 5, 18
    g, mx = rng(950), []
    # frequências totais: aproximação normal com a covariância exata da amostragem sem reposição
    x = g.standard_normal((200_000, 60)); x -= x.mean(1, keepdims=True)
    mx = n * .1 + x.max(1) * np.sqrt(n * .09 * 60 / 59)
    return {"dezena": 10, "vezes": k, "concursos": n, "esperado": n * .1, "taxa": k / n,
            "p_maximo_entre_60_dezenas": float(((mx >= k - .5).sum() + 1) / (len(mx) + 1)),
            "p_dezena_10_fora_da_virada": float(stats.binom.sf(k - kv - 1, n - nv, .1)),
            "nota": "Exploratório, pós-hoc e fora da família BH. Contagem de fonte única, não conferida."}


def main():
    df = pd.read_csv(AQUI / "resultados.csv").sort_values("ano").reset_index(drop=True)
    d = df[[f"d{i}" for i in range(1, 7)]].to_numpy()
    assert len(df) == 18 and (np.diff(d, axis=1) > 0).all() and d.min() >= 1 and d.max() <= 60
    principal, sim = analisar(df, 100)
    sens, _ = analisar(df[df.ano != 2008].reset_index(drop=True), 200)
    out = {"meta": {"semente": SEED, "n_monte_carlo": N_MC, "n_permutacoes": N_PERM, "convencoes": __doc__},
           "principal_18": principal, "sensibilidade_sem_2008": sens,
           "poder_18": poder(sim), "contexto_mega_sena_completa": contexto_historico()}
    (AQUI / "analise.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
