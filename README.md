![Deep Crawl · 深度爬取 · by lesbella chen](assets/cover.jpg)

[中文介绍](README.zh-CN.md) · [Field notes](cases/README.md) · [Optional tools](ENGINES.md) · [Contribute](CONTRIBUTING.md) · [MIT License](LICENSE)

# Deep Crawl · 深度爬取

**12 pages fetched. Zero errors. So where’s page 10?**

Deep Crawl is a Python web crawler that records which links it skipped and why. Follow a page back to its source, prioritize URLs by keyword and revisit skipped links with a second pass.

[Download ZIP](https://github.com/chen666830/ai-imposter/archive/refs/heads/main.zip) · [Run offline](#demo) · [Market research example](#research)

![Two real runs with a limit of 12 URLs. Raising the depth limit from eight to nine allowed the crawler to fetch page ten.](assets/page-ten.gif)

<details>
<summary>See the result without installing anything</summary>

Page 10 was nine clicks from the homepage. The crawler found its link on page 9 but stopped at the eight-click limit. Raising that limit by one replaced a tag page with the missing listing page, keeping the total at 12.

[Compare the two runs](cases/depth.md)

</details>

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

The live run used `partner` from the start. We replayed the same 897 candidates offline with the keyword bonus disabled to calculate the comparison ranks. Only six URLs were processed in the live run. [How to reproduce it](cases/README.md#reproduction)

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
