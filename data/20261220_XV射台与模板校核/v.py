exec(open('geo.py').read().split('for j,h')[0])
for k in (204,888,17,21):
 a=open(str(k)+'.geo').read()
 pts,c=read(a)
 v=[pts[i] for i in re.findall(r"=VERTEX_POINT\('[^']*',#(\d+)",a)]
 print(k, np.min(v,0),np.max(v,0))
 print(sorted(set((round(x-27.5,2),round(y-47.496,2)) for x,y,z in v if z==82.5 and (abs(x-27.5)>335 or abs(y-47.496)>300)))[:65])
