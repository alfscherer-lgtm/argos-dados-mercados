#!/usr/bin/env python3
"""GRAVADOR CONTINUO, gratuito, somente leitura de dados PUBLICOS. Sem chave, sem ordens, so biblioteca padrao.
Frente Seeds Binance + memes BNB (2-3 semanas de observacao).
  A) Seeds: a cada 60 s, foto do livro Spot (data-api.binance.vision) das 15 seeds de maior volume
     (spread, impacto de 25/100/250/1000 USDT, profundidade a 1%); lista renovada a cada 6 h.
     Uma vez por dia (03:30 UTC) baixa dos arquivos publicos do dia anterior: aggTrades Spot e perpetuo e
     metricas do perpetuo (posicao em aberto, razoes comprado/vendido) das mesmas 15.
  B) BNB Chain (GeckoTerminal, <= 20 chamadas/min): a cada 3 min le as pools novas; segue as que tem reserva
     >= US$ 5 mil ou sao da Four.meme com >= 10 negocios; grava negocios NOVOS (com carteira) em t+5, 15, 60 min,
     6 h, 16 h e 24 h, e as velas de 1 min em t+16 h. De hora em hora, foto da liquidez (reserva), preco e volume
     das ~200 pools mais negociadas e em alta (ciclo lento de liquidez, ideia do Andre de 14/12).
Saida: <BASE>/AAAA-MM-DD/*.jsonl.gz (append) e <BASE>/estado.json. Teto de disco: para de gravar acima de MAX_GB.
Uso: python3 -I gravador_seeds_bsc.py <BASE> [--uma-volta]"""
import json, sys, os, io, gzip, time, zipfile, csv, shutil, traceback, urllib.request, urllib.error, urllib.parse, datetime as dt
BASE = sys.argv[1]; UMA = "--uma-volta" in sys.argv; os.makedirs(BASE, exist_ok=True)
MAX_GB = 3.0; UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/120", "Accept": "application/json"}
EST = os.path.join(BASE, "estado.json")
est = json.load(open(EST)) if os.path.exists(EST) else {"top": [], "top_ts": 0, "pools": {}, "ult_arquivo": "", "vistos": {}}
def agora(): return time.time()
def dia(): return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
def log(m):
    with open(os.path.join(BASE, "log.txt"), "a") as f: f.write(f"{dt.datetime.now(dt.timezone.utc).isoformat()} {m}\n")
def grava(nome, obj):
    d = os.path.join(BASE, dia()); os.makedirs(d, exist_ok=True)
    with gzip.open(os.path.join(d, nome + ".jsonl.gz"), "at") as f: f.write(json.dumps(obj, separators=(",", ":")) + "\n")
def disco_ok():
    tot = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(BASE) for f in fs) / 1e9
    livre = shutil.disk_usage(BASE).free / 1e9
    if tot > MAX_GB or livre < 5: log(f"PARADO por disco: usado {tot:.2f} GB, livre {livre:.1f} GB"); return False
    return True
def get(url, t=30, bruto=False):
    try:
        with urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(url, safe=":/?&=%,"), headers=UA), timeout=t) as r:
            b = r.read(); return b if bruto else json.loads(b.decode())
    except urllib.error.HTTPError as e:
        log(f"HTTP {e.code} {url[:120]}"); return None
    except Exception as e:
        log(f"ERR {type(e).__name__} {url[:120]}"); return None
# ---------- A) seeds ----------
SEEDS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "seeds_lista.json")
def renova_top():
    syms = json.load(open(SEEDS)); vol = []
    for s in syms:
        t = get(f"https://data-api.binance.vision/api/v3/ticker/24hr?symbol={s}")
        if t and t.get("quoteVolume"): vol.append((float(t["quoteVolume"]), s))
        time.sleep(0.1)
    est["top"] = [s for _, s in sorted(vol, reverse=True)[:15]]; est["top_ts"] = agora(); log(f"top15 {est['top']}")
def foto_livro(s):
    d = get(f"https://data-api.binance.vision/api/v3/depth?symbol={s}&limit=500")
    if not d or not d.get("bids") or not d.get("asks"): return
    b = [(float(p), float(q)) for p, q in d["bids"]]; a = [(float(p), float(q)) for p, q in d["asks"]]
    mid = (b[0][0] + a[0][0]) / 2; o = {"t": int(agora() * 1000), "s": s, "mid": mid, "spr": (a[0][0] - b[0][0]) / mid * 1e4}
    for usd in (25, 100, 250, 1000):
        rest, q = usd, 0.0
        for p, qq in a:
            v = min(rest, p * qq); q += v / p; rest -= v
            if rest <= 1e-9: break
        o[f"c{usd}"] = None if rest > 1e-9 else round(((usd / q) / mid - 1) * 1e4, 2)
        rq, got = usd / mid, 0.0
        for p, qq in b:
            v = min(rq, qq); got += v * p; rq -= v
            if rq <= 1e-12: break
        o[f"v{usd}"] = None if rq > 1e-12 else round((1 - got / usd) * 1e4, 2)
    o["prof_b1"] = round(sum(p * q for p, q in b if p >= mid * 0.99)); o["prof_a1"] = round(sum(p * q for p, q in a if p <= mid * 1.01))
    grava("seeds_livro", o)
def arquivos_dia_anterior():
    ontem = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=1)).strftime("%Y-%m-%d")
    if est["ult_arquivo"] == ontem or dt.datetime.now(dt.timezone.utc).hour * 60 + dt.datetime.now(dt.timezone.utc).minute < 210: return
    FX = [(0, 100), (100, 1e3), (1e3, 1e4), (1e4, 1e5), (1e5, 1e15)]
    for s in est["top"]:
        for nome, u in (("spot", f"https://data.binance.vision/data/spot/daily/aggTrades/{s}/{s}-aggTrades-{ontem}.zip"),
                        ("perp", f"https://data.binance.vision/data/futures/um/daily/aggTrades/{s}/{s}-aggTrades-{ontem}.zip"),
                        ("metrics", f"https://data.binance.vision/data/futures/um/daily/metrics/{s}/{s}-metrics-{ontem}.zip")):
            b = get(u, 180, bruto=True); time.sleep(0.2)
            if not b: continue
            z = zipfile.ZipFile(io.BytesIO(b)); rows = csv.reader(io.TextIOWrapper(z.open(z.namelist()[0])))
            if nome == "metrics":
                grava("seeds_metricas", {"dia": ontem, "s": s, "linhas": [r for r in rows if r and r[0][:1].isdigit()]}); continue
            # resumo por hora: volume e contagem por faixa de valor, agressor comprador, rajadas no mesmo ms (bruto descartado)
            hh = {}; ult = None
            for r in rows:
                if not r or not r[0][:1].isdigit(): continue
                t = int(r[5]); t = t // 1000 if t > 1e14 else t; v = float(r[1]) * float(r[2]); h = t // 3600000
                x = hh.setdefault(h, {"vol": [0.0] * 5, "n": [0] * 5, "compra": 0.0, "rajada": 0.0})
                for i, (a1, b1) in enumerate(FX):
                    if a1 <= v < b1: x["vol"][i] += v; x["n"][i] += 1
                if r[6].lower() == "false": x["compra"] += v
                if t == ult: x["rajada"] += v
                ult = t
            grava("seeds_negocios_hora", {"dia": ontem, "s": s, "tipo": nome, "horas": hh})
    est["ult_arquivo"] = ontem; log(f"arquivos de {ontem} baixados")
# ---------- B) BNB Chain ----------
G = "https://api.geckoterminal.com/api/v2/networks/bsc"; ult_g = [0.0]
def gget(path):
    esp = 3.1 - (agora() - ult_g[0])
    if esp > 0: time.sleep(esp)
    ult_g[0] = agora(); return get(G + path)
MARCOS = [5, 15, 60, 360, 960, 1440]   # minutos depois da criacao
def novas_pools():
    for p in (1, 2):
        d = gget(f"/new_pools?page={p}&include=dex")
        for x in (d or {}).get("data", []):
            a = x["attributes"]; pid = a.get("address")
            if not pid or pid in est["pools"] or pid in est["vistos"]: continue
            dex = ((x.get("relationships", {}).get("dex", {}) or {}).get("data") or {}).get("id", "")
            res = float(a.get("reserve_in_usd") or 0); tx = (a.get("transactions") or {}).get("h1") or {}
            ntx = (tx.get("buys") or 0) + (tx.get("sells") or 0)
            cri = a.get("pool_created_at"); est["vistos"][pid] = agora()
            grava("bsc_pools_novas", {"t": int(agora() * 1000), "pool": pid, "dex": dex, "nome": a.get("name"), "criada": cri,
                                      "res": res, "fdv": a.get("fdv_usd"), "tx_h1": tx})
            if res >= 5000 or (dex == "four-meme" and ntx >= 10):
                t0 = dt.datetime.fromisoformat(cri.replace("Z", "+00:00")).timestamp() if cri else agora()
                est["pools"][pid] = {"t0": t0, "dex": dex, "feito": [], "hashes": []}
def segue_pools():
    for pid, v in list(est["pools"].items()):
        idade = (agora() - v["t0"]) / 60
        for m in MARCOS:
            if idade >= m and m not in v["feito"]:
                d = gget(f"/pools/{pid}/trades")
                tr = [x["attributes"] for x in (d or {}).get("data", [])]
                novos = [{k: x.get(k) for k in ("block_timestamp", "kind", "tx_from_address", "volume_in_usd", "price_to_in_usd", "tx_hash")}
                         for x in tr if (x.get("tx_hash") or "")[:18] not in v["hashes"]]
                v["hashes"] = (v["hashes"] + [(x["tx_hash"] or "")[:18] for x in novos])[-300:]
                grava("bsc_negocios", {"pool": pid, "marco_min": m, "n": len(novos), "negocios": novos})
                if m == 960:
                    o = gget(f"/pools/{pid}/ohlcv/minute?aggregate=1&limit=1000&currency=usd")
                    grava("bsc_velas", {"pool": pid, "velas": (((o or {}).get("data") or {}).get("attributes") or {}).get("ohlcv_list")})
                v["feito"].append(m); break
        if len(v["feito"]) == len(MARCOS) or idade > 1500: est["pools"].pop(pid, None)
    corte = agora() - 3 * 86400
    est["vistos"] = {k: t for k, t in est["vistos"].items() if t > corte}
def foto_pools_maduras():
    """De hora em hora: reserva (liquidez), preco, volume e compradores das ~200 pools mais negociadas e em alta da BNB Chain."""
    t = int(agora() * 1000)
    for rota in [f"/trending_pools?page={p}&duration=24h" for p in range(1, 6)] + [f"/pools?page={p}&sort=h24_volume_usd_desc" for p in range(1, 6)]:
        d = gget(rota)
        for x in (d or {}).get("data", []):
            a = x["attributes"]
            grava("bsc_pools_maduras", {"t": t, "pool": a.get("address"), "nome": a.get("name"), "criada": a.get("pool_created_at"),
                                        "res": a.get("reserve_in_usd"), "preco": a.get("base_token_price_usd"), "fdv": a.get("fdv_usd"),
                                        "vol": a.get("volume_usd"), "tx": a.get("transactions"), "var": a.get("price_change_percentage")})
# ---------- laco ----------
def salva():
    tmp = EST + ".tmp"; json.dump(est, open(tmp, "w")); os.replace(tmp, EST)
prox = {"maduras": 0, "livro": 0, "pools": 0, "segue": 0, "disco": 0, "salva": 0}; ok_disco = True
log("inicio")
while True:
    try:
        if agora() >= prox["disco"]: ok_disco = disco_ok(); prox["disco"] = agora() + 600
        if not ok_disco:
            if UMA: break
            time.sleep(600); continue
        if agora() - est["top_ts"] > 6 * 3600: renova_top()
        if agora() >= prox["livro"]:
            for s in est["top"]: foto_livro(s)
            prox["livro"] = agora() + 60
        if agora() >= prox["pools"]: novas_pools(); prox["pools"] = agora() + 180
        if agora() >= prox["maduras"]: foto_pools_maduras(); prox["maduras"] = agora() + 3600
        if agora() >= prox["segue"]: segue_pools(); prox["segue"] = agora() + 60
        arquivos_dia_anterior()
        if agora() >= prox["salva"] or UMA: salva(); prox["salva"] = agora() + 60
    except Exception:
        log("EXCECAO " + traceback.format_exc()[-800:])
    if UMA: break
    time.sleep(5)
log("fim")
