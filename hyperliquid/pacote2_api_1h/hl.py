import urllib.request,json,time,gzip,os
def P(b):
    for i in range(8):
        try:
            r=urllib.request.urlopen(urllib.request.Request('https://api.hyperliquid.xyz/info',data=json.dumps(b).encode(),headers={'Content-Type':'application/json'}),timeout=60); return json.loads(r.read())
        except Exception as e: time.sleep(3*(i+1))
    raise RuntimeError(b)
OUT='/tmp/p2/out'; os.makedirs(OUT,exist_ok=True)
dexs=P({'type':'perpDexs'}); json.dump(dexs,open(f'{OUT}/perpDexs.json','w'))
names=['']+[d['name'] for d in dexs if d]
snap={}; sel=[]
for dx in names:
    b={'type':'metaAndAssetCtxs'}; 
    if dx: b['dex']=dx
    try: m,c=P(b)
    except Exception as e: print('falhou dex',dx); continue
    snap[dx or 'principal']=[m,c]
    for u,x in zip(m['universe'],c):
        v=float(x.get('dayNtlVlm') or 0)
        if (not u.get('isDelisted')) and (v>=2e6 or u['name'] in ('BTC','ETH','SOL','HYPE')): sel.append((dx,u['name'],v))
json.dump({'coletado_em':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'dexs':snap},open(f'{OUT}/metaAndAssetCtxs_todos_dexs.json','w'))
print(len(names),'dexs;',len(sel),'perps selecionados'); print(sel[:80])
end=int(time.mktime(time.strptime('2026-12-16','%Y-%m-%d'))*1000)-time.timezone*1000; st=end-5000*3600*1000
C={};F={}
for dx,n,v in sel:
    C[n]=[[k['t'],k['o'],k['h'],k['l'],k['c'],k['v'],k['n']] for k in P({'type':'candleSnapshot','req':{'coin':n,'interval':'1h','startTime':st,'endTime':end}})]
    s=st; fs=[]
    while s<end:
        g=P({'type':'fundingHistory','coin':n,'startTime':s,'endTime':end})
        if not g: break
        fs+= [[x['time'],x['fundingRate'],x['premium']] for x in g]; s=g[-1]['time']+1
        if len(g)<500: break
    F[n]=fs; print(n,len(C[n]),len(fs),flush=True)
with gzip.open(f'{OUT}/hl_velas_1h.json.gz','wt') as f: json.dump({'campos':['t','o','h','l','c','v_moeda','n_negocios'],'inicio':st,'fim':end,'selecao':sel,'velas':C},f)
with gzip.open(f'{OUT}/hl_funding_1h.json.gz','wt') as f: json.dump({'campos':['t','fundingRate','premium'],'funding':F},f)
