"""深度爬取: a bounded two-pass walk over public pages."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import time
from urllib.error import HTTPError
from urllib.parse import urlsplit

import page_tools
import frontier
import public_web as web
import trail_view

def configure(p):
    page_tools.register(p)
    p.add_argument('urls',nargs='*',help='public starting pages, restricted to seed origins')
    p.add_argument('--demo',action='store_true',help='run a synthetic site without network')
    p.add_argument('--out',required=True,help='new output directory')
    p.add_argument('--pages',type=int,default=40,help='combined URL budget')
    p.add_argument('--reserve',type=int,default=None,help='reserve this many slots for pass 2 (0 disables it)')
    p.add_argument('--per-host',type=int,default=30)
    p.add_argument('--depth',type=int,default=8)
    p.add_argument('--first-depth',type=int,default=2)
    p.add_argument('--fanout',type=int,default=4,help='soft links per page for pass 1')
    p.add_argument('--focus',default='',help='boost URLs containing this term')
    p.add_argument('--delay',type=float,default=1)
    p.set_defaults(smart=True,files=False,max_mb=3)

def register(sub):
    configure(sub.add_parser('explore',help='two-pass crawl, health audit and interactive path map'))

def dump(value):
    return json.dumps(value,ensure_ascii=False,separators=(',',':'))

def origin(u):
    x=urlsplit(u)
    return x.scheme+'://'+x.netloc

def fixture(args=None):
    root='https://product.example/'
    def link(path,label):
        return f'<a href="{path}">{label}</a>'
    graph={'/':'<title>示例公司</title>示例公司 '+''.join(link('/'+s,s) for s in
           ('archive','news','team','docs','exhibits','hours','copy','missing','silent')),
           '/news':'公司新闻 '+link('/news/spring','春季发布'),
           '/news/spring':'春季发布计划','/team':'团队介绍','/docs':'用户手册',
           '/exhibits':'产品演示 '+link('/exhibits/maps','产品路线图'),
           '/exhibits/maps':'产品路线图展','/hours':'办公时间','/copy':'办公时间',
           '/silent':'<meta name="robots" content="nofollow">仅供阅读 '+link('/not-followed','不跟随')}
    for n in range(1,7):
        graph['/archive' if n==1 else f'/archive?page={n}']=(
            f'目录第 {n} 页 '+link('/article/'+str(n),'查看公告')+
            (link('/archive?page='+str(n+1),'下一页') if n<6 else ''))
        graph['/article/'+str(n)]=f'产品更新公告 {n}'
    def fetch(url,allowed):
        if not allowed(url): raise AssertionError('outside demo')
        path=url[len(root)-1:]
        if path not in graph: raise HTTPError(url,404,'missing',{},None)
        return page_tools.enrich(dict(final=url,status='ok',**web.extract(url,graph[path],smart=True)),args,url,graph[path],'demo')
    return [root],fetch

def failure(exc):
    if isinstance(exc,HTTPError): return 'HTTP '+str(exc.code)
    msg=str(exc)
    if msg.startswith('robots.txt HTTP '): return 'robots unavailable'
    if msg in ('access gate','site paused','robots disallow','redirect outside scope',
               'empty page or javascript required','non-public host','file too large'):
        return msg
    return type(exc).__name__

def run(a,network=None):
    if a.demo==bool(a.urls): raise SystemExit('choose either --demo or public seed URLs')
    if a.reserve is None: a.reserve=a.pages//3
    if not (1<=a.pages<=5000 and 0<=a.reserve<a.pages and a.per_host>0 and a.fanout>0
            and 0<=a.depth<=50 and a.first_depth>=0 and 0.5<=a.delay<=60):
        raise SystemExit('invalid limits')
    page_tools.prepare(a)
    net=network or web.Network(a)
    seeds,fetch=fixture(a) if a.demo else (list(dict.fromkeys(web.public_url(x) for x in a.urls)),net.fetch)
    if not all(seeds) or len(seeds)>a.pages-a.reserve or max(Counter(urlsplit(u).hostname for u in seeds).values())>a.per_host:
        raise SystemExit('check public URLs and first pass budget')
    allowed_origins={origin(s) for s in seeds}
    def allowed(u):
        return bool(u and web.public_url(u)==u and origin(u) in allowed_origins)
    out=Path(a.out)
    out.mkdir(mode=0o700,parents=True,exist_ok=False)
    nodes={}
    events=[]
    hosts=Counter()
    hashes={}
    finals=set()
    excluded=Counter()
    stopped=set()
    cap=min(15000,max(1000,20*a.pages))
    def add(url,parent,depth,score,why):
        old=nodes.get(url)
        if old:
            if old.get('step') or old['depth']<=depth: return
        elif len(nodes)>=cap:
            excluded['candidate_limit']+=1
            return
        nodes[url]=dict(url=url,parent=parent,depth=depth,score=score,why=why,
            found=len(events),state='waiting')
        if old and 'gap' in old: nodes[url]['gap']=old['gap']
    for seed in seeds: add(seed,'',0,1000,'seed')
    def blocked(n):
        u=n['url']
        if u in finals: return 'redirect_target'
        if origin(u) in stopped or origin(u) in net.stopped: return 'paused'
        if n['depth']>a.depth: return 'depth'
        if hosts[urlsplit(u).hostname]>=a.per_host: return 'per_host'
        return ''
    first=None
    def stats():
        counts=Counter(n['state'] for n in events)
        return dict(attempted=len(events),unique=counts['unique'],duplicate=counts['duplicate'],
            empty=counts['empty'],errors=counts['error'],linked=counts['linked'],
            waiting=len(nodes)-len(events),max_depth=max((n['depth'] for n in events
            if n['state'] in ('unique','duplicate','empty')),default=None))
    def save(name,content):
        temp=out/(name+'.tmp')
        temp.write_text(content,encoding='utf8')
        temp.replace(out/name)
    last=0
    def update(phase,force=False):
        nonlocal last
        if not force and time.monotonic()-last<1: return
        last=time.monotonic()
        view=events[:500]
        save('map.html',trail_view.build(view,stats(),first,phase,a.demo,a.pages))
    update('first',True)
    with (out/'pages.jsonl').open('x',encoding='utf8') as pages,(out/'edges.jsonl').open('x',encoding='utf8') as edges:
        for pass_id in (1,2):
            if pass_id==2 and not a.reserve: break
            limit=a.pages-a.reserve if pass_id==1 else a.pages
            q=frontier.Frontier(a)
            q.cap=cap
            def offer(n):
                if not n.get('step') and not blocked(n):
                    return q.push(n['url'],n['depth'],n['parent'],n['score'])
                return False
            for n in sorted(nodes.values(),key=lambda x:-x['score']): offer(n)
            while q and len(events)<limit:
                url,_,_,_=q.pop()
                n=nodes[url]
                if n.get('step') or blocked(n): continue
                hosts[urlsplit(url).hostname]+=1
                n.update(step=len(events)+1,round=pass_id)
                events.append(n)
                try:
                    data=fetch(url,allowed)
                except Exception as exc:
                    reason=failure(exc)
                    if reason in ('access gate','HTTP 401','HTTP 403','HTTP 429','site paused','robots unavailable'):
                        stopped.add(origin(url))
                    data=dict(status='error',reason=reason)
                if data['status']=='error':
                    n.update(state='error',reason=data['reason'])
                elif data['status']!='ok':
                    n['state']='linked'
                else:
                    finals.add(data['final'])
                    text=' '.join(data.get('text','').split())
                    n['chars']=len(text)
                    key=hashlib.sha256(text.encode()).hexdigest()
                    if not text: n['state']='empty'
                    elif key in hashes: n.update(state='duplicate',duplicate_of=hashes[key])
                    else:
                        hashes[key]=url
                        n['state']='unique'
                    n['title']=data.get('title','')[:100]
                hints=data.pop('priority',{})
                links=data.pop('links',{})
                pages.write(dump(dict(data,**n))+'\n')
                pages.flush()
                used=0
                for t,kind in sorted(links.items(),key=lambda pair:-frontier.rank(pair[0],a.focus,hints)):
                    reason=('nofollow' if data.get('nofollow') else 'scope' if not allowed(t)
                            else 'type' if kind not in ('page','data','table') else '')
                    edges.write(dump(dict(parent=url,url=t,kind=kind,excluded=reason))+'\n')
                    if reason:
                        excluded[reason]+=1
                        continue
                    depth=n['depth']+1
                    if t in nodes and (nodes[t].get('step') or nodes[t]['depth']<=depth): continue
                    score=frontier.rank(t,a.focus,hints)
                    why='discovered' if pass_id==2 else ('first_depth' if depth>a.first_depth else
                         'fanout' if used>=a.fanout else 'ranked')
                    add(t,url,depth,score,why)
                    if t in nodes and why in ('ranked','discovered'):
                        used+=int(offer(nodes[t]))
                update('first' if pass_id==1 else 'second')
            if pass_id==1:
                first=stats()
                for n in nodes.values():
                    if n.get('step'): continue
                    n['gap']=blocked(n) or ('first_budget' if n['why'] in ('ranked','seed') else n['why'])
                save('first.json',dump(dict(metrics=first,gaps=[n for n in nodes.values() if not n.get('step')])))
                update('second' if a.reserve else 'first',True)
    gaps=Counter()
    with (out/'gaps.jsonl').open('x',encoding='utf8') as f:
        for n in nodes.values():
            if n.get('step'): continue
            reason=blocked(n) or ('budget' if len(events)>=a.pages else n.get('gap',n['why']))
            gaps[reason]+=1
            f.write(dump(dict(n,remaining=reason))+'\n')
    final=stats()
    second=[n for n in events if n['round']==2]
    report=dict(mode='synthetic' if a.demo else 'public',first=first,final=final,
        second=dict(attempted=len(second),new_unique=final['unique']-first['unique'],
                    from_first_gaps=sum('gap' in n for n in second),
                    new_paths=sum('gap' not in n for n in second)),
        limits={k:getattr(a,k) for k in ('pages','reserve','depth','per_host','fanout','first_depth')},
        gap_reasons=dict(gaps),excluded_edges=dict(excluded),
        errors=dict(Counter(n['reason'] for n in events if n['state']=='error')),
        tracking_limit=cap,map_nodes=min(500,len(events)))
    if a.engine_versions: report['engines']=a.engine_versions
    save('health.json',json.dumps(report,ensure_ascii=False,indent=2))
    save('health.md',trail_view.audit(report))
    update('done',True)
    print(dump(report))
    return 0 if final['unique'] else 1

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    configure(parser)
    raise SystemExit(run(parser.parse_args()))
