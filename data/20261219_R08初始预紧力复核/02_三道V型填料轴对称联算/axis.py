import sys,numpy as np
job=sys.argv[1]; delta=float(sys.argv[2]);load=float(sys.argv[3])
p=np.loadtxt('seal3d/nodes.csv',delimiter=',')
n=p[:,1:]; a=np.hypot(n[:,0],n[:,1]);mask=(n[:,0]>=0)&(abs(n[:,1])<.061)
s=open('seal3d/model.inp').read()
out=['/prep7','et,1,182','keyopt,1,3,1','et,2,169','et,3,172','keyopt,3,14,3',s[s.index('MP,EX'):s.index('SHPP')],'/nopr']
xy={};ids=set();taken=set();et=1;E=0;ring=[]
for i in np.where(mask)[0]:
 r,z=a[i],n[i,2]
 if i<18513 and n[i,1]<0:continue
 if i<18513 and r<11.149:
  z+=delta*.8;r+=delta
 xy[i+1]=np.array([r,z])
 out.append(f'n,{i+1},{r},{z}')
for l in s.split('/SOLU')[0].splitlines():
 if l.startswith('REAL,'):real=int(l.split(',')[1])
 if l.startswith('TYPE,'):et=int(l.split(',')[1])
 if l.startswith(('REAL,','TYPE,','R,','MAT,')):out.append(l)
 if not l.startswith('EN,'):continue
 if et!=1 and real>20:continue
 m=list(map(int,l.split(',')[2:]));v=list(dict.fromkeys(i for i in m if i in xy))
 if len(v)!=(4 if et==1 else 2):continue
 if (et,real if et!=1 else 0,tuple(sorted(v))) in taken:continue
 taken.add((et,real if et!=1 else 0,tuple(sorted(v))))
 if et==1:
  c=np.mean([xy[i] for i in v],axis=0)
  v.sort(key=lambda i:np.arctan2(*(xy[i]-c)[::-1]))
 else:
  u=n[np.array(m)-1];normal=np.cross(u[1]-u[0],u[2]-u[0])
  dr,dz=xy[v[1]]-xy[v[0]]
  if normal[0]*dz-normal[2]*dr<0:v.reverse()
 E+=1
 out.append(f'en,{E},'+','.join(map(str,v)));ids.update(v)
 if et==3:ring.append((E,real,*v))
out+=['/gopr','allsel','finish','/solu','antype,static','nlgeom,on','nropt,unsym','lnsrch,on','autots,on','neqit,50','outres,all,last','pred,off']
for i in ids:
 if xy[i][0]<1e-6:out.append(f'd,{i},ux')
for l in s.splitlines():
 if l.startswith('D,'):
  _,i,d,*args=l.split(',')
  if int(i) not in ids or d=='UY':continue
  out.append(l.replace(',UZ',',UY').replace('-0.032','-0.10'))
out+=['time,1','nsubst,4,120,1','solve']
for l in s.split('SOLVE')[1].splitlines():
 if l.startswith(('DDELE,','F,')):
  i=int(l.split(',')[1])
  if i not in ids:continue
  if l.startswith('F,'):out.append(f'f,{i},fy,{float(l.split(",")[3])*32*load/7088.49}')
  else:out.append(l.replace('UZ','UY'))
out+=['time,2','nsubst,8,200,1','solve']
for i in ids:
 r,z=xy[i]
 if i<=18513 and abs(r-10.98-delta)<1e-5 and z<-18.3:
  out+= [f'f,{i},fy,{20*np.pi*(11.15**2-r**2)*.5}',f'f,{i},fx,{-16*np.pi*(11.15**2-r**2)*.5}']
 if i>=24841 and i<25961 and abs(r-11.15)<.001 and abs(z+18.33)<.001:
  out+=[f'f,{i},fy,{20*np.pi*(11.15**2-(10.98+delta)**2)*.5}']
out+=['time,3','nsubst,3,100,1','solve','finish','/post1','set,last','/show,png','esel,s,type,,1','esel,r,mat,,1','plnsol,s,eqv','plnsol,eppl,eqv','/show,close','allsel','esel,s,type,,3','etable,cpres,cont,pres','*cfopen,'+job+',csv']
for k,r,i,j in ring:
 out+= [f'*get,pp,elem,{k},etab,cpres',f'*vwrite,{k},{r},pp',"(F8.0,',',F5.0,',',F15.6)"]
out+=['*cfclos','finish','/exit,nosave']
open(job+'.inp','w').write('\n'.join(out)+'\n')
print(E,len(ids),len(ring))


