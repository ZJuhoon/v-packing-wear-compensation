from pathlib import Path
s=Path('geo.cs').read_text().replace('travel.tsv','nose.txt').replace('if(!File.ReadAllText("moves.txt").Contains(n.Substring(0,7)))continue;', 'if(!n.StartsWith("M01_149")&&!n.StartsWith("M01_160")&&!n.StartsWith("M01_144")&&!n.StartsWith("M01_165"))continue;')
s=s[:s.index('exportMesh(b,n.')]+'''exportMesh(b,n.Substring(4,3)+"nose");
foreach(Face2 face in (object[])b.GetFaces()){
Surface p=(Surface)face.GetSurface();var box=(double[])face.GetBox();if(box[2]>-.65||box[0]>.012||box[3]<-.012||box[1]>.012||box[4]<-.012)continue;
f.WriteLine(n.Substring(4,3)+" "+p.Identity()+" "+string.Join(",",box)+(p.IsCone()?" CONE "+string.Join(",",(double[])p.ConeParams):""));}
}}}}}'''
Path("nose.cs").write_text(s)
