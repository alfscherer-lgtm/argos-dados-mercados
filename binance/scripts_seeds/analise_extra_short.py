import json,sys,os,statistics as st,random,datetime as dt
D=sys.argv[1];L=json.load(open(os.path.join(D,"seeds_pos_listagem.json")));random.seed(3)
def b(x,n=4000):
    m=sorted(st.median(random.choices(x,k=len(x))) for _ in range(n));return m[int(.05*n)],m[int(.95*n)]
def yr(e):return dt.datetime.fromtimestamp(e['listagem_ms']/1000,dt.timezone.utc).year
for k in ["e15_r_24h","e15_r_7d","e15_r_30d"]:
  for y in (2023,2024,2025,2026):
    x=[e[k] for e in L if yr(e)==y and e.get(k) is not None]
    if len(x)>=5: print(k,y,len(x),f"med {st.median(x):+.1%} neg {sum(v<0 for v in x)/len(x):.0%}")
# venda a descoberto simulada: entra no fecho do min 15, stop se maxima >= +S, sai em 24h; custo 0.45%
for S in (0.15,0.30,0.50):
  r=[]
  for e in L:
    f=os.path.join(D,f"m1_{e['sym']}.json")
    if not os.path.exists(f):continue
    s=json.load(open(f))
    if len(s)<1440:continue
    pe=float(s[14][4]);out=None
    for k in s[15:1440]:
      if float(k[2])>=pe*(1+S):out=-S;break
    if out is None:out=-(float(s[1439][4])/pe-1)
    r.append(out-0.0045)
  lo,hi=b(r);print(f"short m15->24h stop+{S:.0%}: n={len(r)} med {st.median(r):+.2%} IC90 [{lo:+.2%},{hi:+.2%}] media {st.mean(r):+.2%} acerto {sum(v>0 for v in r)/len(r):.0%} p10 {sorted(r)[len(r)//10]:+.1%}")
# lider: nucleo meme? listagem hora / pico
pk=[e for e in L if e['minuto_do_pico']<5];print("pico<5min:",len(pk),"de",len(L))
print("p0 = minima das 24h em",sum(e['min24_sobre_p0']>=0 for e in L),"de",len(L))
