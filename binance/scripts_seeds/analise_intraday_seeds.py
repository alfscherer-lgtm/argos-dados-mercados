#!/usr/bin/env python3
"""Heuristicas de curto prazo nos perpetuos das seeds de maior volume do dia (5 min). Grade FIXA definida antes de ver os dados:
4 sinais x 2 limiares x 2 saidas x 2 prazos = 32 configuracoes. Escolha no TREINO (jun-ago/2026), leitura no TESTE (set-nov/2026).
Entrada na abertura da vela seguinte ao sinal; stop antes do alvo na mesma vela (conservador); 1 posicao por simbolo; pausa de 2 h.
Custo: 0,05% taxa x2 + 0,10% deslizamento x2 = 0,30% ida e volta + funding real.
Uso: python3 -I analise_intraday_seeds.py <pasta intraday>"""
import sys, os, gzip, glob, statistics as st, random, datetime as dt, json
from collections import defaultdict
D = sys.argv[1]; random.seed(11)
S = {}; F = {}
for f in glob.glob(os.path.join(D, "*.csv.gz")):
    nm = os.path.basename(f)[:-7]
    if nm.startswith("funding_"):
        F[nm[8:]] = {int(a): float(b) for a, b in (l.strip().split(",") for l in gzip.open(f, "rt") if l.strip())}
    else:
        S[nm] = [tuple(float(x) for x in l.split(",")) for l in gzip.open(f, "rt") if l.strip()]
DAY = 86400000
vol_dia = defaultdict(dict)
for s, rows in S.items():
    for r in rows: vol_dia[int(r[0]) // DAY][s] = vol_dia[int(r[0]) // DAY].get(s, 0) + r[5]
top = {d + 1: set(sorted(v, key=lambda s: -v[s])[:10]) for d, v in vol_dia.items()}
CUSTO = 0.003
SINAIS = {"S1_estica_vende": (+1, -1, False), "S2_rompe_compra": (+1, +1, True),
          "S3_queda_vende": (-1, -1, False), "S4_panico_compra": (-1, +1, False)}
GRADE = [(sn, X, ex, H) for sn in SINAIS for X in (0.05, 0.10) for ex in (0.03, 0.05) for H in (12, 48)]
def roda(cfg):
    sn, X, ex, H = cfg; dirsig, lado, usa_taker = SINAIS[sn]; trades = []
    for s, rows in S.items():
        fu = F.get(s, {}); livre = 0; n = len(rows)
        for i in range(288, n - 1):
            t = int(rows[i][0])
            if t < livre or s not in top.get(t // DAY, ()): continue
            c = rows[i][4]; r1h = c / rows[i - 12][4] - 1
            if dirsig * r1h < X: continue
            med = st.median(r[5] for r in rows[i - 288:i:4])
            if med <= 0 or rows[i][5] < 3 * med * 1: continue
            if usa_taker and (rows[i][6] / rows[i][5] if rows[i][5] else 0) < 0.55: continue
            pe = rows[i + 1][1]; ret = None; j = i + 1
            for j in range(i + 1, min(i + 1 + H, n)):
                h, l = rows[j][2], rows[j][3]
                fav = (h / pe - 1) if lado > 0 else (1 - l / pe); adv = (1 - l / pe) if lado > 0 else (h / pe - 1)
                if adv >= ex: ret = -ex; break
                if fav >= ex: ret = ex; break
            if ret is None: ret = lado * (rows[j][4] / pe - 1)
            t_out = int(rows[j][0]) + 300000
            fund = sum(v for tf, v in fu.items() if t <= tf < t_out) * (-lado)   # vendido recebe funding positivo
            trades.append((t, s, ret - CUSTO + fund)); livre = t_out + 2 * 3600000
    return trades
def corte(tr, a, b): return [x for x in tr if a <= x[0] < b]
ms = lambda y, m, d=1: int(dt.datetime(y, m, d, tzinfo=dt.timezone.utc).timestamp() * 1000)
TR, TE = (ms(2026, 6, 1), ms(2026, 9, 1)), (ms(2026, 9, 1), ms(2026, 12, 1))
def resumo(tr, dias):
    if not tr: return {"n": 0}
    r = [x[2] for x in tr]; por_dia = defaultdict(float)
    for t, s, v in tr: por_dia[t // DAY] += v
    serie = [por_dia.get(d, 0.0) for d in dias]
    bs = sorted(st.mean(random.choices(serie, k=len(serie))) for _ in range(2000))
    return {"n": len(r), "por_dia": len(r) / len(dias), "media": st.mean(r), "mediana": st.median(r),
            "acerto": sum(v > 0 for v in r) / len(r), "p10": sorted(r)[len(r) // 10],
            "lucro_dia_lote1": st.mean(serie), "ic90_dia": (bs[100], bs[1900])}
dias = lambda a, b: list(range(a // DAY, b // DAY))
out = []
for cfg in GRADE:
    tr = roda(cfg)
    out.append({"cfg": cfg, "treino": resumo(corte(tr, *TR), dias(*TR)), "teste": resumo(corte(tr, *TE), dias(*TE))})
    o = out[-1]; a, b = o["treino"], o["teste"]
    print(cfg, "| TREINO n", a["n"], f"media {a.get('media',0):+.2%}", "| TESTE n", b["n"],
          f"por dia {b.get('por_dia',0):.1f} media {b.get('media',0):+.2%} acerto {b.get('acerto',0):.0%} lucro/dia (lote=1) {b.get('lucro_dia_lote1',0):+.3f} IC90 {tuple(round(v,3) for v in b.get('ic90_dia',(0,0)))}", flush=True)
ok = [o for o in out if o["treino"]["n"] >= 100]
best = max(ok, key=lambda o: o["treino"]["media"]) if ok else None
print("\nESCOLHIDA NO TREINO:", best and best["cfg"], "\nTESTE:", best and best["teste"])
json.dump(out, open(os.path.join(D, "..", "resultado_intraday.json"), "w"), default=str, indent=1)
