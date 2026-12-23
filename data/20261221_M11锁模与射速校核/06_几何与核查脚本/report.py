from pathlib import Path
import base64,io
from PIL import Image
def img(n,d):
 p=Path(n)
 if n.endswith('bmp'):
  b=io.BytesIO();Image.open(p).save(b,format='PNG');data=b.getvalue()
 else:data=p.read_bytes()
 return '<figure><img src="data:image/png;base64,'+base64.b64encode(data).decode()+'"><figcaption>'+d+'</figcaption></figure>'
t='''<!DOCTYPE html><html lang=zh><meta charset=utf-8><title>M11 锁模承载与射速校核</title><style>body{background:#eef3f6;font:17px/1.75 "Microsoft YaHei",sans-serif;color:#17354b;max-width:1080px;margin:auto}section{margin:16px 0;padding:4%;background:white}h1,h2{line-height:1.35}h2{color:#14656e}b{color:#b04021}aside{padding:16px;background:#fff2e8;border-left:5px solid #c8582f}table{width:100%;border-collapse:collapse;font-size:16px}td,th{border-bottom:1px solid #cddbe4;text-align:left;padding:8px}th{background:#ecf3f8}article{display:grid;grid-template-columns:1fr 1fr;gap:13px}figure{margin:12px 0}img{width:100%}figcaption,small{font-size:14px;color:#496477}a{color:#086679}input{width:90px;font:inherit}label{display:inline-block;padding:6px}output{display:block;background:#e6f4f2;padding:16px;font-weight:bold} @media print{section{break-before:page}figure,article,table{break-inside:avoid}}@media(max-width:700px){article{display:block}table{font-size:13px}td,th{padding:3px}}</style>
<section><small>M11 R57S6　/　100 T　/　LCP-GF30 塑胶　/　ANSYS Mechanical APDL 2025 R2</small>
<h1>980 kN 锁模承载与 500 mm/s 射速校核</h1>
<aside><strong>两个指标均需保留验证。</strong> 锁模时最需要关注转盘在模具与支承垫之间的弯曲。射速取决于负载下可用的瞬时流量和压差。现阶段不建议签署满载、满速验收结论。</aside>
<h2>先确定哪套零件参与受力</h2>
<p>按 设备规格表.pdf，将 980 kN 作为额定最大锁模力。没有额外超载系数，不涵盖超压或冲击工况。M11 总装中的 MC120_CONTEXT 仍有不同系列的参考件。按三根拉杆孔中心与锁模轴线的对应关系，选择 M483214、M28823 和 M85904 独立核算，不叠加其他占据相同位置的零件。</p><article>'''
t+=img('483214.bmp','SolidWorks 上模板 M483214。厚 150 mm，三处拉杆通孔 Φ90。')+img('28823.bmp','下模板 M28823。厚 82 mm，仅计入一份相同位置的模板。')+img('85904.bmp','工位承载盘 M85904。裁取实体外径 1,180 mm，厚 48 mm。规格表 D1310 为转盘规格，需核对外围件及实际承载面。')+img('293630.bmp','底部支承件 M293630。顶面外缘半径约 222.5 mm，计算中将其简化为承压圆区。')
t+='''</article><p>按 STEP 和装配变换求交，M483214 与 M2469095 重叠约 4,939 万 mm³，M2355932 与 M2441898 重叠约 679 万 mm³。这个现象说明参考几何不能全部参与计算。所选零件尚待生产 BOM 核准。</p></section>
<section><h2>一　模板会不会压溃</h2>
<p>980 kN 居中加载，四个 100×75 mm 垫块若均载，每块约 245 kN，按毛面积平均约 32.7 MPa。三根拉杆按坐标静力平衡分配，约 285、285、410 kN。最大螺母座按内外径 90/150 mm 整环估算平均约 36.3 MPa。以上均未扣孔槽、倒角或局部脱开，不能用平均值代替局部接触压力。</p>
<p>三件分别承受 980 kN 等效传力。上模板模侧和转盘模侧采用两档居中方形加载窗口。455 mm 来自最大模具外形，250 mm 是敏感性算例，实际施力只取窗口内的实体面。下模板另按四块支承垫的两档覆盖面积加载。三者不能直接相加。</p>
<table><tr><th>部件与假设</th><th>峰值等效应力<br>MPa</th><th>最小主应力<br>MPa</th><th>最大主应力<br>MPa</th><th>加载点面外偏差<br>mm</th></tr>'''
for j,name in [('uf1','上模板 455'),('uf2','上模板 250'),('lf1','下模板 100×75 垫'),('lf2','下模板 70×52.5 垫'),('rf1','转盘 455'),('rf2','转盘 250'),('disk1','转盘 455 四面体'),('disk2','转盘 250 四面体')]:
 a=list(map(float,Path(j+'.csv').read_text().split(',')));t+=f'<tr><td>{name}</td><td>{a[0]:.1f}</td><td>{a[2]:.1f}</td><td>{a[3]:.1f}</td><td>{a[4]:.3f}</td></tr>'
t+='''</table><p>面外偏差为加载节点轴向位移扣除最佳拟合平面后的峰谷差。是分件柔度指标，不能当作实测合模缝隙。主应力各为全件极值，不一定出现在同一处。</p>
<aside><b>转盘小接触区风险最高。</b> 模具受力区缩小后，载荷集中在四垫块之间，局部孔边和板面产生弯曲拉压。两种网格在 250 mm 工况的等效应力均超过 430 MPa。该工况为假设，不能断言实物已经压溃。即使未屈服，挠度也可能先超过模具允许偏差。</aside>
<p>缺少真实材质及热处理、实际模底有效承压印迹、四垫块高差与接触刚度、允许平行度和压痕限值。对延性材料需核对屈服与接触承压；如为灰铸铁，还需按抗拉、抗压强度及适用失效准则评价。现有计算未包含塑性、脆裂、残余变形、偏心锁模或年 337 万次疲劳。</p></section>
<section><h2>二　ANSYS 工程云图与网格复核</h2><article>'''
for n,cap in [('uf000','上模板 455 mm'),('lf000','下模板四块 100×75 mm'),('disk000','转盘 455 mm，四面体'),('disk002','转盘 250 mm，四面体'),('rf002','转盘 250 mm，六面体'),('rf003','转盘 250 mm，轴向位移 mm，含刚体倾转')]:t+=img(n+'.png',cap+('，等效应力 MPa' if n!='rf003' else ''))
t+='''</article><small>云图保留 MAPDL 自动色标，变形按显示比例放大。表内使用节点应力分量重算等效应力，图中自动平均值可能略有差别。</small>
<p>SOLID185 采用 SolidWorks 表面三角片体素化。上模板 10 / 7.5 mm，下模板及转盘 10 / 8 mm，板厚方向按实际厚度缩放。假定均质线弹性 E=206 GPa，ν=0.30。相对模具中心，上模板螺母座中心为 (±365,245)、(0,−340)，四垫块在 (±140,±95)。两面施加平衡分布力，约束刚体自由度。未求解整机接触再分配。</p>
<table><tr><th>等效应力 MPa</th><th>粗六面体</th><th>细六面体</th><th>二次四面体</th></tr>
<tr><td>上模板 455</td><td>81.5</td><td>110.9</td><td>—</td></tr><tr><td>下模板全垫</td><td>86.9</td><td>69.5</td><td>—</td></tr><tr><td>转盘 455</td><td>115.2</td><td>134.8</td><td>164.3</td></tr><tr><td>转盘 250</td><td>343.4</td><td>441.9</td><td>434.2</td></tr></table>
<p>网格峰值尚未全面收敛。另将螺母支承环轴向固定，细网上模板峰值分别约 197 / 228 MPa，提示支承假设影响很大；该约束允许虚假拉反力，仅作对照。转盘从 STEP 另划 SOLID187 网格，43,418 单元中 62 个有形状警告，求解零错误。小模工况热点距警告单元最近节点约 113 mm。两种方法共同提示风险，不能作为强度合格证。</p></section>
<section><h2>三　500 mm/s 对驱动系统的要求</h2><article>'''
t+=img('2384158.bmp','M2384158 双出杆活塞，螺杆两侧各一件。杆径约 Φ50，活塞体外径约 Φ104.5。')+img('2355932.bmp','M2355932 左右缸孔约 Φ105。按这组同轴零件估算，未采用斜对角的 Φ80/55 部件。')
t+='''</article><p>按两个 Φ105/50 双出杆缸直接同步推动、传动比 1∶1 估算，两缸有效面积合计 13,391 mm²。若实际为电动或不同缸组，需按对应驱动重算。塑料端 Φ22 截面积 380.13 mm²。500 mm/s 对应 190.07 cm³/s，与标称射出率一致；这只验证几何换算。螺杆转速 300 rpm 也不能证明轴向速度。</p>
<aside>达到 500 mm/s 需两缸净进油约 <b>401.7 L/min</b>，每缸约 200.9 L/min，回油也要能通过相应流量。若此时塑料压力同时达到 245 MPa，需提供约 93.13 kN、净压差 6.95 MPa 和机械功率 46.57 kW，未计加速惯性、背压损失、泄漏及摩擦。两个额定极值不一定在同一时刻出现。</aside>
<h3>根据实际压力和流量试算</h3>
<label>两缸合计有效流量 L/min <input id=q type=number min=0 value=400></label><label>塑料压力 MPa <input id=p type=number min=0 value=245></label><output id=r></output>
<script>function run(){let q=Math.max(0,Number(document.querySelector('#q').value)),p=Math.max(0,Number(document.querySelector('#p').value)),v=q*1000000/(60*13391.039);document.querySelector('#r').textContent='理论速度 '+v.toFixed(1)+' mm/s　|　所需净压差 '+(p*380.133/13391.039).toFixed(2)+' MPa　|　对应机械功率 '+(v*p*380.133/1e6).toFixed(1)+' kW'}document.oninput=run;run()</script>
<p>理想流量公式 Q=Av，液压净推力 F=ΔpA。计算关系参见 <a href="https://www.parker.com/content/dam/Parker-com/Literature/Accumulator---Cooler-Division---Americas/Catalogs---Bulletins/GAD-HY10-1630-5-2012/ACD_CoolerCatalog_HY10_1700.pdf#page=43">Parker 液压计算资料</a>。38 cm³ 理论排量约对应 100 mm 行程，满行程净油量约 1.34 L。一直匀速才是 0.20 s，起停过程需额外时间。6–8 s 周期平均流量不能证明瞬时流量充足。</p>
<p>确认实装缸组及运动方向，核查泵、阀、蓄能器和回路在目标压差下的供回流量。若为电驱，核对电机扭矩–转速、丝杠导程、效率及运动质量。先消除参考轴与料筒冲突并核实轴肩全行程，再按批准的调试程序记录 LCP-GF30 正常模具下的螺杆位置、速度、塑压及两腔压力同步曲线，明确达速段和允许误差。当前未进行带料动态试验。</p></section>
<section><h2>四　规格表与文件索引</h2>'''+img('spec.png','用户提供的 设备规格表.pdf 参数页。')+'''<p>工程目录的 uc/uf、lc/lf、rc/rf 分别为上模板、下模板、转盘粗网与细网。disk 为转盘四面体复核，coarse/fine 为刚性支承对照。每个算例包含输入、结果数据库、节点输出及云图。CSV 列依次为峰值等效应力、99.9 分位应力、最小及最大主应力、加载点面外偏差、峰值节点 X/Y/Z。坐标按分件计算局部轴系。</p></section></html>'''
Path('M11_980kN与500射速校核.html').write_text(t,encoding='utf8')
