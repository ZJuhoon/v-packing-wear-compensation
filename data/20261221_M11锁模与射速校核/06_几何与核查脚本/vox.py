import numpy as np,sys
from pathlib import Path
def voxel(part,h):
 tri=np.fromfile(str(part)+'_0.bin','f').astype(float).reshape(-1,3,3)
 if part==483214:tri-=[27.5,47.496076,-67.5]
 else:tri-=[0,240,-40]
 lo=tri.min((0,1));hi=tri.max((0,1))
 x,y,z=[np.arange(np.floor(l/h)*h+.5*h,u,h) for l,u in zip(lo,hi)]
 counts=np.zeros((len(x),len(y),len(z)+1),dtype=np.int16)
 for a,b,c in tri:
  aa,bb,cc=b-a,c-a,a
  den=aa[0]*bb[1]-aa[1]*bb[0]
  if abs(den)<1e-7:continue
  pts=np.array([a,b,c]);l,m=pts.min(0),pts.max(0)
  ix=np.where((x>=l[0]-.001)&(x<=m[0]+.001))[0];iy=np.where((y>=l[1]-.001)&(y<=m[1]+.001))[0]
  if not ix.size or not iy.size:continue
  X=x[ix,None]-a[0]+.000041;Y=y[None,iy]-a[1]+.000015
  U=(X*bb[1]-Y*bb[0])/den;V=(Y*aa[0]-X*aa[1])/den
  i,j=np.where((U>=0)&(V>=0)&(U+V<=1));Z=a[2]+U[i,j]*aa[2]+V[i,j]*bb[2]
  counts[ix[i],iy[j],np.searchsorted(z,Z)]+=1
 print('odd',np.sum(counts.sum(2)%2),'bounds',lo,hi)
 mask=counts.cumsum(2)[:,:,:-1]%2==1
 return np.stack(np.meshgrid(x,y,z,indexing='ij'),-1)[mask]
if __name__=='__main__':
 for p in [483214,28823]:
  for h in ([10,7.5] if p==483214 else [10,8]):
   c=voxel(p,h);print(p,h,len(c),len(c)*h**3/1e9,c.min(0),c.max(0))
   np.save(str(p)+'_'+str(h),c)
