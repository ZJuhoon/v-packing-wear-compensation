from pathlib import Path
import math,shutil
d=Path('<study-dir>')
name='M11_980kN与500射速校核.html'
file=d/name
old=d/'90_历史版_射出章节已撤回'
old.mkdir(exist_ok=True)
if not (old/name).exists():shutil.copy2(file,old/name)
s=(old/name).read_text(encoding='utf8')
a=s.index('<section><h2>三');b=s.index('<section><h2>四',a)
s=s[:a].replace('射速取决于负载下可用的瞬时流量和压差。','项目为电动射出。达到目标速度需要核实伺服在对应转速下的可用扭矩、加速能力和丝杠允许转速。').replace('980 kN 锁模承载与 500 mm/s 射速校核','980 kN 锁模承载与 500 mm/s 电动射出校核').replace('M11 锁模承载与射速校核','M11 锁模承载与电动射出校核')+'''<section><h2>三　电动射出能否带载达到 500 mm/s</h2>
<aside><strong>已确认电动射出，原液压流量与压差判据撤回。</strong> 启动会 V2.0 第 9–10 页列出伺服电机配高导程滚珠丝杠的初步方案，另有直线电机备选。M11 中的参考缸体不能用于推断电驱性能。现有资料未确认正式驱动型号和传动参数。以下均为选型计算，ANSYS 云图仅用于锁模结构。</aside>
<p>Φ22 螺杆截面积 380.13 mm²。500 mm/s 对应 190.07 cm³/s。245 MPa 为规格上限，带料高速段的实际压力需看 LCP-GF30 工艺曲线。塑化螺杆的 0–300 rpm 与射出丝杠转速是两个参数。</p>
<h3>速度和压力同时出现时的负载</h3>
<p>假设单电机直连单丝杠、导程 20 mm/rev、总传动效率 90%，在 1,500 rpm 匀速运行。压力分档仅用于比较，不代表实际材料数据。</p>
<table><tr><th>塑料压力 MPa</th><th>螺杆推力 kN</th><th>直线功率 kW</th><th>电机轴功率 kW</th><th>扭矩 N·m</th></tr>'''
for p in [50,100,150,200,245]:
 f=math.pi*121*p/1000
 s+=f'<tr><td>{p}</td><td>{f:.2f}</td><td>{f*.5:.2f}</td><td>{f*.5/.9:.2f}</td><td>{f*20/(2*math.pi*.9):.1f}</td></tr>'
s+='''</table><h3>导程对转速和扭矩的影响</h3>
<p>保持目标速度、245 MPa 和效率不变。导程增大可降低丝杠转速，同时会提高扭矩要求。所列导程仅为示例。</p>
<table><tr><th>导程 mm/rev</th><th>丝杠转速 rpm</th><th>单电机直连扭矩 N·m</th><th>双电机均载时每台 N·m</th></tr>'''
for h in [10,16,20,25,32,40]:
 t=245*121*h/1800
 s+=f'<tr><td>{h}</td><td>{30000/h:g}</td><td>{t:.1f}</td><td>{t/2:.1f}</td></tr>'
s+='''</table><p>上表未计加速惯量、预紧、摩擦、重力与双轴不均载。两电机均载假设下每台功率减半，实际需核对同步控制和分载。</p></section>
<section><h2>电驱参数试算　·　可更改数值</h2>
<p>默认值为算例。传动比 i = 电机转速 / 丝杠转速。效率从电机轴计至直线输出端。可用扭矩需从对应转速及持续时间的电机曲线读取。</p>
<div id="inputs"></div><output id="ans"></output>
<script>
const specs=[['速度 mm/s',500],['高速段塑压 MPa',245],['导程 mm/rev',20],['速比 i',1],['效率 %',90],['均载电机台数',1],['加速时间 ms',20],['平动质量 kg',0],['每台轴端等效转动惯量 kg·m²',0],['每台对应转速可用扭矩 N·m','']]
document.querySelector('#inputs').innerHTML=specs.map(([label,v])=>'<label>'+label+' <input type="number" step="any" min="0" value="'+v+'"></label>').join('')
function run(){
let el=[...document.querySelectorAll('input')], [v,p,l,i,e,n,t,m,J,T]=el.map(x=>Number(x.value)),out=document.getElementById('ans')
if(el.slice(0,9).some(x=>x.value==='')||Math.min(l,i,e,n,t,v)<=0||e>100||!Number.isInteger(n)||Math.min(m,p,J,T)<0){out.textContent='请核对输入范围。';return}
let w=v*60/l,rm=w*i,f=p*Math.PI*121,a=v/t,tq=f*l/(20*Math.PI*i*e*n),acc=tq+m*a*l/(20*Math.PI*i*e*n)+J*rm*Math.PI/30/(t/1000)
out.innerHTML='丝杠 '+w.toFixed(1)+' rpm　电机 '+rm.toFixed(1)+' rpm　推力 '+(f/1000).toFixed(2)+' kN<br>匀速每台 '+tq.toFixed(1)+' N·m，轴功率 '+(f*v/10000/e/n).toFixed(2)+' kW<br>等加速至目标需 '+(v*t/2000).toFixed(2)+' mm，加速度 '+a.toFixed(2)+' m/s²，同压加速每台 '+acc.toFixed(1)+' N·m<br>'+(m===0||J===0?'质量或惯量为零，动态结果缺项。':'')+(el[9].value===''?'尚无电机曲线，不能判定达速。':T<tq?'输入扭矩不足以维持该压力下的匀速。':T<acc?'匀速扭矩够，加速扭矩不足。':'仅输入项满足扭矩条件，仍需校核速度、热负载与行程。')
}
document.oninput=run;run()
</script>
<p>转速 n=60vi/L，电机轴总匀速扭矩 T=FL/(2π×1000ηi)，其中推力单位 N，导程 L 单位 mm/rev。加速算例采用恒加速度，平动质量和折算到电机轴的转动惯量分开输入，避免重复计入。默认质量和惯量为零表示尚未计入。若使用直线电机，应直接核对推力–速度曲线。</p>
<h3>实机通过条件</h3><ol><li>从生产 BOM 确认电机台数、驱动器、丝杠导程与传动比。从转速–扭矩曲线读取对应转速下允许输出，并核对峰值持续时间与 6–8 秒循环均方根扭矩。</li><li>核实丝杠直径、支承间距和固定方式，复核允许转速、压杆稳定性、额定载荷、支承轴承和循环寿命。参考 <a href="https://www.thk.com/eu/en/products/ball_screw/selection/0007/">THK 允许转速</a>、<a href="https://www.thk.com/us/en/products/ball_screw/selection/0013/">THK 驱动扭矩</a>。</li><li>核对工作轴和真实射出起止位，排除参考轴几何冲突。记录带料射出时的速度、位置、塑压、电机转矩及峰值持续时间，区分峰值与稳定速度。约 100 mm 为理论排量行程，不作为实际高速段长度。</li></ol></section>'''+s[b:]
file.write_text(s,encoding='utf8')
Path('electric.html').write_text(s,encoding='utf8')
