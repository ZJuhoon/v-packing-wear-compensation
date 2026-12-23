import numpy as np,sys
from pathlib import Path
j=sys.argv[1];h=10 if j.endswith('c') else (7.5 if j[0]=='u' else 8)
part={'u':483214,'l':28823,'r':85904}[j[0]]
c=np.load(str(part)+'_'+str(h)+'.npy')
corn=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]])
xyz,conn=np.unique((c[:,None,:]+(corn-.5)*h).reshape(-1,3),axis=0,return_inverse=True)
conn=conn.reshape(-1,8)+1
xyz[:,2]*={483214:150,28823:82,85904:48}[part]/max(xyz[:,2])
x,y,z=c.T;X,Y,Z=xyz.T
with open(j+'.inp','w') as f:
 w=lambda a:f.write(a+'\n')
 w('/prep7\n/title,M11 Load test 980 kN '+j+' mm-MPa\net,1,185\nmp,ex,1,206000\nmp,prxy,1,.30\n/uis,msgpop,3\n/nopr')
 for i,(a,b,d) in enumerate(xyz,1):w(f'n,{i},{a},{b},{d}')
 for r in conn:w('e,%d,%d,%d,%d,%d,%d,%d,%d'%tuple(r))
 w('/gopr\nfinish\n/solu\neqslv,pcg,1e-7')

 def weights(mask,side):
  nodes,ns=np.unique(conn[mask,side],return_counts=True)
  return nodes-1,ns/ns.sum()
 def fix(idx):
  for u,d in zip(idx,['ux,uy,uz','uy,uz','uz']):
   for key in d.split(','):w(f'd,{u+1},{key},0')
 def group(ms,sl):
  vs=[weights(m,sl) for m in ms]
  B=np.array([[1,X[t]@v,Y[t]@v] for t,v in vs]).T
  return vs,B
 def pads():return [(abs(x-a)<50.001)&(abs(y-b)<37.501) for a in [-140,140] for b in [-95,95]]
 def resultant(mask,sl):
  idx,v=weights(mask,sl);B=np.array([np.ones(len(idx)),X[idx],Y[idx]])
  v=v*(1+B.T@np.linalg.solve((B*v)@B.T,np.array([1,0,0])-B@v))
  assert min(v)>0
  return [(idx,v)],np.ones(1)
 def distributed(ms,sl):
  vs,B=group(ms,sl);coeff=np.linalg.lstsq(B,[1,0,0],rcond=None)[0]
  return vs,coeff
 bot=z==min(z);top=z==max(z)
 if part==483214:
  regions=[(np.hypot(x-a,y-b)>=45)&(np.hypot(x-a,y-b)<=75)&bot for a,b in [(-365,245),(365,245),(0,-340)]]
  sup=distributed(regions,slice(4))
 elif part==28823:sup=resultant(bot&(np.hypot(x,y)<222.5),slice(4))
 else:sup=distributed([p&bot for p in pads()],slice(4))
 idx=np.concatenate([t for t,v in sup[0]])
 fix([idx[np.argmin((X[idx]-a)**2+(Y[idx]-b)**2)] for a,b in [(-300,180),(300,180),(0,-310)]])
 for i,side in enumerate([455,250] if part!=28823 else [100,70],1):
  if part==28823:load=distributed([p&top&(abs(abs(x)-140)<side/2+.001)&(abs(abs(y)-95)<side*.375+.001) for p in pads()],slice(4,8))
  else:load=resultant(top&(abs(x)<=side/2)&(abs(y)<=side/2),slice(4,8))
  F=np.zeros(len(X))
  for (vs,cf),sign in [(sup,1),(load,-1)]:
   for (t,v),factor in zip(vs,cf):F[t]+=sign*980000*factor*v
  print(j,i,len(c),F.sum(),F@X,F@Y,sup[1],flush=True)
  np.savez(j+str(i),xyz=xyz,F=F)
  w('fdele,all,all\n/nopr')
  for u in np.flatnonzero(F):w(f'f,{u+1},fz,{F[u]:.10f}')
  w(f'/gopr\ntime,{i}\nsolve')
 w('finish\n/post1\n/show,png\n/gfile,1350\n/edge,1,0\n/view,1,1,-1,1\n/graphics,full')
 for i in (1,2):
  w(f'set,{i},last\n/title,M{part} 980kN case {i} - {h}mm mesh\nplnsol,s,eqv\nplnsol,u,z\n/output,{j}{i},txt\n/page,1000000,,1000000\nprnsol,s,comp\nprnsol,u,comp\nprrsol,f\n/output')
 w('/show,close\nsave\nfinish\n/exit,nosave')
