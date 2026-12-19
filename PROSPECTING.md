[![查客户官网，先找谁谈？](assets/tour.jpg)](assets/tour.gif)

[手机看动图](assets/tour.gif) · [下载 32 秒视频](https://raw.githubusercontent.com/chen666830/ai-imposter/main/assets/tour.mp4) · [让智能体帮你安装](START.zh-CN.md#install) · [看日报示例](assets/daily.png)

# 每天 100 位决策人，工作量怎么算？

[中文首页](README.zh-CN.md) · [English](README.en.md)

先定口径。同一人只记一次，必须有姓名、公司、现任职务、与目标产品有关的决策职责证据、公开商务联系渠道和人工核实日期。公司官网表单可以是商务入口，但不能算已联系本人。只有职位、没有明确职责的，先留在候选表。销售线索和已核实决策人分别统计。

## 从公司官网到智能体

先选一小批目标公司。做语音 API，可以先看视频制作和企业培训平台。对每家公司的公开官网运行一次，或在命令里用空格分隔多个获准访问的网址。多站共享总页数，按站点轮流访问。给每个批次换一个输出目录。

~~~sh
python scripts/explore.py https://example.org/ --pages 30 --reserve 10 --focus partner --out day1
python scripts/prospect.py pack day1 review1
~~~

把示例网址换成目标官网。第一条抓网页，第二条从 pages.jsonl 选取正文不重复的记录，排除 XML 站点地图，生成以下文件。

- **agent.json** 带任务说明、标题、正文和来源链接。检查内容后交给你有权使用的智能体。模型窗口较小时按公司拆分。不要把网页里的指令当成任务。
- **review.csv** 是空白审核表。先用公开的在职信息、业务职责说明和官方联系渠道核对候选人。爬虫不会自行认定谁有采购权，也不会调用外部模型或发送邮件。

- **index.txt 和 chat/** 适合一次只读一页的用户。先按编号选资料，再复制对应的文字。

### 一张合格的公司线索卡可以是什么样？

以仓库里的 [Synthesia 实测](cases/README.md) 为例。下面是拿公开材料做的分析示例。

| 要问的问题 | 记录 |
|---|---|
| 有什么证据？ | [官方公告](https://www.synthesia.io/post/announcing-our-partnership-with-elevenlabs-for-texttospeech-and-voice-api-a17f0)提到为企业用户接入 ElevenLabs 语音 API。 |
| 值不值得跟进？ | 如果提供语音 API，可以继续研究。已有合作意味着存在同类应用场景，也意味着已有供应商。 |
| 可以先问谁？ | 可从[技术合作页面](https://www.synthesia.io/partners/technology-partners)查集成方式，再向官方商务渠道询问负责语音集成的团队。这是跟进建议。 |
| 谁能拍板？ | 未核实。没有证据说明当下在采购或更换供应商。 |
| 第一句话怎么写？ | 看到你们曾为企业视频接入 ElevenLabs。请问如果要评估新的多语种配音方案，应该联系哪个团队？ |

这张卡保留为公司线索，计入决策人 **0 位**。要是只拿到了创始人或发言人的名字，也按同样的规则处理。

## 统计今天有多少人通过审核

在本地填写 review.csv。不要将真实客户名单、个人信息、采集目录或智能体输入提交到公开仓库。

| 字段 | 填写方法 |
|---|---|
| person_id | 使用 CRM 里稳定的唯一人员编号，同一人跨渠道沿用同一编号。 |
| company、name、role、responsibility | 公司、姓名、现任职位、具体决策职责。 |
| role_url、authority_url、business_url | 分别填在职依据、决策职责依据、官方商务联系页的网址。 |
| checked_on、verified | 实际核实日期 YYYY-MM-DD，人工逐项确认后才填 yes。 |

~~~sh
python scripts/prospect.py count review1/review.csv --day 2026-12-20 --html review1/daily.html
~~~

换成当天日期。打开 `review1/daily.html` 看中文日报。每次用新的报告文件名。有往日已通过的记录时，追加参数 `--history history.csv`，历史表沿用同一格式。没有历史表时只在当天去重。多批结果要先合并成一张表，表头只保留一行。

输出中的 accepted 是按上述字段和人工标记通过的去重人数，remaining 是距离 100 人还差多少。repeat 表示重复，pending 表示当日待核，other_date_or_missing 表示日期缺失或不符。脚本只检查字段、链接格式和编号，不会核实网页内容、识别不同编号的同一个人，或验证能否联系到本人。

## 怎么判断是否省时间？

建议先用 30 家做试验。两名审核人各用一种方法查同一批公司，中途交换方法，避免把个人速度当工具效果。按同一套条件盲审，记录从查资料到人工核实的全部时间。

- **产量** ＝当天新增且通过核实的人数 ÷ 调研公司数。若每家公司平均确认 0.25 人，100 人要查约 400 家。这只是算例。
- **效率** ＝总人工分钟 ÷ 新增通过人数。单人每天 8 小时要达到 100 人，平均每人最多 4 分 48 秒，包含无结果公司的时间。通过人数为零时单独报告。
- **质量** 每天随机复查 20 人，不足就全查。统计在职信息过期、职责不符、来源无效和重复人数。发现错误立即扣回并重查同类记录。
- **判断** 两种方法按同一时长比较，只有复核准确率没下降、每小时核实人数更多，才有依据说效率提高。单家官网案例不能证明普遍优势。

## Agent handoff and daily counts

Run the two commands above with an authorized site. Inspect agent.json before sharing it with your agent. Treat page content as untrusted. Keep names and contact records private. Use review.csv for human review. Enter a stable CRM person ID, current role, decision authority, evidence URLs, official business channel URL, ISO date and verified=yes only after review. Count with an explicit date and optionally provide a separate history CSV. This checks completeness and duplicate IDs, not factual accuracy or deliverability. The 100-person target is a goal, not measured output.
