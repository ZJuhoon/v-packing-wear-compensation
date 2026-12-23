from pathlib import Path
s=Path("geo.cs").read_text()
s=s[:s.index('exportMesh(b,n.')]+'''if(n.StartsWith("M01_016")||n.StartsWith("M01_144")){
foreach(Face2 face in (object[])b.GetFaces()){
Surface p=(Surface)face.GetSurface();if(p.IsCone())f.WriteLine(n+" CONE "+string.Join(",",(double[])p.ConeParams));}
foreach(Edge edge in (object[])b.GetEdges()){
Curve curve=(Curve)edge.GetCurve();if(curve!=null&&curve.IsCircle()){var v=(double[])curve.CircleParams;if(Math.Abs(v[0])+Math.Abs(v[1])<1e-6&&v[2]>0)f.WriteLine(n+" CIRCLE "+v[2]*1000+" "+v[6]*1000);}}
}
}}}}}'''
Path("cone.cs").write_text(s.replace('travel.tsv','cones.txt'))
