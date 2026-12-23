from pathlib import Path
p=Path('check.cs')
s=p.read_text().replace('ModelDoc2 m=(ModelDoc2)a.ActiveDoc;',r'''int err=0;
ModelDoc2 m=(ModelDoc2)a.ActivateDoc3("M11_001_A22_SERVICE_FULL_ASSEMBLY.SLDASM",false,2,ref err);
m.ShowNamedView2("*Isometric",7);m.ViewZoomtofit2();m.GraphicsRedraw2();m.SaveBMP(Path.GetDirectoryName(dir)+@"\service.bmp",1650,1250);''').replace('object info;', '''if(!File.ReadAllText("pairs.txt").Contains(n.Substring(0,7)))continue;
object info;''')
p.write_text(s)
pairs=[(144,i) for i in [165,25,26,27,15,16,24]]+[(i,j) for i in (108,109,110,111,112) for j in range(max(110,i+1),114)]+[(25,26),(26,27),(16,27),(24,27)]
Path('pairs.txt').write_text(''.join('M01_%03d M01_%03d\n'%x for x in pairs))
