from pathlib import Path
s=Path('faces.cs').read_text()
s=s[:s.index('using(var f')]+'''var mod=(Modeler)a.GetModeler();
var bodies=new System.Collections.Generic.Dictionary<string,Body2>();
using(var f=new StreamWriter("check.tsv")){
f.AutoFlush=true;
foreach(Component2 c in (object[])asm.GetComponents(false)){
string n=Path.GetFileNameWithoutExtension(c.GetPathName());
if(!n.StartsWith("M01_")&&!n.StartsWith("M11_GUIDE"))continue;
if(!c.GetPathName().ToLower().EndsWith("sldprt"))continue;
object info;var bs=(object[])c.GetBodies3(0,out info);if(bs==null)continue;
foreach(Body2 src in bs){
Body2 b=(Body2)src.Copy();b.ApplyTransform(c.Transform2);
bodies[n.Substring(0,n.StartsWith("M11")?11:7)]=b;
}}
foreach(string line in File.ReadAllLines("pairs.txt")){
string[] keys=line.Split(' ');
try{
Body2 b=bodies[keys[0]],d=bodies[keys[1]];
object p,q,r;
bool hit=mod.CheckInterferenceBetweenTwoBodies(b,d,false,out p,out q,out r);
double vol=0;if(r!=null)foreach(Body2 x in (object[])r)vol+=((double[])x.GetMassProperties(1))[3]*1e9;
f.WriteLine(line+" "+hit+" "+vol);
}catch(Exception x){f.WriteLine(line+" "+x.Message);}
}}}}
'''
Path('check.cs').write_text(s)
