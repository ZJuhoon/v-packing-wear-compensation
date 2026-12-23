import re,collections,numpy as np
s=open('model.stp','rb').read().decode('gbk')
parts=re.split(r'(?=#\d+=PRODUCT\()',s)
def read(h):
 pts={i:tuple(round(float(x),3) for x in v.split(',')) for i,v in re.findall(r"#(\d+)=CARTESIAN_POINT\('[^']*',\((.*?)\)",h)}
 ax=dict(re.findall(r"#(\d+)=AXIS2_PLACEMENT_3D\('[^']*',#(\d+)",h))
 circ=collections.Counter((round(float(r),2),*pts[ax[i]]) for i,r in re.findall(r"=CIRCLE\('[^']*',#(\d+),(.*?)\);",h) if i in ax)
 return pts,circ
for j,h in enumerate(parts):
 if re.match(r"#\d+=PRODUCT\('[~]*(V120R2-MB|V3-2R-120RD|V3-2R-120GA)",h):
  a=parts[j+1];pts,c=read(a)
  print(h.split("'")[1],a[:10],sorted(c,reverse=True)[:6])
  open(str(j)+'.geo','w').write(a)
