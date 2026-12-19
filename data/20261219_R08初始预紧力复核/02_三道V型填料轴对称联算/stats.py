import numpy as np
for j in ['joint','fit','refine']:
 for st in [2,3]:
  v=np.loadtxt(f'{j}p{st}.csv',delimiter=',')
  print(j,st)
  for i in (3,4,5):
   p=v[v[:,1]==i,2]
   print(i,len(p),np.round([min(p),p.mean(),max(p)],3))
