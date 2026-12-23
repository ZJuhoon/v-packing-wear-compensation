from pathlib import Path
import re
s=next(Path('../M11_PORTABLE').glob('*.step')).read_bytes()
head=s[:s.index(b'#1 =')]
def start(i):return s.index(('#%d ='%i).encode())
for i in [483214,28823,117782,2384158,2355932,2468206,2441898,507150,85904,2807036,293630]:
 k=start(i-4);r=s.find(b'GEOMETRIC_REPRESENTATION_CONTEXT',k)
 end=s.find(b'NEXT_ASSEMBLY_USAGE_OCCURRENCE',r)
 tail=s[k:s.rfind(b'\n#',r,end)]
 dic={int(v[1]):v[0] for v in re.finditer(rb'#(\d+) = .*?;',tail,re.S)}
 def add(j):
  if j in keep:return
  keep.add(j)
  if j not in dic:
   a=start(j);dic[j]=s[a:s.index(b';',a)+1]
  for t in re.findall(rb'#(\d+)',dic[j]):add(int(t))
 keep=set();add(i-4)
 print(i,len(keep),dic[i+3][:75])
 Path(str(i)+'.step').write_bytes(head+b'\n'.join(dic[j] for j in sorted(keep))+b'\nENDSEC;\nEND-ISO-10303-21;\n')
