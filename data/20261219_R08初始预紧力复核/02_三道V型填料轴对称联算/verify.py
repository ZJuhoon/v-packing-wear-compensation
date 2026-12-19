import re
b=open('r08.inp').read()
pre=b.split('d,26281,uy,-0.24')[0]
s=pre
for h,st in [(0.214147,6),(0.231527,7)]:
 s+=''.join(f'd,{n},uy,-{h}\n' for n in ['26281','26282','26505','27017','27018','27241'])
 s+=f'time,{st}\nnsubst,4,150,1\nsolve\n'
s+='finish\n/post1\n/show,png\n'
for st in [6,7]:
 s+=f'allsel\nset,{st},last\nesel,s,mat,,1\n/title,R08  Packing  -  Step {st}   (N mm MPa)\nplnsol,s,eqv\nplnsol,eppl,eqv\nallsel\nesel,s,type,,3\netable,eras\netable,cpres,cont,pres\n*cfopen,contact{st},csv\n'
 t=open('map08.inp').read()
 s+=t[t.index('*get,pp,elem'):t.index('*cfclos')]+'*cfclos\n'
s+='allsel\n/show,close\nset,first\n'+b.split('set,first\n')[1].replace('r08f','checkf')
open('check.inp','w').write(s)

