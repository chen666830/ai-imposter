import argparse
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from email.message import Message
from unittest.mock import patch
from urllib.error import HTTPError

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import explore as x
import public_web as w

ROOT='https://public.example/'
class Reply(io.BytesIO):
    def __init__(self,body,mime='text/html'):
        super().__init__(body.encode())
        self.status=200
        self.headers=Message()
        self.headers['Content-Type']=mime

class Explore(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.out=Path(t.name)/'report'
        self.calls=[]
    def read(self,name):
        return (self.out/name).read_text(encoding='utf8')
    def records(self):
        return [json.loads(s) for s in self.read('pages.jsonl').splitlines()]
    def walk(self,graph,*opts):
        parser=argparse.ArgumentParser()
        x.configure(parser)
        def response(u,*a,**k):
            self.calls.append(u)
            if graph is None: raise AssertionError('demo requested network')
            path=u[len(ROOT)-1:]
            if path=='/robots.txt': return Reply(graph.get(path,'User-agent: *\nAllow: /'),'text/plain')
            raw=graph[path]
            if type(raw)==int: raise HTTPError(u,raw,'',{},None)
            return Reply(raw)
        with patch.object(w,'public_open',side_effect=response),patch.object(w.Network,'wait'),redirect_stdout(io.StringIO()):
            x.run(parser.parse_args(['--demo' if graph is None else ROOT,'--out',str(self.out),*opts]))
        return json.loads(self.read('health.json'))
    def test_fixture(self):
        r=self.walk(None)
        self.assertEqual(self.calls,[])
        self.assertEqual(r['first']['waiting'],7)
        self.assertEqual(r['second'],dict(attempted=15,new_unique=13,from_first_gaps=7,new_paths=8))
        self.assertEqual(r['final']['duplicate'],1)
        self.assertEqual(r['final']['max_depth'],7)
        self.assertEqual(r['errors'],{'HTTP 404':1})
        self.assertNotIn('http-equiv="refresh"',self.read('map.html'))
        self.assertEqual(self.read('map.html').count('<g data-i='),23)
    def test_two_pass_budget(self):
        r=self.walk(None,'--pages','6','--reserve','2')
        self.assertEqual(r['first']['attempted'],4)
        self.assertEqual(r['final']['attempted'],6)
        self.assertTrue(r['gap_reasons']['budget'])
    def test_disable(self):
        r=self.walk(None,'--reserve','0')
        self.assertEqual(r['first'],r['final'])
        self.assertEqual(r['second']['attempted'],0)
    def test_depth(self):
        r=self.walk(None,'--depth','1')
        self.assertEqual(r['final']['max_depth'],1)
        self.assertGreater(r['gap_reasons']['depth'],0)
    def test_host_limit(self):
        r=self.walk(None,'--per-host','3')
        self.assertEqual(r['final']['attempted'],3)
        self.assertTrue(r['gap_reasons']['per_host'])
    def test_scope_and_access(self):
        r=self.walk({'/':'<a href="/deny">1</a><a href="https://remote.example/">2</a><a href="/a">3</a><a href="/x?token=secret">4</a><a href="http://127.0.0.1/">5</a>',
        '/a':'<meta name="robots" content="nofollow"><a href="/blocked">no</a>',
        '/robots.txt':'User-agent: *\nDisallow: /deny'},'--first-depth','0')
        self.assertEqual(len(self.calls),3)
        self.assertEqual(r['errors'],{'robots disallow':1})
        self.assertNotIn('secret',self.read('edges.jsonl'))
        self.assertEqual(r['excluded_edges'],dict(scope=1,nofollow=1))
    def test_pause(self):
        r=self.walk({'/':'<a href="/news">X</a><a href="/b">B</a>','/news':429},'--fanout','1')
        self.assertEqual(r['gap_reasons'],{'paused':1})
        self.assertEqual(r['errors'],{'HTTP 429':1})
        self.assertNotIn(ROOT+'b',self.calls)
    def test_cycles_and_duplicates(self):
        r=self.walk({'/':'<a href="/a">X</a><a href="/b">Y</a>','/a':'x<a href="/">back</a>','/b':'x<a href="/">back</a>'},'--fanout','1')
        self.assertEqual(r['final']['duplicate'],1)
        self.assertEqual(len(set(self.calls)),len(self.calls))
        self.assertEqual(self.records()[-1]['duplicate_of'],ROOT+'a')
    def test_html(self):
        self.walk({'/':'<title>&lt;/script&gt;&lt;script&gt;alert(1)&lt;/script&gt;</title>ok'})
        self.assertNotIn('<script>alert(1)',self.read('map.html'))
    def test_live(self):
        html=x.trail_view.build([],dict(attempted=0,unique=0,duplicate=0,errors=0,waiting=1),None,'first',False,40)
        self.assertIn('http-equiv="refresh"',html)
    def test_expansion_and_priority(self):
        r=self.walk({'/':'<a href="/x">x</a><a href="/target">y</a>','/target':'first','/x':'second<a href="/end">end</a>','/end':'deep'},'--fanout','1','--focus','target')
        self.assertEqual([i['url'] for i in self.records()],[ROOT,ROOT+'target',ROOT+'x',ROOT+'end'])
        self.assertEqual(r['second']['new_paths'],1)
