import sys
case=sys.argv[1]
m=int(sys.argv[2])
h=float(sys.argv[3])
N=6*m
lines=['/prep7','et,1,182','keyopt,1,3,1','keyopt,1,1,2','mp,ex,1,206000','mp,prxy,1,0.3','/nopr']
for j in range(m+1):
 for i in range(N+1):
  k=j*(N+1)+i+1
  lines.append(f'n,{k},{5.1+8.9*i/N},{h*(1-i/N)+1.5*j/m}')
for j in range(m):
 for i in range(N):
  k=j*(N+1)+i+1
  lines.append(f'e,{k},{k+1},{k+N+2},{k+N+1}')
top=m*(N+1)+1
lines+=['/gopr',f'd,{N+1},uy,0','finish','/solu','antype,static','nlgeom,on','outres,all,last','nsubst,5,100,2','autots,on']
for i,gap in enumerate([.35,.30,.25,.20,.15,.10,.05,0]):
 lines += [f'time,{i+1}',f'd,{top},uy,{-h+gap}','solve']
lines+=['finish','/post1',f'*cfopen,{case},csv']
for i in range(8):
 lines+= [f'set,{i+1},last',f'*get,fy1,node,{top},rf,fy',f'*get,fy2,node,{N+1},rf,fy',f'*get,ux1,node,{top},u,x','*vwrite,'+str(i+1)+',fy1,fy2,ux1',"(F5.0,',',F14.5,',',F14.5,',',F14.7)"]
lines+=['*cfclos','set,1,last','/show,png','/view,1,0,0,1','plnsol,s,eqv','/show,close','finish','/exit,nosave']
open(case+'.inp','w').write('\n'.join(lines)+'\n')
