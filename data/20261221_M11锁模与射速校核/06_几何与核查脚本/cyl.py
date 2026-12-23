import re,sys
import numpy as np
def cyl(i):
 t=open(str(i)+'.step').read()
 d={int(j):v for j,v in re.findall(r'#(\d+) = (.*?);',t,re.S)}
 def vals(j):return np.fromstring(d[j].split('(')[-1].split(')')[0],sep=',')
 def ids(k):return [int(j) for j in re.findall(r'#(\d+)',k)]
 for v in d.values():
  if v.startswith('CYLINDRICAL_SURFACE'):
   r=float(v.split(',')[-1].strip(') \n'))
   q=ids(d[ids(v)[0]])
   yield (*vals(q[0]).round(3),*vals(q[1]).round(3),r)
for i in sys.argv[1:]:
 print(i)
 for x in sorted(set(cyl(i)),key=lambda v:-v[-1])[:16]:print(*x)
