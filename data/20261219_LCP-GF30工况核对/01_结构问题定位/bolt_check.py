exec(open("work/t.py",encoding="utf8").read().replace("if any(x in n","if False and any(x in n"))
for n,(p,S,o,M) in a.items():
 if not n.startswith(('003_','001_','011_','007_')):continue
 print(n)
 for k in S:
  if not D[k].startswith('CYLINDRICAL_SURFACE'):continue
  b,Q=frame(R[k][0]);x,y,z=b@M+o
  if abs(abs(x)-25)<.1 and abs(abs(y)-26.5)<.1:print(round(x,2),round(y,2),round(z,2),round(float(D[k].split(',')[-1].split(')')[0]),3))
 print(sorted(set((round(float(z),3),round(float(np.hypot(abs(x)-25,abs(y)-26.5)),3)) for x,y,z in p if np.hypot(abs(x)-25,abs(y)-26.5)<10 and z>15)))
