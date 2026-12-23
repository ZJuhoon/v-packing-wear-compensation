import gmsh as g,numpy as np,sys
g.initialize()
m=g.model;o=m.occ
g.option.setNumber("General.Terminal",0)
if __name__=='__main__':
 o.importShapes('model.stp')
 o.synchronize()
 a=[]
 for d,i in m.getEntities(3):
  b=np.round(o.getBoundingBox(d,i),1);v=o.getMass(d,i)
  a.append((round(v/1e6,3),i,*b[:3],*b[3:],*np.round(b[3:]-b[:3],2),m.getEntityName(d,i)))
 with open('parts.txt','w',encoding='utf8') as f:
  for x in sorted(a,reverse=True):print(*x,file=f)
 for x in sorted(a,reverse=True)[:30]:
  o.remove([(3,j) for _,j,*_ in a if j!=x[1]],recursive=True) if False else None
 g.write('all.brep')
