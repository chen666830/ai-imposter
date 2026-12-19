import argparse
import importlib.util
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
from urllib.error import HTTPError

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import page_tools as pt
import public_web as web

def opts(*flags):
    parser=argparse.ArgumentParser()
    pt.register(parser)
    args=parser.parse_args(flags)
    pt.prepare(args)
    return args

class AdapterTests(unittest.TestCase):
    def test_default_no_dependency(self):
        a=opts()
        self.assertEqual(a.engine_tag,'')
        self.assertEqual(pt.enrich({},a,'https://example.org/', '<h1>Hello</h1>'),{})
    def test_invalid_selector_configuration(self):
        with self.assertRaises(SystemExit): opts('--select-css','p')
    def test_no_private_transport(self):
        with patch.object(pt,'curl_open') as curl,patch.object(web,'getproxies',return_value={}):
            with self.assertRaises(ValueError): web.public_open('https://127.0.0.1/',curl_limit=100)
            curl.assert_not_called()
    def test_disallowed_before_curl(self):
        net=web.Network(SimpleNamespace(transport='curl',delay=0,smart=False,max_mb=1))
        net.robots['https://example.org']=(lambda _:False,0)
        with patch.object(pt,'curl_open') as curl:
            with self.assertRaisesRegex(ValueError,'robots'):net.fetch('https://example.org/x',lambda _:True)
            curl.assert_not_called()

    @unittest.skipUnless(importlib.util.find_spec('curl_cffi'),'optional HTTP client')
    def test_curl_bounds_redirect_and_limit(self):
        from curl_cffi import requests
        from curl_cffi.curl import CURL_WRITEFUNC_ERROR
        def fake(url,**kw):
            self.assertFalse(kw['allow_redirects'])
            self.assertTrue(kw['verify'])
            self.assertEqual(kw['content_callback'](b'abcd'),CURL_WRITEFUNC_ERROR)
        with patch.object(requests,'get',fake):
            with self.assertRaisesRegex(ValueError,'too large'): pt.curl_open('https://example.org',2,{},3)
        net=web.Network(SimpleNamespace(transport='curl',delay=0,smart=True,max_mb=1))
        origin='https://example.org'
        net.robots[origin]=(lambda _:True,0)
        with patch.object(web,'public_open',side_effect=HTTPError(origin,429,'test',{},None)) as op:
            with self.assertRaises(HTTPError):net.fetch(origin+'/',lambda _:True)
            self.assertIn(origin,net.stopped)
            self.assertIn('curl_limit',op.call_args.kwargs)
    @unittest.skipUnless(all(importlib.util.find_spec(n) for n in ['scrapling','crawl4ai']),'optional extractors')
    def test_same_html_and_no_extra_requests(self):
        a=opts('--extract','both','--select-css','.card')
        self.assertNotEqual(a.engine_tag,opts('--extract','both','--select-css','p').engine_tag)
        url='https://example.org/'
        html='<html><head><meta name="robots" content="nofollow"></head><body><h1>中文标题</h1><p class="card">测试一</p><p class="card">测试二</p><a href="/news">新闻</a></body></html>'
        base=web.extract(url,html)
        original=dict(base)
        with patch('socket.socket.connect',side_effect=AssertionError('unexpected request')):
            got=pt.enrich(base,a,url,html)
        x=got.pop('extraction')
        self.assertEqual(got,original)
        self.assertTrue(got['nofollow'])
        self.assertEqual(x['scrapling']['items'],['测试一','测试二'])
        self.assertIn('中文标题',x['crawl4ai']['markdown'])
