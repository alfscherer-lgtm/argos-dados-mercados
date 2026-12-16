#!/usr/bin/env python3
"""Analise robusta (mediana, MAD, percentis, bootstrap) da saida de coleta_seeds_binance.py.
Uso: python3 -I analise_seeds.py <pasta saida_seeds>"""
import json, sys, os, random, statistics as st, glob, datetime as dt
D = sys.argv[1]; random.seed(7)
L = json.load(open(os.path.join(D, "seeds_pos_listagem.json")))
B = json.load(open(os.path.join(D, "seeds_livro_agora.json")))
def pct(x, q):
    x = sorted(x); k = (len(x) - 1) * q; f = int(k); c = min(f + 1, len(x) - 1); return x[f] + (x[c] - x[f]) * (k - f)
def boot_med(x, n=4000):
    m = sorted(st.median(random.choices(x, k=len(x))) for _ in range(n)); return m[int(.05 * n)], m[int(.95 * n)]
def resumo(nome, x):
    x = [v for v in x if v is not None]
    if len(x) < 5: return f"{nome}: n={len(x)} (poucos)"
    med = st.median(x); mad = st.median([abs(v - med) for v in x]); lo, hi = boot_med(x)
    neg = sum(v < 0 for v in x) / len(x)
    return (f"{nome}: n={len(x)} mediana={med:+.1%} IC90%[{lo:+.1%},{hi:+.1%}] MAD={mad:.1%} "
            f"p10={pct(x,.1):+.1%} p25={pct(x,.25):+.1%} p75={pct(x,.75):+.1%} p90={pct(x,.9):+.1%} neg={neg:.0%}")
print("== Universo:", len(L), "tokens; anos de listagem:",
      {y: sum(1 for e in L if dt.datetime.utcfromtimestamp(e['listagem_ms']/1000).year == y) for y in range(2023, 2027)})
print("status hoje:", {s: sum(1 for e in L if e['status_hoje'] == s) for s in set(e['status_hoje'] for e in L)})
print("\n== Retorno desde a 1a negociacao (preco de abertura do 1o minuto)")
for k in ["r_1m", "r_15m", "r_1h", "r_4h", "r_24h", "r_7d", "r_30d", "r_90d", "r_180d"]:
    print(resumo(k, [e.get(k) for e in L]))
print("\n== Ajustado ao BTC (r - r_btc)")
for k, b in [("r_24h", "btc_24h"), ("r_7d", "btc_7d"), ("r_30d", "btc_30d")]:
    print(resumo(k + "_adj", [e[k] - e[b] for e in L if e.get(k) is not None and e.get(b) is not None]))
print("\n== Entrada no fecho do minuto 15")
for k in ["e15_r_1h", "e15_r_4h", "e15_r_24h", "e15_r_7d", "e15_r_30d"]:
    print(resumo(k, [e.get(k) for e in L]))
print("\n== Primeiras 24h")
print(resumo("maxima_24h_sobre_p0", [e["max24_sobre_p0"] for e in L]))
print(resumo("minima_24h_sobre_p0", [e["min24_sobre_p0"] for e in L]))
pm = [e["minuto_do_pico"] for e in L]; print("minuto do pico: mediana", st.median(pm), "p25", pct(pm, .25), "p75", pct(pm, .75),
      "| pico nos 1os 5 min:", f"{sum(p < 5 for p in pm)/len(pm):.0%}")
print("volume 1a hora (USDT) mediana", f"{st.median([e['qv_1h_usdt'] for e in L]):,.0f}",
      "| 24h", f"{st.median([e['qv_24h_usdt'] for e in L]):,.0f}")
print(resumo("taker_buy_1h", [e["taker_buy_1h"] for e in L]))
an = [(e["listagem_ms"] - e["anuncio_ms"]) / 3.6e6 for e in L if e.get("anuncio_ms")]
an = [a for a in an if 0 < a < 24 * 30]
if an: print("horas entre anuncio e 1a negociacao: mediana", f"{st.median(an):.1f}", "p10", f"{pct(an,.1):.1f}", "p90", f"{pct(an,.9):.1f}", "n", len(an))
print("\n== Livro agora (seeds em negociacao)", len(B))
for k in ["spread_bps", "compra_25_bps", "venda_25_bps", "compra_100_bps", "venda_100_bps", "compra_250_bps", "venda_250_bps", "compra_1000_bps", "venda_1000_bps"]:
    x = [b[k] for b in B if b.get(k) is not None]
    if x: print(f"{k}: mediana {st.median(x):.1f} bps p75 {pct(x,.75):.1f} p90 {pct(x,.9):.1f} max {max(x):.1f} (n={len(x)})")
x = [b["prof_1pct_venda_usdt"] for b in B]; print("profundidade 1% venda (USDT): mediana", f"{st.median(x):,.0f}", "p10", f"{pct(x,.1):,.0f}") if x else None
x = [b["qv_24h_atual"] for b in B if b.get("qv_24h_atual")]; print("volume 24h atual (USDT): mediana", f"{st.median(x):,.0f}") if x else None

# Regras simples sobre as series de 1 min das 24h iniciais (custo ida e volta: taxa 0,075%x2 + 2x meio-spread/impacto)
def simula(serie, i_ent, alvo, stop, tmax, custo):
    pe = float(serie[i_ent][4])
    for j in range(i_ent + 1, min(i_ent + 1 + tmax, len(serie))):
        h, l = float(serie[j][2]), float(serie[j][3])
        if l <= pe * (1 + stop): return stop - custo          # conservador: stop antes do alvo no mesmo minuto
        if h >= pe * (1 + alvo): return alvo - custo
    j = min(i_ent + tmax, len(serie) - 1); return float(serie[j][4]) / pe - 1 - custo
custo = 0.0015 + 0.0030   # taxas + ~30 bps de spread/impacto ida e volta (ajustar ao livro medido)
reg = {"A_listagem_m15_8/6/15": [], "B_volume2x_taker60_8/6/15": [], "C_caixa": []}
for f in glob.glob(os.path.join(D, "m1_*.json")):
    s = json.load(open(f))
    if len(s) < 120: continue
    reg["A_listagem_m15_8/6/15"].append(simula(s, 14, .08, -.06, 15, custo))
    ult = -999
    for i in range(60, len(s) - 16):
        if i - ult < 60: continue
        v = [float(k[5]) for k in s[i - 60:i]]; m = st.median(v)
        qv, tb = float(s[i][5]), float(s[i][6])
        if m > 0 and qv >= 2 * m and qv > 0 and tb / qv >= .6 and float(s[i][4]) > float(s[i][1]):
            reg["B_volume2x_taker60_8/6/15"].append(simula(s, i, .08, -.06, 15, custo)); ult = i
print("\n== Regras exploratorias nas 24h iniciais (custo ida e volta", f"{custo:.2%})")
for k, x in reg.items():
    if x: print(resumo(k, x), "| media", f"{st.mean(x):+.2%}", "| acerto", f"{sum(v>0 for v in x)/len(x):.0%}")
