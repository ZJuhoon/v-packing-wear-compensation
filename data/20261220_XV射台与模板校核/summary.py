from pathlib import Path
import numpy as np
for tag in ['m1','m2','m3']:
 p=Path(tag)
 for case in ('full','rim','ecc'):
  f=p/(case+'.dat')
  if not f.exists():continue
  a=np.loadtxt(f);xyz=np.load(p/'nodes.npy')[1:];i=np.load(p/'corners.npy')-1
  if len(a)!=len(xyz):continue
  x,y,z=xyz.T;u,s,t,c=a.T
  print(tag,case,len(i),sum(s[i]==0),u.min(),np.ptp(u[(z==150)&(abs(x)<=125)&(abs(y)<=125)]))
  for v in [s,t,-c]:
   j=i[v[i].argmax()];print(round(v[j],2),xyz[j].round(1),np.percentile(v[i],99.9).round(2))
