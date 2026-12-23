from pathlib import Path
s=Path('geo.cs').read_text()
s=s[:s.index('using(var f=new BinaryWriter')]+'''if(!name.Contains("_"))return;
using(var f=new BinaryWriter(File.Create(name+".mesh"))){
Tessellation t=(Tessellation)b.GetTessellation(null);
t.CurveChordTolerance=0.000025;t.SurfacePlaneTolerance=.000025;
if(!t.Tessellate())throw new Exception("tess fail");
int n=t.GetFacetCount();File.AppendAllText("progress.txt",name+" "+n+"\\n");
for(int i=0;i<n;i++){
foreach(int fi in (int[])t.GetFacetFins(i)){
int v=((int[])t.GetFinVertices(fi))[0];
foreach(double x in (double[])t.GetVertexPoint(v))f.Write((float)(x*1000));
}}
}
}
'''+s[s.index('static string bounds'):]
Path('mesh.cs').write_text(s.replace('travel.tsv','sample.tsv').replace('moves.txt','sample.txt'))
Path('sample.txt').write_text('M01_144 M01_016 -15\nM01_144 M01_165 0\n')
