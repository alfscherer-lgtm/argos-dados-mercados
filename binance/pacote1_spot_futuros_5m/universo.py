import urllib.request,re,io,zipfile,csv,json,concurrent.futures as cf
def lst(prefix):
    out=[];marker=''
    while True:
        x=urllib.request.urlopen(f"https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?prefix={prefix}&delimiter=/&marker={marker}",timeout=60).read().decode()
        ps=re.findall(r'<Prefix>([^<]+)</Prefix></CommonPrefixes>',x); out+=ps
        if '<IsTruncated>true' not in x: break
        marker=re.search(r'<NextMarker>([^<]+)',x).group(1)
    return [p.rstrip('/').split('/')[-1] for p in out]
spot=lst('data/spot/monthly/klines/'); um=set(lst('data/futures/um/monthly/klines/'))
bad=re.compile(r'(UP|DOWN|BULL|BEAR)USDT$')
stables={'USDC','FDUSD','TUSD','USDP','DAI','BUSD','EUR','AEUR','EURI','USDE','XUSD','PAXG','WBTC','WBETH','BFUSD','USD1','RLUSD','PYUSD','UST','USTC','SUSD','GBP','AUD','BRL','TRY'}
cand=[s for s in spot if s.endswith('USDT') and not bad.search(s) and s[:-4] not in stables]
print(len(spot),len(cand),len(um))
def vol(s):
    try:
        b=urllib.request.urlopen(f"https://data.binance.vision/data/spot/monthly/klines/{s}/1d/{s}-1d-2025-11.zip",timeout=60).read()
        z=zipfile.ZipFile(io.BytesIO(b)); r=list(csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))))
        return s,sum(float(x[7]) for x in r if x and x[0].isdigit())
    except Exception: return s,None
with cf.ThreadPoolExecutor(24) as ex: res=list(ex.map(vol,cand))
res=[r for r in res if r[1]]; res.sort(key=lambda r:-r[1])
json.dump({'ranking_nov2025':res,'um_perps':sorted(um)},open('/tmp/p1/universo.json','w'))
top=[s for s,_ in res[:30]]
print(len(res)); print([(s,round(v/1e6)) for s,v in res[:35]]); print('sem perp:',[s for s in top if s not in um])
