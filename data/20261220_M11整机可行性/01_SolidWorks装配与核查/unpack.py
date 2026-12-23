import sys,zipfile,hashlib,csv,io,pathlib
z=zipfile.ZipFile(sys.argv[1]);rows=list(csv.DictReader(io.StringIO(z.read('M11_PORTABLE/00_文件清单_SHA256.csv').decode('utf-8-sig'))));print(len(rows))
p=pathlib.Path('M11_PORTABLE');p.mkdir(exist_ok=True)
for f in z.namelist():
 assert pathlib.Path(f).parent==p
 pathlib.Path(f).write_bytes(z.read(f))
for r in rows:
 b=(p/r['FileName']).read_bytes()
 assert len(b)==int(r['Size']) and hashlib.sha256(b).hexdigest().upper()==r['SHA256']
print('OK',sum(int(r['Size']) for r in rows))
for r in rows:
 if any(t in r['FileName'] for t in ['180006','170063','GUIDE_','SHAFT_UN','SPRING','R03_','V55LSR','R08']):print(r['FileName'])
