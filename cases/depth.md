# Where did page 10 go? · 第 10 页去哪了？

Two live runs on the [Quotes to Scrape practice site](https://toscrape.com/), 2026-12-16. Both used the same entry point and scheduling settings. We changed only the depth limit and the output directory. The home page is depth 0.

| Run · 实测 | URL attempts · 处理网址 | Errors · 错误 | Page 10 · 第 10 页 | Pending · 仍未访问 |
|---|---:|---:|---|---:|
| [Depth 8](depth-8.json) | 12 | 0 | skipped at depth 9 | 184 |
| [Depth 9](depth-9.json) | 12 | 0 | visited at step 11 | 197 |

In the first run, page 9 linked to page 10. The gap record gave the reason `depth`. Raising the cap traded the tag page `/tag/deep-thoughts/page/1/` for `/page/10/`. With different links discovered, the pending set grew. Neither run establishes completeness. These files include the visit order, selected target record and aggregate counts. Site text is omitted.

第一次运行中，第 9 页链接到了第 10 页。后者超过了深度上限。将上限改成 9，第二次在第 11 步访问到第 10 页，同时少抓了一个标签页。两次发现的链接也不同，第二次留下的候选更多。仅凭成功率无法判断目标页是否已抓到。两个 JSON 文件只保留访问顺序、目标记录和汇总数据。

## Reproduce from the project root · 在项目根目录复现

These commands make live requests. Respect the site's current access rules and choose fresh output directories. Results may change with the site.

~~~sh
python scripts/explore.py https://quotes.toscrape.com/ --pages 12 --reserve 6 --first-depth 1 --focus /page/ --fanout 2 --depth 8 --out run-8
python scripts/explore.py https://quotes.toscrape.com/ --pages 12 --reserve 6 --first-depth 1 --focus /page/ --fanout 2 --depth 9 --out run-9
~~~

Look for `/page/10/` in run-8/gaps.jsonl and run-9/pages.jsonl. These are separate runs at the same URL limit. The second pass within each run always respects its own limit. The depth setting was changed manually between runs.

现场运行受站点变化影响。对照 run-8/gaps.jsonl 和 run-9/pages.jsonl 中的目标链接。调整深度是两次独立运行之间的人工决定，自动补采始终遵守当次深度上限。


[8 步回放](../demo/depth-8.html) · [9 步回放](../demo/depth-9.html)
