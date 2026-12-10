# -*- coding: utf-8 -*-
"""Batch summarize v2 two-step baseline cases into Markdown tables."""
import csv, os, sys, json

SOLVER = r"E:\ANSYS_SOLVER\seal_support_12mpa_20261208"

# case dir -> (preload N, inlet label, interference um, fpp stage)
CASES = {
    "pre015_inner_j":            (176.04, "inner",  20, "-"),
    "pre020_inner_j2":           (230.24, "inner",  20, "-"),
    "pre015_backface_k":         (176.04, "backface",20, "-"),
    "pre020_backface_k5":        (230.24, "backface",20, "-"),
    "pre015_inner_10um_k6":      (176.04, "inner",  10, "-"),
    "pre020_inner_10um_k7":      (230.24, "inner",  10, "-"),
}

REACT = ("SHAFT", "SUPPORT", "HOUSING")
LOAD = ("INLET", "PRELOAD")


def read_loads(path):
    g = {}
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            name = r["group"].strip()
            mean = float(r["mean_q_or_uy"]); maxc = float(r["max_q_or_rf"]); fy = float(r["fy_or_count"])
            g.setdefault(name, []).append((mean, maxc, fy))
    out = {}
    for name, rows in g.items():
        mean, maxc, fy = rows[0]
        if name in REACT:
            out[name] = maxc
        elif name in LOAD:
            out[name] = fy
        elif name == "GLAND_LO":
            out["gland_uy"] = mean
        elif name == "GLAND":
            out["gland_uy_top"] = mean
    resid = sum(out.get(k, 0.0) for k in REACT) + sum(out.get(k, 0.0) for k in LOAD)
    out["resid"] = resid
    return out


def read_contact(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r.get("pair"):
                rows.append(r)
    by = {}
    for r in rows:
        real = int(float(r["pair"]))
        d = by.setdefault(real, {"n": 0, "closed": 0, "cp": []})
        d["n"] += 1
        if float(r["stat"]) >= 2:
            d["closed"] += 1; d["cp"].append(float(r["cpres"]))
    res = {}
    for real, d in by.items():
        res[real] = (d["closed"], d["n"],
                     round(sum(d["cp"]) / len(d["cp"]), 3) if d["cp"] else 0.0,
                     round(max(d["cp"]), 3) if d["cp"] else 0.0)
    return res


def main():
    lines = []
    # Load balance table, LS3 (pressurized)
    lines.append("### 轴向反力与平衡（LS3 加压后，N）\n")
    lines.append("| 算例 | 预紧 | 口径 | 过盈 | SHAFT | SUPPORT | HOUSING | INLET | PRELOAD | 残差 | 压盖UY(mm) |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|")
    contact_ls2 = {}
    for cdir, (pre, inlet, um, fpp) in CASES.items():
        lp = os.path.join(SOLVER, cdir, "loads_ls2.csv")
        cp = os.path.join(SOLVER, cdir, "contact_ls2.csv")
        if not os.path.exists(lp):
            continue
        L = read_loads(lp)
        contact_ls2[cdir] = read_contact(cp) if os.path.exists(cp) else {}
        lines.append("| {d} | {p:.2f} | {i} | {u} | {s:.2f} | {su:.2f} | {h:.2f} | {il:.2f} | {pr:.2f} | {rs:.3f} | {uy:.4f} |".format(
            d=cdir, p=pre, i=inlet, u=um, s=L.get("SHAFT",0), su=L.get("SUPPORT",0),
            h=L.get("HOUSING",0), il=L.get("INLET",0), pr=L.get("PRELOAD",0),
            rs=L["resid"], uy=L.get("gland_uy", 0)))
    # LS2 preload-only table
    lines.append("\n### 轴向反力与平衡（LS2 预紧释放后，N）\n")
    lines.append("| 算例 | 预紧 | 口径 | 过盈 | SHAFT | SUPPORT | HOUSING | PRELOAD | 残差 | 压盖UY(mm) |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|")
    for cdir, (pre, inlet, um, fpp) in CASES.items():
        lp = os.path.join(SOLVER, cdir, "loads_ls1.csv")
        if not os.path.exists(lp):
            continue
        L = read_loads(lp)
        lines.append("| {d} | {p:.2f} | {i} | {u} | {s:.2f} | {su:.2f} | {h:.2f} | {pr:.2f} | {rs:.3f} | {uy:.4f} |".format(
            d=cdir, p=pre, i=inlet, u=um, s=L.get("SHAFT",0), su=L.get("SUPPORT",0),
            h=L.get("HOUSING",0), pr=L.get("PRELOAD",0), rs=L["resid"], uy=L.get("gland_uy",0)))

    # Contact lip table LS3
    NAMES = {3:"R1-轴",4:"R2-轴",5:"R3-轴",14:"R1-壳",15:"R2-壳",16:"R3-壳"}
    lines.append("\n### 三道内外唇接触状态（LS3，闭合/总数，pavg/pmax MPa）\n")
    header = "| 算例 | " + " | ".join(NAMES.values()) + " |"
    lines.append(header); lines.append("|" + "---|" * (len(NAMES)+1))
    for cdir, contact in contact_ls2.items():
        cells = [cdir]
        for real in NAMES:
            if real in contact:
                cl, n, pa, pm = contact[real]
                cells.append(f"{cl}/{n}<br>{pa}/{pm}")
            else:
                cells.append("-")
        lines.append("| " + " | ".join(cells) + " |")

    out = "\n".join(lines)
    print(out)
    outdir = r"E:\三道V型填料磨损与碟簧补偿分析\05_结果数据\seal_support_12MPa_20261208"
    with open(os.path.join(outdir, "v2_对照表_片段.md"), "w", encoding="utf-8") as f:
        f.write(out)


if __name__ == "__main__":
    main()
