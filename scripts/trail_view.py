"""Offline report and self-contained, replayable discovery tree."""
from collections import defaultdict
from html import escape
import json

TIPS={
 'depth':'达到深度上限。核实目标路径后调整 --depth。',
 'per_host':'达到单站上限。核实访问许可后再调整 --per-host。',
 'budget':'页面预算用完。优先核对 gaps.jsonl 中分数较高的候选。',
 'paused':'站点暂停。检查访问许可或限流状态，不自动重试。',
 'redirect_target':'重定向目标已访问，不再重复请求。',
 'first_depth':'探路深度截断。可保留第二轮预算。',
 'fanout':'首轮分支数截断。检查 --fanout 或为第二轮预留名额。',
 'first_budget':'首轮预算已满。检查总页数上限。'}
def audit(r):
    a,b=r['first'],r['final']
    lines=['# 采集体检 · 深度爬取','',
           '合成演示 · 不代表真实站点表现' if r['mode']=='synthetic' else '公开网页 · 按本次实际记录统计',
           '', '| 指标 | 首轮 | 两轮累计 |','|---|---:|---:|']
    for name,k in [('处理网址','attempted'),('不同的非空文本','unique'),('重复文本','duplicate'),
                   ('空文本','empty'),('失败','errors'),('仅记录链接','linked'),('待查候选','waiting'),('最深成功层','max_depth')]:
        lines.append(f"| {name} | {a[k]} | {b[k]} |")
    s=r['second']
    lines+=['','## 补采带来的变化','',f"第二轮处理 {s['attempted']} 个网址，其中 {s['from_first_gaps']} 个来自首轮缺口，{s['new_paths']} 个为补采中新发现的路径。新增 {s['new_unique']} 份不同的非空文本。",'','## 未访问原因','']
    for k,n in r['gap_reasons'].items(): lines.append(f"- {n} 个 · {TIPS.get(k,k)}")
    if not r['gap_reasons']: lines.append('已跟踪的候选均已处理。不能据此认定已抓完整个网站。')
    lines+=['','## 需要复核','']
    for k,n in r['errors'].items(): lines.append(f'- {k} × {n}')
    if b['duplicate']: lines.append('- 重复项保留在 pages.jsonl，duplicate_of 指向首次出现的网址。')
    if b['empty']: lines.append('- 空文本可能依赖脚本或图片，需人工核对。')
    if not (b['errors']+b['duplicate']+b['empty']): lines.append('未发现失败、重复或空文本。')
    lines+=['','按链接事件统计的排除项（同一网址可出现多次）','']
    lines.extend(f'- {k} × {n}' for k,n in r['excluded_edges'].items())
    lines+=['','正文按提取文本合并空白后精确去重，不判断内容是否真实或符合业务目标。候选仅限已发现且纳入跟踪的网址。请求跳转、robots 查询不计入页面预算。']
    return '\n'.join(lines)+'\n'

def build(events,metrics,first,phase,demo,limit):
    data=json.dumps(events,ensure_ascii=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    levels=defaultdict(list)
    ids={}
    for e in events:
        levels[e['depth']].append(e)
        ids[e['url']]=e['step']
    width=max(760,96*len(levels)+40)
    height=max(300,42*max(map(len,levels.values()),default=0)+80)
    points={}
    lines=[]
    rings=[]
    for d,rows in levels.items():
        x=56+d*(width-110)/max(1,len(levels)-1)
        lines.append(f'<text x="{x}" y="24">L{d}</text><path class="guide" d="M{x} 35 V{height}"/>')
        for i,e in enumerate(rows):
            y=54+(height-74)*(i+.5)/len(rows)
            k=e['step']
            points[k]=(x,y)
            cl=e['state'] if e['state']!='unique' else ('new' if e['round']==2 else 'base')
            rings.append(f'<g data-i="{k}" class="{cl}" tabindex="0" role="button" aria-label="第{k}个网址"><title>{escape(e["url"])}</title><circle cx="{x}" cy="{y}" r="14"/><text x="{x}" y="{y+4}">{k}</text></g>')
    for e in events:
        k=e['step']
        if e['parent'] in ids:
            j=ids[e['parent']]
            x,y=points[j]
            a,b=points[k]
            m=(x+a)/2
            lines.append(f'<path data-end="{k}" data-start="{j}" d="M{x} {y} C{m} {y} {m} {b} {a} {b}"/>')
    refresh='' if phase=='done' else '<meta http-equiv="refresh" content="3">'
    state={'done':'采集结束','first':'首轮探索','second':'定向补采'}[phase]
    before=first or metrics
    cards=''.join(f'<div>{label}<strong>{value}</strong></div>' for label,value in [
        ('已处理网址',f"{metrics['attempted']} / {limit}"),('不同文本',metrics['unique']),
        ('补采新增文本','+'+str(metrics['unique']-before['unique'])),('重复 / 失败',f"{metrics['duplicate']} / {metrics['errors']}"),
        ('仍未访问',metrics['waiting'])])
    detail=f"第一遍访问了 {before['attempted']} 个网址，留下 {before['waiting']} 个候选。第二遍又访问了 {metrics['attempted']-before['attempted']} 个网址。"
    if metrics['attempted']>500: detail+=' 仅显示前 500 个节点。'
    return ('''<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none';style-src 'unsafe-inline';script-src 'unsafe-inline';base-uri 'none'">'''+refresh+'''
<title>深度爬取 · 探索地图</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1200px;padding:4vw;background:#f4f4ed;color:#132d33;font:15px/1.5 system-ui,sans-serif}
header,.bar,.legend{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px}
header{border-bottom:1px solid #c5d1c8;padding-bottom:15px}b{letter-spacing:1px}
h1{font-size:clamp(26px,4vw,46px);letter-spacing:-1px;margin:24px 0 0}p{margin:6px 0 20px;color:#466568}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(124px,1fr));gap:8px;margin-bottom:18px}
.cards div,article{background:white;border:1px solid #dce2da;border-radius:14px;padding:15px;color:#486269;font-size:13px}strong{display:block;font-size:24px;color:#153d42}
.cards div:nth-child(3){background:#d2f68a}section{border-radius:18px;background:#10292f;color:#e8f4f3;padding:18px}
.legend{justify-content:flex-start;font-size:13px}.legend span:before{content:"●";margin-right:5px;color:var(--c)}
.base{--c:#77dcff}.new{--c:#c5f76d}.duplicate{--c:#ffc26c}.error{--c:#ff8980}.empty,.linked{--c:#c3c9cc}
.chart{overflow:auto;max-height:490px;margin:12px 0}svg{display:block;min-width:100%}
path{fill:none;stroke:#4a6b72;stroke-width:1.6}.guide{stroke:#254249;stroke-dasharray:3 7}
text{text-anchor:middle;font:12px monospace;fill:#94b5b8}g text{fill:#10292f;font-weight:bold;pointer-events:none}
g{cursor:pointer}circle{fill:var(--c)}g.active circle,g:focus circle{stroke:white;stroke-width:3}path.active{stroke:#c5f76d;stroke-width:3}
button{color:inherit;background:#294950;border:0;padding:9px 14px;border-radius:9px;cursor:pointer}input{flex:1;min-width:90px;accent-color:#c5f76d}
article{margin-top:12px;overflow-wrap:anywhere}article b{color:#173d42;font-size:16px}
#url{font:13px monospace;padding:8px 0}footer{font-size:12px;margin-top:16px;color:#53676b}
body{background:radial-gradient(ellipse at 85% 0%,#064567,transparent 48%),#031427;color:#eaf6fb;padding:clamp(16px,3.4vw,42px);min-height:100vh}
header{color:#9ed8ea;border-color:#1e455e;padding-bottom:14px;font-size:13px}header b{color:#fbfeff;font-size:20px}
h1{font-size:clamp(26px,4.5vw,42px)}p,footer{color:#acd0e3}
.cards div,article{background:#0c2943;color:#b4e1ed;border:1px solid #224960}
.cards strong,article b{color:#fff}.cards div:nth-child(3){background:#064259}
.cards div:nth-child(3) strong,#path{color:#ffc17a}
section{background:#051d32;border:1px solid #1a4d68}.guide{stroke:#163953}
path{stroke:#356078}.base{--c:#77ddff}.new{--c:#43e5d2}.duplicate{--c:#f8c974}
path.active{stroke:#ff923b;stroke-width:3.5}g.active circle{stroke:#ffab61;stroke-width:4}
g:focus circle{stroke:#fff}input{accent-color:#ff933e}button{background:#16435e;font-weight:bold}
#play{background:#a5f5ff;color:#092039}
#path{margin-top:5px}button:hover{filter:brightness(1.12)}button:focus-visible{outline:2px solid white}
@media(max-width:620px){section{padding:10px}.bar{gap:6px}button{padding:10px 9px}.cards{grid-template-columns:1fr 1fr 1fr;gap:5px}.cards div{padding:8px;font-size:11px}.cards strong{font-size:18px}input{flex-basis:70%}.legend{font-size:11px;gap:7px}.chart{max-height:48vh}}
</style><header><b>深度爬取</b><span>'''+('离线合成样例' if demo else '网页采集')+'　/　'+state+'''</span></header>
<h1>点一下，看看它是怎么找到的</h1><p>'''+detail+''' 点选编号查看来源。</p>
<div class="cards">'''+cards+'''</div><section><div class="legend"><span class="base">首轮新增</span><span class="new">补采新增</span><span class="duplicate">重复</span><span class="error">失败</span><span class="empty">空文本或仅链接</span></div>
<div class="chart"><svg width="'''+str(width)+'" height="'+str(height)+'">'+''.join(lines+rings)+'''</svg></div>
<div class="bar"><button id="play">回放</button><button id="one">看首轮</button><input aria-label="回放进度" type="range" min="0" id="slider"><output id="step"></output></div></section>
<article><b id="title">等待页面记录</b><div id="url"></div><div id="reason"></div><div id="path"></div></article>
<footer>by lesbella chen　·　连线为实际选取的父路径，地图最多展示前 500 个网址。不同文本按内容去重，不代表业务有效性。完整结果见 health.md 和 pages.jsonl。</footer>
<script type="application/json" id="records">'''+data+'''</script><script>
const el=id=>document.getElementById(id), rows=JSON.parse(el('records').textContent), ids=new Map(rows.map(r=>[r.url,r.step]));
const why={seed:'起始网址',ranked:'首轮按分排序',first_depth:'首轮深度截断',first_budget:'首轮预算用尽',fanout:'首轮分支名额用尽',discovered:'补采中新发现'};
const statusText={unique:'不同文本',duplicate:'重复文本',error:'访问失败',linked:'仅链接',empty:'空文本'};
const slider=el('slider');let timer;slider.max=rows.length;
function show(n,k=n){
  slider.value=n;el('step').textContent=n+' / '+rows.length;
  let r=rows[k-1],path=[];
  for(let p=r;p&&path.length<=rows.length;p=rows[ids.get(p.parent)-1])path.unshift(p.step);
  document.querySelectorAll('[data-i],[data-end]').forEach(t=>{
    let i=+(t.dataset.i||t.dataset.end);t.style.display=i<=n?'':'none';t.classList.toggle('active',path.includes(i));
  });
  el('title').textContent=r?'#'+k+' · '+(r.title||statusText[r.state]):'等待页面记录';
  el('url').textContent=r?r.url:'';
  el('reason').textContent=r?['第 '+r.round+' 轮',statusText[r.state],why[r.gap||r.why],r.reason,r.duplicate_of?'重复自 #'+ids.get(r.duplicate_of):'',r.depth?'优先分 '+r.score:''].filter(Boolean).join('　·　'):'';
  el('path').textContent=r?'从入口走了 '+(path.length-1)+' 步　'+path.map(i=>'#'+i).join(' → '):'';
}
function stop(){clearInterval(timer);timer=null;el('play').textContent='回放'}
el('play').onclick=()=>{if(timer){stop();return}if(+slider.value>=rows.length)show(0);el('play').textContent='暂停';timer=setInterval(()=>{show(Math.min(rows.length,+slider.value+1));if(+slider.value>=rows.length)stop()},450)};
slider.oninput=()=>{stop();show(+slider.value)};
el('one').onclick=()=>{stop();show(rows.filter(r=>r.round===1).length)};
document.querySelectorAll('[data-i]').forEach(g=>{g.onclick=()=>{stop();show(+slider.value,+g.dataset.i)};g.onkeydown=e=>{if(e.key==='Enter')g.onclick()}});
show(rows.length);
</script></html>''')
