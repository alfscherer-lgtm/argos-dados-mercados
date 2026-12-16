import urllib.request,io,zipfile,json,hashlib,gzip,os,datetime as dt,concurrent.futures as cf,sys
U=json.load(open('/tmp/p1/universo.json')); top=[s for s,_ in U['ranking_nov2025'][:30]]
B='https://data.binance.vision/data/'; OUT='/tmp/p1/out'; os.makedirs(OUT,exist_ok=True)
months=[f"{y}-{m:02d}" for y,m in [(2025,12)]+[(2026,i) for i in range(1,12)]]
days=[(dt.date(2026,12,1)+dt.timedelta(d)).isoformat() for d in range(15)]
mdays=[(dt.date(2025,12,1)+dt.timedelta(d)).isoformat() for d in range((dt.date(2026,12,15)-dt.date(2025,12,1)).days+1)]
def jobs(s):
    J=[]
    for m in months: J.append(('spot_klines_5m',f"spot/monthly/klines/{s}/5m/{s}-5m-{m}.zip"))
    for d in days: J.append(('spot_klines_5m',f"spot/daily/klines/{s}/5m/{s}-5m-{d}.zip"))
    for k in ('markPriceKlines','indexPriceKlines'):
        for m in months: J.append((k+'_5m',f"futures/um/monthly/{k}/{s}/5m/{s}-5m-{m}.zip"))
        for d in days: J.append((k+'_5m',f"futures/um/daily/{k}/{s}/5m/{s}-5m-{d}.zip"))
    for m in months: J.append(('fundingRate',f"futures/um/monthly/fundingRate/{s}/{s}-fundingRate-{m}.zip"))
    for d in mdays: J.append(('metrics',f"futures/um/daily/metrics/{s}/{s}-metrics-{d}.zip"))
    return J
def get(url,tries=4):
    for i in range(tries):
        try:
            r=urllib.request.urlopen(url,timeout=120); return r.read()
        except urllib.error.HTTPError as e:
            if e.code==404: return None
        except Exception: pass
    raise RuntimeError(url)
def fetch(job):
    ds,path=job; b=get(B+path)
    if b is None: return ds,path,None,'404'
    c=get(B+path+'.CHECKSUM'); ok='semchecksum'
    if c: ok='ok' if c.decode().split()[0]==hashlib.sha256(b).hexdigest() else 'FALHA'
    z=zipfile.ZipFile(io.BytesIO(b)); txt=z.open(z.namelist()[0]).read().decode()
    return ds,path,txt,ok
man=[]
syms=top if len(sys.argv)<2 else sys.argv[1:]
for s in syms:
    J=jobs(s); res={}
    with cf.ThreadPoolExecutor(16) as ex:
        for ds,path,txt,ok in ex.map(fetch,J):
            man.append([s,ds,path,ok]); 
            if txt is None: continue
            lines=[l for l in txt.splitlines() if l.strip()]
            hdr=None
            if lines and not lines[0][0].isdigit(): hdr,lines=lines[0],lines[1:]
            r=res.setdefault(ds,{'hdr':hdr,'rows':[]}); r['hdr']=r['hdr'] or hdr; r['rows']+=lines
    for ds,r in res.items():
        rows=sorted(set(r['rows']))
        with gzip.open(f"{OUT}/{s}__{ds}.csv.gz",'wt') as f:
            if r['hdr']: f.write(r['hdr']+'\n')
            f.write('\n'.join(rows)+'\n')
    print(s,{ds:len(r['rows']) for ds,r in res.items()},sum(1 for m in man if m[0]==s and m[3]=='FALHA'),flush=True)
json.dump(man,open(f'/tmp/p1/manifesto_{syms[0]}.json','w'))
