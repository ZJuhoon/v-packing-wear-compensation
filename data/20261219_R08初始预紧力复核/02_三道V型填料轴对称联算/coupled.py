import numpy as np,re,sys
job=sys.argv[1]
s=open(sys.argv[2]+'.inp').read().split('outres,all,all')[0]
s=re.sub(r'^D,\d+,UY,-0.10\n','',s,flags=re.M)
c=np.loadtxt('catalog.csv',encoding='utf-8-sig',delimiter=',',skiprows=1)
d=[(-r[0],-r[3]) for r in c[::-10]]+[(.1,c[10,3])]
rc=['et,4,39','keyopt,4,3,2','type,4','mat,4','real,50']
for i in range(0,len(d),3):rc+=[('r,50,' if not i else 'rmore,')+','.join(str(round(v,7)) for x in d[i:i+3] for v in x)]
rc+=['n,30001,11.2,4.5','e,26281,30001','cp,1,uy,26281,26282,26505,27017,27018,27241']
s=s.replace('/gopr','/gopr\n'+'\n'.join(rc))
s+='''outres,all,last
d,26281,uy,-0.08
d,30001,uy,-0.18
time,1
nsubst,5,200,1
solve
ddele,26281,uy
d,30001,uy,-1.4
time,2
nsubst,12,240,3
solve
d,30001,uy,-1.631527
time,3
nsubst,4,120,1
solve
finish
/post1
/show,png
'''
for st in [2,3]:
 s+=f'allsel\nset,{st},last\nesel,s,mat,,1\n/title,A22 R08    Step {st}   (N mm MPa)\nplnsol,s,eqv\nplnsol,eppl,eqv\nallsel\nesel,s,type,,3\netable,eras\netable,cpres,cont,pres\n*cfopen,{job}p{st},csv\n'
 t=open('map08.inp').read()
 s+=t[t.index('*get,pp,elem'):t.index('*cfclos')]+'*cfclos\n'
s+=f'allsel\n/show,close\n*cfopen,{job},csv\n'
for st in [1,2,3]:
 s+=f'set,{st},last\n*get,force1,node,30001,rf,fy\n*get,u1,node,30001,u,y\n*get,u2,node,26281,u,y\n*vwrite,u1,u2,force1\n(F12.7,",",F12.7,",",F16.6)\n'.replace('"',"'")
s+='*cfclos\nfinish\n/exit,nosave\n'
open(job+'.inp','w').write(s)

