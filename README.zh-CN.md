![深度爬取 · Deep Crawl · by lesbella chen](assets/prospect.jpg)

[English](README.md) · [下载源码](https://github.com/chen666830/ai-imposter/archive/refs/heads/main.zip) · [使用说明](usage.zh-CN.md) · [MIT 许可证](LICENSE)

# 深度爬取｜把客户官网变成 AI 能用的销售资料

**手上有 100 家公司的名单，今天先联系哪几家？第一封邮件写什么？**

我做 API 销售，每天都要开发新客户。要给一家陌生公司写邮件，最花时间的是翻官网、找合作公告，想清楚自己的产品能帮上什么忙。

现在我把公司网址和关键词交给 Deep Crawl。它顺着链接查官网，把相关页面、正文和出处整理好。接下来用自己熟悉的 AI 筛客户、做跟进表、起草邮件。想核对哪句话，点回原文就能看。

**选一个你顺手的用法**

[下载免登录的跟进表工具](https://raw.githubusercontent.com/chen666830/ai-imposter/main/sales.html) · [打开方式](START.zh-CN.md#local)

| 你在用什么 | 从哪里开始 |
| --- | --- |
| 手机上的豆包 | [复制一段现成资料，试写第一封开发信](START.zh-CN.md#mobile) |
| WorkBuddy | [让 AI 把多家公司的资料整理成跟进表](START.zh-CN.md#workbuddy) |
| Agnes Code | [打开调研资料，生成团队能用的 CSV 表格](START.zh-CN.md#agnes) |
| Python | [自己抓官网，生成上面要用的文件](START.zh-CN.md#python) |

只想先看效果？[拿一条真实公告试试](START.zh-CN.md#mobile)，手机上复制就行。 [五期计划](#roadmap)

## 如果你卖语音 API，会怎么开发 Synthesia 这家客户？

![从官网找到合作线索，整理成智能体资料包，再由销售核实决策人。案例动画根据抓取记录制作。](assets/prospect-zh.gif)

我们在视频生成公司 Synthesia 的官网跑了两次。两次都只允许访问 6 个网址，读完首页和网站地图，都还剩 **897 条链接**。接下来只够再看 4 页。

| 设置 | 后 4 次访问去了哪里 | 找到的合作资料 |
| --- | --- | --- |
| 不给关键词 | 德语博客、分类和文章，其中 1 个网址返回 404 | 0 页 |
| 关键词填 `partner` | 技术合作页、ElevenLabs、Shutterstock、Allied For Startups 合作公告 | 4 页 |

[核对两次访问的全部网址和结果](cases/partner-comparison.json) · [看四份原文](#research)

对卖语音 API 的人来说，最值得读的是[这篇公告](https://www.synthesia.io/post/announcing-our-partnership-with-elevenlabs-for-texttospeech-and-voice-api-a17f0)。它写明 Synthesia 曾与 ElevenLabs 合作，为企业用户的视频提供语音服务。你现在知道对方有这类应用场景，也知道他们已有合作伙伴。

**第一封邮件就有了具体的问法。**

> 你好，看到你们曾和 ElevenLabs 合作，为企业视频提供配音。我们做多语种语音 API，想请教一下，贵司如果评估新的配音方案，通常由哪个团队负责？如果方向合适，我可以用同一段脚本做一组不同语种的试听样本。

这封示例邮件只问一件事，谁负责评估。等对方指明团队，再发对口的试听样本。

## 从公司名单到当天的跟进表

| 销售要解决的问题 | 社区版现在能做什么 |
| --- | --- |
| 几十家公司，先查哪几页？ | 一次传入多个官网，轮流访问。按网址里的关键词、分页和目录特征排序。可用 `partner` 找合作公告，用 `pricing` 找价格页。 |
| 内容藏得深怎么办？ | 默认首轮最多往下走 2 步，第二轮可继续到 8 步，深度可调。练习站实测走了 9 步，找到了第 10 页。 |
| 一次查多广？ | 默认两轮合计最多处理 40 个网址，单个主机最多 30 个。首轮每页优先展开 4 条链接，第二轮默认预留 13 次访问。都能调整。40 个网址不等于 40 家公司。 |
| 怎么少做重复功？ | 标记正文相同的页面，记录每条链接从哪里发现。没访问、访问失败和正文重复分开看。 |
| 智能体拿到什么？ | 本次 6 次访问去掉网站地图，留下 5 页正文。运行打包命令后，`agent.json` 包含标题、来源、正文和分析要求，可以交给你自己的智能体。想直接复制文字，打开 `index.txt` 和 `chat/`。 |
| 怎么核对 100 人？ | 在 `review.csv` 填写核实结果，按人员编号去重，可对照往日记录，统计当天通过、待核、重复和还差多少人。 |

工具不自动发送邮件。它也不能发现所有未链接的网页。示例里，关键词组跑完后仍有 898 条待查链接，因为新页面又带来了更多链接。

## 我们集成了什么？又自己做了什么？

| 可选工具 | 在拓客时有什么用 |
| --- | --- |
| [curl_cffi](https://github.com/lexiforest/curl_cffi) | 读取公开网页，把内容交给后面的工具处理。 |
| [Scrapling](https://github.com/D4Vinci/Scrapling) | 指定网页里要取的区域，比如合作伙伴列表中的公司名，逐条提取。 |
| [Crawl4AI](https://github.com/unclecode/crawl4ai) | 把网页整理成保留标题和链接的 Markdown 文档，方便给智能体阅读。 |

同一份网页可以同时做成清单和文档。我们在练习站用这三个工具读取了 2 页，拿到 20 条名言和 2 份文档。[查看测试记录](cases/extraction.json) · [安装方法](ENGINES.md)

Deep Crawl 自己负责[安排先后顺序](scripts/frontier.py)、[沿链接继续查和补抓](scripts/explore.py)、[回放访问路线](scripts/trail_view.py)、[准备智能体资料和统计审核结果](scripts/prospect.py)。基础版只用 Python 就能运行。

<a id="roadmap"></a>

## 五期计划

| 阶段 | 解决什么问题 | 公开进度 |
| --- | --- | --- |
| 一期 · 官网调研 | 多站点、关键词排序、深度抓取、第二轮补抓、查重、漏页报告、路线回放 | 已发布 |
| 二期 · 销售跟进 | 把资料交给智能体，人工核实后统计新增人数 | 资料包、审核表、去重统计已发布。自动回填待做 |
| 三期 · 动态网页 | 看懂滚动后才出现的内容，保留截图，用 OCR 识别图片文字 | 社区版规划 |
| 四期 · 持续跟踪 | 批量复查目标公司，只提醒新增的合作、产品或团队变化 | 社区版规划 |
| 五期 · 团队协作 | 对接 CRM，跟踪线索分配、回复和约谈结果 | 社区版规划 |


我给自己定的日目标是核实 100 位决策人。[查看我怎么去重、记进度和抽查结果](PROSPECTING.md)。

## 12 页都抓成功了，怎么还漏了第 10 页？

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

## Synthesia 实测的四份原文

下表列出了我们实际打开的页面。点公司名就能核对官网原文。最后一列比较的是同一批链接在两种设置下的排位。

| 官网原文 | 这页讲了什么 | 不设关键词 → 设为 `partner` |
|---|---|---:|
| [技术合作页](https://www.synthesia.io/partners/technology-partners) | 应用集成与 API 文档 | 290 → **1** |
| [ElevenLabs](https://www.synthesia.io/post/announcing-our-partnership-with-elevenlabs-for-texttospeech-and-voice-api-a17f0) | 语音合成及语音 API | 291 → **2** |
| [Shutterstock](https://www.synthesia.io/post/partnering-shutterstock-accelerate-ai-research) | 共同推进 AI 研究 | 292 → **3** |
| [Allied For Startups](https://www.synthesia.io/post/synthesia-partners-allied-for-startups-strengthen-europe-innovation-ecosystem) | 支持欧洲创新与创业 | 293 → **4** |

这次联网一共访问了 6 个网址，包括首页和网站地图。为了弄清关键词有没有用，我们又把保存下来的 897 条链接在本地重新排了一次。表里的内容摘要由我们阅读原文后整理。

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

要交给智能体，接着运行 `python scripts/prospect.py pack site-run review1`。查看 [审核表填写与统计方法](PROSPECTING.md)。每次运行请使用新的输出文件夹。在 `site-run` 里，你可以按需要打开这些文件。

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
