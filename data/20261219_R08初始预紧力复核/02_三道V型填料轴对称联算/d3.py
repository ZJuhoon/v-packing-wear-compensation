import sys
t=sys.argv[1]
s=open(t+'.inp').read().split('time,1')[0]
import re
top=re.findall('D,(\\d+),UY,-0.10',s)
s+= 'outres,all,all\n'
for i in range(1,8):
 s+='\n'.join(f'd,{n},uy,{-i*.04}' for n in top)+f'\ntime,{i}\nnsubst,3,150,1\nsolve\n'
s+='finish\n/post1\nset,last\n/show,png\nesel,s,mat,,1\nplnsol,s,eqv\nplnsol,eppl,eqv\n/show,close\nallsel\nset,first\n*get,sets,active,0,set,nset\n*cfopen,'+t+'f,csv\n*do,ii,1,sets\nset,,,,,,,ii\n*get,dis,node,26281,u,y\nfsum1=0\n'
for n in top:s+=f'*get,rn,node,{n},rf,fy\nfsum1=fsum1+rn\n'
s+='*vwrite,dis,fsum1\n(F14.7,\',\',F17.5)\n*enddo\n*cfclos\nfinish\n/exit,nosave\n'
open(t+'.inp','w').write(s)


