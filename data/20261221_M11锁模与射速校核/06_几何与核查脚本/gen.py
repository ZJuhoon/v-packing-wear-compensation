import numpy as np,sys
from pathlib import Path
j=sys.argv[1];h=7.5 if j[0]=='f' else 10
c=np.load('483214_'+str(h)+'.npy')
corn=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]])
xyz,conn=np.unique((c[:,None,:]+(corn-.5)*h).reshape(-1,3),axis=0,return_inverse=True)
conn=conn.reshape(-1,8)+1
x,y,z=c.T;X,Y,Z=xyz.T
with open(j+'.inp','w') as f:
 w=lambda a:f.write(a+'\n')
 w('/prep7\n/title,M11 V120R2-MB01 980 kN '+j+' mm-MPa\net,1,185\nmp,ex,1,206000\nmp,prxy,1,.30\n/uis,msgpop,3\n/nopr')
 for i,(a,b,d) in enumerate(xyz,1):w(f'n,{i},{a},{b},{d}')
 for r in conn:w('e,%d,%d,%d,%d,%d,%d,%d,%d'%tuple(r))
 w('/gopr\nfinish\n/solu\neqslv,pcg,1e-7')
 for k,(a,b) in enumerate([(-365,245),(365,245),(0,-340)]):
  r=np.hypot(X-a,Y-b);idx=np.where((r>=45)&(r<=75)&(Z==0))[0]+1
  for u in idx:w(f'd,{u},uz,0')
  if k==2:w(f'd,{idx[0]},ux,0')
  else:w(f'd,{idx[0]},uy,0')
  np.savetxt(j+str(k)+'.ids',idx,fmt='%d')
 for i,side in enumerate([455,250],1):
  m=(z==150-h/2)&(abs(x)<=side/2)&(abs(y)<=side/2)
  ids,num=np.unique(conn[m,4:],return_counts=True)
  print(j,i,len(xyz),len(c),m.sum()*h*h,980000/(m.sum()*h*h),flush=True)
  w('fdele,all,all\n/nopr')
  for u,n in zip(ids,num):w(f'f,{u},fz,{-980000*n/num.sum():.10f}')
  w(f'/gopr\ntime,{i}\nsolve')
 w('finish\n/post1\n/show,png\n/gfile,1350\n/edge,1,0\n/view,1,1,-1,1\n/graphics,full')
 for i in (1,2):
  w(f'set,{i},last\n/title,Upper platen 980kN {455 if i==1 else 250}mm - {h}mm mesh\nplnsol,s,eqv\nplnsol,u,z\n/output,{j}{i},txt\n/page,1000000,,1000000\nprnsol,s,comp\nprnsol,u,comp\nprrsol,f\n/output')
 w('/show,close\nsave\nfinish\n/exit,nosave')
