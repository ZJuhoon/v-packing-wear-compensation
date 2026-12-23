from pathlib import Path
import base64,io
from PIL import Image
def pic(n,caption):
 p=Path(n)
 if p.suffix=='.bmp':
  buf=io.BytesIO();Image.open(p).save(buf,'PNG');b=buf.getvalue()
 else:b=p.read_bytes()
 return '<figure><img src="data:image/png;base64,'+base64.b64encode(b).decode()+'"><figcaption>'+caption+'</figcaption></figure>'
def line(label,v,m,s):
 return f'<div class="line"><span>{label}</span><div><i style="width:{100*v/m}%"></i></div><b>{s}</b></div>'
t='''<!doctype html><html lang=zh><meta charset=utf-8><title>M11 R57S6 射出与预紧可行性复核</title>
<style>body{font:17px/1.72 "Microsoft YaHei",sans-serif;color:#19364b;background:#eff3f5;margin:auto;max-width:1080px}section{background:white;margin:18px;padding:4%}h1{font-size:34px;line-height:1.3}h2{color:#105d68}small,figcaption{font-size:14px;color:#536a79}article{padding:18px;background:#fff3e8;border-left:5px solid #c35420}figure{margin:15px 0}img{width:100%;display:block}table{border-collapse:collapse;width:100%}td,th{padding:9px;text-align:left;border-bottom:1px solid #ccd7dc}th{background:#e7f2f3}aside{display:grid;grid-template-columns:1fr 1fr;gap:14px}.line{display:grid;grid-template-columns:125px 1fr 118px;align-items:center;gap:12px}.line div{background:#edf1f4}i{display:block;background:#13838a;height:16px}b{color:#a34b20}a{color:teal}@media print{section{break-before:page;margin:0}figure,table{break-inside:avoid}}@media(max-width:650px){aside{display:block}body{font-size:15px}}</style>
<section><small>100 T　/　LCP-GF30 塑胶　/　Φ22　/　500 mm/s　　工程复核 01</small>
<h1>M11 R57S6 射出机构与预紧可行性</h1>
<article><strong>当前装配不能作为投产依据。</strong> 若按现有参考轴制造，螺棱与料筒有实体重叠。若参考轴只用于定位，需替换成工作轴再审查。当前几何也无法给出唯一的防漏预紧力。</article>
<p>从 M11_seal_assembly.SLDASM 进入 M11_001，再核对 M11_002_A22_R03_SEAL_ASSEMBLY。按用户指定的 100 T 塑胶机评估。未使用硅胶压力或旧 R08 的 9,550 N。仅审查射出与预紧，不含锁模、转盘和整机安全认证。</p><aside>'''
t+=pic('main.bmp','01　SolidWorks 总装原保存坐标的等轴视图。主机固定参考与射出组件一起载入。')+pic('service.bmp','02　M11_001 射出组件。沿长轴从左下的密封端到右上的射出端。')+'''</aside><p>清单 1,149 项的长度、SHA-256 均相符。SolidWorks 总装遍历 1,919 个实例。清单校验只验证文件一致性。以下采用射出子装配局部坐标，朝喷嘴为 −Z，长度单位 mm。</p></section>
<section><h2>01　为什么不能直接验证全行程</h2>'''
t+=pic('M11_002.bmp','03　M11_002 密封组件原图。左下为外伸轴端，右上为螺棱。图中 M01_144 的文件名明确包含 REF_ORIGINAL_SHAFT_UNMODIFIED。')
t+='''<p><b>第一处冲突位于螺棱与料筒。</b> M01_144 的螺棱圆柱面半径 11.50，M01_165 的内孔半径 11.00，局部径向重叠 0.50。SolidWorks 对变换至同一坐标系的实体求交得到 1,213.17 mm³。现有光轴部分也存在 Φ22 对 Φ22 的名义零间隙。工作件应依据热膨胀、偏心、加工公差和回流要求重新核定间隙，不能直接把螺棱车至 Φ22。</p>
<p><b>第二处冲突位于轴肩与压盖。</b> Φ22 直段在 Z=24 后过渡到 Φ32。固定压盖，单独向喷嘴平移参考轴，变径段会进入压盖小孔。以下为抽样求交，数值仅对列出的零件对有效。</p>
<table><tr><th>前移量</th><th>受检对象</th><th>与轴重叠 mm³</th></tr>'''
for l in (Path('endgap.tsv').read_text()+Path('travel.tsv').read_text()).splitlines():
 _,n,x,hit,vol=l.split()
 if (n,x) in [('M01_016','-12.7'),('M01_016','-12.8'),('M01_016','-15'),('M01_210','-20'),('M01_027','-30')] and not (x=='-15' and '366.95' not in vol):
  row=f'<tr><td>{x[1:]}</td><td>{n}　'+{'M01_016':'上半压盖','M01_210':'随动压环上半','M01_027':'第三道填料'}[n]+f'</td><td>{float(vol):.2f}</td></tr>'
  if row not in t:t+=row
t+='''</table><p>从保存位置出发，上半压盖在前移 12.7 至 12.8 mm 之间开始与轴重叠。规格表理论射量 38 cm³ 对应约 100 mm 的排量行程。<strong>保存位置可能已靠近射出终点，12.7 mm 不能当成整机最大行程。</strong> 需按真实计量后退位、射出终点、残料量及压盖是否随动重建运动关系，再检查整个往返路径。</p></section>
<section><h2>02　四组碟簧实际能提供多少预紧力</h2>
<p>直接读取 M01_110 和 111 的圆边。外径 18，内径 10，轴向厚度 0.60，单片建模高度 1.00。四组各四片反向串联，承压面从 Z=27.50 至 31.50。每组安装高度为 4.00。旧图的 Φ28×10.2×1.5 弹簧不能代入。</p>
<article>若原图表示无应力自由状态，理想压缩量为零。若原图表示安装后的状态，就必须知道自由高度或力–位移曲线。此时仅靠装配高度无法反推初始力。</article>
<h3>不同假定自由高度下的四组总反力</h3>'''
for i in range(1,5):
 v=float(Path(f'result{i}.txt').read_text().split()[1]);t+=line('%.2f mm'%(1+.05*i),v,1100,'%.1f N'%v)
t+='''<p>MAPDL 2025 R2，PLANE183 轴对称大变形。单片假定钢 E=206 GPa，ν=0.30，内缘下端约束轴向位移，外缘上端压到片高 1.00，径向自由。四组等载，总力为单片反力的四倍。自由高 1.05 的网格尺寸 0.10 / 0.05 对应 250.10 / 250.00 N。未计接触摩擦、残余应力、塑性、压盖偏载和热松弛。上图仅为参数敏感性，不能选作安装值。</p>'''
t+=pic('disc2001.png','04　ANSYS 轴向位移云图，假设自由高 1.10 mm。图中位移单位 mm。四组总反力 506.47 N 不代表已通过密封测试。')
t+='''<p>最直接的核验办法是测量实际四片组合在高度 4.00 mm 附近的加载与卸载力，分别记录四组数据并相加。同步核实装配后垫片承压面间距。串并联关系参见 <a href="https://www.spirol.com/product/disc-springs/">SPIROL 碟簧技术资料</a>。</p></section>
<section><h2>03　射出压力与安全系数</h2>
<p>按 设备规格表.pdf 的 Φ22、最高 245 MPa、500 mm/s，截面积 380.13 mm²，理论最大推力 93.13 kN，最高排量流率 190.07 cm³/s。两项极值若同时出现，理想功率约 46.6 kW。仍需驱动推力–速度曲线、加速质量和周期负载核实，不能假定两个极值同时可达。</p>'''
t+=pic('b1000.png','05　M01_165 的 Φ105 / Φ22 光滑圆筒截面。左边为内孔，色标为 von Mises 等效应力 MPa。仅为轴对称局部简化。')
t+='''<p>选取 Z=−677.5 至 −409.5 范围内的等径段，取 20 mm 长理想闭端筒段，内压 245 MPa，外壁自由，底面轴向约束，顶面等效轴向拉应力 11.25 MPa。线弹性 E=206 GPa，ν=0.30。未建孔、螺纹、端部、温差和装配接触，未将此压力加载到尾部填料。</p>
<table><tr><th>网格尺寸</th><th>内壁中点等效应力</th><th>径向膨胀</th></tr><tr><td>1.00 mm</td><td>442.26 MPa</td><td>0.01803 mm</td></tr><tr><td>0.25 mm</td><td>443.73 MPa</td><td>0.01803 mm</td></tr></table>
<p>两次相差约 0.33%。静屈服安全系数表示工作温度下屈服强度与计算等效应力之比。仅就该光滑截面，若以 1.5 为演示目标，屈服强度需约 666 MPa。1.5 是算例，非验收标准。缺料筒实际牌号、热处理和工作温度强度，无法给出实际系数。此项不证明年约 337 万次循环寿命。</p></section>
<section><h2>04　按这个顺序关闭问题</h2>
<ol><li>先核对 M01_144 是否生产轴。替换成实轴，给出射出前后两个位置和压盖运动关系，验证螺棱、轴肩、随动压环与三道填料全程间隙。</li>
<li>实测四组碟簧装配力和热态衰减。若实装采用 Φ28 碟簧，应先更新 M11 中对应的安装座、导向与弹簧几何，再重算。</li>
<li>测量 LCP-GF30 在尾部第一道填料前的压力与温度时间历程，记录实际转速、轴向速度及允许漏料量。用实际填料热态压缩、蠕变与摩擦数据分析三道开口和接触压力，再做泄漏与磨损台架试验。现阶段尚无最佳防漏力。</li>
<li>补齐料筒及轴的热态强度、疲劳数据和驱动曲线，按 6–8 秒周期复核局部孔口、过渡区及循环寿命。当前未完成整机热力耦合、动态磨损、泄漏量或疲劳验证。</li></ol>
<small>原始数据索引　tree.tsv 为总装实例，faces.tsv 为子装配实体数据（BOX 为 mm，圆柱和圆边原始长度为 m），check.tsv、travel.tsv、limit.tsv、endgap.tsv 分别为静态与位移求交记录，末列为 mm³。b0 / b1 对应料筒，disc0–4 对应碟簧。求解记录见 .out，数据库及结果见 .db / .rst。</small></section></html>'''
Path('M11_R57S6_射出与预紧可行性.html').write_text(t,encoding='utf8')
