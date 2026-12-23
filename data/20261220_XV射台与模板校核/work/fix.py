p='loads.py'
s=open(p).read().replace('x,y,z=xyz.T','x,y,z=xyz.T\nz[:]=z.round(5)\nnp.save(p/"corners",np.unique(e[:,:4]))')
s=s.replace('u,v,w=((a+b+c)/3).T','''sel=((w0:=(a[:,2]))==150)&(abs(a[:,0])<230)&(abs(a[:,1])<180)
for i,j in [(-365,245),(365,245),(0,-340)]:sel|=(w0==0)&(np.hypot(a[:,0]-i,a[:,1]-j)<130)
a,b,c,area,tri=a[sel],b[sel],c[sel],area[sel],tri[sel]
pts=np.array([(i+.33,j+.33) for i in range(10) for j in range(10-i)]+[(i+.67,j+.67) for i in range(9) for j in range(9-i)])/10
u,v,w=(a[:,None,:]+(b-a)[:,None,:]*(1-2*pts[:,0,None])+(c-a)[:,None,:]*(1-2*pts[:,1,None])).transpose(2,0,1)
''').replace('tri[mask].flatten(),weights=np.repeat(area[mask]/3,3)','tri.flatten(),weights=np.repeat(area*mask.mean(1)/3,3)')
open(p,'w').write(s)
