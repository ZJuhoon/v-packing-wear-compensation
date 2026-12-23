import numpy as np,sys,re,os
from pathlib import Path
for name in sys.argv[1:]:
 for i in [1,2]:
  f=name+str(i)
  txt=Path(f+'.txt').read_text(errors='ignore')
  def block(tag,n):
   q=txt.index(tag);q=txt.index('\n',q)+1
   s=txt[q:txt.index('\n\n',q)]
   arr=np.fromstring(re.sub(r'(?<!E)-',' -',s),sep=' ').reshape(-1,n)
   global snodes
   if n==7:snodes=arr[:,0].astype(int)-1
   else:assert np.array_equal(arr[:,0],np.arange(1,len(arr)+1))
   return arr[:,1:]
  S=block('NODE     SX',7);u=block('NODE       UX',5)
  x,y,z,a,b,c=S.T;vm=np.sqrt(.5*((x-y)**2+(x-z)**2+(y-z)**2)+3*(a*a+b*b+c*c))
  T=np.array([[x,a,c],[a,y,b],[c,b,z]]).transpose(2,0,1);p=np.linalg.eigvalsh(T)
  if Path(f+'.npz').exists():
   data=np.load(f+'.npz');xyz=data['xyz'];F=data['F'];q=xyz[F<0];w=u[F<0,2];dev=w-np.c_[q[:,:2],np.ones(len(q))]@np.linalg.lstsq(np.c_[q[:,:2],np.ones(len(q))],w,rcond=None)[0]
   print(f,'peakxyz',xyz[snodes[vm.argmax()]],'loaded flat',round(np.ptp(dev),5),'maxR',txt.split('TOTAL VALUES')[-1][:70])
  if Path(f+'.npz').exists():
   out=[vm.max(),np.percentile(vm,99.9),p.min(),p.max(),np.ptp(dev),*xyz[snodes[vm.argmax()]]]
   Path(f+'.csv').write_text(','.join(str(round(v,5)) for v in out))
  print(f,len(vm),'VM,p99.9,Smin,Smax,Uz span',np.array([vm.max(),np.percentile(vm,99.9),p.min(),p.max(),np.ptp(u[:,2])]).round(4))

