"""Reproduz os testes A1 (carteiras), C1 (funding extremo) e B1 (cascata por vela) da prospeccao HL de 16/12/2026.
Uso: python3 reproduzir_hl.py hl_dados.json custos_bps.json"""
import json,sys,random,statistics as st,bisect
from datetime import datetime,timezone
D=json.load(open(sys.argv[1])); COST=json.load(open(sys.argv[2]))
ms=lambda s:int(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp()*1000)
def at(h,t):
    v=None
    for x in h:
        if x[0]<=t: v=x[1]
        else: break
    return v
def boot_day(rows,seed=99,B=2000):
    byd={}
    for t,r in rows: byd.setdefault(t//86400000,[]).append(r)
    Ds=list(byd.values()); rnd=random.Random(seed); out=[]
    for _ in range(B):
        s=n=0
        for _ in Ds:
            d=rnd.choice(Ds); s+=sum(d); n+=len(d)
        out.append(s/n)
    out.sort(); return out[int(.05*B)],out[int(.95*B)]
def resumo(rows,dias):
    if not rows: return {'n':0}
    v=sorted(r for _,r in rows); n=len(v); lo,hi=boot_day(rows)
    return dict(n=n,por_dia=round(n/dias,2),media_bps=round(st.mean(v)*1e4,1),mediana_bps=round(v[n//2]*1e4,1),p10=round(v[int(.1*n)]*1e4,1),p90=round(v[int(.9*n)]*1e4,1),ic90_media_bps=(round(lo*1e4,1),round(hi*1e4,1)),acerto=round(sum(x>0 for x in v)/n,3))
# ---- A1
def dobra(A,B,C):
    rows=[]
    for a,p in D['portfolio'].items():
        h=p['pnl']
        if not h or h[0][0]>A: continue
        va,vb,vc=at(h,A),at(h,B),at(h,C); avB=at(p['av'],B)
        if None in (va,vb,vc) or vb==va: continue
        rows.append((vb-va,vc-vb,avB))
    rows.sort(key=lambda r:-r[0]); k=len(rows)//10; top=rows[:k]
    roi=[max(-1,r[1]/r[2]) for r in top if r[2] and r[2]>1000]
    return dict(elegiveis=len(rows),k=k,top_frac_pos=round(sum(r[1]>0 for r in top)/k,3),base_frac_pos=round(sum(r[1]>0 for r in rows)/len(rows),3),top_mediana_teste_usd=round(st.median(r[1] for r in top)),top_roi_mediano=round(st.median(roi),3),top_roi_medio=round(st.mean(roi),3))
print('A1 dobra principal',dobra(ms('2026-10-01'),ms('2026-11-16'),ms('2026-12-16')))
print('A1 dobra anterior ',dobra(ms('2026-09-05'),ms('2026-10-16'),ms('2026-11-16')))
# ---- C1 / B1
SPLIT=ms('2026-10-16'); H=3600000
out={k:{'dev':[],'val':[]} for k in ('C1','B1queda','B1alta','ALL24')}; t0s=[];t1s=[]
for c,K in D['velas_1h'].items():
    if len(K)<400: continue
    cost=COST.get(c,20)/1e4; F={round(x[0]/H)*H:x[1] for x in D['funding_1h'][c]}
    t0s.append(K[200][0]); t1s.append(K[-1][0]); bC=bB=bA=-1
    for i in range(200,len(K)-24):
        t=K[i][0]; per='dev' if t<SPLIT else 'val'
        fund=lambda d,n:d*sum(F.get(t+h*H,0) for h in range(1,n+1))
        ret=lambda d,n:d*(K[i+n][1]/K[i][1]-1)
        if i>=bA and i%24==0: out['ALL24'][per].append((t,ret(1,24)-fund(1,24)-cost)); bA=i+24
        hist=[F[t-h*H] for h in range(1,169) if (t-h*H) in F]; fl=F.get(t)
        if fl is not None and len(hist)>=150 and i>=bC:
            s=sorted(hist); p95=s[int(.95*len(s))]; p5=s[int(.05*len(s))]; d=0
            if fl>=p95 and fl>0: d=-1
            elif fl<=p5 and fl<0: d=1
            if d: out['C1'][per].append((t,ret(d,24)-fund(d,24)-cost)); bC=i+24
        if i>=bB:
            rs=[K[j][4]/K[j][1]-1 for j in range(i-169,i-1)]; vs=[K[j][5]*K[j][4] for j in range(i-169,i-1)]
            r=K[i-1][4]/K[i-1][1]-1; v=K[i-1][5]*K[i-1][4]; sr=sorted(rs); med=sr[84]; mad=sorted(abs(x-med) for x in rs)[84]*1.4826; mv=sorted(vs)[84]
            if v>=3*mv and mad>0:
                if r<=med-4*mad: out['B1queda'][per].append((t,ret(1,4)-fund(1,4)-cost)); bB=i+4
                elif r>=med+4*mad: out['B1alta'][per].append((t,ret(-1,4)-fund(-1,4)-cost)); bB=i+4
dd=(SPLIT-min(t0s))/864e5; dv=(max(t1s)-SPLIT)/864e5
for k in out: print(k,'dev',resumo(out[k]['dev'],dd)); print(k,'val',resumo(out[k]['val'],dv))
