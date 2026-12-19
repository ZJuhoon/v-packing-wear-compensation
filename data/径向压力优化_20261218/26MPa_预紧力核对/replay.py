# coding: utf-8
from pathlib import Path
import csv,math
root=Path('.')
def results(case):
    data=[]
    for step in range(3,20):
        folder=root/case
        load=folder/f'loads_ls{step}.csv'
        if not load.exists():break
        with load.open() as stream:
            lines=list(csv.reader(stream))[1:]
        forces={line[0].strip():list(map(float,line[1:])) for line in lines}
        with (folder/f'contact_ls{step}.csv').open() as stream:
            raw=[list(map(float,row)) for row in list(csv.reader(stream))[1:]]
        lips=[]
        for pair in (3,4,5):
            band=[(abs(r[3]-r[5]),max(r[6],0) if r[7]>=2 else 0) for r in raw if r[1]==pair]
            assert abs(sum(d for d,p in band)-5)<.001
            lips.append(sum(d*p for d,p in band)/5)
        f=-forces['PRELOAD'][2]
        err=forces['R10_FOLL'][1]+forces['R11_FOLL'][1]-f
        data.append((f,-forces['GLAND'][0],*lips,err))
    return data

def band(case,step,pair=5):
    raw=[list(map(float,r)) for r in list(csv.reader((root/case/f'contact_ls{step}.csv').open()))[1:]]
    points=sorted((min(r[3],r[5]),abs(r[3]-r[5]),max(0,r[6]) if r[7]>=2 else 0) for r in raw if r[1]==pair)
    scores=[]
    for i in range(len(points)):
        width=0
        score=1e6
        for _,dz,p in points[i:]:
            width+=dz
            score=min(score,p)
            if width>=.49999:
                scores.append(score)
                break
    width=best=0
    for _,dz,p in points:
        width=width+dz if p>=22 else 0
        best=max(best,width)
    return max(scores),best,max(row[2] for row in points)

import numpy as np
curve=np.loadtxt('180006.csv',delimiter=',',skiprows=1)
stroke=curve[:,0]
force=curve[:,3]
wearfactor=1.21e-7*.5815338927254253*1000*10800
grid=[]
for h in [0,5,10,15,20,25]:
    case='reband15' if h==15 else 'band'+str(h)
    rows=results(case)
    if len(rows)==4:
        grid.append((h,np.array([list(row[1:5])+list(band(case,j)) for j,row in enumerate(rows,3)])))
loads=np.array([6000,8000,9500,force[-1]])
def state_at(f,h):
    by_depth=np.array([[np.interp(f,loads,col) for col in mat.T] for z,mat in grid])
    return np.array([np.interp(h,[z for z,mat in grid],col) for col in by_depth.T])
def setting(f,h):
    return np.interp(f,force,stroke)+state_at(f,h)[0]
def trace(initial,mode=3):
    lock=setting(initial,0)
    t=0
    events=[]
    for i in range(1+round(grid[-1][0]*10)):
        h=i/10
        f=initial
        for _ in range(7):
            f=np.interp(lock-state_at(f,h)[0],stroke,force)
        data=state_at(f,h)
        if data[4]<22:
            reset=state_at(initial,h)
            events.append([round(v,3) for v in [h,t,f,reset[4],data[4]]])
            if reset[4]<22:break
            lock=setting(initial,h)
            data=reset
        t+=.1/(wearfactor*data[mode])
    return events

def strategy(initial,method=3):
    setting0=setting(initial,0)
    t=0
    history=[]
    for i in range(round(grid[-1][0]*20)+1):
        h=i/20
        f=initial
        for _ in range(6):
            f=np.interp(setting0-state_at(f,h)[0],stroke,force)
        data=state_at(f,h)
        if data[4]<22:
            history.append((h,t*24,f,setting0))
            if len(history)==2 or state_at(loads[-1],h)[4]<22:
                break
            setting0=setting(loads[-1],h)
            data=state_at(loads[-1],h)
        t+=.05/(wearfactor*data[method])
    return history

def limit(index):
    samples=[]
    for h,case in enumerate(['match0','match20','match40','high60','ref80','high100','high120']):
        rows=results(case)
        if len(rows)!=4:break
        samples.append((20*h,rows[index][2]))
    days=0
    for (x,p),(y,q) in zip(samples,samples[1:]):
        if q<=22:
            y=x+(y-x)*(p-22)/(p-q)
            q=22
        days+=(y-x)*math.log(p/q)/(wearfactor*(p-q)) if p!=q else (y-x)/(wearfactor*p)
        if q==22:return samples,round(y,2),round(days,3)
    return samples,None,round(days,3)
def day_target():
    lo,hi=9500,10890
    for _ in range(12):
        mid=(lo+hi)/2
        if strategy(mid)[0][1] < 24:lo=mid
        else:hi=mid
    return hi

D=Path('.')
rows=[]
for F in [9500,10000,10200,10500,10890]:
 d=state_at(F,0);a,b=strategy(F)
 rows.append([F,d[4],d[3],d[3]*wearfactor,a[0],a[1],a[2],b[1],strategy(F,4)[0][1]])
with open(D/'筛选复算.csv','w',encoding='utf-8-sig',newline='') as f:
 t=csv.writer(f);t.writerow('预紧N,初始带压MPa,R3均压MPa,初始磨损um每天,首调磨损um,首调h,首调剩余N,补一次再触发累计h,带压磨损法首调h'.split(','));t.writerows(rows)
print(rows,day_target(),band('verify14',6))
