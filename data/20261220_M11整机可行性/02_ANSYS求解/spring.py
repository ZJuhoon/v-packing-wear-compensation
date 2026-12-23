from pathlib import Path
s=''
for i,(d,h) in enumerate([(.05,.1),(.05,.05),(.1,.05),(.15,.05),(.2,.05)]):
 s+=f'''/clear,nostart
/filname,disc{i}
/title,M11 disc assumed free H={1+d} mm to H=1.00 - sensitivity
/prep7
et,1,183
keyopt,1,3,1
mp,ex,1,206000
mp,prxy,1,.3
k,1,5,0
k,2,9,{0.4+d}
k,3,9,{1+d}
k,4,5,.6
a,1,2,3,4
mshape,0,2d
mshkey,1
esize,{h}
amesh,all
lowid=node(5,0,0)
highid=node(9,{1+d},0)
d,lowid,uy,0
d,highid,uy,-{d}
finish
/solu
nlgeom,on
nsubst,10,100,5
solve
finish
/post1
set,last
*get,fy,node,lowid,rf,fy
*cfopen,result{i},txt
*vwrite,fy,fy*4
(2F16.6)
*cfclos
/show,png
/gfile,1300
/edge,1,0
plnsol,u,y
/show,close
save
finish
'''
Path('disc.inp').write_text(s+'/exit,nosave\n')

