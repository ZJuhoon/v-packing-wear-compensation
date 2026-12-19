exec(open("work/t.py",encoding="utf8").read().replace("if any(x in n","if False and any(x in n"))
for n,(p,S,o,M) in a.items():
 if n.startswith(('003_','G24_CTX','011_','002_','010_','012_','013_','014_')):
  print(n)
  if n.startswith(('012_','013_','014_')):print(np.round(p.min(0),3),np.round(p.max(0),3));continue
  for h in S:
   if not D[h].startswith("ADVANCED_FACE"):continue
   k=R[h][-1]
   if not D[k].startswith(("CONICAL_SURFACE","CYLINDRICAL_SURFACE","PLANE ")):continue
   seen=set();pts=[];walk(h);q=np.array(pts)@M+o
   if len(q) and q[:,2].max()>-30 and np.hypot(q[:,0],q[:,1]).min()<16.6 and q[:,2].min()<34 and (not D[k].startswith('PLANE') or n.startswith(('002','010'))):
    print(D[k].split('_')[0][:4],sorted(set((round(float(z),3),round(float(np.hypot(x,y)),3)) for x,y,z in q))[:5],np.round(frame(R[k][0])[1][2],3))
