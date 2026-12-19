import re,sys,numpy as np
D=dict(re.findall(r'#(\d+) =\s*([^;]+);',open(sys.argv[1]).read()))
R={i:re.findall(r'#(\d+)',v) for i,v in D.items()}
B={R[i][0]:R[i][1] for i,v in D.items() if v.startswith('SHAPE_REPRESENTATION_RELATIONSHIP ')}
def vec(i):return np.array([float(x) for x in D[i].split('(')[-1].split(')')[0].split(',')])
def frame(i):
 o,z,x=map(vec,R[i]);return o,np.array([x,np.cross(z,x),z])
def walk(i):
 if i in seen:return
 seen.add(i)
 if D[i].startswith('VERTEX_POINT'):pts.append(vec(R[i][0]));return
 for j in R[i]:walk(j)
a={}
for i,v in D.items():
 if 'WITH_TRANSFORMATION' not in v:continue
 _,j,t=R[i];n=D[j].split("'")[1].split('R53_')[-1].split('CTX_R00_')[-1]
 n=re.sub(r'\\X2\\(.*?)\\X0\\',lambda m:bytes.fromhex(m[1]).decode('utf-16be'),n)
 o,M=frame(R[t][0]);seen=set();pts=[]
 for k in R[B[j]][:-2]:walk(k)
 p=np.array(pts)@M+o
 if any(x in n for x in ["碟簧","导向","002_","010_","REF_ORIG","V55LSR","外围","018_","012_"]):print(n,len(R[B[j]])-2,np.round(o,3),np.round(p[:14],3).tolist() if any(x in n for x in ["导向","安装态","002_","010_","012_"]) else "")
 a[n]=(p,seen,o,M)
