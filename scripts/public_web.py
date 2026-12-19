"""Public page parser and bounded HTTP transport."""
import csv
import page_tools
import hashlib
import ipaddress
import json
import re
import socket
import time
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote, urljoin, urlsplit, urlunsplit, parse_qsl
from urllib.request import Request, HTTPRedirectHandler, build_opener, getproxies, proxy_bypass
from xml.etree import ElementTree

AGENT = 'PublicWebCollector'
EXT = {k: group for group, words in {
    'image':'jpg jpeg png svg webp gif bmp tif tiff avif heic ico',
    'audio':'wav ogg mp3 opus flac m4a aac',
    'video':'mp4 mov webm mkv avi m4v m3u8',
    'document':'pdf doc docx ppt pptx odt odp epub rtf',
    'table':'csv tsv xls xlsx ods parquet',
    'archive':'zip gz tar rar 7z bz2 xz',
    'data':'json xml jsonl geojson rss atom txt yaml yml',
    'other':'css js mjs exe wasm woff woff2 ttf bin'
}.items() for k in words.split()}
GATE = re.compile(r'^(?:just a moment|access denied|captcha|attention required|verify you are human|sign in|log in|登录|访问受限|安全验证)(?:\b|[.!…| -])',re.I)

def normalize(value, base=''):
    """Preserve signed query parameters and remove fragments."""
    try:
        value = value.strip()
        if not value or value.startswith('#') or len(value)>8192 or '\\' in value or any(ord(c)<32 for c in value):
            return ''
        u=urlsplit(urljoin(base,value))
        if u.scheme not in ('http','https') or u.username is not None or u.port not in (None,443 if u.scheme=='https' else 80):
            return ''
        host=(u.hostname or '').rstrip('.').encode('idna').decode().lower()
        if not re.fullmatch(r'[a-z0-9.-]+',host) or '.' not in host or host.endswith(('.local','.internal','.localhost','.lan','.home')):
            return ''
        try:
            addr=ipaddress.ip_address(socket.inet_ntoa(socket.inet_aton(host)))
            if not addr.is_global or addr.is_multicast: return ''
            host=str(addr)
        except OSError:
            if re.fullmatch(r'[0-9.]+',host): return ''
        return urlunsplit((u.scheme,host,quote(u.path or '/',safe="/%:@!$&'()*+,;=-._~"),quote(u.query,safe="/?%:@!$&'()*+,;=-._~"),''))
    except (ValueError,UnicodeError,AttributeError):
        return ''

def public_url(value,base=''):
    """Exclude common credential-bearing links from the public catalog."""
    url=normalize(value,base)
    for key,_ in parse_qsl(urlsplit(url).query,keep_blank_values=True):
        if re.fullmatch(r'(?:access[_-]?token|token|refresh[_-]?token|api[_-]?key|key|password|passwd|secret|sig|signature|session(?:id)?|auth|authorization|x-amz-(?:signature|credential|security-token)|x-goog-signature)',key,re.I):
            return ''
    return url

def kind(url):
    return EXT.get(Path(urlsplit(url).path).suffix.lower()[1:],'page')

def clean(s):
    return ' '.join(s.split())

class Page(HTMLParser):
    def __init__(self,url):
        super().__init__()
        self.base=url
        self.links={}
        self.body=[]
        self.title=[]
        self.hidden=0
        self.head=False
        self.lang=''
        self.tables=[]
        self.table=self.row=self.cell=None
        self.nofollow=False
        self.hints={}
        self.smart=False
        self.nav=0
        self.anchor=None

    def add(self,url,hint='page'):
        url=public_url(url or '',self.base)
        if url and len(self.links)<3000:
            self.links[url]=kind(url) if hint=='page' else hint

    def handle_starttag(self,t,attrs):
        a={k:v or '' for k,v in attrs}
        if t in ('script','style','template','noscript','svg'): self.hidden+=1
        if self.hidden: return
        if t in ("header","nav","footer"): self.nav+=1
        if t=="a": self.anchor=None
        if self.smart and t in ('a','link'):
            rel=a.get('rel','').lower().split()
            target=public_url(a.get('href',''),self.base)
            if target and 'nofollow' not in rel and len(self.hints)<3000:
                if 'next' in rel or 'sitemap' in rel or ('alternate' in rel and re.search('rss|atom',a.get('type',''),re.I)):
                    self.add(target)
                    self.hints[target]=90
                elif t=='a' and target not in self.hints:
                    self.hints[target]=-25 if self.nav else 0
                if t=="a": self.anchor=target
        if t=='html': self.lang=a.get('lang','')
        if t=='base': self.base=normalize(a.get('href',''),self.base) or self.base
        if t=='title': self.head=True
        if t in ('a','area') and 'nofollow' not in a.get('rel','').lower().split(): self.add(a.get('href'))
        if t in ('img','audio','video','source','track','iframe','embed','object'):
            src=a.get('src') or a.get('data-src') or a.get('data')
            hint={'img':'image','video':'video','audio':'audio','iframe':'page'}.get(t,'other')
            self.add(src,hint if kind(normalize(src or '',self.base))=='page' else 'page')
            self.add(a.get('poster'),'image')
            for s in a.get('srcset','').split(','):
                if s.strip(): self.add(s.split()[0],'image')
        if t=='meta':
            key=(a.get('property') or a.get('name','')).lower()
            if key in ('og:image','og:video','og:audio'): self.add(a.get('content'),key.split(':')[1])
            if key=='robots' and re.search(r'\b(nofollow|none)\b',a.get('content',''),re.I): self.nofollow=True
        if t=='table':
            self.table=[]
            self.tables.append(self.table)
        if t=='tr' and self.table is not None:
            self.row=[]
            self.table.append(self.row)
        if t in ('th','td') and self.row is not None: self.cell=[]

    def handle_endtag(self,t):
        if t in ("header","nav","footer"): self.nav=max(0,self.nav-1)
        if t=="a": self.anchor=None
        if t in ('script','style','template','noscript','svg'): self.hidden=max(0,self.hidden-1)
        if t=='title': self.head=False
        if t in ('th','td') and self.cell is not None and self.row is not None:
            self.row.append(clean(' '.join(self.cell)))
            self.cell=None
        if t=='tr': self.row=None
        if t=='table': self.table=self.row=self.cell=None

    def handle_data(self,s):
        if self.anchor and not self.hidden and re.fullmatch(r"下一页|下页|更多|next(?: page)?|older posts|›|»",s.strip(),re.I):
            self.hints[self.anchor]=90
        if self.hidden: return
        if self.cell is not None: self.cell.append(s)
        (self.title if self.head else self.body).append(s)

def decode(data,encoding):
    m=re.search(br'charset\s*=\s*["\x27]?([\w.-]+)',data[:4096],re.I)
    for enc in (encoding,m[1].decode() if m else None,'utf-8-sig','gb18030'):
        if not enc: continue
        try: return data.decode(enc)
        except (UnicodeError,LookupError): pass
    return data.decode('utf-8','replace')

def extract(url,text,mime='text/html',title='',links=(),lang='',smart=False):
    page=Page(url)
    page.smart=smart
    if mime in ('text/html','application/xhtml+xml'):
        page.feed(text)
        page.close()
        text=clean(' '.join(page.body))
        title=clean(' '.join(page.title)) or title
    elif 'xml' in mime or mime in ('application/rss','application/atom'):
        if re.search(r'<!DOCTYPE|<!ENTITY',text,re.I): raise ValueError('XML declarations not supported')
        root=ElementTree.fromstring(text)
        for el in root.iter():
            if el.tag.split('}')[-1] in ('loc','link','enclosure'):
                page.add(el.get('href') or el.get('url') or el.text)
    elif 'json' in mime and not ('jsonl' in mime or 'ndjson' in mime):
        obj=json.loads(text)
        if isinstance(obj,dict):
            for k in ('next','next_url','nextPage','next_page_url'):
                if isinstance(obj.get(k),str): page.add(obj[k])
    elif mime in ('text/csv','text/tab-separated-values'):
        import io
        page.tables.append(list(csv.reader(io.StringIO(text),delimiter='\t' if 'tab-' in mime else ',')))
    for item in links or []:
        if isinstance(item,str): page.add(item)
    if GATE.search(title.strip()): raise ValueError('access gate')
    if not text.strip() and not page.links and not page.tables: raise ValueError('empty page or javascript required')
    return dict(**({'priority':page.hints} if smart else {}),title=title,lang=page.lang or lang,text=text,links=page.links,tables=page.tables,nofollow=page.nofollow,
                sha256=hashlib.sha256((text or json.dumps(page.links)).encode()).hexdigest())

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args): return None

OPENER=build_opener(NoRedirect)

def public_open(url,timeout=15,headers=None,*,curl_limit=None):
    url=normalize(url)
    if not url: raise ValueError('invalid or non-public URL')
    u=urlsplit(url)
    # A managed proxy enforces outbound scope and may handle DNS itself.
    if not getproxies().get(u.scheme) or proxy_bypass(u.hostname):
        for info in socket.getaddrinfo(u.hostname,u.port or 443,type=socket.SOCK_STREAM):
            ip=ipaddress.ip_address(info[4][0])
            if not ip.is_global or ip.is_multicast: raise ValueError('non-public host')
    if curl_limit is not None:
        return page_tools.curl_open(url,timeout,{'User-Agent':AGENT+'/1.0','Accept-Encoding':'identity',**(headers or {})},curl_limit)
    return OPENER.open(Request(url,headers={'User-Agent':AGENT+'/1.0','Accept-Encoding':'identity',**(headers or {})}),timeout=timeout)

def policy(text):
    groups=[]
    names=[]
    rules=[]
    for line in text.splitlines():
        k,_,v=line.split('#',1)[0].partition(':')
        k,v=k.strip().lower(),v.strip()
        if k=='user-agent':
            if rules:
                groups.append((names,rules))
                names,rules=[],[]
            names.append(v.lower())
        elif names and k in ('disallow','allow','crawl-delay'): rules.append((k,v))
    groups.append((names,rules))
    specific=[rs for ns,rs in groups if AGENT.lower() in ns]
    selected=specific or [rs for ns,rs in groups if '*' in ns]
    delay=0
    patterns=[]
    for rs in selected:
        for k,v in rs:
            if k=='crawl-delay':
                if re.fullmatch(r'\d+(?:\.\d+)?',v): delay=max(delay,float(v))
            elif v:
                pat=re.escape(v.removesuffix('$')).replace(r'\*','.*')+('$' if v.endswith('$') else '')
                patterns.append((len(v.replace('*','').rstrip('$')),k=='allow',pat))
    def allows(path):
        return max(((n,ok) for n,ok,p in patterns if re.match(p,path)),default=(0,True))[1]
    return allows,delay

class Network:
    def __init__(self,args):
        self.args=args
        self.robots={}
        self.cooldown={}
        self.stopped=set()
        self.maps={}

    def wait(self,origin,delay):
        delay=max(0.5,self.args.delay,delay)
        if delay>60: raise ValueError('crawl delay exceeds session limit')
        time.sleep(max(0,self.cooldown.get(origin,0)+delay-time.monotonic()))
        self.cooldown[origin]=time.monotonic()

    def fetch(self,url,allowed):
        for _ in range(6):
            u=urlsplit(url)
            origin=u.scheme+'://'+u.netloc
            if not allowed(url): raise ValueError('redirect outside scope')
            if origin in self.stopped: raise ValueError('site paused')
            if origin not in self.robots:
                self.stopped.add(origin)
                self.wait(origin,0)
                try:
                    with public_open(origin+'/robots.txt') as r:
                        raw=r.read(512001)
                        if len(raw)>512000 or b'<html' in raw.lower(): raise ValueError('unreadable robots.txt')
                        rules=raw.decode('utf-8-sig','replace')
                except HTTPError as exc:
                    if exc.code not in (404,410): raise ValueError('robots.txt HTTP '+str(exc.code)) from exc
                    rules=''
                self.robots[origin]=policy(rules)
                if getattr(self.args,'smart',False):
                    self.maps[origin]=re.findall(r'(?im)^sitemap:[ \t]*(\S+)',rules)[:10]
                self.stopped.remove(origin)
            allows,delay=self.robots[origin]
            if not allows(u.path+('?' + u.query if u.query else '')): raise ValueError('robots disallow')
            self.wait(origin,delay)
            try:
                use_curl=getattr(self.args,'transport','native')=='curl'
                if use_curl:
                    response=public_open(url,curl_limit=self.args.max_mb*1024**2)
                else:
                    response=public_open(url)
            except HTTPError as exc:
                if exc.code in (401,403,429): self.stopped.add(origin)
                if exc.code in (301,302,303,307,308):
                    url=public_url(exc.headers.get('Location',''),url)
                    if url: continue
                raise
            with response as r:
                mime=r.headers.get_content_type()
                istext=mime.startswith('text/') or 'json' in mime or 'xml' in mime
                if not istext:
                    return dict(final=url,status='linked',mime=mime)
                size=self.args.max_mb*1024**2
                raw=r.read(size+1)
                if len(raw)>size: raise ValueError('file too large')
                if not raw: raise ValueError('empty response')
                if r.status!=200 or (r.headers.get('Content-Length') and len(raw)!=int(r.headers['Content-Length'])): raise ValueError('incomplete response')
                data=dict(final=url,mime=mime,bytes=len(raw),status='ok',
                          etag=r.headers.get('ETag'),modified=r.headers.get('Last-Modified'))
                if use_curl: data['transport']='curl_cffi'
                if istext:
                    try:
                        body=decode(raw,r.headers.get_content_charset())
                        data.update(extract(url,body,mime,smart=getattr(self.args,'smart',False)))
                        if mime in ('text/html','application/xhtml+xml'):
                            page_tools.enrich(data,self.args,url,body)
                    except ValueError as e:
                        if str(e)=='access gate': self.stopped.add(origin)
                        raise
                if mime in ('text/html','application/xhtml+xml') and kind(url) not in ('page','data'):
                    raise ValueError('expected file, received HTML')
                if istext and getattr(self.args,'smart',False):
                    for item in self.maps.get(origin,[]):
                        target=public_url(item)
                        if target and allowed(target):
                            data['links'][target]=kind(target)
                            data['priority'][target]=70
                return data
        raise ValueError('too many redirects')
