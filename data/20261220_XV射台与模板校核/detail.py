exec(open('geo.py').read().split('for j,h')[0])
for n in (197222,1177599,11643):
 a=next(h for h in parts if h.startswith('#%d='%n))
 pts,c=read(a)
 print(n,collections.Counter(t[3] for t in c).most_common(10))
 print([(r,x,y,z) for r,x,y,z in sorted(c,reverse=True) if r>=40][:32])
 print(collections.Counter(z for x,y,z in pts.values()).most_common(8))
 print([l for l in a.splitlines() if 'NEXT_ASSEMBLY' in l][:4])
