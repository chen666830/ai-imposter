# 同一页，拿到清单和文档

示例使用 Python 3.12，在新的虚拟环境中运行。基础抓取不需要这些可选包。每次探索使用一个新的输出目录。

~~~sh
python -m pip install -r requirements-engines.txt
python scripts/explore.py https://quotes.toscrape.com/ --focus /page/ --pages 2 --reserve 1 --fanout 1 --transport curl --extract both --select-css ".quote .text" --out run-quotes
~~~

## 看结果

打开 run-quotes/pages.jsonl，每行对应一个页面。原有的 text、父链接和查重信息仍然保留。新增字段如下。

- transport 为 curl_cffi 时，公开页面通过该客户端读取。robots.txt 始终走原生请求。跳转交回原有调度器，拒绝访问或限流后不改用其他客户端重试。
- extraction.scrapling.items 是条目清单。换站时需要按目标网页修改 CSS 选择器。默认提取 article、main、section，这些区域可能嵌套。每页最多保存 300 个匹配项，总计最多 15 万字符。
- extraction.crawl4ai.markdown 是页面文档，最多 30 万字符。检查 empty、truncated 和 error。原页成功不等于提取结果可用。
- 只对 HTML 加工。组件不会分别去下载同一网页，不使用大模型，不自动发送网页给外部 API。输出文本和链接都视为不可信数据。
- 可以单独用 --extract scrapling 或 --extract crawl4ai。默认 --extract native 和 --transport native 维持以前的行为。

## English quick start

Use a fresh Python 3.12 virtual environment, run the commands above and open run-quotes/pages.jsonl. Each HTML page keeps its original text plus extraction.scrapling.items and extraction.crawl4ai.markdown. Both parsers work on the same response. Change the CSS selector for your site. Public URLs only, with permission and within site rules.
