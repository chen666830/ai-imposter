# 两组实测 · Field notes

[翻页与查漏 · Pagination](depth.md) · [回到首页](../README.md)

## Synthesia 官网合作调研 · 2026-12-17

目的很简单。剩 4 个名额，先看哪些页面才有机会找到合作公告？

## 两组实测分别回答什么问题？

- **实际点开了什么？** [两次独立联网记录](partner-comparison.json)各用了 6 次访问。扣掉首页和网站地图，默认排序访问了德语博客和分类网址，其中一个返回 404。优先查 `partner` 的那次，4 页都与合作有关。
- **同一条公告排名变了多少？** 用下面这次采集保存的 897 条链接做离线复算，只切换关键词加分，语音 API 公告从第 291 位升到第 2 位。离线排名和实际访问次数分别计算。

## 带关键词的那次采集

1. 入口是 [Synthesia 首页](https://www.synthesia.io/)，关键词从一开始就设为 `partner`。第一轮处理了首页和[站点地图](https://www.synthesia.io/sitemap.xml)，留下 897 条待查链接。
2. 其中 7 条网址含有 `partner`。第二轮实际打开的前 4 条都来自站点地图，得到 4 份不同的非空文本。点击[首页表格](../README.md)里的链接可查原文。
3. 新页面也带来新链接。用完 6 个名额时，仍有 898 条待查。这里的 897 是**第一轮结束**时的数目。robots 查询和重定向不计入名额。

本次运行参数如下。站点会变化，如需重跑，请先确认当前站点规则和访问权限，选择新的输出目录。

~~~sh
python scripts/explore.py https://www.synthesia.io/ --pages 6 --reserve 4 --fanout 1 --focus partner --out run-synthesia
~~~

## 怎么算出第 290 位

[快照](snapshot.json)保留首轮候选的顺序、路径、深度、链接提示分和第二轮实际访问的 4 条路径。作者路径及首页查询参数做过替换，替换前后两组评分均核对一致。网页正文没有放进包里。

[复算脚本](../scripts/replay.py)调用同一套排序代码。在相同输入上只切换关键词加分。命中网址路径或查询字符串时加 60 分，其他规则照常生效。同分先取路径浅的，再按录入顺序。首轮录入顺序已受原运行设置影响，关闭加分的结果只适合比较这个时间点的排序。

[核对四条记录](comparison.json) · [返回演示](../demo/map.html)

这份排名快照只取自带关键词的那次采集。排名不代表节省的访问次数、耗时或全站覆盖率，也不能推断其他站点的表现。

## Reproduction

The [two recorded crawls](partner-comparison.json) each attempted six URLs. The ranking snapshot below comes from the run with the focus word enabled from the outset. It processed the homepage, sitemap and four result pages. We froze the 897 candidates remaining after the first two visits. The snapshot stores paths, depths, link hints and the four observed result paths. Author slugs and the homepage query were masked without changing scores.

To compare ranks, the replay toggles the 60-point URL substring bonus on this fixed set, preserving discovery order for ties at the same depth. That original order may already reflect the focus setting. The rank without the bonus is an offline calculation. The separate control crawl records actual visits. The figures measure neither speed nor full-site coverage.

Run from the repository root with Python 3.10+.

~~~sh
python scripts/replay.py
python -m unittest discover -s tests -v
~~~
