from pathlib import Path
s=Path('../travel.cs').read_text()
s=s[:s.index('int err=')]+r'''a.SetCurrentWorkingDirectory(dir);int err=0,wrn=0;
ModelDoc2 m=a.OpenDoc6(dir+@"\M11_001_A22_SERVICE_FULL_ASSEMBLY.SLDASM",2,3,"",ref err,ref wrn);
((AssemblyDoc)m).ResolveAllLightWeightComponents(false);
'''+s[s.index('AssemblyDoc asm='):]
s=s.replace('public static void Run',r'''static void exportMesh(Body2 b,string name){
using(var f=new BinaryWriter(File.Create(name+".bin"))){
foreach(Face2 face in (object[])b.GetFaces()){
float[] vals=face.GetTessTriangles(true) as float[];
if(vals!=null)foreach(float x in vals)f.Write(x*1000);
}}
}
static string bounds(Body2 b){
double[] t=new double[6];
for(int i=0;i<6;i++){double[] v=new double[3];v[i%3]=i<3?-1:1;double x,y,z;b.GetExtremePoint(v[0],v[1],v[2],out x,out y,out z);t[i]=Math.Round(1000*new double[]{x,y,z}[i%3],6);}
return string.Join(",",t);}
public static void Run''').replace('bodies[n.Substring','exportMesh(b,n.Substring(4,3));bodies[n.Substring').replace('double vol=0;', 'int id=0;double vol=0;').replace(')vol+=', '''){string tag=keys[1].Substring(4)+"_"+keys[2]+"_"+id++;f.WriteLine(tag+" "+bounds(x));exportMesh(x,tag);vol+=''').replace('*1e9;','*1e9;}')
Path('geo.cs').write_text(s)
Path('moves.txt').write_text(''.join('M01_144 M01_%03d %s\n'%(j,x) for j in [165,16,24] for x in ([0] if j==165 else [0,-12.7,-12.8,-15,-16,-20])))
