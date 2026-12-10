# -*- coding: utf-8 -*-
import csv, math, os, sys, json

NAMES = {3:"R1_lip",4:"R2_lip",5:"R3_lip",6:"R1-R2_inter",
         7:"R2-R3_inter",8:"follower-R3",9:"OD-housing"}

def load(path):
    rows=[]
    with open(path,"r",encoding="utf-8",errors="ignore") as f:
        lines=[ln.strip() for ln in f if ln.strip()]
    for ln in lines[1:]:
        p=ln.split()
        if len(p)<11: continue
        rows.append(dict(real=int(float(p[1])),r1=float(p[2]),z1=float(p[3]),
            r2=float(p[4]),z2=float(p[5]),dlen=float(p[6]),cp=float(p[7]),
            st=float(p[8]),gap=float(p[9]),fpen=float(p[10])))
    return rows

def analyze(rows):
    res={}
    for real,name in NAMES.items():
        g=[r for r in rows if r["real"]==real]
        if not g: continue
        dA=[2*math.pi*((r["r1"]+r["r2"])/2.0)*r["dlen"] for r in g]
        closed=[i for i,r in enumerate(g) if r["st"]>=2]
        Fn=sum(g[i]["cp"]*dA[i] for i in range(len(g)))
        Aclosed=sum(dA[i] for i in closed)
        pavg=Fn/Aclosed if Aclosed>0 else 0.0
        fpen_pos=[r["fpen"] for r in g if r["fpen"]>1e-6]
        res[name]=dict(real=real,n_total=len(g),n_closed=len(closed),
            A_closed_mm2=round(Aclosed,4),F_N_N=round(Fn,3),
            p_avg_MPa=round(pavg,4),p_max_MPa=round(max(r["cp"] for r in g),4),
            max_gap_mm=round(max(r["gap"] for r in g),6),
            n_fpen=len(fpen_pos),fpen_max=round(max(fpen_pos),4) if fpen_pos else 0.0)
    return res

if __name__=="__main__":
    src=sys.argv[1]; label=sys.argv[2] if len(sys.argv)>2 else "v4"
    res=analyze(load(src))
    print("== %s =="%label)
    for k,v in res.items():
        print("  %-14s F_N=%8.2f A=%8.3f pavg=%6.3f pmax=%6.3f closed=%d/%d fpen+=%d fpenMax=%.3f"
          %(k,v["F_N_N"],v["A_closed_mm2"],v["p_avg_MPa"],v["p_max_MPa"],
            v["n_closed"],v["n_total"],v["n_fpen"],v["fpen_max"]))
    if len(sys.argv)>3:
        json.dump({label:res},open(sys.argv[3],"w",encoding="utf-8"),ensure_ascii=False,indent=2)
