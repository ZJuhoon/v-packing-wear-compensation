from pathlib import Path
import numpy as np
tree=[]
for l in open('../tree.tsv',encoding='utf8'):
 a=l.split('\t');x=np.fromstring(a[5],sep=',')*1000
 if len(x)!=6:continue
 n=Path(a[4]).stem.replace('.step','')
 tree.append((n,x[3:]-x[:3],(x[3:]+x[:3])/2,a[0],a[4].lower().endswith('prt')))
def show(test):
 for n,d,c,h,p in tree:
  if test(n,d,c,h,p):print(n,*d.round(1),' | ',*c.round(1))
if __name__=='__main__':show(lambda n,d,c,h,p:p and d[0]>350 and d[1]>320 and d[2]>30 or not p and h.count('/')==2 and max(d)>500)
