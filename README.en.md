![Deep Crawl · 深度爬取 · by lesbella chen](assets/prospect-en.jpg)

[中文介绍](README.md) · [Field notes](cases/README.md) · [Optional tools](ENGINES.md) · [Contribute](CONTRIBUTING.md) · [MIT License](LICENSE)

# Deep Crawl · Open-source web research for B2B sales

**Which companies already use a product like yours, and what would you ask them first?**

Give this Python crawler a list of company websites and a keyword. It prioritizes likely pages by URL, follows deeper links, flags duplicate text, and bundles the evidence for your AI agent. A human reviews the decision-maker and the public business contact channel.

[中文拓客案例](README.zh-CN.md) · [Download ZIP](https://github.com/chen666830/ai-imposter/archive/refs/heads/main.zip) · [Try offline](#demo) · [Agent handoff](PROSPECTING.md)

![Animated walkthrough of a recorded Synthesia crawl with sample analysis and an unsent draft](assets/prospect-en.gif)

## Selling voice APIs? Here's a reason to start a conversation

Two runs on Synthesia's website. Six URL attempts each. After the homepage and sitemap, both runs had 897 candidates and just four visits left.

| Setting | Next four attempts | Partnership pages |
| --- | --- | ---: |
| Default ranking | German blog pages, including one 404 | 0 |
| Boost URLs containing `partner` | Technology partners and three announcements | 4 |

[Inspect both runs](cases/partner-comparison.json) · [Read the four sources](#research)

The [ElevenLabs announcement](https://www.synthesia.io/post/announcing-our-partnership-with-elevenlabs-for-texttospeech-and-voice-api-a17f0) shows an existing voice integration. A useful first question might be “Which team evaluates new multilingual voice APIs for enterprise video?” Open the [copy-and-paste example](START.zh-CN.md#mobile) to try a first message with your AI assistant.

[Watch the 32-second walkthrough in Chinese](https://raw.githubusercontent.com/chen666830/ai-imposter/main/assets/tour.mp4)

## How it works

1. Pass multiple authorized company URLs. By default, Deep Crawl rotates among hosts, attempts up to 40 URLs in total and 30 per host, and reserves 13 attempts for a second pass. Default depth limits are two hops on the first pass and eight overall.
2. Inspect the path map, text duplicates and skipped-link report. Optionally use curl_cffi for retrieval, Scrapling for lists and Crawl4AI for Markdown.
3. Run `python scripts/prospect.py pack site-run review1` after crawling. Review the source text before sharing agent.json with your own agent. Use review.csv for human verification and count unique IDs against prior records. [Instructions](PROSPECTING.md#agent-handoff-and-daily-counts)

Run `python scripts/prospect.py count review1/review.csv --day 2026-12-20 --html review1/daily.html` with your review date and a new output filename for a local daily report.

## Five phases

| Phase | Community edition |
| --- | --- |
| 1 · Website research | Released. Prioritization, two-pass crawling, deduplication and path replay. |
| 2 · Sales workflow | Agent-ready evidence, review template and daily counts released. Automatic write-back planned. |
| 3 · Dynamic content | Planned. JavaScript rendering, screenshots and OCR. |
| 4 · Change tracking | Planned. Surface new partnerships and product changes across accounts. |
| 5 · Team workflows | Planned. CRM handoff, replies and meeting outcomes. |

No release dates are promised. The private decision-maker research method stays private.

## Use the tools you already have

Open [sales.html](sales.html) locally after downloading the project. Try the built-in five-page example (Chinese summaries with sources) or import agent.json, edit notes, export CSV and copy a prompt for your AI assistant. The Chinese interface runs locally without a sign-in.

- **Agnes Code** — ask it to run `python quickstart.py` with terminal access. Open the sample daily report and import the generated JSON into sales.html.
- **WorkBuddy or Muse** — share the approved research folder when file access is available.
- **Doubao** — paste a numbered snippet from `chat/` with its URL.
- **Python** — run the crawler and export the same evidence as plain text and structured JSON.

The handoff uses files or pasted text. [See the workflow and verification scope](START.zh-CN.md).

## How can 12 successful visits miss page 10?

On Quotes to Scrape we got nine listing pages and three tag pages. The crawler had already found the link to page 10. Its log showed the depth limit had been reached. Getting to that page took nine clicks, and we had allowed eight.

We raised the limit to nine and ran it again. With the same 12 visits, page 10 replaced one tag page. Click node **11** in the [second map](demo/depth-9.html) to trace its path. Download the HTML and open it locally to use the controls.

[Run 1](cases/depth-8.json) · [Run 2](cases/depth-9.json) · [Reproduce the comparison](cases/depth.md)

<a id="demo"></a>

## Try it offline

From the repository root, run this command with Python 3.10 or later. The demo needs no network, extra packages or API keys.

~~~sh
python scripts/explore.py --demo --out my-run
~~~

Open `my-run/map.html` to replay the crawl. Check `my-run/health.md` for gaps and duplicates. The synthetic site includes a deliberate 404 and a duplicate page. The map controls and report are in Chinese. Use a new output directory for each run.

## One fetch, two useful outputs

On a public practice site, curl_cffi fetched two pages. Scrapling extracted 20 quotes and Crawl4AI turned the same HTML into two Markdown documents. These three integrations are optional.

[Recorded counts](cases/extraction.json) · [Installation and example](ENGINES.md)

<a id="research"></a>

## 897 links. Four visits left. Which pages would you open?

I wanted to know who Synthesia had worked with. I gave Deep Crawl the company homepage, the keyword `partner`, and a limit of six URLs.

The homepage and sitemap took two visits. That left 897 candidate URLs and four visits. Here are the next four pages, with short editorial summaries.

| Original page | What it covers | Keyword bonus off → on |
|---|---|---:|
| [Technology partners](https://www.synthesia.io/partners/technology-partners) | App integrations and API docs | 290 → **1** |
| [ElevenLabs](https://www.synthesia.io/post/announcing-our-partnership-with-elevenlabs-for-texttospeech-and-voice-api-a17f0) | Text-to-speech and voice API | 291 → **2** |
| [Shutterstock](https://www.synthesia.io/post/partnering-shutterstock-accelerate-ai-research) | AI research | 292 → **3** |
| [Allied For Startups](https://www.synthesia.io/post/synthesia-partners-allied-for-startups-strengthen-europe-innovation-ecosystem) | European startup ecosystem | 293 → **4** |

The snapshot comes from the run that used `partner` from the start. We replayed the same 897 candidates offline with the keyword bonus disabled to calculate the comparison ranks. Each of the two live runs processed six URLs. [How to reproduce it](cases/README.md#reproduction)

## Try the replay offline

Unzip the project and open [demo/map.html](demo/map.html). Use the two buttons to compare ranks. The source links open the live site. To check the numbers from the command line, run the following with Python 3.10+ from the project root. No additional packages or API keys are needed.

~~~sh
python scripts/replay.py
~~~

## Try a site you have permission to crawl

Replace the example URL, choose a focus word, and use a fresh output folder for each run.

~~~sh
python scripts/explore.py https://example.org/ --focus pricing --pages 30 --reserve 10 --out site-run
~~~

Open `site-run/map.html` for a replay of the first 500 visits. Look in `pages.jsonl` for page text and source URLs. Review `gaps.jsonl` and `health.md` for unvisited links and limits.

[frontier.py](scripts/frontier.py) scores URL substrings, pagination cues and link hints. [explore.py](scripts/explore.py) revisits pending links within a shared budget and flags duplicate text. [public_web.py](scripts/public_web.py) parses static pages. [trail_view.py](scripts/trail_view.py) writes an interactive local map.

This version supports public static pages. It checks robots.txt, stays on the seed origins and does not execute page JavaScript. It can explain gaps only for links it discovered and recorded. Relevant pages with opaque URLs can be missed. Run `python scripts/explore.py --help` for options.

If this helped you track down a missing page, star the repo to find it again. You can also [send a minimal example](.github/ISSUE_TEMPLATE/missing-page.md) to help improve the crawler.

Created by **lesbella chen**
