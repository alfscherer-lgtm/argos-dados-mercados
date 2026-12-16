import json,random,statistics as st
rows=json.loads(open('/tmp/s1.json').read())
ok=[r for r in rows if isinstance(r[1],int)]
def fix(r):
    g=r[3]; gs=-0.30 if r[6] else 1-1/(1+g)
    return gs-(r[3]-r[5]-r[4])+r[4] if False else gs + (r[5]-r[3])  # net = gross' + (net-gross) keeps fees+funding+stop slip
nets=[(r[0],r[1],fix(r)) for r in ok]
def summ(v):
    v=sorted(v); n=len(v); random.seed(1)
    bs=sorted(st.mean(random.choices(v,k=n)) for _ in range(4000))
    bm=sorted(st.median(random.choices(v,k=n)) for _ in range(4000))
    return dict(n=n,med=round(st.median(v)*100,1),mean=round(st.mean(v)*100,1),ci90_mean=(round(bs[200]*100,1),round(bs[3800]*100,1)),ci90_med=(round(bm[200]*100,1),round(bm[3800]*100,1)),win=round(sum(x>0 for x in v)/n,2),p10=round(v[int(.1*n)]*100,1),stops=None)
print('todas',summ([x[2] for x in nets]))
for y in (2023,2024,2025,2026): print(y,summ([x[2] for x in nets if x[1]==y]) if any(x[1]==y for x in nets) else None)
print('stops',sum(r[6] for r in ok),'de',len(ok))
