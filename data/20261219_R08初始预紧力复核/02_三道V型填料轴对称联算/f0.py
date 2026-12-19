import numpy as np
c=np.loadtxt('catalog.csv',encoding='utf-8-sig',skiprows=1,delimiter=',')
print(c[140])
x,y=-np.loadtxt('r08f.csv',delimiter=',').T
u=np.linspace(.18,.25,70001)
for v in [np.interp(1.4-u,c[:,0],c[:,3]),np.full(len(u),c[140,3])]:
 i=np.argmin(abs(v-np.interp(u,x,y))); print(u[i],v[i],1.4-u[i])
