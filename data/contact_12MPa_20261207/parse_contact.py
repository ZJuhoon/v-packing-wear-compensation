# -*- coding: utf-8 -*-
# 12MPa new-contact offline integration: dA=2*pi*r*dell, F_N=sum(p_n*dA)
# state: 1 open, 1.5 near-open, 2 closed sliding, 3 closed sticking
import csv, math, os, sys, json

RING_NAME = {3: "R1", 4: "R2", 5: "R3"}

def load(path):
    rows = []
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        lines = [ln.strip() for ln in f if ln.strip()]
    for ln in lines[1:]:
        p = ln.split()
        if len(p) < 11:
            continue
        rows.append(dict(
            elem=float(p[0]), real=int(float(p[1])),
            r1=float(p[2]), z1=float(p[3]), r2=float(p[4]), z2=float(p[5]),
            dlen=float(p[6]), cp=float(p[7]), st=float(p[8]),
            gap=float(p[9]), fpen=float(p[10])))
    return rows

def analyze(rows):
    res = {}
    for real, name in RING_NAME.items():
        g = [r for r in rows if r["real"] == real]
        if not g:
            continue
        dA = [2*math.pi*((r["r1"]+r["r2"])/2.0)*r["dlen"] for r in g]
        closed = [i for i, r in enumerate(g) if r["st"] >= 2]
        near = [i for i, r in enumerate(g) if abs(r["st"]-1.5) < 1e-6]
        Fn = sum(g[i]["cp"]*dA[i] for i in range(len(g)))
        Aclosed = sum(dA[i] for i in closed)
        Anear = sum(dA[i] for i in closed + near)
        pavg = Fn/Aclosed if Aclosed > 0 else 0.0
        pavg_near = Fn/Anear if Anear > 0 else 0.0
        pmax = max(r["cp"] for r in g)
        maxgap = max(r["gap"] for r in g)
        mingap = min(r["gap"] for r in g)
        res[name] = dict(
            n_total=len(g), n_closed=len(closed), n_near=len(near),
            A_closed_mm2=round(Aclosed, 4), A_near_mm2=round(Anear, 4),
            F_N_N=round(Fn, 3), p_avg_MPa=round(pavg, 4),
            p_avg_near_MPa=round(pavg_near, 4), p_max_MPa=round(pmax, 4),
            max_gap_mm=round(maxgap, 6), min_gap_mm=round(mingap, 6),
            dA_unit_mm2=round(dA[0], 4))
    return res

if __name__ == "__main__":
    src = sys.argv[1]
    label = sys.argv[2] if len(sys.argv) > 2 else "case"
    rows = load(src)
    res = analyze(rows)
    print("== %s  (%s) ==" % (label, os.path.basename(src)))
    for name, v in res.items():
        print("  %s  F_N=%8.2f N  A_closed=%7.3f mm2  p_avg=%6.3f MPa  "
              "p_max=%6.3f MPa  closed=%d/%d  maxgap=%.5f minG=%.5f" %
              (name, v["F_N_N"], v["A_closed_mm2"], v["p_avg_MPa"],
               v["p_max_MPa"], v["n_closed"], v["n_total"],
               v["max_gap_mm"], v["min_gap_mm"]))
    if len(sys.argv) > 3:
        with open(sys.argv[3], "w", encoding="utf-8") as f:
            json.dump({label: res}, f, ensure_ascii=False, indent=2)
