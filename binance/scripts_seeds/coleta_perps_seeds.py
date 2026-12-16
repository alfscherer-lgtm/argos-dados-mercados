#!/usr/bin/env python3
"""Somente leitura, dados PUBLICOS (data.binance.vision, arquivos de futuros USDT-M). Sem chave, sem ordens,
so biblioteca padrao. Para cada seed de saida_seeds/seeds_pos_listagem.json: o perpetuo existia na abertura do Spot?
Simula venda a descoberto no perpetuo (entrada = fecho do minuto 15 do Spot), stop +S, saida 24h, com funding real.
Uso: python3 -I coleta_perps_seeds.py <pasta saida_seeds>   -> grava <pasta>/perps_seeds.json"""
import json, sys, os, io, zipfile, csv, time, datetime as dt, urllib.request, urllib.error, urllib.parse
D = sys.argv[1]; L = json.load(open(os.path.join(D, "seeds_pos_listagem.json")))
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/120"}
BASE = "https://data.binance.vision/data/futures/um"
LOG = open(os.path.join(D, "log_perps.txt"), "a")
def zcsv(url):
    try:
        req = urllib.request.Request(urllib.parse.quote(url, safe=":/%"), headers=UA)
        with urllib.request.urlopen(req, timeout=60) as r: b = r.read()
    except urllib.error.HTTPError as e:
        LOG.write(f"HTTP {e.code} {url}\n"); return []
    except Exception as e:
        LOG.write(f"ERR {e} {url}\n"); return []
    z = zipfile.ZipFile(io.BytesIO(b)); rows = list(csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))))
    return [r for r in rows if r and r[0][:1].isdigit()]
def meses(t0, n=2):
    d = dt.datetime.fromtimestamp(t0 / 1000, dt.timezone.utc); out = []
    y, m = d.year, d.month
    for _ in range(n):
        out.append(f"{y}-{m:02d}"); m += 1
        if m == 13: y, m = y + 1, 1
    return out
def dias(t0, n):
    d = dt.datetime.fromtimestamp(t0 / 1000, dt.timezone.utc).date()
    return [(d + dt.timedelta(days=i)).isoformat() for i in range(-1, n)]
def klines_1m(sym, t0):
    rows = []
    for ym in meses(t0):
        rows += zcsv(f"{BASE}/monthly/klines/{sym}/1m/{sym}-1m-{ym}.zip"); time.sleep(0.2)
    if not any(int(r[0]) >= t0 for r in rows):   # mes corrente: arquivos diarios
        for d in dias(t0, 3):
            rows += zcsv(f"{BASE}/daily/klines/{sym}/1m/{sym}-1m-{d}.zip"); time.sleep(0.2)
    return sorted({int(r[0]): r for r in rows}.values(), key=lambda r: int(r[0]))
def funding(sym, t0):
    rows = []
    for ym in meses(t0):
        rows += zcsv(f"{BASE}/monthly/fundingRate/{sym}/{sym}-fundingRate-{ym}.zip"); time.sleep(0.2)
    return sorted({int(r[0]): float(r[2]) for r in rows}.items())
out = []
for e in L:
    sym = e["sym"]; t0 = e["listagem_ms"]; t15 = t0 + 15 * 60000; t24 = t0 + 24 * 3600000
    k = klines_1m(sym, t0)
    res = {"sym": sym, "listagem_spot_ms": t0, "perp_1a_vela_ms": int(k[0][0]) if k else None}
    if k:
        res["perp_antes_do_spot_min"] = (t0 - int(k[0][0])) / 60000
        ent = [r for r in k if int(r[0]) == t15 - 60000]   # vela que fecha no minuto 15
        if ent:
            pe = float(ent[0][4]); res["perp_preco_m15"] = pe
            jan = [r for r in k if t15 <= int(r[0]) < t24]
            for S in (0.15, 0.30, 0.50):
                ret = None
                for r in jan:
                    if float(r[2]) >= pe * (1 + S): ret = -S; break
                if ret is None and jan: ret = -(float(jan[-1][4]) / pe - 1)
                res[f"short_stop{int(S*100)}_bruto"] = ret
            f = funding(sym, t0)
            fw = [x for t, x in f if t15 <= t < t24]
            res["funding_24h_soma"] = sum(fw) if f else None   # positivo = vendido RECEBE
            res["funding_24h_n"] = len(fw)
            res["funding_max_abs"] = max((abs(x) for x in fw), default=None)
    out.append(res); print(sym, {kk: res.get(kk) for kk in ("perp_antes_do_spot_min", "short_stop30_bruto", "funding_24h_soma")}, flush=True)
json.dump(out, open(os.path.join(D, "perps_seeds.json"), "w"), ensure_ascii=False, indent=1)
print("perps com vela no minuto 15:", sum(1 for r in out if r.get("perp_preco_m15")), "de", len(out))
