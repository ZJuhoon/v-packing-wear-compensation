# -*- coding: utf-8 -*-
import json, csv, os

OD = os.path.dirname(os.path.abspath(__file__))

cases = {
    "pre015": dict(preload_mm=0.15, top_FY=176.03634, follower_UY=-0.000011,
                   shaft_FY=-60.33812,
                   j1="pre015_ls1.json", j2="pre015_ls2.json"),
    "pre020": dict(preload_mm=0.20, top_FY=230.24000, follower_UY=-0.000048,
                   shaft_FY=-109.12180,
                   j1="pre020_ls1.json", j2="pre020_ls2.json"),
}
rings = ["R1", "R2", "R3"]

def load_json(fn):
    with open(os.path.join(OD, fn), "r", encoding="utf-8") as f:
        d = json.load(f)
    return list(d.values())[0]

def status(nc, nt):
    if nc == nt:
        return "全周闭合"
    if nc > 0:
        return "部分闭合, %d 单元脱开" % (nt - nc)
    return "脱开"

rows = []
header = ["case", "preload_mm", "loadstep", "ring", "F_N_N", "A_closed_mm2",
          "p_avg_MPa", "p_max_MPa", "closed_over_total", "contact_status",
          "max_open_gap_mm", "min_penetration_mm", "follower_UY_mm",
          "follower_top_FY_N", "shaft_end_reaction_FY_N", "note"]

for cid, c in cases.items():
    ls1 = load_json(c["j1"])
    ls2 = load_json(c["j2"])
    for ls, label, UY in [(ls1, "LS1_preload", ""), (ls2, "LS2_pressure_12MPa", c["follower_UY"])]:
        for r in rings:
            v = ls[r]
            nt, nc = v["n_total"], v["n_closed"]
            note = "FSUM based on final geometry; housing/lower-support axial reaction not listed separately"
            if ls is ls1:
                note = "LS1 preload only; follower displacement not extracted. " + note
            rows.append([
                cid, c["preload_mm"], label, r,
                v["F_N_N"], v["A_closed_mm2"], v["p_avg_MPa"], v["p_max_MPa"],
                "%d/%d" % (nc, nt), status(nc, nt),
                v["max_gap_mm"], v["min_gap_mm"], UY,
                c["top_FY"] if ls is ls2 else c["top_FY"],
                c["shaft_FY"] if ls is ls2 else "",
                note])

out = os.path.join(OD, "contact_12MPa.csv")
with open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(header)
    w.writerows(rows)
print("written", out, "rows=", len(rows))
for r in rows:
    print("  %-7s %-20s %s F_N=%8.2f A=%8.3f pavg=%6.3f closed=%s" %
          (r[0], r[2], r[3], r[4], r[5], r[6], r[8]))
