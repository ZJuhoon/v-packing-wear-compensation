from occ import *
import math
def imp(n,i=0):
 v=o.importShapes(str(n)+'.step')
 t=D[n][i];mat=t[:9].reshape(3,3).T
 if abs(np.trace(mat)+1)<1e-5:o.rotate(v,0,0,0,*np.linalg.eigh(mat)[1][:,-1],math.pi)
 else:assert np.allclose(mat,np.eye(3))
 o.translate(v,*(t[9:12]*1000));return v
for a,b in [(2384158,2468206),(2384158,2355932),(483214,2469095),(483214,2745489),(483214,2807036),(2355932,2441898),(2355932,2468206)]:
 try:
  l=imp(a);r=imp(b);v,_=o.intersect(l,r)
  print(a,b,round(sum(o.getMass(*p) for p in v),3),flush=True)
 except Exception as e:print(a,b,e)
