#!/usr/bin/env python3
"""Somente leitura de dados PUBLICOS, sem chave, sem ordens, so biblioteca padrao.
(1) Testa se as APIs publicas de outras corretoras respondem desta maquina e, para as seeds da Binance,
    pega o preco nessas corretoras entre o anuncio da Binance e as 24 h depois da abertura na Binance.
(2) Baixa as velas DIARIAS completas das seeds na Binance (data-api) para o recorte 'dez maiores volumes do dia'.
Uso: python3 -I coleta_ideias_andre.py <pasta saida_seeds>  -> grava <pasta>/outras_corretoras.json, diarias_seeds.json"""
import json, sys, os, time, urllib.request, urllib.error, urllib.parse
D = sys.argv[1]; L = json.load(open(os.path.join(D, "seeds_pos_listagem.json")))
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/120", "Accept": "application/json"}
LOG = open(os.path.join(D, "log_ideias.txt"), "a")
def get(url):
    try:
        req = urllib.request.Request(urllib.parse.quote(url, safe=":/?&=%-_."), headers=UA)
        with urllib.request.urlopen(req, timeout=30) as r: return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        LOG.write(f"HTTP {e.code} {url}\n"); return e.code, None
    except Exception as e:
        LOG.write(f"ERR {type(e).__name__} {url}\n"); return -1, None
# ---- adaptadores: devolvem lista [(t_ms, o, h, l, c, vol_quote)] na janela [a, b] ----
def mexc(base, a, b):
    out = []; t = a
    while t < b:
        s, d = get(f"https://api.mexc.com/api/v3/klines?symbol={base}USDT&interval=5m&startTime={t}&endTime={b}&limit=1000")
        if not d: break
        out += [(int(k[0]), *map(float, k[1:5]), float(k[7])) for k in d]
        if len(d) < 1000: break
        t = int(d[-1][0]) + 1; time.sleep(0.2)
    return out
def gate(base, a, b):
    s, d = get(f"https://api.gateio.ws/api/v4/spot/candlesticks?currency_pair={base}_USDT&interval=1h&from={a//1000}&to={b//1000}")
    return [(int(k[0]) * 1000, float(k[5]), float(k[3]), float(k[4]), float(k[2]), float(k[1])) for k in (d or [])]
def kucoin(base, a, b):
    s, d = get(f"https://api.kucoin.com/api/v1/market/candles?type=5min&symbol={base}-USDT&startAt={a//1000}&endAt={b//1000}")
    d = (d or {}).get("data") or []
    return sorted((int(k[0]) * 1000, float(k[1]), float(k[3]), float(k[4]), float(k[2]), float(k[6])) for k in d)
def bitget(base, a, b):
    s, d = get(f"https://api.bitget.com/api/v2/spot/market/history-candles?symbol={base}USDT&granularity=5min&endTime={min(b, a + 2*3600000 + 16*3600000)}&limit=200")
    d = (d or {}).get("data") or []
    return sorted((int(k[0]), *map(float, k[1:5]), float(k[6])) for k in d if a <= int(k[0]) <= b)
def okx(base, a, b):
    s, d = get(f"https://www.okx.com/api/v5/market/history-candles?instId={base}-USDT&bar=5m&after={min(b, a + 2*3600000 + 8*3600000)}&limit=100")
    d = (d or {}).get("data") or []
    return sorted((int(k[0]), *map(float, k[1:5]), float(k[7])) for k in d if a <= int(k[0]) <= b)
def bybit(base, a, b):
    s, d = get(f"https://api.bybit.com/v5/market/kline?category=spot&symbol={base}USDT&interval=5&start={a}&end={b}&limit=1000")
    d = ((d or {}).get("result") or {}).get("list") or []
    return sorted((int(k[0]), *map(float, k[1:5]), float(k[6])) for k in d)
EXC = {"mexc": mexc, "gate": gate, "kucoin": kucoin, "bitget": bitget, "okx": okx, "bybit": bybit}
PING = {"mexc": "https://api.mexc.com/api/v3/ping", "gate": "https://api.gateio.ws/api/v4/spot/time",
        "kucoin": "https://api.kucoin.com/api/v1/timestamp", "bitget": "https://api.bitget.com/api/v2/public/time",
        "okx": "https://www.okx.com/api/v5/public/time", "bybit": "https://api.bybit.com/v5/market/time"}
acesso = {k: get(u)[0] for k, u in PING.items()}; print("acesso:", acesso, flush=True)
def antes(serie, t):
    x = [k for k in serie if k[0] + 60000 <= t]; return x[-1][4] if x else None
res = []
for e in L:
    base = e["sym"][:-4]; t0 = e["listagem_ms"]; an = e.get("anuncio_ms") or (t0 - 4 * 3600000)
    a, b = an - 2 * 3600000, t0 + 24 * 3600000
    r = {"sym": e["sym"], "anuncio_ms": an, "listagem_ms": t0}
    for nome, f in EXC.items():
        if acesso.get(nome) != 200: continue
        try: s = f(base, a, b)
        except Exception as ex: LOG.write(f"falha {nome} {base}: {ex}\n"); s = []
        if not s: continue
        first = s[0][0]
        r[nome] = {"primeira_vela_ms": first, "ja_negociava_no_anuncio": first <= an,
                   "p_anuncio": antes(s, an), "p_abertura_binance": antes(s, t0),
                   "max_anuncio_ate_abertura": max((k[2] for k in s if an <= k[0] < t0), default=None),
                   "p_abertura_mais_15m": antes(s, t0 + 15 * 60000), "p_abertura_mais_24h": antes(s, t0 + 24 * 3600000),
                   "vol_quote_anuncio_ate_abertura": sum(k[5] for k in s if an <= k[0] < t0), "n_velas": len(s)}
        time.sleep(0.15)
    res.append(r); print(e["sym"], [k for k in r if k in EXC], flush=True)
json.dump({"acesso": acesso, "tokens": res}, open(os.path.join(D, "outras_corretoras.json"), "w"), ensure_ascii=False, indent=1)
# ---- (2) diarias completas na Binance ----
dia = {}
for e in L:
    sym = e["sym"]; t = e["listagem_ms"] - 86400000; rows = []
    while True:
        s, d = get(f"https://data-api.binance.vision/api/v3/klines?symbol={sym}&interval=1d&startTime={t}&limit=1000")
        if not d: break
        rows += [[k[0], k[1], k[2], k[3], k[4], k[7], k[8], k[10]] for k in d]
        if len(d) < 1000: break
        t = d[-1][0] + 1
    dia[sym] = rows; time.sleep(0.15)
json.dump(dia, open(os.path.join(D, "diarias_seeds.json"), "w"))
print("fim: diarias de", sum(1 for v in dia.values() if v), "simbolos")
