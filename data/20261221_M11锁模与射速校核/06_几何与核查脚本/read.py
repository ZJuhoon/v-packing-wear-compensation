from pathlib import Path
s=Path('../detail/geo.cs').read_text()
s=s[:s.index('ModelDoc2 m=')]+r'''foreach(string key in new string[]{"483214","28823","2384158","2355932","124091","85904","117782","293630"}){
string file=Directory.GetFiles(dir,"M"+key+"_*.SLDPRT")[0];
ModelDoc2 m=a.OpenDoc6(file,1,3,"",ref err,ref wrn);
if(m==null){Console.WriteLine(key+" failed "+err);continue;}
var parts=(object[])((PartDoc)m).GetBodies2(0,false);if(parts==null)continue;
int i=0;foreach(Body2 b in parts){Console.WriteLine(key+" "+bounds(b)+" "+((double[])b.GetMassProperties(1))[3]);exportMesh(b,key+"_"+i++);}
m.ShowNamedView2("*Isometric",7);m.ViewZoomtofit2();m.GraphicsRedraw2();m.SaveBMP(Directory.GetCurrentDirectory()+"\\"+key+".bmp",1500,1080);
}
}}'''
Path('read.cs').write_text(s)
