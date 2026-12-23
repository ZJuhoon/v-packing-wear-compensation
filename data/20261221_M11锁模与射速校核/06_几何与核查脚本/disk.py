from occ import *
m.add('turn');v=o.importShapes('85904.step');o.synchronize()
g.option.setNumber('Mesh.MeshSizeMax',22)
g.option.setNumber('Mesh.MeshSizeMin',6)
g.option.setNumber('Mesh.MeshSizeFromCurvature',9)
g.option.setNumber('Mesh.MinimumCirclePoints',10)
g.option.setNumber('Mesh.Algorithm3D',1)
g.option.setNumber('Mesh.MeshSizeFromPoints',0);g.option.setNumber('Mesh.MeshSizeExtendFromBoundary',0);g.option.setNumber('Mesh.MeshSizeMin',12);g.option.setNumber('Mesh.MeshSizeFromCurvature',0);g.option.setNumber('Mesh.SecondOrderLinear',1);m.mesh.generate(3);m.mesh.setOrder(2)
tags,coords,_=m.mesh.getNodes();xyz=coords.reshape(-1,3)[tags.argsort()]
assert np.array_equal(np.sort(tags),np.arange(1,len(tags)+1))
el=m.mesh.getElementsByType(11)[1].reshape(-1,10).astype(int)
face=m.mesh.getElementsByType(9)[1].reshape(-1,6).astype(int)
print(xyz.shape,el.shape,face.shape,xyz.min(0),xyz.max(0))
np.savez('disk.npz',xyz=xyz,el=el,face=face)

