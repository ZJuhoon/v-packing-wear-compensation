from pathlib import Path
import sys,zipfile
if not Path('g4/gmsh-4.13.dll').exists():
 w=zipfile.ZipFile(next(Path('.').glob('gmsh-4*.whl')));Path('g4/gmsh-4.13.dll').write_bytes(w.read(next(n for n in w.namelist() if n.endswith('.dll'))))
sys.path.insert(0,'g4')
import gmsh as g
g.initialize();g.option.setNumber('General.Terminal',0);m=g.model;o=m.occ
from inspectM import *
D={}
for l in open('../tree.tsv',encoding='utf8'):
 a=l.split('\t');n=Path(a[4]).stem.split('_')[0][1:]
 if not n.isdigit():continue
 tr=np.fromstring(a[6],sep=',')
 if len(tr)==16:D.setdefault(int(n),[]).append(tr)
def get(n,i=0):
 v=o.importShapes(str(n)+'.step')
 t=D[n][i];z=np.c_[t[:9].reshape(3,3).T,t[9:12]*1000];o.affineTransform(v,z.flatten())
 return v
if __name__=='__main__':
 for n in [483214,2384158,2355932,2468206,2441898,28823,85904]:
  v=get(n);print(n,len(v),np.round(o.getBoundingBox(*v[0]),2),o.getMass(*v[0]))
