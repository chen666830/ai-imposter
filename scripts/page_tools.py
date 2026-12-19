"""Optional stages. Parsing always uses the already accepted page, never a second GET."""
import hashlib
import json
from email.message import Message
from io import BytesIO
from urllib.error import HTTPError

def register(parser):
    parser.add_argument('--extract', choices=['native','scrapling','crawl4ai','both'], default='native',
                        help='additional HTML extraction, preserving original text and link policy')
    parser.add_argument('--select-css', help='repeatable page elements to save as text with Scrapling')
    parser.add_argument('--transport', choices=['native','curl'], default='native',
                        help='HTTP client for public pages only (robots always uses native)')

def enabled(args):
    return getattr(args, 'extract', 'native') != 'native'

def prepare(args):
    mode = getattr(args,'extract','native')
    selector = getattr(args,'select_css', None)
    uses_scrapling = mode in ('scrapling','both')
    if selector is not None and (not uses_scrapling or not selector.strip() or len(selector)>512):
        raise SystemExit('Use a CSS selector of 1-512 characters with --extract scrapling or both')
    curl = getattr(args,'transport','native')=='curl'
    if curl and (getattr(args,'snapshots',None) or getattr(args,'demo',False)):
        raise SystemExit('--transport curl requires live URLs')
    versions = {}
    try:
        from importlib.metadata import version
        if curl:
            from curl_cffi import requests
            versions['curl_cffi']=version('curl_cffi')
        if uses_scrapling:
            from scrapling.parser import Selector
            versions['scrapling']=version('scrapling')
            if selector:
                try: Selector('<html><body><p>test</p></body></html>').css(selector)
                except Exception as exc: raise SystemExit('Invalid --select-css') from exc
        if mode in ('crawl4ai','both'):
            from crawl4ai import LXMLWebScrapingStrategy
            from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator
            versions['crawl4ai']=version('crawl4ai')
    except ImportError as exc:
        raise SystemExit('Missing optional dependency: '+str(exc)+'. Install requirements-engines.txt') from exc
    args.engine_tag = (hashlib.sha256(json.dumps([versions,selector],sort_keys=True).encode()).hexdigest()[:16]+'-') if versions else ''
    args.engine_versions = versions

def enrich(result, args, url, html, source='html'):
    if not enabled(args):
        return result
    mode = args.extract
    extra = {'source':source}
    if mode in ('scrapling','both'):
        from scrapling.parser import Selector
        try:
            doc = Selector(html, url=url)
            css = args.select_css or 'article,main,section'
            matches = doc.css(css)
            if not args.select_css and not matches:
                matches = doc.css('body') or [doc]
            texts, remaining = [], 150000
            truncated = len(matches)>300
            for el in matches[:300]:
                text = str(el.get_all_text(separator=' ', strip=True)) if hasattr(el,'get_all_text') else str(el)
                text = ' '.join(text.split())
                if not text: continue
                if not remaining:
                    truncated = True
                    break
                item=text[:min(remaining,10000)]
                truncated |= len(item)<len(text)
                texts.append(item)
                remaining-=len(item)
            extra['scrapling']={'items':texts,'matched':len(matches),'truncated':truncated}
        except Exception as exc:
            extra['scrapling']={'error':type(exc).__name__}
    if mode in ('crawl4ai','both'):
        from crawl4ai import LXMLWebScrapingStrategy
        from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator
        try:
            doc=LXMLWebScrapingStrategy().scrap(url,html,word_count_threshold=1,
                excluded_tags=['script','style','form','nav','footer'],remove_forms=True)
            if not doc.success: raise ValueError('scrape failed')
            md=DefaultMarkdownGenerator().generate_markdown(doc.cleaned_html,base_url=url,citations=False).raw_markdown.strip()
            extra['crawl4ai']={'markdown':md[:300000],'truncated':len(md)>300000,'empty':not bool(md)}
        except Exception as exc:
            extra['crawl4ai']={'error':type(exc).__name__}
    result['extraction']=extra
    return result

class _Response(BytesIO):
    def __init__(self, data, headers, status):
        super().__init__(data)
        self.headers=headers
        self.status=status

def curl_open(url, timeout, headers, limit):
    """One bounded request. Redirect decisions stay with Network.fetch."""
    from curl_cffi import requests
    from curl_cffi.curl import CURL_WRITEFUNC_ERROR
    buf=bytearray()
    exceeded=False
    def write(chunk):
        nonlocal exceeded
        if len(buf)+len(chunk)>limit:
            exceeded=True
            return CURL_WRITEFUNC_ERROR
        buf.extend(chunk)
        return len(chunk)
    try:
        response=requests.get(url, headers=headers, timeout=timeout, allow_redirects=False,
                              accept_encoding='identity', content_callback=write, verify=True)
    except Exception as exc:
        if exceeded: raise ValueError('file too large') from exc
        raise ValueError('curl transport error: '+type(exc).__name__) from exc
    if exceeded: raise ValueError('file too large')
    message=Message()
    for k,v in response.headers.multi_items():
        message[k]=v
    if response.status_code!=200:
        raise HTTPError(url,response.status_code,'HTTP '+str(response.status_code),message,BytesIO())
    return _Response(buf,message,response.status_code)
