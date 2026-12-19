exec(open("work/t.py",encoding="utf8").read().replace("if any(x in n","if False and any(x in n"))
for n,(p,S,o,M) in a.items():
 if n.startswith(('G24_CTX','G24_ORIG_22','A22R08_SERVICE_FOLLOWER_M','003_','001_','012_','008_')):
  print(n)
  res=set()
  for h in S:
   if not D[h].startswith("ADVANCED_FACE"):continue
   k=R[h][-1]
   if not D[k].startswith(('CYLINDRICAL_SURFACE','CONICAL_SURFACE')):continue
   o1,M1=frame(R[k][0]);direct=M1[2]@M
   seen=set();pts=[];walk(h);q=np.array(pts)@M+o
   if not len(q):continue
   r0=float(D[k].split(',')[-1].split(')')[0])
   if n.startswith('G24_CTX') and q[:,2].max()<-340:continue
   if n.startswith('003') and abs(direct[2])<.99:continue
   if n.startswith('G24_ORIG_22') and q[:,2].min()<-650 and r0<10:continue
   rs=np.hypot(q[:,0],q[:,1])
   res.add((D[k][:2],round(r0,3),tuple(np.round(direct,2).tolist()),tuple(np.round([q[:,2].min(),q[:,2].max(),rs.min(),rs.max()],4).tolist())))
  for row in sorted(res):print(*row)
