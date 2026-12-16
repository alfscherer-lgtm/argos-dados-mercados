#!/usr/bin/env python3
"""Somente leitura, arquivos PUBLICOS data.binance.vision. Velas de 5 min dos perpetuos USDT-M (e funding)
das seeds, jun-nov/2026. Sem chave, sem ordens, so biblioteca padrao.
Uso: python3 -I coleta_intraday_seeds.py <pasta saida_seeds>  -> <pasta>/intraday/<SYM>.csv.gz e funding_<SYM>.csv.gz"""
import json, sys, os, io, zipfile, csv, gzip, time, urllib.request, urllib.error, urllib.parse
D = sys.argv[1]; L = json.load(open(os.path.join(D, "seeds_pos_listagem.json")))
OUT = os.path.join(D, "intraday"); os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/120"}
B = "https://data.binance.vision/data/futures/um/monthly"
MESES = ["2026-06", "2026-07", "2026-08", "2026-09", "2026-10", "2026-11"]
LOG = open(os.path.join(D, "log_intraday.txt"), "a")
def zrows(url):
    try:
        req = urllib.request.Request(urllib.parse.quote(url, safe=":/%"), headers=UA)
        with urllib.request.urlopen(req, timeout=90) as r: b = r.read()
    except urllib.error.HTTPError as e:
        LOG.write(f"HTTP {e.code} {url}\n"); return []
    except Exception as e:
        LOG.write(f"ERR {e} {url}\n"); return []
    z = zipfile.ZipFile(io.BytesIO(b))
    return [r for r in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))) if r and r[0][:1].isdigit()]
n = 0
for e in L:
    s = e["sym"]; rows = []; fr = []
    for m in MESES:
        rows += zrows(f"{B}/klines/{s}/5m/{s}-5m-{m}.zip"); fr += zrows(f"{B}/fundingRate/{s}/{s}-fundingRate-{m}.zip"); time.sleep(0.1)
    if not rows: continue
    with gzip.open(os.path.join(OUT, f"{s}.csv.gz"), "wt") as f:   # t,o,h,l,c,quote_vol,taker_buy_quote,trades
        for r in rows: f.write(f"{r[0]},{r[1]},{r[2]},{r[3]},{r[4]},{r[7]},{r[10]},{r[8]}\n")
    with gzip.open(os.path.join(OUT, f"funding_{s}.csv.gz"), "wt") as f:
        for r in fr: f.write(f"{r[0]},{r[2]}\n")
    n += 1; print(s, len(rows), flush=True)
print("simbolos com perpetuo:", n)
