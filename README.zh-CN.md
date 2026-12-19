![深度爬取 · Deep Crawl · by lesbella chen](assets/cover.jpg)

[English](README.md) · [下载源码](https://github.com/chen666830/ai-imposter/archive/refs/heads/main.zip) · [使用说明](usage.zh-CN.md) · [MIT 许可证](LICENSE)

# 深度爬取 Deep Crawl

**给它一个网站，告诉它你想找什么。它会优先抓取相关页面，把正文和原文链接整理好，再列出哪些链接没抓、为什么。**

深度爬取是一款开源的 Python 网页爬虫，适合做竞品调研、收集行业资料，或给 AI 准备带出处的网页内容。

举个例子。你想知道视频生成公司 Synthesia 和谁合作过。官网上有产品、教程、新闻和客户案例，靠自己一篇篇翻，得看到什么时候？

我们把官网地址交给深度爬取，关键词填了 `partner`（合作伙伴）。读完首页和网站地图后，还有 **897 条链接**。我们只让它再打开 **4 页**，就拿到了技术合作页面，以及跟 ElevenLabs、Shutterstock 和 Allied For Startups 有关的三篇合作公告。

## 和按顺序抓网页有什么不同？

- **先抓你关心的。** 你可以限制最多抓多少页。网址中带有关键词的链接会优先排到前面，分页和目录链接也会影响顺序。
- **顺着链接往下找。** 从首页到新闻列表，再从列表翻到下一页。你可以在地图上点开一篇文章，看爬虫是怎么一路找到它的。
- **第一遍没抓完，还能接着抓。** 比如一共允许访问 30 页，可以留 10 页给第二轮。两轮结束后，哪些链接还没访问，是因为层数太深，还是页数用完了，都有记录。

## 集成了哪些工具？

深度爬取自己负责决定访问顺序、记录路径、识别重复正文和安排第二轮抓取。读取和整理网页时，你还可以按需启用三个开源工具。

| 工具 | 它帮你做什么 |
| --- | --- |
| [curl_cffi](https://github.com/lexiforest/curl_cffi) | 获取网页，供后面的工具读取。 |
| [Scrapling](https://github.com/D4Vinci/Scrapling) | 从网页里逐条提取你指定的内容，比如每条商品名或每篇文章的标题。 |
| [Crawl4AI](https://github.com/unclecode/crawl4ai) | 清理网页，把正文整理成保留标题和链接的 Markdown 文档，方便交给 AI 阅读。 |

我们拿一个名言网站做过测试。curl_cffi 读取了两页，Scrapling 从中提取了 **20 条名言**，Crawl4AI 同时生成了 **2 份文档**。两个工具用的是同一份网页内容，不用再下载一次。

[查看实测记录](cases/extraction.json) · [安装和使用这三个工具](ENGINES.md)

## 抓取全都成功了，怎么还会漏页？

![两次抓取对比，深度从 8 步调到 9 步后，找到了第 10 页](assets/page-ten.gif)

在 Quotes to Scrape 练习站，我们想收集前 10 页的名言。第一次成功访问了 12 个页面，一次也没报错。仔细一看，其中 3 个是标签页，名言列表只抓到了第 9 页。

查了抓取记录才发现，**爬虫已经在第 9 页看到了“下一页”，但我们只允许它从首页往下走 8 步。** 首页算第 1 页，走 8 步正好到第 9 页。

我们把深度上限从 8 步调到 9 步，重新跑了一次。

| 同样访问 12 页 | 名言列表 | 标签页 |
| --- | --- | --- |
| [最多走 8 步](cases/depth-8.json) | 第 1 至 9 页 | 3 页 |
| [最多走 9 步](cases/depth-9.json) | 第 1 至 10 页 | 2 页 |

[查看复现步骤](cases/depth.md) · [查看第二次抓取的路线图](demo/depth-9.html)（下载后用浏览器打开，点第 11 个节点）

<a id="research"></a>

## 回到前面的例子，897 条链接是怎么选出这 4 条的？

下表列出了我们实际打开的页面。点公司名就能核对官网原文。最后一列比较的是同一批链接在两种设置下的排位。

| 官网原文 | 这页讲了什么 | 不设关键词 → 设为 `partner` |
|---|---|---:|
| [技术合作页](https://www.synthesia.io/partners/technology-partners) | 应用集成与 API 文档 | 290 → **1** |
| [ElevenLabs](https://www.synthesia.io/post/announcing-our-partnership-with-elevenlabs-for-texttospeech-and-voice-api-a17f0) | 语音合成及语音 API | 291 → **2** |
| [Shutterstock](https://www.synthesia.io/post/partnering-shutterstock-accelerate-ai-research) | 共同推进 AI 研究 | 292 → **3** |
| [Allied For Startups](https://www.synthesia.io/post/synthesia-partners-allied-for-startups-strengthen-europe-innovation-ecosystem) | 支持欧洲创新与创业 | 293 → **4** |

这次联网一共访问了 6 个网址，包括首页和网站地图。为了弄清关键词有没有用，我们又把保存下来的 897 条链接在本地重新排了一次。这次去掉了关键词，技术合作页就从第 1 位退到了第 290 位。表里的内容摘要由我们阅读原文后整理。

[查看测试方法](cases/README.md) · [下载源码后打开排序演示](demo/map.html)

<a id="demo"></a>

## 怎么试？

[下载项目压缩包](https://github.com/chen666830/ai-imposter/archive/refs/heads/main.zip)，解压后在项目文件夹打开终端。基础功能只需要 Python 3.10 或更高版本，不需要 API 密钥，也不用先安装上面三个工具。

**先跑一个离线示例。** 这个模拟网站特意放了一条失效链接和一页重复内容，方便你看报告里怎样记录它们。

~~~sh
python scripts/explore.py --demo --out my-run
~~~

打开 `my-run/map.html` 看抓取路线，打开 `my-run/health.md` 看结果。想复算前面 897 条链接的排名，运行 `python scripts/replay.py`。

**再换成你有权抓取的公开网站。** 把下面的网址换成目标网站。找价格页可以用 `pricing`，找合作信息可以用 `partner`。

~~~sh
python scripts/explore.py https://example.org/ --focus pricing --pages 30 --reserve 10 --out site-run
~~~

每次运行请使用新的输出文件夹。在 `site-run` 里，你可以按需要打开这些文件。

| 想看什么 | 打开哪个文件 |
| --- | --- |
| 网页正文、原网址和重复记录 | `pages.jsonl` |
| 从哪一页点进来的 | `map.html`，显示前 500 条访问记录 |
| 哪些链接没访问，为什么 | `gaps.jsonl` |
| 总共抓了多少，有哪些错误 | `health.md` |

## 能力范围

社区版抓取公开的静态网页，遵守网站的 robots.txt 规则。它不会登录，也不执行网页里的 JavaScript。需要滚动或点击才加载的内容可能抓不到。

关键词匹配的是网址里的文字。如果价格页的网址只有一串数字，输入 `pricing` 就未必能让它排到前面。查漏报告也只能解释已经发现并记录的链接，无法证明整个网站都抓全了。

[完整参数](usage.zh-CN.md) · [查看排序代码](scripts/frontier.py) · [参与改进](CONTRIBUTING.md) · [提交漏页案例](https://github.com/chen666830/ai-imposter/issues/new?template=missing-page.md)

如果这个项目帮你找到了原来漏掉的页面，欢迎点个 ⭐ Star。

作者 **lesbella chen**
