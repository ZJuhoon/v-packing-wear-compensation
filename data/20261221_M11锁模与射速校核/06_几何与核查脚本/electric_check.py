import re,zipfile,pathlib,xml.etree.ElementTree as et
r=pathlib.Path('<input-dir>')
z=zipfile.ZipFile(next(r.glob('*.pptx')))
for n in z.namelist():
 if re.match('ppt/slides/slide[0-9]+.xml',n):
  s=''.join(i.text or '' for i in et.fromstring(z.read(n)).iter() if i.tag.endswith('}t'))
  print(n[16:-4],s[:500] if re.search('电机|伺服|滚珠|丝杆|丝杠|扭矩|導程|导程|KW|kW|功率|rpm|射出',s) else s[:30])
print([n for n in z.namelist() if 'embedding' in n])
z=zipfile.ZipFile(r/'100T.zip');print(len(z.namelist()),z.namelist()[:12])
