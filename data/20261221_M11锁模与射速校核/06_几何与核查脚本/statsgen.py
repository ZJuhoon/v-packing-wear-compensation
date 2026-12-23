from pathlib import Path
s=Path('post.py').read_text().replace('for name in sys.argv[1:]:','for name in sys.argv[1:]:').replace("  print(f,len(vm)",'''  if Path(f+'.npz').exists():
   out=[vm.max(),np.percentile(vm,99.9),p.min(),p.max(),np.ptp(dev),*xyz[vm.argmax()]]
   Path(f+'.csv').write_text(','.join(str(round(v,5)) for v in out))
  print(f,len(vm)''')
Path('stats.py').write_text(s)
