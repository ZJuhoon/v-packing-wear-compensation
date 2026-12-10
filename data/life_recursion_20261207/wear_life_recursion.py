# -*- coding: utf-8 -*-
# Three V-packing wear-life recursion, conditional ASSUMED industry baseline.
# Not a machine-pair calibrated life. F_N / contact area / restored preload must be
# confirmed by contact FEA; spring compensation here uses report curve + placeholder steps.
import math, csv, os

# ---- geometry (source: STEP / nameplate) ----
d_mm = 22.0
C_mm = math.pi * d_mm
A_i_mm2 = 146.9          # per-ring contact area, assumed from old model (b~2.13 mm)

# ---- operating ----
p_i_MPa = 20.0
p_n_MPa = 12.0           # user-specified normal contact pressure baseline (wear calc)

# ---- wear constitutive (ASSUMED industry baseline; k_s sensitivity range) ----
ks_base = 3.0e-6
ks_lo, ks_hi = 1.2e-6, 5.0e-6
H_MPa = 25.0
mu = 0.085

# ---- leakage criterion (ASSUMED placeholder; to be FEA/test calibrated) ----
hcrit_base_um = 80.0
hcrit_lo_um, hcrit_hi_um = 50.0, 100.0

# ---- slip per cycle; missing items are explicit placeholders ----
s2 = 0.100               # injection forward, pure axial (100 mm)
L3 = 0.005               # discharge back-off, placeholder 0..0.01 m
N1_turns = 1.0           # rotations during plastification, placeholder
L1 = 0.100               # retraction during plastification, placeholder
circ_m = math.pi * d_mm / 1000.0
s1 = math.sqrt((circ_m * N1_turns) ** 2 + L1 ** 2)
s3 = L3
s_c = s1 + s2 + s3

# ---- disc spring report curve (source), compression mm -> total force N ----
spring = [(0.020,24.478),(0.040,48.537),(0.070,84.068),(0.110,130.541),
          (0.150,176.036),(0.175,203.910),(0.200,232.621)]
preload_comp, preload_F = 0.150, 176.036
spring_k_Nmm = 1132.0
spring_limit_comp = 0.200   # report curve end only; NOT a verified physical limit

def spring_F(comp):
    if comp <= spring[0][0]: return spring[0][1]
    for i in range(1, len(spring)):
        x0,y0 = spring[i-1]; x1,y1 = spring[i]
        if comp <= x1:
            return y0 + (y1-y0)*(comp-x0)/(x1-x0)
    x1,y1 = spring[-1]; x0,y0 = spring[-2]
    k = (y1-y0)/(x1-x0)
    return y1 + k*(comp-x1)

def calc(ks, hcrit_um, sc):
    hcrit = hcrit_um/1000.0
    FN = p_n_MPa * A_i_mm2
    dh = ks * p_n_MPa * sc          # mm/cycle (Archard line wear)
    dV = ks * FN * sc              # mm3/cycle
    Nfirst = hcrit / dh
    return FN, dh, dV, Nfirst

FN, dh, dV, Nf = calc(ks_base, hcrit_base_um, s_c)

print("=== geometry / slip ===")
print("circumference m/cycle turn = %.5f" % circ_m)
print("s1=%.4f s2=%.4f s3=%.4f  s_c=%.4f m/cycle" % (s1,s2,s3,s_c))
print("=== baseline (ks=3.0e-6, hcrit=80um) ===")
print("F_N per ring = %.1f N" % FN)
print("wear depth per cycle = %.3e mm" % dh)
print("wear volume per cycle = %.4e mm3" % dV)
print("first-leak cycles per ring = %.0f" % Nf)

# sensitivity grid N_first: rows k_s, cols hcrit
ks_list = [ks_lo, ks_base, ks_hi]
hc_list = [hcrit_lo_um, hcrit_base_um, hcrit_hi_um]
grid = []
for ks in ks_list:
    row = []
    for hc in hc_list:
        _,_,_,N = calc(ks, hc, s_c)
        row.append(N)
    grid.append(row)

# conditional compensation model: each re-tightening re-compresses spring by d_disc mm,
# assume full restoration to baseline contact pressure (to be verified by FEA).
d_disc = 0.025
n_recomp = int(math.floor((spring_limit_comp - preload_comp)/d_disc))
total_cycles_cond = (n_recomp + 1) * Nf

print("=== conditional compensation model ===")
print("recompression steps to report end = %d" % n_recomp)
print("conditional total cycles (placeholder steps) = %.0f" % total_cycles_cond)

# write CSVs
out = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(out,"baseline_result.csv"),"w",newline="",encoding="utf-8") as f:
    w=csv.writer(f)
    w.writerow(["item","value","unit","status"])
    w.writerow(["circumference_per_turn",round(circ_m,5),"m","source"])
    w.writerow(["s1_plastification",round(s1,4),"m","assumed_placeholder"])
    w.writerow(["s2_injection",round(s2,4),"m","source"])
    w.writerow(["s3_backoff",round(s3,4),"m","assumed_placeholder"])
    w.writerow(["s_c_per_cycle",round(s_c,4),"m","assumed"])
    w.writerow(["F_N_per_ring",round(FN,1),"N","assumed_pn"])
    w.writerow(["wear_depth_per_cycle",format(dh,'.3e'),"mm/cycle","assumed"])
    w.writerow(["wear_volume_per_cycle",format(dV,'.4e'),"mm3/cycle","assumed"])
    w.writerow(["first_leak_cycles_per_ring",round(Nf),"cycle","conditional_assumed"])
    w.writerow(["recompression_steps",n_recomp,"-","conditional_placeholder"])
    w.writerow(["conditional_total_cycles",round(total_cycles_cond),"cycle","conditional_not_fea"])

with open(os.path.join(out,"sensitivity_Nfirst.csv"),"w",newline="",encoding="utf-8") as f:
    w=csv.writer(f)
    w.writerow(["ks_mm3/(N*m)","hcrit=50um","hcrit=80um","hcrit=100um"])
    for ks,row in zip(ks_list,grid):
        w.writerow([format(ks,'.1e')]+[round(x) for x in row])

with open(os.path.join(out,"spring_compensation_curve.csv"),"w",newline="",encoding="utf-8") as f:
    w=csv.writer(f)
    w.writerow(["compression_mm","spring_force_N","force_increment_vs_preload_N","note"])
    for c,F in spring:
        w.writerow([round(c,3),round(F,2),round(F-preload_F,2),
                    "report_end" if abs(c-spring_limit_comp)<1e-6 else ""])

print("CSVs written to", out)
