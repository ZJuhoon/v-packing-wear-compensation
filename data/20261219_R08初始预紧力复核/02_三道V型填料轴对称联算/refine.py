import re,numpy as np
s=open('joint.inp').read()
data={};points={};mid={};z=[];D={};real=0;et=1;cnt=0;cp=[];cmap=[]
for l in s.splitlines():
 if l.startswith('D,') or l.startswith('d,') and l.endswith('ux'):
  _,i,d=l.split(',');D.setdefault(int(i),set()).add(d.upper())
top=[26281,26282,26505,27017,27018,27241]
def center(ids):
 k=tuple(sorted(ids))
 if k in mid:return mid[k]
 j=40000+len(mid);mid[k]=j
 x,y=np.mean([points[m] for m in ids],0)
 z.append(f'n,{j},{x},{y}')
 if len(ids)==2:
  if all(m in top for m in ids):cp.append(j)
  for d in D.get(ids[0],set())&D.get(ids[1],set()):data[j,d]=1
  if x==0:data[j,'UX']=1
 return j
for l in s.split('/post1')[0].splitlines():
 if l.startswith('n,'):
  _,i,x,y=l.split(',');points[int(i)]=[float(x),float(y)]
 if l.startswith('TYPE,'):et=int(l.split(',')[1])
 if l.startswith('REAL,'):real=int(l.split(',')[1])
 if l.startswith('en,'):
  v=list(map(int,l.split(',')[2:]))
  if len(v)==4:
   w=[center([v[i],v[(i+1)%4]]) for i in range(4)]
   o=center(v)
   sub=[[v[i],w[i],o,w[i-1]] for i in range(4)]
  else:
   m=center(v);sub=[[v[0],m],[m,v[1]]]
  for r in sub:
   cnt+=1;z.append('en,'+str(cnt)+','+','.join(map(str,r)))
   if et==3:cmap.append((cnt,real))
 elif l.startswith('cp,1,'):
  z.append(l)
  for j in cp:z.append(f'cp,1,uy,{j}')
 elif l.startswith('outres,all,last'):
  for j,d in data:z.append(f'd,{j},{d}')
  z.append(l)
 else:z.append(l)
q='/post1'+s.split('/post1')[1]
for st in [2,3]:
 b=q.split(f'*cfopen,jointp{st},csv\n')[1].split('*cfclos')[0]
 q=q.replace(b,''.join(f"*get,pp,elem,{i},etab,cpres\n*vwrite,{i},{k},pp\n(F8.0,',',F5.0,',',F15.6)\n" for i,k in cmap))
open('refine.inp','w').write('\n'.join(z)+'\n'+q.replace('joint','refine'))
print(cnt,cp)
