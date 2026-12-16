import io, json, zipfile, urllib.request, urllib.error, sys, time, datetime as dt, os, gzip, glob
GR = sys.argv[1]
now = time.time()
def mkzip(rows):
    b = io.BytesIO(); z = zipfile.ZipFile(b, "w"); z.writestr("x.csv", "\n".join(",".join(map(str, r)) for r in rows)); z.close(); return b.getvalue()
class R:
    def __init__(s, b): s.b = b
    def read(s): return s.b
    def __enter__(s): return s
    def __exit__(s, *a): pass
calls = []
def fake(req, timeout=0):
    u = req.full_url; calls.append(u)
    J = lambda o: R(json.dumps(o).encode())
    if "ticker/24hr" in u: return J({"quoteVolume": str(len(u))})
    if "/depth" in u: return J({"bids": [[str(1 - 0.001 * i), "500"] for i in range(1, 60)], "asks": [[str(1 + 0.001 * i), "500"] for i in range(1, 60)]})
    if "new_pools" in u:
        cri = dt.datetime.fromtimestamp(now - 3600 * 25, dt.timezone.utc).isoformat().replace("+00:00", "Z")
        return J({"data": [{"attributes": {"address": f"0xpool{i}", "name": f"P{i}", "pool_created_at": cri, "reserve_in_usd": "8000" if i % 2 else "10",
                                            "transactions": {"h1": {"buys": 5, "sells": 7}}}, "relationships": {"dex": {"data": {"id": "pancakeswap_v2" if i < 3 else "four-meme"}}}} for i in range(5)]})
    if "trending_pools" in u or "/pools?page" in u: return J({"data": [{"attributes": {"address": "0xm", "name": "M", "reserve_in_usd": "500000", "base_token_price_usd": "0.1", "volume_usd": {"h24": "1"}}}]})
    if "/trades" in u: return J({"data": [{"attributes": {"block_timestamp": "x", "kind": "buy", "tx_from_address": "0xw", "volume_in_usd": "10", "price_to_in_usd": "1", "tx_hash": f"0xh{i}"}} for i in range(3)]})
    if "ohlcv" in u: return J({"data": {"attributes": {"ohlcv_list": [[1, 1, 1, 1, 1, 1]]}}})
    if "aggTrades" in u: return R(mkzip([["id", "p", "q", "f", "l", "t", "m"]] + [[i, "2", "600", 0, 0, 1765400000000000 + (i // 2) * 1000, "false" if i % 3 else "true"] for i in range(50)]))
    if "metrics" in u: return R(mkzip([["create_time"], ["2026-12-10 00:00:00", "X", "1", "2", "1.5", "2.1", "1.1", "0.9"]]))
    raise urllib.error.HTTPError(u, 404, "x", None, None)
urllib.request.urlopen = fake
# acelera: marcos todos vencidos (pools com 25 h); horario > 03:30
for volta in range(9):
    sys.argv = ["g", "base", "--uma-volta"]
    exec(compile(open(GR).read(), GR, "exec"), {"__name__": "__main__", "__file__": GR})
print("chamadas:", len(calls))
for f in sorted(glob.glob("base/*/*.jsonl.gz")): print(f, sum(1 for _ in gzip.open(f, "rt")))
e = json.load(open("base/estado.json")); print("top", e["top"][:3], "pools seguidas", len(e["pools"]), "vistos", len(e["vistos"]), "ult_arquivo", e["ult_arquivo"])
print(open("base/log.txt").read()[-600:])
neg = [json.loads(l) for l in gzip.open(glob.glob("base/*/bsc_negocios.jsonl.gz")[0], "rt")]; print("marcos", [(x["pool"], x["marco_min"], x["n"]) for x in neg][:8])
print(json.loads(gzip.open(glob.glob("base/*/seeds_negocios_hora.jsonl.gz")[0], "rt").readline()))
