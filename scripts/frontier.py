"""Fair across hosts, best first within each host."""
import heapq
import re
from collections import deque, Counter
from urllib.parse import urlsplit, unquote

def rank(url,focus,hints):
    path=unquote(urlsplit(url).path+'?'+urlsplit(url).query).casefold()
    score=hints.get(url,0)
    if re.search(r'[?&](page|cursor|offset|start|after)=|/page/|sitemap|archive|/feed|\.rss',path):
        score+=50
    if re.search(r'team|about|leadership|news|article|blog|author|docs|video|prompt|团队|新闻|关于',path):
        score+=30
    if focus and focus.casefold() in path: score+=60
    if re.search(r'login|signup|privacy|terms|logout|calendar|cart',path): score-=100
    return score

class Frontier:
    def __init__(self,args):
        self.args=args
        self.pending=set()
        self.turn=deque()
        self.heaps={}
        self.serial=0
        self.cuts=Counter()
        self.samples={}
        self.cap=min(10000,max(200,args.pages*8))

    def cut(self,flag,url,parent):
        self.cuts[flag]+=1
        self.samples.setdefault(flag,dict(url=url,parent=parent))

    def push(self,url,level,parent,score):
        if url in self.pending: return False
        if len(self.pending)>=self.cap:
            self.cut('queue_capacity',url,parent)
            return False
        host=urlsplit(url).hostname
        if host not in self.heaps:
            self.heaps[host]=[]
            self.turn.append(host)
        self.serial+=1
        heapq.heappush(self.heaps[host],(-score,level,self.serial,url,parent))
        self.pending.add(url)
        return True

    def __bool__(self):
        return bool(self.turn)

    def pop(self):
        host=self.turn.popleft()
        heap=self.heaps[host]
        _,level,_,url,parent=heapq.heappop(heap)
        self.pending.remove(url)
        if heap: self.turn.append(host)
        else: del self.heaps[host]
        return url,level,parent,None
