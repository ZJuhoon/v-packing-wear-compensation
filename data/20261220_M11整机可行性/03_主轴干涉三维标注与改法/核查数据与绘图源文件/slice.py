import numpy as np
for n in ['016','144']:
 a=np.fromfile(n+'.bin','f').reshape(-1,3,3)
 for tri in a:
  pts=[]
  for u,v in zip(tri,np.roll(tri,1,0)):
   if min(u[0],v[0])<=.03<max(u[0],v[0]):pts.append(u+(v-u)*((.03-u[0])/(v[0]-u[0])))
  if len(pts)==2 and 10<pts[0][1]<19 and 2<pts[0][2]<42 and np.linalg.norm(pts[0]-pts[1])>.05:print(n,*[p[1:].round(4) for p in pts])
