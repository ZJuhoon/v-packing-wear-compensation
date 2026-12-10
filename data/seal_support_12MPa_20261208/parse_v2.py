# -*- coding: utf-8 -*-
"""Parse supported-case contact csv + loads csv for the v2 two-step baseline.

Balance convention (FY, N):
  Constraint reactions counted: SHAFT, SUPPORT, HOUSING.
  External loads: INLET (pressure push, +Y), PRELOAD (spring push, -Y).
  GLAND / GLAND_LOWI / GLAND_LOWO are free follower nodes after LS2 release:
  their RFY field is a residual/contact quantity and is NOT counted in equilibrium.
"""
import csv, json, os, sys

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
REACTION_GROUPS = {"SHAFT", "SUPPORT", "HOUSING"}
LOAD_GROUPS = {"INLET", "PRELOAD"}
DISP_GROUPS = {"GLAND", "GLAND_LOWI", "GLAND_LOWO"}


def parse_contact(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r.get("pair"):
                rows.append(r)
    by = {}
    for r in rows:
        real = int(float(r["pair"]))
        d = by.setdefault(real, {"n": 0, "closed": 0, "open": 0, "cp": [], "gap": [], "fprs": []})
        d["n"] += 1
        st = float(r["stat"]); cp = float(r["cpres"]); gap = float(r["gap"])
        fp = max(float(r["fprs_i"]), float(r["fprs_j"]))
        if st >= 2:
            d["closed"] += 1; d["cp"].append(cp); d["gap"].append(gap)
        else:
            d["open"] += 1
        d["fprs"].append(fp)
    out = {}
    for real, d in sorted(by.items()):
        n = len(d["cp"])
        out[real] = {
            "name": REAL_NAME.get(real, "?"),
            "n_total": d["n"], "n_closed": d["closed"], "n_open": d["open"],
            "p_avg": round(sum(d["cp"]) / n, 4) if n else 0.0,
            "p_max": round(max(d["cp"]), 4) if n else 0.0,
            "max_gap": round(max(d["gap"]), 5) if d["gap"] else 0.0,
            "fprs_max": round(max(d["fprs"]), 5),
        }
    return out


def parse_loads(path):
    groups = {}
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            g = r["group"].strip()
            mean = float(r["mean_q_or_uy"]); maxc = float(r["max_q_or_rf"]); fy = float(r["fy_or_count"])
            if g in REACTION_GROUPS:
                reaction_fy = maxc  # constraint reaction lives in the second column
                load_fy = None
            elif g in LOAD_GROUPS:
                reaction_fy = None
                load_fy = fy        # pressure resultant lives in the third column
            else:
                reaction_fy = None
                load_fy = None
            groups[g] = {"mean": mean, "max": maxc, "fy": fy,
                         "reaction_fy": reaction_fy, "load_fy": load_fy}
    resid = 0.0
    for g in REACTION_GROUPS:
        if g in groups:
            resid += groups[g]["reaction_fy"]
    for g in LOAD_GROUPS:
        if g in groups:
            resid += groups[g]["load_fy"]
    follower = {g: groups[g] for g in DISP_GROUPS if g in groups}
    return {"groups": groups, "balance_resid_N": round(resid, 4), "follower": follower}


if __name__ == "__main__":
    case = sys.argv[1]
    res = {"contact": {}, "loads": {}}
    for ls in ("ls1", "ls2"):
        cp = os.path.join(case, f"contact_{ls}.csv")
        lp = os.path.join(case, f"loads_{ls}.csv")
        if os.path.exists(cp):
            res["contact"][ls] = parse_contact(cp)
        if os.path.exists(lp):
            res["loads"][ls] = parse_loads(lp)
    jf = os.path.join(case, "contact_summary.json")
    json.dump(res, open(jf, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    for ls in ("ls1", "ls2"):
        if ls in res["loads"]:
            L = res["loads"][ls]
            print(f"\n== loads {ls}  balance residual = {L['balance_resid_N']} N")
            for g, v in L["groups"].items():
                tag = "RF" if g in REACTION_GROUPS else ("LOAD" if g in LOAD_GROUPS else "free")
                fy = v["reaction_fy"] if v["reaction_fy"] is not None else v["load_fy"]
                fys = f"{fy:12.4f}" if fy is not None else "          -"
                print(f"  {g:12} [{tag:4}] mean/uy {v['mean']:12.5f}  fy/RF {fys}")
        if ls in res["contact"]:
            print(f"\n== contact {ls} ==")
            for real, d in res["contact"][ls].items():
                print(f'R{real:<2} {d["name"]:24} closed {d["n_closed"]}/{d["n_total"]} '
                      f'pavg {d["p_avg"]:.3f} pmax {d["p_max"]:.3f} fprs {d["fprs_max"]:.3f}')
