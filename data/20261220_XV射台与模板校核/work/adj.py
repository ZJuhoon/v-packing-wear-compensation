p='speed.py'
s=open(p).read().replace('n,2,1,0,0','n,2,0,0,0').replace('r,1,{m},{m},{m}','r,1,{m}').replace('r,2,120,120,120','r,2,120').replace('timint,off\nd,1,ux','timint,on\nkbc,1\nic,2,ux,{-load/5e8},0').replace('ddele,1,ux','').replace('min(force,load+fac*inertia)','load+fac*min(force-load,inertia)')
open(p,'w').write(s)
