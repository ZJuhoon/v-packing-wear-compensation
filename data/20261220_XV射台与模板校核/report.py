import numpy as np
from pathlib import Path
a=np.loadtxt('velocity.csv',skiprows=1,delimiter=',')
def curve(j,color):
 return '<polyline fill="none" stroke="'+color+'" stroke-width="3" points="'+' '.join(f'{55+11*x:.1f},{250-.4*y:.2f}' for x,y in a[:,[0,j]])+'"/>'
fig='<svg viewBox="0 0 850 300" style="width:100%">'+''.join(f'<path d="M55 {250-y*.4}h748" stroke="#d6dee6"/><text x="12" y="{255-y*.4}">{y}</text>' for y in range(0,501,100))+''.join(f'<text x="{50+11*t}" y="275">{t}</text>' for t in range(0,69,10))+curve(2,'#007c80')+curve(3,'#d57125')+'<text x="55" y="22">螺杆速度（mm/s）</text><text x="730" y="278">时间（ms）</text></svg>'
html="""<!doctype html><html lang=zh-CN><meta charset=utf-8><title>100T 射台与模板初步校核</title><style>body{font:16px/1.75 "Microsoft YaHei",sans-serif;color:#19344a;margin:4% auto;max-width:1000px;padding:0 24px}h1,h2{line-height:1.4}h2{margin-top:36px;color:#007477}table{width:100%;border-collapse:collapse}th,td{padding:9px;text-align:right;border-bottom:1px solid #cddde3}th:first-child,td:first-child{text-align:left}th{background:#19344a;color:white}aside{padding:18px;background:#fff2df;border-left:4px solid #d57125}img{width:50%}a{color:#007477}small{color:#49627a}@media print{h2{break-after:avoid}table,svg,aside{break-inside:avoid}}</style>
<small>ANSYS Mechanical APDL 2025 R2　/　100T 全电动立式圆盘机　/　方案评审</small>
<h1>锁模模板承载与 Φ22 射台动态响应</h1>
<aside><b>结论　暂不能签发强度或射速合格结论。</b> 上模板中心台阶孔是优先复核位置。1176 kN 居中工况下，孔边主拉应力约 117 MPa，主压应力幅值约 147 MPa。射台在指定假设下能达到 500 mm/s。实际材料、模具支承、伺服能力和熔体负荷均需实证。</aside>
<h2>01　锁模力与装模面变形</h2>
<p>源模型为 120XV-R2-LSR，提取锁模组件下 V120R2-MB01（STEP #197211，子件 #197222）局部坐标，以喷嘴孔为原点平移。按原主要顶点重建八边形外形，外包 920 × 785 mm，厚 150 mm。三处 Φ90 拉杆孔中心为 (±365,245)、(0,−340) mm，中心孔 Φ160 深 110 mm、余厚 40 mm 为 Φ120。省略螺纹、盲孔、局部沉孔、倒角和侧孔。未叠加另一版本 MB01-3。新机 PDF 转盘 Φ1310 与原 RD01 主圆 Φ1180 有差异。此处只校核一块简化上模板，未求解下模板、转盘、拉杆及整机接触。</p>
<table><tr><th>工况</th><th>载荷 kN</th><th>主拉 MPa</th><th>主压幅值 MPa</th><th>Mises MPa</th><th>承压区位移差 mm</th></tr>
<tr><td>居中方形</td><td>980</td><td>97.8</td><td>122.9</td><td>114.1</td><td>0.116</td></tr>
<tr><td>居中方框</td><td>980</td><td>88.5</td><td>89.6</td><td>89.5</td><td>0.085</td></tr>
<tr><td>方框偏心 50 mm</td><td>980</td><td>97.1</td><td>125.0</td><td>107.8</td><td>0.093</td></tr>
<tr><td>居中方形，独立求解</td><td>1176</td><td>117.4</td><td>147.5</td><td>137.0</td><td>0.140</td></tr>
<tr><td>偏心方框，线性外推</td><td>1176</td><td>116.5</td><td>150.0</td><td>129.4</td><td>0.111</td></tr></table>
<p>1176 kN 是指定的 1.2 倍计算载荷，未测定破坏极限。均布方形取 PDF 第 2 页最小模具 250 × 250 mm，扣除中心孔。方框外宽 250、内宽 210 mm，偏心沿 +X。居中两种工况在超载下的名义承压分别约 23 和 64 MPa，偏心方框约 64.5 MPa。窄框使承压升高，同时减轻部分整体弯曲。边缘真实峰值需接触求解。位移差含倾斜，不等于分型面开缝。</p>
<img src="compression.png"><img src="tension.png">
<small>根据 MAPDL 表面三角形角节点主应力平均着色。压图显示 −σ₃，拉图显示 σ₁，低于零的值按零着色。表中为角节点极值。</small>
<h2>02　边界、误差与放行条件</h2>
<p>假设均质线弹性 E = 170 GPa、ν = 0.28，未指定钢或铸铁强度。模具侧施加 −Z 分布载荷，背面三个 Φ90～160 假设环座施加 +Z 平衡反力。根据轴力及两个弯矩平衡求解，居中约 29.1%、29.1%、41.9%。三处孔边用 3-2-1 约束消除刚体运动。承压范围按三角面子区采样，力按面积分配至边中节点。边界未包含螺母预紧、间隙、摩擦、热变形及偏载引起的脱开。</p>
<p>采用 <a href="https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/ans_thry/thy_el187.html">SOLID187</a>。26 / 17 / 12 mm 名义网格各 34640 / 122890 / 334790 单元。980 kN 居中最大 |Uz| 分别为 0.2875 / 0.2879 / 0.2883 mm，Mises 峰值 114.1 / 112.7 / 114.1 MPa。细网格有 14 个形状警告。应力导出提示部分中间节点无值，已筛选全部 62075 个角节点并核查有效性。峰值受孔缘几何、载荷离散影响，网格比较仅验证当前简化模型。</p>
<p><b>强度判据待补。</b> 若按延性材料、静态屈服安全系数示例 1.5，仅居中超载 Mises 即需屈服强度 ≥205.5 MPa。若为脆性铸铁，应按牌号及厚度分别验算拉压及组合应力。需提供材质证明、热处理、实际模底和拉杆座接触图、平面度与允许开缝、循环载荷。必须另核实局部塑性压陷、疲劳、下模板及转盘挠曲。当前结果不能授权实机超载。</p>
<h2>03　500 mm/s 注射轴瞬态</h2>
<p>Φ22 截面积 380.13 mm²，500 mm/s 对应 190.07 cm³/s。原 STEP 为液压 LSR 结构，以下用候选电驱等效模型。两台直驱轴各按 20 mm 导程、效率 0.90、旋转惯量 0.010 kg·m²，最高射速对应 1500 rpm。旋转惯量按理想运动关系折算合计 1974 kg，另设移动质量 120 kg，串联刚度 5×10⁸ N/m、阻尼 38000 N·s/m。MASS21 + COMBIN14，SI 制，0.1 ms 步长，初始预压平衡，假定重力已补偿。忽略丝杠侧向模态、摩擦变化、伺服闭环与供电限制。</p>
<table><tr><th>恒定等效熔压</th><th>推力 kN</th><th>恒速双轴 kW</th><th>单轴加速峰值 N·m</th><th>平台均速 mm/s</th></tr>
<tr><td>150 MPa</td><td>57.0</td><td>31.7</td><td>209.7</td><td>499.97</td></tr>
<tr><td>245 MPa</td><td>93.1</td><td>51.7</td><td>273.6</td><td>499.97</td></tr>
<tr><td>245 MPa，限矩</td><td>93.1</td><td>按目标需 51.7</td><td>200.0</td><td>162.08</td></tr></table>
FIGURE
<p><b style="color:#007c80">青色　按负载补偿的两条曲线重合</b>　　<b style="color:#d57125">橙色　单轴限矩 200 N·m</b></p>
<p>按目标反算施力，未强制速度。加速段 19 ms，首尾各 2 ms 线性过渡，19～39 ms 取平台平均，之后对称减速。速度峰值 505.35 mm/s。限矩工况对称削减加减速力，在相同时序只达到约 162 mm/s，不能视为电机绝对最高速度。模型只验证短行程响应，未覆盖 100 mm 全行程、保压和温升。还需电机转矩转速曲线、实际惯量与质量、丝杠刚度、驱动器过载时间和周期。</p>
<p><b>LCP-GF30</b> 已确认材料类别。150 和 245 MPa 是假设负荷和规格上限，均非模流预测。需厂家具体牌号、<a href="https://help.autodesk.com/view/MOLDFLOW/2013/ENU/caas.html?url=caas%2Fvhelp%2Fhelp-dev-autodesk-com%2Fv%2FSimulation-Moldflow%2Fenu%2F2013%2FHelp%2F5Communicator%2F0566-Results566%2F0699-Fill-ana699%2F0765-Viscosit765.html">黏度随剪切速率及温度数据</a>、熔温模温、喷嘴流道浇口、制件壁厚和投影面积。按型腔压力分布积分核对胀模力，不能用螺杆端压力直接替代型腔压力。</p>
<h2>04　工程交接</h2>
<p>原件 model.stp、PDF、PPTX 均在同目录。m1～m3 为三档网格。m3/over、full、rim、ecc 依次为居中超载、额定居中、方框、偏心。speed/p150、p245、limit 对应上表。每组包含 .inp、.db、.rst、.out，使用 MAPDL 2025 R2 恢复同名数据库后进入 POST1 读取同名结果。复算时复制到独立工作目录，静力先运行 mesh.inp（作业名 grid），再以对应工况名运行输入文件。动态输入可独立运行。work 为过程和废弃调试文件，不作验收依据。</p>
<a href="plate.csv">结构数据</a>　<a href="velocity.csv">射速时程</a>　<a href="m3/over.out">超载求解日志</a>　<a href="speed/p245.out">射速求解日志</a></html>"""
Path('Report.html').write_text(html.replace('FIGURE',fig),encoding='utf8')
