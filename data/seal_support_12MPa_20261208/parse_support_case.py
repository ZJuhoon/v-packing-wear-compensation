# -*- coding: utf-8 -*-
import csv, json, os, sys, glob

REAL_NAME = {
 3:"R1-inner lip to shaft",14:"R1 OD to housing",
 4:"R2-inner lip to shaft",15:"R2 OD to housing",
 5:"R3-inner lip to shaft",16:"R3 OD to housing",
 6:"R1-R2 inner cone",7:"R1-R2 outer cone",
 8:"R2-R3 inner cone",9:"R2-R3 outer cone",
 10:"R3-follower inner",11:"R3-follower outer",
 12:"R1-support inner",13:"R1-support outer",
 17:"follower-housing guide",
}

def parse(path):
    rows=[]
    with open(path,encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if not r.get("pair"): continue
            rows.append(r)
    by={}
    for r in rows:
        real=int(float(r["pair"]))
        d=by.setdefault(real,{"n":0,"closed":0,"open":0,"cp":[],"gap":[],"fprs":[]})
        d["n"]+=1
        st=float(r["stat"])
        cp=float(r["cpres"]); gap=float(r["gap"]); pe=float(r["pen"])
        fi=float(r["fprs_i"]); fj=float(r["fprs_j"]); fp=max(fi,fj)
        if st>=2:
            d["closed"]+=1; d["cp"].append(cp); d["gap"].append(gap)
        else:
            d["open"]+=1
        d["fprs"].append(fp)
    out={}
    for real,d in sorted(by.items()):
        n=len(d["cp"])
        out[real]={
          "name":REAL_NAME.get(real,"?"),
          "n_total":d["n"],"n_closed":d["closed"],"n_open":d["open"],
          "p_avg":round(sum(d["cp"])/n,4) if n else 0.0,
          "p_max":round(max(d["cp"]),4) if n else 0.0,
          "max_gap":round(max(d["gap"]),5) if d["gap"] else 0.0,
          "fprs_max":round(max(d["fprs"]),5),
        }
    return out

if __name__=="__main__":
    case=sys.argv[1]
    res={}
    for ls in ("ls1","ls2"):
        p=os.path.join(case,f"contact_{ls}.csv")
        if os.path.exists(p): res[ls]=parse(p)
    jf=os.path.join(case,"contact_summary.json")
    json.dump(res,open(jf,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
    for ls in ("ls1","ls2"):
        if ls not in res: continue
        print(f"\n== {ls} ==")
        for real,d in res[ls].items():
            print(f'R{real:<2} {d["name"]:24} closed {d["n_closed"]}/{d["n_total"]} open {d["n_open"]} '
                  f'pavg {d["p_avg"]:.3f} pmax {d["p_max"]:.3f} gap {d["max_gap"]:.4f} fprs {d["fprs_max"]:.3f}')
