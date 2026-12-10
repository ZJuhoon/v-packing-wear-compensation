# -*- coding: utf-8 -*-
import json, csv, os
OD = os.path.dirname(os.path.abspath(__file__))
CASES = [
    ("v4_pre015_LS1", "pre015", 176.036, "LS1_preload"),
    ("v4_pre015_LS2", "pre015", 176.036, "LS2_12MPa"),
    ("v4_pre020_LS1", "pre020", 230.240, "LS1_preload"),
    ("v4_pre020_LS2", "pre020", 230.240, "LS2_12MPa"),
]
PAIR_ORDER = ["R1_lip","R2_lip","R3_lip","R1-R2_inter","R2-R3_inter","follower-R3","OD-housing"]
rows = []
for jkey, case, pre, ls in CASES:
    jf = os.path.join(OD, jkey + ".json")
    if not os.path.exists(jf): continue
    data = json.load(open(jf, encoding="utf-8"))
    pairs = data[jkey]
    for p in PAIR_ORDER:
        d = pairs[p]
        rows.append({"case":case,"preload_N":round(pre,3),"loadstep":ls,"pair":p,
            "real":d["real"],"F_N_N":round(d["F_N_N"],3),"A_closed_mm2":round(d["A_closed_mm2"],4),
            "p_avg_MPa":round(d["p_avg_MPa"],4),"p_max_MPa":round(d["p_max_MPa"],4),
            "closed":d["n_closed"],"total":d["n_total"],"max_gap_mm":round(d["max_gap_mm"],5),
            "fpen_max_MPa":round(d["fpen_max"],5)})
out = os.path.join(OD, "contact_12MPa_v4.csv")
with open(out,"w",newline="",encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
for r in rows:
    print(f'{r["case"]:8} {r["loadstep"]:12} {r["pair"]:13} F_N={r["F_N_N"]:8.2f} closed={r["closed"]}/{r["total"]:2} pavg={r["p_avg_MPa"]:.3f} pmax={r["p_max_MPa"]:.3f}')
print("WROTE", out, "rows=", len(rows))
