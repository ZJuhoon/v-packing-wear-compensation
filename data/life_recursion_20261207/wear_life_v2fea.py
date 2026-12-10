# -*- coding: utf-8 -*-
# V2 FEA-backfilled recursion: per-ring F_N from axisymmetric v2 converged solution (LS2).
# Still ASSUMED k_s / h_crit / s_c; conditional estimate, not calibrated life.
import math, csv, os

d_mm=22.0; A_i_mm2=146.9
p_i=20.0

rings={
 "R1_hp": dict(FN=261.0, cov=4,  pavg=0.754, pmax=7.066),
 "R2_mid":dict(FN=375.1, cov=12, pavg=1.084, pmax=3.038),
 "R3_lp": dict(FN=584.3, cov=20, pavg=1.689, pmax=3.049),
}

ks_base=3.0e-6; ks_lo,ks_hi=1.2e-6,5.0e-6
hc_base=80.0; hc_lo,hc_hi=50.0,100.0
s_c=0.1216+0.1000+0.0050

def nfirst(FN,ks,hc_um,sc):
    pn=FN/A_i_mm2
    dh=ks*pn*sc
    return pn,dh,hc_um/1000.0/dh

print("s_c=%.4f m/cycle  A_i=%.1f mm2"%(s_c,A_i_mm2))
rows=[]
for name,r in rings.items():
    pn,dh,Nf=nfirst(r["FN"],ks_base,hc_base,s_c)
    r["pn"]=pn; r["dh"]=dh; r["Nf"]=Nf
    print("%-7s FN=%6.1fN cov=%2d/20 pn=%5.3fMPa dh=%.3e Nfirst=%8.0f"%(
        name,r["FN"],r["cov"],pn,dh,Nf))
    rows.append((name,r))

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"v2fea_sensitivity.csv"),"w",newline="",encoding="utf-8") as f:
    w=csv.writer(f)
    w.writerow(["ring","F_N_N","pn_MPa","ks","hcrit_um","N_first"])
    for name,r in rings.items():
        for ks in (ks_lo,ks_base,ks_hi):
            for hc in (hc_lo,hc_base,hc_hi):
                _,_,N=nfirst(r["FN"],ks,hc,s_c)
                w.writerow([name,round(r["FN"],1),round(r["pn"],3),format(ks,'.1e'),hc,round(N)])

spring=[(0.020,24.478),(0.040,48.537),(0.070,84.068),(0.110,130.541),
        (0.150,176.036),(0.175,203.910),(0.200,232.621)]
pre=176.036
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"v2fea_spring.csv"),"w",newline="",encoding="utf-8") as f:
    w=csv.writer(f)
    w.writerow(["compression_mm","spring_F_N","incr_vs_preload_N"])
    for c,F in spring: w.writerow([round(c,3),round(F,2),round(F-pre,2)])

first=min(rows,key=lambda x:x[1]["Nf"])
print("earliest leak ring (baseline):",first[0],"Nfirst=%.0f"%first[1]["Nf"])
