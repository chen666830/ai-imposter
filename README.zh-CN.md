![深度爬取 · Deep Crawl · by lesbella chen](assets/cover.jpg)

[English](README.md) · [实测数据](cases/README.md) · [使用说明](usage.zh-CN.md) · [MIT 许可证](LICENSE)

# 深度爬取 · Deep Crawl

**抓了 12 页，零报错。为什么偏偏漏了第 10 页？**

给这个 Python 爬虫一个网址和关键词，它会优先查相关链接。哪条链接跳过了、为什么没抓、从哪一页能找到它，都能在抓取记录里回看。

[下载源码 ZIP](https://github.com/chen666830/ai-imposter/archive/refs/heads/main.zip) · [离线试跑](#demo) · [看竞品调研案例](#research)

![两次实测，深度上限从 8 步调到 9 步后找回第 10 页。](assets/page-ten.gif)

<details>
<summary>手机上点这里看结果 · 同样抓 12 页，改一个设置就找到了第 10 页</summary>

从首页出发，点 9 次「下一页」才能到第 10 页。第一次最多走 8 步，爬虫在第 9 页发现了链接，却没继续。把上限改成 9 步，第二次抓到 10 个列表页和 2 个标签页。

[对照两次抓取记录](cases/depth.md)

</details>

在 Quotes to Scrape 练习站，我们想抓前 10 页。爬虫返回了 12 页，没有一次报错。可一看结果，里面只有前 9 页，另外 3 页是标签页。

**第 10 页的链接早就找到了。** 它就在第 9 页底下。从首页点过去要走 9 步，而我们只允许走 8 步。爬虫把这个原因记了下来。

手动把上限从 8 步调到 9 步，重跑一次。还是只抓 12 页，这次少抓了一个标签页，拿到了第 10 页。

| 同一网站，两次实测 | 抓到的内容 | 第 10 页 |
|---|---|---|
| [最多走 8 步](cases/depth-8.json) | 9 个列表页、3 个标签页 | 超出深度上限 |
| [最多走 9 步](cases/depth-9.json) | 10 个列表页、2 个标签页 | 第 11 次访问时抓到 |

想知道它从哪儿找来的？打开 [9 步地图](demo/depth-9.html)，点编号 **11**，从首页到第 10 页的整条路都会亮起来。地图上的编号表示访问顺序。

<a id="demo"></a>

## 一条命令，离线试跑

在项目根目录运行，需要 Python 3.10 或更高版本。离线示例不用联网、安装额外依赖或申请 API 密钥。

~~~sh
python scripts/explore.py --demo --out my-run
~~~

打开 `my-run/map.html` 看回放，打开 `my-run/health.md` 查结果。示例专门设置了一个失效链接和一页重复内容。再次运行时请换个输出目录。仓库里的 HTML 示例需下载后用浏览器打开。

## 同一个页面，可以直接拿到两种结果

想逐条筛选，拿走清单。想送给 AI 阅读，拿走整页 Markdown 文档。两个解析器共用同一份 HTML，网页只需取一次。

| 工具 | 分工 | 练习站实测 |
|---|---|---|
| curl_cffi | 读取公开网页 | 2 个列表页 |
| Scrapling | 按你指定的区域拆分条目 | 每页 10 条，共 20 条 |
| Crawl4AI | 清理网页并生成 Markdown | 每页一份，保留标题和链接 |

[看实测记录](cases/extraction.json) · [安装可选组件](ENGINES.md)

<a id="research"></a>

## 做竞品调研，897 条链接先看哪几条？

我们想查视频生成公司 Synthesia 跟谁合作过。官网首页和站点地图看完，还有 897 条链接等着查。只再看 4 页，怎么选？

把关键词设为 `partner`，技术合作页排到了第一，接着打开的三页全是合作公告。

| 官网原文 | 里面讲了什么 | 关闭加分 → 开启加分 |
|---|---|---:|
| [技术合作页](https://www.synthesia.io/partners/technology-partners) | 应用集成与 API 文档 | 290 → **1** |
| [ElevenLabs](https://www.synthesia.io/post/announcing-our-partnership-with-elevenlabs-for-texttospeech-and-voice-api-a17f0) | 语音合成及语音 API | 291 → **2** |
| [Shutterstock](https://www.synthesia.io/post/partnering-shutterstock-accelerate-ai-research) | 共同推进 AI 研究 | 292 → **3** |
| [Allied For Startups](https://www.synthesia.io/post/synthesia-partners-allied-for-startups-strengthen-europe-innovation-ecosystem) | 支持欧洲创新与创业 | 293 → **4** |

要做语音产品，我会先读 ElevenLabs 那篇，看看双方怎么合作。要把自己的产品接进 Synthesia，我会直接看第一条。

**第 290 位怎么来的？** 我们固定首轮留下的 897 条链接，关掉关键词加分，重新算了一次顺序。第 290 位是离线对照的结果。实际联网时，从一开始就设了关键词，第二轮只打开了 4 页。表中的合作内容是读完原文后另写的摘要。[查看复现方法](cases/README.md)

## 自己试一下

下载并解压项目，打开 [demo/map.html](demo/map.html)，切换「不加关键词」和「加入 partner」。排序可以离线看，打开官网原文需要联网。

也可以在项目目录用 Python 3.10 或以上版本复算。复算和基础爬取只用标准库，无需 API 密钥。

~~~sh
python scripts/replay.py
~~~

## 换成你关心的网站

把示例网址换成你获准访问的公开网站。想查价格可以试试 `pricing`，想找案例可以试试 `case`。如果网址不带这个词，相关页面也可能排在后面。

~~~sh
python scripts/explore.py https://example.org/ --focus pricing --pages 30 --reserve 10 --out site-run
~~~

- 打开 `site-run/map.html`，点一下页面，看它从哪里找到。地图显示前 500 个访问记录。
- 打开 `site-run/pages.jsonl`，查看原网址、正文和重复记录。
- 想找的页面没出现？在 `gaps.jsonl` 查已发现却没访问的链接，在 `health.md` 看原因。每次运行请换一个新目录。

## 里面是怎么做的？

| 要解决的问题 | 做法 |
|---|---|
| 首页链接太多 | [frontier.py](scripts/frontier.py) 用 Python 的 heapq 排序。分页、目录和网址里的关键词都会影响顺序。 |
| 第一遍没来得及看 | [explore.py](scripts/explore.py) 记录跳过的链接，给第二轮留名额，用 hashlib 标出重复正文。 |
| 点开网页，读出内容 | [public_web.py](scripts/public_web.py) 用 urllib 和 html.parser 读取公开网页、提取文字与链接。 |
| 想核实来路 | [trail_view.py](scripts/trail_view.py) 把访问路径写成能在浏览器里回放的地图。 |

查漏只覆盖已经发现并记录的链接，不能据此判断全站还有多少页。社区版只抓取公开静态页面，按网址中的字词排序。它不做语义判断，不登录网站，也不运行网页里的 JavaScript。抓取范围、页数、深度和站点规则都会影响结果。

[完整参数和限制](usage.zh-CN.md) · [参与改进](CONTRIBUTING.md) · [反馈漏页](.github/ISSUE_TEMPLATE/missing-page.md)

如果它帮你找回了漏掉的页面，点一下右上角的 Star，方便下次再用。

作者 **lesbella chen**
