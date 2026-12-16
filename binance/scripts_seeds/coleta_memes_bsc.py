#!/usr/bin/env python3
"""Somente leitura, API PUBLICA e gratuita do GeckoTerminal (sem chave, <=25 chamadas/min).
Amostra de pools NOVAS na BNB Chain (PancakeSwap) e velas de 1 min das primeiras ~16 h de cada uma.
Uso: python3 -I coleta_memes_bsc.py <pasta saida>  -> <pasta>/bsc_pools.json, <pasta>/bsc_ohlcv/<pool>.json"""
import json, sys, os, time, urllib.request, urllib.error
D = sys.argv[1]; os.makedirs(os.path.join(D, "bsc_ohlcv"), exist_ok=True)
H = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/120", "Accept": "application/json"}
G = "https://api.geckoterminal.com/api/v2"
LOG = open(os.path.join(D, "log_bsc.txt"), "a"); ult = [0.0]
def get(path):
    for i in range(4):
        espera = 2.6 - (time.time() - ult[0])
        if espera > 0: time.sleep(espera)
        ult[0] = time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(G + path, headers=H), timeout=30) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            LOG.write(f"HTTP {e.code} {path}\n")
            if e.code == 429: time.sleep(30); continue
            if e.code in (400, 404): return None
        except Exception as e:
            LOG.write(f"ERR {e} {path}\n"); time.sleep(5)
    return None
pools = {}
for p in range(1, 11):
    d = get(f"/networks/bsc/new_pools?page={p}&include=dex,base_token,quote_token")
    for x in (d or {}).get("data", []):
        a = x["attributes"]; rel = x.get("relationships", {})
        pools[x["id"]] = {"addr": a.get("address"), "nome": a.get("name"), "criada": a.get("pool_created_at"),
                          "dex": (rel.get("dex", {}).get("data") or {}).get("id"),
                          "quote": (rel.get("quote_token", {}).get("data") or {}).get("id"),
                          "base": (rel.get("base_token", {}).get("data") or {}).get("id"),
                          "reserva_usd": a.get("reserve_in_usd"), "fdv_usd": a.get("fdv_usd"),
                          "vol_h24": (a.get("volume_usd") or {}).get("h24"),
                          "tx_h24": (a.get("transactions") or {}).get("h24")}
# tambem as pools mais negociadas agora (memes que ja migraram ha mais tempo)
for p in range(1, 6):
    d = get(f"/networks/bsc/trending_pools?page={p}&duration=24h&include=dex")
    for x in (d or {}).get("data", []):
        a = x["attributes"]; rel = x.get("relationships", {})
        pools.setdefault(x["id"], {"addr": a.get("address"), "nome": a.get("name"), "criada": a.get("pool_created_at"),
                                    "dex": (rel.get("dex", {}).get("data") or {}).get("id"), "trending": True,
                                    "reserva_usd": a.get("reserve_in_usd"), "vol_h24": (a.get("volume_usd") or {}).get("h24")})
json.dump(pools, open(os.path.join(D, "bsc_pools.json"), "w"), indent=1)
print("pools:", len(pools), flush=True)
for pid, v in pools.items():
    if not v.get("addr") or "pancakeswap" not in (v.get("dex") or ""): continue
    d = get(f"/networks/bsc/pools/{v['addr']}/ohlcv/minute?aggregate=1&limit=1000&currency=usd")
    lst = (((d or {}).get("data") or {}).get("attributes") or {}).get("ohlcv_list") or []
    json.dump(sorted(lst), open(os.path.join(D, "bsc_ohlcv", f"{v['addr']}.json"), "w"))
    print(v["nome"], len(lst), flush=True)
print("fim")
