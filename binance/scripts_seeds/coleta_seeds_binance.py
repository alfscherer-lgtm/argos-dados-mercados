#!/usr/bin/env python3
"""Coleta somente leitura de dados PUBLICOS da Binance sobre tokens com Seed Tag.
Sem chave, sem instalacao (so biblioteca padrao), sem ordens. Grava em ./saida_seeds/.
Uso: python3 coleta_seeds_binance.py [--paginas 40]
"""
import json, os, re, sys, time, urllib.request, urllib.error, urllib.parse, statistics as st

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36",
      "Accept": "application/json"}
BASES = ["https://api.binance.com", "https://data-api.binance.vision"]
OUT = "saida_seeds"; os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, "log.txt"), "a")

def get(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(urllib.parse.quote(url, safe=':/?&=%'), headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            LOG.write(f"HTTP {e.code} {url}\n")
            if e.code in (400, 404): return None
            time.sleep(2 * (i + 1))
        except Exception as e:
            LOG.write(f"ERR {e} {url}\n"); time.sleep(2 * (i + 1))
    return None

def api(path):
    for b in BASES:
        d = get(b + path)
        if d is not None: return d
    return None

# 1) Anuncios de novas listagens (catalogo 48) com "Seed Tag" no titulo
def anuncios(paginas):
    arts = []
    for p in range(1, paginas + 1):
        u = ("https://www.binance.com/bapi/composite/v1/public/cms/article/list/query"
             f"?type=1&catalogId=48&pageNo={p}&pageSize=50")
        d = get(u)
        try: a = d["data"]["catalogs"][0]["articles"]
        except Exception: a = []
        if not a: break
        arts += a; time.sleep(0.3)
    json.dump(arts, open(os.path.join(OUT, "anuncios_cat48.json"), "w"))
    seeds = []
    for a in arts:
        t = a.get("title", "")
        if "seed tag" in t.lower():
            tick = re.findall(r"\(([A-Z0-9一-鿿]{2,15})\)", t)
            seeds.append({"titulo": t, "anuncio_ms": a.get("releaseDate"), "tickers": tick})
    json.dump(seeds, open(os.path.join(OUT, "anuncios_seed.json"), "w"), ensure_ascii=False, indent=1)
    return arts, seeds

def kl(sym, itv, start, limit):
    return api(f"/api/v3/klines?symbol={sym}&interval={itv}&startTime={start}&limit={limit}") or []

def close_at(k1m, minutos):
    return float(k1m[minutos - 1][4]) if len(k1m) >= minutos else None

def estudo(sym, anuncio_ms):
    d1 = kl(sym, "1d", 0, 200)
    if not d1: return None
    t0 = d1[0][0]
    m1 = kl(sym, "1m", t0, 1000)          # primeiras ~16h
    if not m1: return None
    t_list = m1[0][0]
    m1b = kl(sym, "1m", t_list + 1000 * 60000, 440)  # completa 24h
    m1 = m1 + m1b
    h1 = kl(sym, "1h", t_list, 24 * 30)
    btc1h = kl("BTCUSDT", "1h", t_list, 24 * 30)
    p0 = float(m1[0][1])
    def r(p): return None if p is None else p / p0 - 1
    def hclose(h): return float(h1[h - 1][4]) if len(h1) >= h else None
    def btcr(h):
        if len(btc1h) >= h: return float(btc1h[h - 1][4]) / float(btc1h[0][1]) - 1
    def dclose(n): return float(d1[n - 1][4]) if len(d1) >= n else None
    hi24 = max(float(k[2]) for k in m1[:1440]); lo24 = min(float(k[3]) for k in m1[:1440])
    pico_min = max(range(min(1440, len(m1))), key=lambda i: float(m1[i][2]))
    qv1h = sum(float(k[7]) for k in m1[:60]); tb1h = sum(float(k[10]) for k in m1[:60])
    qv24 = sum(float(k[7]) for k in m1[:1440])
    lr = [abs(float(k[4]) / float(k[1]) - 1) for k in m1[:1440] if float(k[1]) > 0]
    e15 = close_at(m1, 15)
    res = dict(sym=sym, anuncio_ms=anuncio_ms, listagem_ms=t_list, p0=p0, dias_hist=len(d1),
               r_1m=r(close_at(m1, 1)), r_15m=r(e15), r_1h=r(close_at(m1, 60)), r_4h=r(close_at(m1, 240)),
               r_24h=r(close_at(m1, 1440)), r_7d=r(hclose(24 * 7)), r_30d=r(hclose(24 * 30)),
               r_90d=r(dclose(90)), r_180d=r(dclose(180)),
               btc_24h=btcr(24), btc_7d=btcr(24 * 7), btc_30d=btcr(24 * 30),
               max24_sobre_p0=hi24 / p0 - 1, min24_sobre_p0=lo24 / p0 - 1, minuto_do_pico=pico_min,
               qv_1h_usdt=qv1h, taker_buy_1h=(tb1h / qv1h if qv1h else None), qv_24h_usdt=qv24,
               mediana_amplitude_1m_24h=(st.median(lr) if lr else None))
    # entrada a +15 min (fecho do 15o minuto)
    if e15:
        for lab, p in [("1h", close_at(m1, 60)), ("4h", close_at(m1, 240)), ("24h", close_at(m1, 1440)),
                       ("7d", hclose(24 * 7)), ("30d", hclose(24 * 30))]:
            res[f"e15_r_{lab}"] = None if p is None else p / e15 - 1
    # serie 1m das 24h (compacta: t,o,h,l,c,qv,takerq) para estudos de regra
    json.dump([[k[0], k[1], k[2], k[3], k[4], k[7], k[10]] for k in m1[:1440]],
              open(os.path.join(OUT, f"m1_{sym}.json"), "w"))
    return res

def custo_livro(sym):
    d = api(f"/api/v3/depth?symbol={sym}&limit=500")
    if not d or not d.get("bids") or not d.get("asks"): return None
    bids = [(float(p), float(q)) for p, q in d["bids"]]; asks = [(float(p), float(q)) for p, q in d["asks"]]
    mid = (bids[0][0] + asks[0][0]) / 2
    out = {"sym": sym, "ts": int(time.time() * 1000), "spread_bps": (asks[0][0] - bids[0][0]) / mid * 1e4}
    for usd in (25, 100, 250, 1000):
        # compra: gasta usd nas ofertas de venda
        rest, qty = usd, 0.0
        for p, q in asks:
            v = min(rest, p * q); qty += v / p; rest -= v
            if rest <= 1e-9: break
        out[f"compra_{usd}_bps"] = None if rest > 1e-9 else ((usd / qty) / mid - 1) * 1e4
        # venda: vende usd/mid em tokens nas ofertas de compra
        rest_q, got = usd / mid, 0.0
        for p, q in bids:
            v = min(rest_q, q); got += v * p; rest_q -= v
            if rest_q <= 1e-12: break
        out[f"venda_{usd}_bps"] = None if rest_q > 1e-12 else (1 - got / usd) * 1e4
    dep = lambda side, lim: sum(p * q for p, q in side if abs(p / mid - 1) <= lim)
    out["prof_1pct_compra_usdt"] = dep(bids, 0.01); out["prof_1pct_venda_usdt"] = dep(asks, 0.01)
    t = api(f"/api/v3/ticker/24hr?symbol={sym}")
    if t: out["qv_24h_atual"] = float(t["quoteVolume"]); out["var_24h_pct"] = float(t["priceChangePercent"])
    return out

def main():
    pag = int(sys.argv[sys.argv.index("--paginas") + 1]) if "--paginas" in sys.argv else 40
    arts, seeds = anuncios(pag)
    print(f"anuncios lidos: {len(arts)}; com Seed Tag: {len(seeds)}")
    info = api("/api/v3/exchangeInfo?permissions=SPOT") or {"symbols": []}
    status = {s["symbol"]: s["status"] for s in info["symbols"]}
    linhas, livros, vistos = [], [], set()
    for s in seeds:
        for tk in s["tickers"]:
            sym = tk + "USDT"
            if sym in vistos: continue
            vistos.add(sym)
            try:
                e = estudo(sym, s["anuncio_ms"])
            except Exception as ex:
                LOG.write(f"falha estudo {sym}: {ex}\n"); e = None
            if e:
                e["status_hoje"] = status.get(sym, "AUSENTE"); e["titulo"] = s["titulo"]; linhas.append(e)
                if status.get(sym) == "TRADING":
                    c = custo_livro(sym)
                    if c: livros.append(c)
            time.sleep(0.25)
    json.dump(linhas, open(os.path.join(OUT, "seeds_pos_listagem.json"), "w"), ensure_ascii=False, indent=1)
    json.dump(livros, open(os.path.join(OUT, "seeds_livro_agora.json"), "w"), indent=1)
    print(f"tokens estudados: {len(linhas)}; livros cotados: {len(livros)}; ver {OUT}/")

if __name__ == "__main__":
    main()
