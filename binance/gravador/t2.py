import sys; sys.argv=["t","gravador_seeds_bsc.py"]
import json,sys,time,datetime as dt,glob,gzip
import sys; sys.argv=["t","gravador_seeds_bsc.py"]
exec(open("teste_gravador.py").read().split("# acelera")[0].replace("now - 3600 * 25","now - 60*6"))
GR="gravador_seeds_bsc.py"
def run():
    sys.argv=["g","base","--uma-volta"];exec(compile(open(GR).read(),GR,"exec"),{"__name__":"__main__","__file__":GR})
run()
for desloc in (10,50,300,600,480,1000):
    e=json.load(open("base/estado.json"))
    for v in e["pools"].values(): v["t0"]-=desloc*60
    json.dump(e,open("base/estado.json","w")); run()
neg=[json.loads(l) for f in sorted(glob.glob("base/*/bsc_negocios.jsonl.gz")) for l in gzip.open(f,"rt")]
print([(x["pool"],x["marco_min"],x["n"]) for x in neg])
print("velas",sum(1 for f in glob.glob("base/*/bsc_velas.jsonl.gz") for _ in gzip.open(f,"rt")),"seguidas",len(json.load(open("base/estado.json"))["pools"]))
