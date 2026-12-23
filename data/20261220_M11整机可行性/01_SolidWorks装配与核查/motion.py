from pathlib import Path
s=Path('check.cs').read_text().replace('check.tsv','travel.tsv').replace('pairs.txt','moves.txt').replace('object p,q,r;', '''var mu=(MathUtility)a.GetMathUtility();
var mat=(MathTransform)mu.CreateTransform(new double[]{1,0,0,0,1,0,0,0,1,0,0,double.Parse(keys[2])/1000,1,0,0,0});
b=(Body2)b.Copy();b.ApplyTransform(mat);
object p,q,r;''')
Path('travel.cs').write_text(s)
Path('moves.txt').write_text(''.join('M01_144 M01_%03d %s\n'%(j,x) for x in [0,-10,-15,-16,-20,-25,-30,-40,-50,-100] for j in [16,210,27])+''.join('M01_%03d M01_%03d 0\n'%(i,j) for i,j in [(210,27),(209,27),(15,25),(23,25)]))
