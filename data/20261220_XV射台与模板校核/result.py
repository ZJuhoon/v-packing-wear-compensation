from pathlib import Path
import numpy as np,csv
from PIL import Image,ImageDraw,ImageFont
p=Path('m3')
xyz=np.load(p/'nodes.npy')
x,y,z=xyz.T
i=np.load(p/'corners.npy')
with open(p/'mesh.cdb') as f:
 h=next(l for l in f if l.startswith('EBLOCK'));ne=int(h.split(',')[-1]);next(f)
 e=np.array([list(map(int,(next(f)+next(f)).split()[11:15])) for _ in range(ne)])
faces=np.vstack([e[:,ids] for ids in [[0,1,2],[0,1,3],[0,2,3],[1,2,3]]])
def field(a,side,title,top,file):
 tri=faces[(abs(z[faces]-side)<.001).all(1)]
 im=Image.new('RGB',(1100,940),'white');d=ImageDraw.Draw(im)
 font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',23)
 d.text((42,14),title,fill='#163249',font=font)
 cols=np.array([[29,55,110],[18,139,181],[55,196,167],[254,226,109],[240,116,54],[171,25,33]])
 def color(v):
  t=np.clip(v/top*5,0,4.99999);k=int(t)
  return tuple(((1-t+k)*cols[k]+(t-k)*cols[k+1]).astype(int))
 for t in tri:
  d.polygon([(int(510+x[j]),int(427-y[j])) for j in t],fill=color(a[t].mean()))
 for j in range(600):d.line((175+j,890,175+j,907),fill=color(j*top/600))
 for k in range(6):d.text((165+120*k,908),str(round(top*k/5)),fill='black',font=font)
 im.save(file)
rows=[]
for case,off in [('full',0),('rim',0),('ecc',50),('over',0)]:
 if not (p/(case+'.dat')).exists():continue
 a=np.vstack([np.zeros(4),np.loadtxt(p/(case+'.dat'))]);u,s,t,c=a.T
 assert len(a)==len(x) and np.all(s[i]>0)
 mask=(abs(z-150)<.001)&(abs(x-off)<=125)&(abs(y)<=125)
 if case in ('rim','ecc'):mask&=(np.maximum(abs(x-off),abs(y))>=105)
 print(case,u.min(),np.ptp(u[mask]),s[i].max(),t[i].max(),c[i].min())
 rows.append([case,1176 if case=='over' else 980,u.min(),np.ptp(u[mask]),s[i].max(),t[i].max(),c[i].min()])
 if case=='over':
  field(-c,150,'1176 kN   |   装模面   −σ₃   压应力幅值（MPa）',150,'compression.png')
  field(t,0,'1176 kN   |   背面   σ₁   拉应力（MPa）',120,'tension.png')
with open('plate.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['工况','锁模力kN','最低Uz mm','承压区轴向位移极差mm','最大Mises MPa','最大主应力MPa','最小主应力MPa']);w.writerows(rows)
vals=[np.loadtxt('speed/'+k+'.dat') for k in ('p150','p245','limit')]
np.savetxt('velocity.csv',np.array([(vals[0][:,0]-.0001)*1000]+[v[:,1]*1000 for v in vals]).T,delimiter=',',header='ms,p150_mm_s,p245_mm_s,limit_mm_s',comments='')

