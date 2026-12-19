[![深度爬取｜查客户官网，先找谁谈？](assets/tour.jpg)](https://raw.githubusercontent.com/chen666830/ai-imposter/main/assets/tour.mp4)

[下载 32 秒视频](https://raw.githubusercontent.com/chen666830/ai-imposter/main/assets/tour.mp4) · [▶ 手机看动图](assets/tour.gif) · [上手教程](START.zh-CN.md) · [下载源码](https://github.com/chen666830/ai-imposter/archive/refs/heads/main.zip) · [English](README.en.md) · [MIT](LICENSE)

# 深度爬取｜查客户官网，找到第一封开发信的切入点

**给它一批公司官网。它帮你找出值得跟进的页面、标出遗漏，把原文和链接整理好，交给你常用的 AI。**

假设你卖多语种配音服务，想把产品卖给做企业视频的平台。你查到一家叫 **Synthesia** 的公司。它的官网有 897 条候选链接，你只来得及再看 4 页。先点哪 4 页？

我们在这个官网做了[两次对照](cases/partner-comparison.json)，每次都先读首页和网站地图，再访问 4 个网址。

| 查法 | 接下来查了什么 | 找到合作资料 |
| --- | --- | ---: |
| 默认排序 | 德语博客和分类页，含 1 个失效网址 | 0 页 |
| 优先看网址里含 `partner` 的页面 | 技术合作页和 3 篇合作公告 | **4 页** |

其中[一篇公告](https://www.synthesia.io/post/announcing-our-partnership-with-elevenlabs-for-texttospeech-and-voice-api-a17f0)说，Synthesia 已经用过 ElevenLabs 的语音服务。**你要开发的客户是 Synthesia，ElevenLabs 是它合作过的供应商。** 第一封信就可以问得具体些。

> 看到你们给企业视频接入过 ElevenLabs 配音。如果要给同一段视频试几种新语言，哪支团队负责评估？我可以先做一组试听样本。

[六步拓客](#workflow) · [架构和开源组件](#architecture) · [五期计划](#roadmap) · [让智能体安装](START.zh-CN.md#install)

![智能选页、深度、补采、行业选择、资料交接、跟进与日报](assets/tour.gif)

<a id="workflow"></a>

## 六步拓客，从查官网到核实决策人

### ① 智能爬取，先看最可能有用的页面

很多官网一打开，最先看到的都是导航栏、登录和帮助。要找合作公告，就让爬虫优先查网址里带 `partner` 的链接。它会给普通导航链接降分，碰到“下一页”会优先跟进去。给它多家公司时，各家轮流查，同一家先看得分高的页面。

<details>
<summary>点开看每条链接怎么算分</summary>

先看[页面位置和标记](scripts/public_web.py)。例如，普通导航链接初始分为 −25，标为“下一页”的链接可拿到 90 分。再看[网址里的文字](scripts/frontier.py)。命中你的关键词加 60 分，分页或网站地图等加 50 分，团队、新闻等加 30 分，登录、购物车等减 100 分。

这一步靠规则排序，基础版无需调用大模型。AI 读正文、判断是否值得跟进，放在第 4 步。

</details>

把上面 897 条链接放在一起[复算](cases/comparison.json)，语音合作公告从第 291 位排到第 2 位。网址里没有相关字样时，还得读正文确认。

### ② 深度探索，跟着链接走到里面去

首页算第 0 步。假如从首页点进产品，再点案例、客户故事、合作公告，就是走了 4 步。每一步都记下来，打开 `map.html` 就知道那篇公告是从哪儿找来的。

默认第一轮走 2 步，第二轮最深到第 8 步，整个任务默认最多访问 40 个网址，单个主机最多 30 个。深度和访问次数都能调。[练习站实测](cases/depth.md)中，两次都访问了 12 页，把深度从 8 调到 9，才翻到第 10 页。

### ③ 查漏补采，把第一轮没来得及看的链接捡回来

第一轮每页默认先跟 4 条链接，其余候选记在 `first.json`。默认留出 13 次访问给第二轮。它会把暂时搁下的链接重新排序，也会顺着新发现的路径走。首轮没用完的次数可以接着用。

**内置练习里，第一轮拿到 8 份正文，第二轮多拿到 13 份。** 第二轮查了首轮留下的 7 条链接，又查了 8 条新路径。去掉 1 份重复、记下 1 个失效网址，最终得到 21 份不同的正文。

**怎么知道还漏了什么？** Synthesia 那次找到了 4 份合作资料，仍有 898 条候选链接没访问。因为点进新页面，又发现了更多链接。

打开 `health.md` 看两轮差别。还有缺口就查 `gaps.jsonl`。标着 `depth` 就考虑加深，`budget` 就考虑增加总页数，`per_host` 就检查单站上限。404 在失败记录里单列。报告只覆盖已发现并记录的网址。

### ④ 智能体协作，让 AI 读原文，给出跟进建议

回到 Synthesia 的例子。优先查合作的那次访问了 6 个网址，扣掉网站地图，剩下 5 页正文。打包后，把 `agent.json` 交给能读文件的智能体。用手机就从 `index.txt` 选一条，把 `chat/` 里的对应文字贴过去。

| 你让 AI 回答 | Synthesia 案例 |
| --- | --- |
| 谁是潜在客户？ | Synthesia，帮企业制作视频的平台。ElevenLabs 是它合作过的配音服务商。 |
| 为什么值得跟？ | [官网公告](https://www.synthesia.io/post/announcing-our-partnership-with-elevenlabs-for-texttospeech-and-voice-api-a17f0)写明接入过语音 API，有同类使用场景。 |
| 先找谁？ | 建议从技术合作团队问起，确认谁负责评估新语种。 |
| 还缺什么？ | 谁能决定供应商、近期有没有新需求，都需要核实。 |

**跟着视频试一次。** [解压项目](https://github.com/chen666830/ai-imposter/archive/refs/heads/main.zip)后打开 `sales.html`，默认选中第 3 页配音公告。点“复制给 AI”，再粘贴进你自己的对话框。也可以把[这 5 页的中文摘要和原文链接](demo/video-platform.json)一起交给智能体。

### ⑤ 拓客审核，分清公司线索和决策人

**这条公告能记 1 家值得跟进的公司，核实的决策人仍是 0 位。** 在 `sales.html` 里写下一步、导出跟进表，留给销售去问。找到具体人后，再填 `review.csv`，每人一行。

核对姓名、公司、现任职务、决策职责和官方商务入口，附上在职、职责、联系页三条链接。填好人员编号和核实日期，人工确认后填 `verified=yes`。同一人从不同渠道找到，沿用同一个编号。[逐列填写说明](PROSPECTING.md)

### ⑥ 每日统计，今天离 100 人还差多少？

我的日目标是核实 100 位决策人。**运行统计后，在审核表所在文件夹打开 `daily.html`**，就能看到当天进度。自检版叫 `demo-daily.html`。这张示例日报用了 4 行模拟数据。

![模拟日报，新增 2 人，待核 1 条，重复 1 条，离 100 人还差 98 人](assets/daily.png)

[复制给智能体生成日报](START.zh-CN.md#daily)，或自己运行这条命令。

~~~sh
python scripts/prospect.py count review1/review.csv --day 2026-12-20 --html review1/daily.html
~~~

把日期换成核实当天。加 `--history history.csv` 可以扣掉往日已核实的人。日报按编号和人工标记统计，重新生成时请换新文件名。已发邮件和客户回复另外记录。

<a id="architecture"></a>

## 工具架构，谁负责哪一步？

```mermaid
flowchart TD
 A[目标官网和关键词] --> B[frontier 排序和多站轮换]
 B --> C[public_web 检查访问规则并读取网页]
 C --> D[解析正文与链接，按需使用 page_tools]
 D --> E[explore 查重和两轮调度]
 E -->|还有可查链接和额度| B
 E --> F[路线图和采集报告]
 E --> G[prospect 整理带出处的资料]
 G --> H[智能体分析和跟进表]
 H --> I[人工核实后填写 review.csv]
 I --> J[prospect 去重和日报]
```

基础版用 Python 标准库即可运行。下面三个开源组件按需启用，同一份 HTML 可以同时做成清单和文档。智能体通过文件或复制文字接手，使用哪家 AI 由你决定。

| 可选工具 | 在拓客时有什么用 |
| --- | --- |
| [curl_cffi](https://github.com/lexiforest/curl_cffi) | 读取公开网页，把内容交给后面的工具处理。 |
| [Scrapling](https://github.com/D4Vinci/Scrapling) | 指定网页里要取的区域，比如合作伙伴列表中的公司名，逐条提取。 |
| [Crawl4AI](https://github.com/unclecode/crawl4ai) | 把网页整理成保留标题和链接的 Markdown 文档，方便给智能体阅读。 |

我们在练习站用这三个工具读取了 2 页，拿到 20 条名言和 2 份文档。[查看测试记录](cases/extraction.json) · [安装方法](ENGINES.md)

Deep Crawl 自己负责[安排先后顺序](scripts/frontier.py)、[沿链接继续查和补抓](scripts/explore.py)、[回放访问路线](scripts/trail_view.py)、[准备智能体资料和统计审核结果](scripts/prospect.py)。基础版只用 Python 就能运行。

<a id="roadmap"></a>

## 五期计划

| 阶段 | 解决什么问题 | 公开进度 |
| --- | --- | --- |
| 一期 · 官网调研 | 多站点、关键词排序、深度抓取、第二轮补抓、查重、漏页报告、路线回放 | 已发布 |
| 二期 · 销售跟进 | 把资料交给智能体，人工核实后统计新增人数 | 资料包、跟进表、人工审核表和本地日报已发布。自动回填待做 |
| 三期 · 动态网页 | 看懂滚动后才出现的内容，保留截图，用 OCR 识别图片文字 | 社区版规划 |
| 四期 · 持续跟踪 | 批量复查目标公司，只提醒新增的合作、产品或团队变化 | 社区版规划 |
| 五期 · 团队协作 | 对接 CRM，跟踪线索分配、回复和约谈结果 | 社区版规划 |


我给自己定的日目标是核实 100 位决策人。[查看我怎么去重、记进度和抽查结果](PROSPECTING.md)。

## 先选行业，再选一个顺手的工具

想开发短剧出海客户，可以先找发行商，查它有没有做过多语言版本。卖工业产品视频，就看厂商在哪些国家有经销商。[五个行业，五种找客户的思路](START.zh-CN.md#industry)

**下面任选一种，不用全装。** 能运行命令的智能体可以帮你安装和自检。只能聊天的 AI 也能读资料、写开场白。

- **[Agnes Code](https://agnescode.agnes-ai.cn/zh-Hans/)** 登录后可以免费使用内置模型，适合让 AI 操作项目文件、跑脚本、做表格。能使用终端时，把[安装提示词](START.zh-CN.md#install)交给它，跑完示例再整理公司资料。
- **[WorkBuddy](START.zh-CN.md#workbuddy)** 适合把文件夹里的多份资料整理成表格。
- **[Muse](START.zh-CN.md#muse)** 适合接着做你手上的客户调研。把资料发给它，请它按证据强弱列出下一步。
- **[豆包](START.zh-CN.md#mobile)** 适合手机上贴一段资料试写开场白。
- **Python** 适合自己调参数、跑批次。

[让智能体帮我安装](START.zh-CN.md#install) · [手机直接试](START.zh-CN.md#mobile) · [查看验证范围](START.zh-CN.md#checks)

### 复制这段话，让智能体帮你装好、跑一遍

~~~text
请在新文件夹下载并解压 https://github.com/chen666830/ai-imposter/archive/refs/heads/main.zip
先检查代码，用 Python 3.10 或以上版本在项目目录运行 python quickstart.py。
如果看到 PASS，请打开 run-check- 开头的新目录里的 demo-daily.html 和项目里的 sales.html。
再读 demo/video-platform.json，选出与配音业务最有关的一页，给我原文链接、建议联系的团队和一句开场白。
不能运行或打开文件时，告诉我卡在哪一步。不要上传文件、发送消息或替我审核人员。
~~~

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

两次对照各访问 6 个网址，包括首页和网站地图。为了弄清关键词有没有用，我们又把保存下来的 897 条链接在本地重新排了一次。表里的内容摘要由我们阅读原文后整理。

[查看测试方法](cases/README.md) · [下载源码后打开排序演示](demo/map.html)

<a id="demo"></a>

## 怎么试？

[下载项目压缩包](https://github.com/chen666830/ai-imposter/archive/refs/heads/main.zip)，解压后在项目文件夹打开终端。基础功能只需要 Python 3.10 或更高版本，不需要 API 密钥，也不用先安装上面三个工具。

**先跑一次自检。** 运行 `python quickstart.py`，按输出提示打开示例日报和跟进工具。只想看爬虫部分，也可以单独跑下面的命令。 这个模拟网站特意放了一条失效链接和一页重复内容，方便你看报告里怎样记录它们。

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
