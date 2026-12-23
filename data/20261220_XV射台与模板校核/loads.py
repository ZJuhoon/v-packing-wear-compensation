import numpy as np,sys
from pathlib import Path
p=Path(sys.argv[1])
with open(p/'mesh.cdb') as f:
 h=next(l for l in f if l.startswith('NBLOCK'));n=int(h.split(',')[-1]);next(f)
 xyz=np.zeros((n+1,3))
 for _ in range(n):
  l=next(f);xyz[int(l[:9])]=[float(l[j:j+21].strip() or 0) for j in (27,48,69)]
 h=next(l for l in f if l.startswith('EBLOCK'));ne=int(h.split(',')[-1]);next(f)
 e=np.array([list(map(int,(next(f)+next(f)).split()[11:])) for _ in range(ne)])
np.save(p/'nodes',xyz)
x,y,z=xyz.T
z[:]=z.round(5)
np.save(p/"corners",np.unique(e[:,:4]))
tri=np.vstack([e[:,ids] for ids in [[4,5,6],[4,8,7],[5,9,8],[6,7,9]] if True])
tri=tri[(z[tri]==150).all(1)|(z[tri]==0).all(1)]
a,b,c=xyz[tri].transpose(1,0,2)
area=2*np.linalg.norm(np.cross(b-a,c-a),axis=1)
sel=((w0:=(a[:,2]))==150)&(abs(a[:,0])<230)&(abs(a[:,1])<180)
for i,j in [(-365,245),(365,245),(0,-340)]:sel|=(w0==0)&(np.hypot(a[:,0]-i,a[:,1]-j)<130)
a,b,c,area,tri=a[sel],b[sel],c[sel],area[sel],tri[sel]
pts=np.array([(i+.33,j+.33) for i in range(10) for j in range(10-i)]+[(i+.67,j+.67) for i in range(9) for j in range(9-i)])/10
u,v,w=(a[:,None,:]+(b-a)[:,None,:]*(1-2*pts[:,0,None])+(c-a)[:,None,:]*(1-2*pts[:,1,None])).transpose(2,0,1)

def load(mask):
 t=np.bincount(tri.flatten(),weights=np.repeat(area*mask.mean(1)/3,3),minlength=n+1)
 print(round(t.sum(),1),end=' ')
 return t/t.sum()
pins=[(-365,245),(365,245),(0,-340)]
R=[load((w==0)&(np.hypot(u-i,v-j)<80)) for i,j in pins]
mat=np.array([np.ones(n+1),x,y])
base=['resume,grid,db','/solu','antype,static','eqslv,pcg,1e-8','/nopr']
for k,(i,j) in enumerate(pins):
 idx=np.argmin((x-i-45)**2+(y-j)**2+z**2)
 base.append(f'd,{idx},uz,0')
 if k<2:base.append(f'd,{idx},uy,0')
 if k==0:base.append(f'd,{idx},ux,0')
for tag,width,inner,offset in [('full',125,0,0),('rim',125,105,0),('ecc',125,105,50)]:
 d=np.maximum(abs(u-offset),abs(v))
 q=load((w==150)&(d<=width)&(d>=inner))
 r=np.linalg.solve(mat@np.array(R).T,mat@q)
 F=(r@np.array(R)-q)*980000
 print(tag,r,mat@F)
 lines=base+[f'f,{i},fz,{F[i]:.12g}' for i in np.flatnonzero(F)]
 lines+=['/gopr','solve','finish','save','/post1','set,last','prrsol','*dim,tab,array,%d,4'%n,'*vget,tab(1,1),node,1,u,z','*vget,tab(1,2),node,1,s,eqv','*vget,tab(1,3),node,1,s,1','*vget,tab(1,4),node,1,s,3',f'*cfopen,{tag},dat','*vwrite,tab(1,1),tab(1,2),tab(1,3),tab(1,4)','(4E20.10)','*cfclos','finish','/exit,nosave']
 (p/(tag+'.inp')).write_text('\n'.join(lines))
np.save(p/'faces',tri)
