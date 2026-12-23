from pathlib import Path
for tag,h in [('m1',26),('m2',17),('m3',12)]:
 p=Path(tag);p.mkdir(exist_ok=True)
 lines=['/prep7','et,1,187','mp,ex,1,170000','mp,prxy,1,0.28']
 for i,(x,y) in enumerate([(-460,345),(-460,195),(-278.73,-303.03),(-80,-440),(80,-440),(278.73,-303.03),(460,195),(460,345)]):
  lines.append(f'k,{i+1},{x},{y},0')
 lines+=['a,1,2,3,4,5,6,7,8','vext,1,,,,,150']
 for x,y,r,z1,z2 in [(-365,245,45,-1,151),(365,245,45,-1,151),(0,-340,45,-1,151),(0,0,60,-1,151),(0,0,80,-1,110)]:
  lines+=['*get,oldv,volu,0,num,min',f'cyl4,{x},{y},{r},0,,360,{z2-z1}','vsel,u,volu,,oldv','*get,toolv,volu,0,num,min',f'vgen,2,toolv,,,,,{z1},,,1','allsel','vsbv,oldv,toolv']
 lines+=['allsel','vsum','mshape,1,3d','mshkey,0',f'esize,{h}','vmesh,all','allsel','save','cdwrite,db,mesh,cdb','finish','/exit,nosave']
 (p/'mesh.inp').write_text('\n'.join(lines))
