# -*- coding: utf-8 -*-
# r3: segment-based slip distance + 65s cycle-time conversion.
# Wear Archard V=k_s*F_N*s. All kinematic lengths/turns are ASSUMED placeholders
# until工艺卡 N1/L1/L2/L3 are supplied. Conditional estimate only, not calibrated life.
import csv, os, math

HERE=os.path.dirname(os.path.abspath(__file__))

# ---- kinematic assumptions (ASSUMED, to be backfilled from工艺卡) ----
d_m=0.022
C=math.pi*d_m                 # circumference m
n1_rpm=200.0                  # preplasticizing rotation, upper limit placeholder
v_ax=0.100                    # axial speed, m/s, upper limit placeholder
L1=0.100                      # metering retract travel m (displacement-derived placeholder)
L2=0.100                      # injection advance travel m (placeholder)
L3=0.005                      # back-off retract travel m (placeholder)
cycle_time_s=65.0             # one往复 cycle wall-clock, interpretation A: full cycle beat

t1=L1/v_ax
N1=n1_rpm*t1/60.0
s1t=C*N1
s1a=L1
s1=math.sqrt(s1t*s1t+s1a*s1a)
s2=L2
s3=L3
s_c=s1+s2+s3
print("C=%.5f m  t1=%.3fs  N1=%.3f rev  s1=%.4f  s2=%.4f  s3=%.4f  s_c=%.4f m/cycle"%(
    C,t1,N1,s1,s2,s3,s_c))
print("cycle_time=%.0f s  -> 1 cycle=%.5f h"%(cycle_time_s,cycle_time_s/3600.0))

A_i_mm2=146.9
rings={
 "R1_hp":  dict(FN=261.0, cov=4,  pavg=0.754, pmax=7.066),
 "R2_mid": dict(FN=375.1, cov=12, pavg=1.084, pmax=3.038),
 "R3_lp":  dict(FN=584.3, cov=20, pavg=1.689, pmax=3.049),
}
ks_base=3.0e-6; ks_lo,ks_hi=1.2e-6,5.0e-6
hc_base=80.0; hc_lo,hc_hi=50.0,100.0

def nfirst(FN,ks,hc_um,sc):
    pn=FN/A_i_mm2
    dh=ks*pn*sc
    return pn,dh,hc_um/1000.0/dh

rows=[]
for name,r in rings.items():
    pn,dh,Nf=nfirst(r["FN"],ks_base,hc_base,s_c)
    r.update(pn=pn,dh=dh,Nf=Nf,hours=Nf*cycle_time_s/3600.0,days=Nf*cycle_time_s/86400.0)
    print("%-7s FN=%6.1fN cov=%2d/20 pn=%5.3fMPa dh=%.3e Nfirst=%8.0f  =%7.1fh =%5.1fd"%(
        name,r["FN"],r["cov"],pn,dh,Nf,r["hours"],r["days"]))
    rows.append((name,r))

with open(os.path.join(HERE,"v2fea_sensitivity_r3.csv"),"w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["ring","F_N_N","pn_MPa","ks","hcrit_um","N_first","hours","days"])
    for name,r in rings.items():
        for ks in (ks_lo,ks_base,ks_hi):
            for hc in (hc_lo,hc_base,hc_hi):
                _,_,N=nfirst(r["FN"],ks,hc,s_c)
                w.writerow([name,round(r["FN"],1),round(r["pn"],3),format(ks,'.1e'),hc,
                            round(N),round(N*cycle_time_s/3600.0,1),round(N*cycle_time_s/86400.0,2)])

# ---- spring audited curves (mu=0.1, four stacks) ----
LOAD=[(0.000,0.00),(0.010,12.10),(0.020,23.91),(0.035,41.44),(0.055,64.50),
      (0.075,87.10),(0.095,109.32),(0.115,131.30),(0.135,153.24),(0.155,175.43),
      (0.175,198.29),(0.1875,212.59),(0.200,230.24)]
UNLOAD=[(0.000,0.200,231.15),(0.020,0.180,209.04),(0.050,0.150,175.44),
        (0.100,0.100,118.38),(0.150,0.050,59.88),(0.200,0.000,0.00)]
PRE_020=230.24
FORCE_TRAVEL=sorted([(f,t) for t,_,f in UNLOAD])
def travel_for_force(F):
    if F>=FORCE_TRAVEL[-1][0]: return 0.0
    if F<=FORCE_TRAVEL[0][0]: return FORCE_TRAVEL[-1][1]
    for (f0,t0),(f1,t1) in zip(FORCE_TRAVEL,FORCE_TRAVEL[1:]):
        if f0<=F<=f1: return t0+(t1-t0)*(F-f0)/(f1-f0)
    return FORCE_TRAVEL[-1][1]

with open(os.path.join(HERE,"v2fea_spring_r3.csv"),"w",newline="",encoding="utf-8") as f:
    w=csv.writer(f)
    w.writerow(["phase","compression_or_travel_mm","remaining_compression_mm",
                 "four_stack_force_N","incr_vs_pre020_N","note"])
    for c,F in LOAD:
        w.writerow(["loading",round(c,4),"",round(F,2),round(F-PRE_020,2),"audited mu0.1"])
    for t,rc,F in UNLOAD:
        w.writerow(["unloading",round(t,4),round(rc,4),round(F,2),round(F-PRE_020,2),
                    "released from 0.20 preload"])

with open(os.path.join(HERE,"v2fea_spring_examples_r3.csv"),"w",newline="",encoding="utf-8") as f:
    w=csv.writer(f)
    w.writerow(["example_required_remaining_force_N","max_release_travel_mm",
                "remaining_compression_mm","status"])
    for F in (50.0,100.0,150.0,200.0,230.0):
        t=travel_for_force(F)
        w.writerow([round(F,1),round(t,4),round(0.200-t,4),"conditional example, NOT validated F_seal"])

first=min(rows,key=lambda x:x[1]["Nf"])
print("earliest leak ring (baseline):",first[0],"Nfirst=%.0f"%first[1]["Nf"])
