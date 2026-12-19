from pathlib import Path
import csv,numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import shutil,zipfile
w=Path(__file__).resolve().parent
d=w.parent
plt.rcParams.update({'font.family':'Microsoft YaHei','axes.unicode_minus':False,'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#a2abb6','text.color':'#142f49','axes.labelcolor':'#142f49','xtick.color':'#405469','ytick.color':'#405469','pdf.fonttype':42})
colors=['#2157a0','#007970','#bf530b']
def profile(ls,pair):
 r=np.loadtxt(w/f'contact_ls{ls}.csv',delimiter=',',skiprows=1)
 a=r[r[:,1]==pair]
 x=np.minimum(a[:,3],a[:,5])
 ix=np.argsort(x)
 edge=np.r_[x[ix],np.maximum(a[:,3],a[:,5]).max()]
 y=np.where(a[:,7]>=2,a[:,6],0)[ix]
 assert abs(np.ptp(edge)-5)<.001
 j=np.argmax([min(y[i:i+3]) for i in range(len(y)-2)])
 assert .50<=edge[j+3]-edge[j]<.53
 return edge,y,np.dot(np.diff(edge),y)/5,min(y[j:j+3]),j
pdf=PdfPages(d/'10200N_结果图册.pdf')
def page(title,sub):
 f=plt.figure(figsize=(13,7.5))
 f.text(.06,.9,title,size=22,weight='bold')
 f.text(.06,.84,sub,size=12)
 return f
def save(f,name,note):
 f.text(.06,.047,note,size=10,color='#405469')
 f.savefig(d/(name+'.png'),dpi=170)
 pdf.savefig(f)
 plt.close(f)
f=page('10.2 kN 预紧下的三道内唇径向接触压力','新件  /  介质压力 20 MPa  /  15% CF–PTFE  /  MAPDL 2025 R2  /  载荷步 5  /  单元平均值')
for i,c in enumerate(colors):
 a=f.add_axes([.067+.315*i,.20,.275,.51])
 x,y,m,b,j=profile(5,i+3)
 print(i,m,b,y.max(),x[j],x[j+3])
 a.step(x,np.r_[y,y[-1]],where='post',color=c,lw=2)
 a.axhline(22,color='#a52840',ls='--',lw=1.3)
 a.text(x[0]+.1,23,'22 MPa 参考线',size=9,color='#a52840')
 if i==2:
  a.axvspan(x[j],x[j+3],color=c,alpha=.14)
  a.annotate(f'{b:.2f} MPa',((x[j]+x[j+3])/2,b),xytext=(x[0]+1.25,34),arrowprops={'arrowstyle':'->','color':c},color=c)
 a.set_title(f'R{i+1}    整带均值 {m:.2f} MPa',color=c,pad=12)
 a.set_ylim(0,max(45,y.max()*1.1))
 a.set_xlabel('初始轴向坐标 z（mm）')
 if not i:a.set_ylabel('接触压力（MPa）')
 a.grid(axis='y',alpha=.23)
save(f,'01_三道内唇压力','阴影标出 R3 上连续 3 个单元（约 0.517 mm）中最低压力最高的一段。22 MPa 是设计参考值，未标定为实际泄漏点。')
rows=[]
for ls,n in enumerate([6000,8000,10200,10890.44],3):
 forces={r[0].strip():list(map(float,r[1:])) for r in list(csv.reader(open(w/f'loads_ls{ls}.csv')))[1:]}
 res=[profile(ls,i) for i in (3,4,5)]
 rows.append([ls,n,-forces['PRELOAD'][2],forces['R10_FOLL'][1]+forces['R11_FOLL'][1],forces['GLAND'][0],*[r[2] for r in res],res[2][3],max(res[2][1])])
with open(d/'载荷与压力汇总.csv','w',encoding='utf-8-sig',newline='') as stream:
 t=csv.writer(stream)
 t.writerow('载荷步,名义总力N,面压积分N,随动反力N,压盖位移mm,R1均压MPa,R2均压MPa,R3均压MPa,R3带压MPa,R3峰压MPa'.split(','))
 t.writerows(rows)
print(rows[2])
f=page('碟簧总预紧力与径向接触压力','同一新件逐级加力  /  介质压力保持 20 MPa  /  圆点为直接求解值，连线辅助阅读')
a=f.add_axes([.085,.2,.57,.56])
v=np.array(rows)
for k,c,l in zip([5,6,7,8],colors+['#743a97'],['R1 均压','R2 均压','R3 均压','R3 局部带压']):
 a.plot(v[:,1]/1000,v[:,k],'-o',color=c,label=l,lw=2)
a.axhline(22,color='#a52840',ls='--',lw=1)
a.axvline(10.2,color='#888888',ls=':')
a.grid(alpha=.17)
a.legend(ncol=2,frameon=False,loc='upper left')
a.set_ylim(4,33)
a.set_xticks([6,8,10.2,10.89])
a.set_xlabel('名义总预紧力（kN）')
a.set_ylabel('接触压力（MPa）')
for i,(t,q) in enumerate([('R3 局部带压',v[2,8]),('R3 整道均压',v[2,7]),('R3 单元峰压',v[2,9])]):
 f.text(.72,.7-i*.17,t+'  /  10.2 kN',size=11)
 f.text(.72,.635-i*.17,f'{q:.2f} MPa',size=19,weight='bold')
save(f,'02_预紧力与径向压力',f'原插值约 26.26 MPa，本次直接求解相差 {abs(v[2,8]-26.26):.3f} MPa。红虚线为 22 MPa 设计参考线。')
for i,(s,t) in enumerate([('网格','三道 V 型填料轴对称网格'),('总位移','总位移（mm）'),('内唇接触压力','内唇接触单元压力（MPa）'),('等效应力','填料等效应力（MPa）'),('填料单元网格','填料单元网格'),('装配网格','轴对称装配网格')]):
 p=w/f'trial00{i}.png'
 if not p.exists(): continue
 shutil.copyfile(p,d/f'0{i+3}_ANSYS_{s}.png')
 f=page(t,'MAPDL 原始图形窗口导出  /  LS5  /  10,200 N  /  20 MPa')
 ax=f.add_axes([.03,.035,.94,.77])
 ax.imshow(plt.imread(p));ax.axis('off')
 pdf.savefig(f);plt.close(f)
sp=np.loadtxt(w/'180006.csv',delimiter=',',skiprows=1)
s=np.interp(10200,sp[:,3],sp[:,0])
print(s,sp[-1])
f=page('180006 碟簧组  /  10.2 kN 工作点','4 组并联，每组 4 片串联  /  28 × 10.2 × 1.5 mm  /  51CrV4  /  20 °C 理论曲线')
a=f.add_axes([.09,.2,.55,.57])
a.plot(sp[:,0],sp[:,3]/1000,lw=2.6,color=colors[0],label='资料包理论曲线')
a.scatter([.7,1.4,2.1],[4.012,7.596,10.892],marker='D',color=colors[1],label='目录参考点',zorder=5)
a.scatter([s],[10.2],s=80,color=colors[2],zorder=5)
a.plot([0,s,s],[10.2,10.2,0],ls='--',color=colors[2])
a.set(xlim=(0,2.2),ylim=(0,12),xlabel='每组总压缩量（mm）',ylabel='四组总力（kN）')
a.grid(alpha=.2);a.legend(frameon=False,loc='upper left')
a.annotate('10.20 kN',(s,10.2),xytext=(1.12,10.95),arrowprops={'arrowstyle':'->','color':colors[2]},color=colors[2])
for i,(t,q) in enumerate([('每组承载','2,550 N'),('每组压缩量',f'{s:.4f} mm'),('单片压缩量',f'{s/4:.4f} mm'),('R3 局部带压 · 有限元','26.30 MPa')]):
 f.text(.71,.735-i*.145,t,size=11)
 f.text(.71,.677-i*.145,q,size=17,weight='bold')
save(f,'09_180006碟簧工作点','2.10 mm 是 75% 锥高参考点。实装允许载荷、止挡与可用行程尚未核实。碟簧组压缩量与压盖位移分别计算。')
pdf.close()
(d/'阅读说明.txt').write_text(f"""10.2 kN 直接复算 | ANSYS Mechanical APDL 2025 R2
在工程副本目录中 RESUME,trial,db 后进入 /POST1，FILE,trial,rst，再 SET,5,LAST。切勿默认读取最后一步，LS6 对应 10.89 kN。建议解压至英文路径，分别运行 plots.inp 和 mesh.inp 导出结果图与网格图。trial.inp 是求解输入，trial.out 是求解日志。制图脚本放在工程子目录中运行。
LS5 名义总力 10200 N，四组均分每组 2550 N。按变形面计算轴向力 {v[2,2]:.2f} N，随动接触轴向反力 {v[2,3]:.2f} N。R3 带压 {v[2,8]:.4f} MPa，整带均值 {v[2,7]:.4f} MPa，峰值 {v[2,9]:.4f} MPa。
均值按初始 5 mm 接触带轴向长度加权，开口计零。带压取连续三单元最小值中的最大值。0.5 mm 带宽和 22 MPa 均为筛选假设。
基于历史密封子模型，轴对称，未磨损，径向过盈 20 微米，填料线弹性 E=700 MPa，泊松比 0.42，摩擦系数 0.18。等效面压加载，未联算流体渗透、蠕变和实际弹簧。结果不证明真实泄漏点或最优安装力。
""",encoding='utf-8-sig')
with zipfile.ZipFile(d/'MAPDL_10200N.zip','w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for p in w.iterdir():
  if p.suffix.lower() in ['.inp','.db','.out','.rst','.csv','.py','.mntr','.err','.png']:z.write(p,'MAPDL/'+p.name)
 for p in d.iterdir():
  if p.suffix in ['.txt','.csv','.pdf','.png']:z.write(p,p.name)

