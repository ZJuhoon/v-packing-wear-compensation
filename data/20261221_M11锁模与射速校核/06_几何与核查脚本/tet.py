import numpy as np
d=np.load('disk.npz')
xyz=d['xyz']+[0,340,5];conn=d['el'][:,[0,1,2,3,4,5,6,7,9,8]]
X,Y,Z=xyz.T
faces=d['face']-1
q=xyz[faces];x,y,z=q.mean(axis=1).T
a,b,c=q[:,:3].transpose(1,0,2);area=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
def load(mask,coef):
 ids=faces[mask,3:];w=area[mask];force=np.bincount(ids.ravel(),weights=np.repeat(w/3,3),minlength=len(xyz))
 B=np.array([np.ones(len(X)),X,Y]);cent=(B@force)/force.sum()
 rhs=np.array([1,0,0]) if coef==1 else cent
 return force*(B.T@np.linalg.solve((B*force)@B.T,rhs))*coef*980000
pads=[(abs(x-a)<50)&(abs(y-b)<37.5)&(abs(z-48)<1e-4) for a in (-140,140) for b in (-95,95)]
sup=sum(load(p,.25) for p in pads)
with open('disk.inp','w') as f:
 w=lambda s:f.write(s+'\n')
 w('/prep7\net,1,187\nmp,ex,1,206000\nmp,prxy,1,.30\n/nopr')
 for i,(a,b,d) in enumerate(xyz,1):w(f'n,{i},{a},{b},{d}')
 for r in conn:w('e,%d,%d,%d,%d,%d,%d,%d,%d\nemore,%d,%d'%tuple(r))
 w('/gopr\nfinish\n/solu\neqslv,pcg,1e-7')
 for a,b,dof in [(-140,95,'xyz'),(140,95,'yz'),(140,-95,'z')]:
  u=np.argmin((X-a)**2+(Y-b)**2+(Z-48)**2)
  for key in dof:w(f'd,{u+1},u{key},0')
 for i,side in enumerate([455,250],1):
  base=load((abs(z)<1e-4)&(abs(x)<side/2)&(abs(y)<side/2),1)
  B=np.array([np.ones(len(X)),X,Y]);F=sup-base*(B.T@np.linalg.solve((B*base)@B.T,B@sup))
  print(len(conn),F@X,F@Y,F.sum(),(sup@X)/980000,(sup@Y)/980000,flush=True)
  np.savez('disk'+str(i),F=F,xyz=xyz)
  w('fdele,all,all\n/nopr')
  for u in np.flatnonzero(F):w(f'f,{u+1},fz,{F[u]:.10f}')
  w(f'/gopr\ntime,{i}\nsolve')
 s=open('bal.py').read();j='disk';h=22;part=85904
 exec("if True:\n"+s[s.index(" w('finish\\n/post1"):])

