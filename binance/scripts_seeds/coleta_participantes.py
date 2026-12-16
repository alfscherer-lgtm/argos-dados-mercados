#!/usr/bin/env python3
"""Somente leitura, dados PUBLICOS e gratuitos, sem chave, sem ordens, so biblioteca padrao.
(1) Binance (data.binance.vision): negocios agregados (aggTrades) de Spot e perpetuo das 8 seeds de maior volume
    em 3 dias de amostra; metricas diarias dos perpetuos (posicoes em aberto, razao comprados/vendidos) de nov/2026.
(2) BNB Chain (GeckoTerminal): ultimos ~300 negocios de cada pool PancakeSwap de saida_bsc/bsc_pools.json (carteira, lado, valor).
(3) DefiLlama: volume e taxas diarios da Four.meme e da PancakeSwap.
Uso: python3 -I coleta_participantes.py <pasta saida_seeds> <pasta saida_bsc>"""
import json, sys, os, io, zipfile, csv, gzip, time, urllib.request, urllib.error, urllib.parse
DS, DB = sys.argv[1], sys.argv[2]; OUT = os.path.join(DS, "participantes"); os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/120", "Accept": "application/json"}
LOG = open(os.path.join(OUT, "log.txt"), "a")
def raw(url, t=90):
    try:
        with urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(url, safe=":/?&=%"), headers=UA), timeout=t) as r: return r.read()
    except urllib.error.HTTPError as e: LOG.write(f"HTTP {e.code} {url}\n")
    except Exception as e: LOG.write(f"ERR {e} {url}\n")
def zrows(url):
    b = raw(url)
    if not b: return []
    z = zipfile.ZipFile(io.BytesIO(b))
    return [r for r in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))) if r and r[0][:1].isdigit()]
# ---- (1) Binance ----
L = json.load(open(os.path.join(DS, "seeds_livro_agora.json")))
top = [x["sym"] for x in sorted(L, key=lambda x: -(x.get("qv_24h_atual") or 0))[:8]]
DIAS = ["2026-11-10", "2026-11-20", "2026-11-30"]
for s in top:
    for d in DIAS:
        for nome, url in (("spot", f"https://data.binance.vision/data/spot/daily/aggTrades/{s}/{s}-aggTrades-{d}.zip"),
                          ("perp", f"https://data.binance.vision/data/futures/um/daily/aggTrades/{s}/{s}-aggTrades-{d}.zip")):
            rows = zrows(url)
            if not rows: continue
            with gzip.open(os.path.join(OUT, f"agg_{nome}_{s}_{d}.csv.gz"), "wt") as f:
                for r in rows:   # spot: id,price,qty,first,last,time,isBuyerMaker ; perp: id,price,qty,first,last,time,isBuyerMaker
                    f.write(f"{r[5]},{r[1]},{r[2]},{r[6]}\n")
            print(nome, s, d, len(rows), flush=True)
    for dd in range(1, 31):
        d = f"2026-11-{dd:02d}"
        rows = zrows(f"https://data.binance.vision/data/futures/um/daily/metrics/{s}/{s}-metrics-{d}.zip")
        if rows:
            with open(os.path.join(OUT, f"metrics_{s}.csv"), "a") as f:
                for r in rows: f.write(",".join(r) + "\n")
        time.sleep(0.05)
json.dump(top, open(os.path.join(OUT, "top8.json"), "w"))
# ---- (3) DefiLlama ----
for slug in ("four.meme", "pancakeswap-amm", "pancakeswap-amm-v3"):
    for kind in ("fees", "dexs"):
        b = raw(f"https://api.llama.fi/summary/{kind}/{slug}?excludeTotalDataChart=false&excludeTotalDataChartBreakdown=true&dataType=dailyVolume" if kind == "dexs" else f"https://api.llama.fi/summary/{kind}/{slug}?excludeTotalDataChartBreakdown=true")
        if b: open(os.path.join(OUT, f"llama_{kind}_{slug}.json"), "wb").write(b)
# ---- (2) GeckoTerminal trades ----
P = json.load(open(os.path.join(DB, "bsc_pools.json"))); ult = 0.0; n = 0
for pid, v in P.items():
    if not v.get("addr") or "pancakeswap" not in (v.get("dex") or ""): continue
    espera = 2.6 - (time.time() - ult)
    if espera > 0: time.sleep(espera)
    ult = time.time()
    b = raw(f"https://api.geckoterminal.com/api/v2/networks/bsc/pools/{v['addr']}/trades", 30)
    if not b: continue
    d = json.loads(b).get("data") or []
    t = [{k: x["attributes"].get(k) for k in ("block_timestamp", "kind", "tx_from_address", "volume_in_usd", "price_to_in_usd", "tx_hash")} for x in d]
    json.dump(t, open(os.path.join(OUT, f"bsc_trades_{v['addr']}.json"), "w")); n += 1
print("fim; pools com negocios:", n)
