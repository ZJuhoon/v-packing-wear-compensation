from pathlib import Path
import numpy as np
def rows():
 for l in Path("faces.tsv").read_text().splitlines():
  a=l.split('\t')
  if len(a)<3:continue
  yield a[0][:7],a[1],np.fromstring(a[2],sep=','),a[3:]
boxes={n:x for n,k,x,_ in rows() if k=='BOX'}
if __name__=='__main__':
 for n,k,x,a in rows():
  if k=='BOX' and n[-3:] in '014 015 016 017 018 019 020 021 022 023 024 025 026 027 108 109 110 111 112 113 144 165':print(n,x)
  if k=='CIR' and n[-3:] in ['110','111','144','025'] and abs(x[0])+abs(x[1])<.00001 or k=='CIR' and n.endswith('110'):print(n, round(x[2]*1000,5),round(x[-1]*1000,5))
  if k=='CYL' and n.endswith('165') and abs(x[0])+abs(x[1])<.00001 and float(a[0])>1000:print(n,x[-1]*1000,np.round(np.fromstring(a[1],sep=',')[[2,5]]*1000,4))
