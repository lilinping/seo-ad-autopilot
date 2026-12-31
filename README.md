# SEO-AD AutoPilot

**Site owners need people to find the right page in search and still be able to read, sign up or buy when ads appear.** SEO-AD AutoPilot brings search optimization and ad placement into one workspace. Editors and developers can see what blocks discovery, where an ad would get in the way and how a proposed change affects the page.

Give it a site URL and a goal. You get a page report with supporting evidence, suggested ad positions and an HTML preview of the changes. With an authorized delivery channel, you can approve a change, follow the release and roll it back where supported.

[简体中文](README.zh-CN.md) · [Try the Video Skill Studio film link](https://video.morain.xin/?workId=case-ferry24-night#works) · [See the workspace](docs/audit-screenshots/10-project-workspace-fixed.png) · [Run locally](#quick-start) · [Skill directory](#skill-directory) · [API](#api-reference)

## Overview

| Decision | What to check in the workspace |
| --- | --- |
| Can search engines find and understand this page? | Check the page title, internal links and possible barriers to crawling or indexing. Verify any warning against the page itself. |
| Where could an ad interrupt a sign-up or purchase? | Read the reason for each suggested or excluded position. Leave the page ad-free if no suitable spot remains. |
| What would approval do? | Compare the original and proposed HTML side by side. Check warnings and the delivery destination before using the [approval screen](docs/audit-screenshots/07-approvals-fixed.png). Approval can trigger deployment. |

**Start with one page.** After setup, create a project with the site URL, the goal and the pages to review. Sync the project to create a task. Check whether it used a real crawl or sample data. If you use an assistant, try this request.

> Check one local sample page for an indexing issue. Show the evidence, suggest a fix and mark any areas where ads could interrupt sign-up. Explain how to retest and undo the change. Stop at preview.

**What still needs verification.** The goal is to follow a change through release, monitoring and rollback. Today, each delivery method needs its own setup and permissions. Before approving, check that it supports the change and its reversal. Afterwards, check the provider’s receipt and the destination page. Search rankings, traffic and sign-ups require separate measurement.

[Feature coverage and acceptance notes in Chinese](docs/功能完善与验收说明.md)

**In use at [Video Skill Studio](https://video.morain.xin/#works).** A shared gallery URL could reopen on the wrong film. The audit found no ordinary link carrying the film ID. The [direct film link](https://video.morain.xin/?workId=case-ferry24-night#works) put the intended film first and carried its title into the inquiry form on mobile and desktop.

Stop before submitting the form. Automatic link generation was tested locally. The effect on indexing, traffic and sales is unknown.

## Architecture

| Layer | Responsibility |
| --- | --- |
| [Next.js console](apps/web/) | Project overview, strategy, approval queue, acceptance checks and settings |
| [FastAPI](apps/api/seo_ad_autopilot/app.py) and [workflow service](apps/api/seo_ad_autopilot/service.py) | Project setup, reports, rules, tasks, deployment history and rollback |
| [Worker](apps/worker/) and [connectors](apps/api/seo_ad_autopilot/connectors.py) | Queued work, provider calls and evidence |
| [Visual farm](apps/visual_farm/) and [runtime edge](apps/runtime_edge/) | Compare screenshots and route requests using saved versions of the routing rules |

## Features

### Core Pipeline

Read a page over HTTP or through a configured browser. Review its metadata, headings, links and images. The reports cover crawling, structured data, search visibility and gaps in topic coverage. Compare proposed fixes with the original page and check whether ads fit the layout and which areas to exclude.

### Control Console

Compare projects, open a task preview and look for unexpected visual changes. Review approvals individually or in bulk, then follow alerts. If a release fails, check the failure code and whether rollback is available. After a rollback, verify that the destination actually changed back.

### Integrations

[Search adapters](apps/api/seo_ad_autopilot/search_engines/) cover search and AI discovery. [Ad platform modules](apps/api/seo_ad_autopilot/ad_platforms/) describe network options. GitHub, CMS, script delivery, analytics, notifications and model providers depend on configuration and authorization. Check which services are connected, which results use sample data and which fields are missing. External requests can use paid quota.

## Keeping ads out of a sign-up form

We ran two offline checks on a sample guide to repotting basil. The search report used a local page record. The ad reviewer used the [sample article layout](examples/placements.json#L2-L12). We changed one input at a time.

| Check | Before | After |
| --- | --- | --- |
| Search | The article had a heading, but the page title used in the browser tab (`<title>`) was empty. The report flagged a missing title tag. | With the title `How to Repot Basil`, that warning cleared. The warnings about missing crawl evidence remained. |
| Ads | The generic label `.panel` put the sign-up area and article body on the shortlist. | With `.signup-form`, the reviewer excluded the form as `Lead generation form`. Only the article body (`.post-content`) remained. |

**Keep the headline.** Fill in the page title and check it in the browser tab. Keep the form ad-free and inspect the proposed body placement on a phone. Both ad reviews excluded the sidebar and returned `proceed` because the article body still qualified. Only the list of placements shows what happened to the form.

[See the demo output](#try-a-local-review) · [View the sample workspace](docs/audit-screenshots/10-project-workspace-fixed.png)

To reproduce the ad comparison, run the command below on the original file for the “after” result. For “before”, replace `.signup-form` with `.panel` in a copy and run the same command on that copy. The command checks placements only. Neither check changed a website, served an ad or measured indexing, traffic or sign-up rates.

## Try a local review

From a fresh checkout, run this with Python 3.11. The [reviewer](apps/api/seo_ad_autopilot/skills/ad_slot_auditor.py) uses only the standard library. It reads [two fictional page layouts](examples/placements.json) offline, without fetching a site, using an account or placing ads.

```sh
python3 apps/api/seo_ad_autopilot/skills/ad_slot_auditor.py examples/placements.json
```

```text
article  proceed
  review   .post-content  0.725
  exclude  .sidebar  User-specified exclusion
  exclude  .signup-form  Lead generation form
checkout  no_ads
  exclude  .checkout-cta  Primary purchase CTA
  exclude  .payment-form  Checkout / payment flow
  No eligible block remained in the supplied snapshot.
```

The article has one spot to inspect. Checkout gets `no_ads` because the only two areas in the sample are the purchase button and the payment form.

**What if the article body must also stay ad-free?** In a copy of the JSON, set the article’s `exclude_selectors` to `[".sidebar", ".post-content"]` and run the command with that file. Both pages now return `no_ads`.

`proceed` means a block is worth reviewing. The score estimates placement fit using the supplied layout hints. The reviewer looks for matching text in each selector, the label that identifies a page element. Include the surrounding form or checkout area in that label when it matters. Inspect the rendered page, policies and real analytics separately. Missing elements or blank selectors stop the review with a nonzero exit code. A URL alone cannot establish where an ad belongs.

<details>
<summary>Compare two positions by score and check a page-wide restriction</summary>

A separate [scoring function](apps/api/seo_ad_autopilot/ad_analyzer.py) compares general positions on a 100-point scale. In a Python shell at the repository root, try the same article in two positions.

```python
from runpy import run_path

score = run_path("apps/api/seo_ad_autopilot/ad_analyzer.py")["score_ad_slot"]
for position in ("hero", "content"):
    r = score({"content": "blog article"}, position)
    print(position, r.overall_score, r.conversion_risk)
```

```text
hero 58.75 60
content 74.75 20
```

The content placement scores higher and carries a lower conversion-risk score in this example. These are built-in heuristics. They measure neither traffic nor revenue. No page is fetched or changed.

After [setup](#quick-start), try a stricter check in a disposable workspace with provider credentials unset.

```sh
python -m unittest -v apps.api.tests.test_smoke_unittest.SmokeWorkflowTests.test_ad_audit_report_includes_negative_conditions
```

The [test](apps/api/tests/test_smoke_unittest.py) submits a fictional clinic page to a local workflow. It expects advertising to be disallowed and the report to explain why. A passing run ends in `OK`.

</details>

[Try two sample pages](examples/placements.json) · [Google's SEO Starter Guide](https://developers.google.com/search/docs/fundamentals/seo-starter-guide)

## Quick Start

### Prerequisites

Use Python 3.11 as in CI, Node.js 18+ and pnpm 10.32.1 as pinned in [package.json](package.json). The Python project declares 3.9+ in [pyproject.toml](pyproject.toml). The default queue uses memory. Redis is optional. The commands below assume a clean checkout.

<a id="1-clone--setup"></a>
### 1. Clone and set up

```sh
git clone https://github.com/lilinping/seo-ad-autopilot.git
cd seo-ad-autopilot
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
pnpm install
```

On Windows use PowerShell after cloning and entering the repository.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
pnpm install
```

### 2. Configure

Start in an isolated checkout without production credentials. The API bootstraps an empty database and runs demo analyses. Some demo records can be approved automatically when policy permits. Importing the API package can also start initialization. Keep live services disconnected during review. Approving a task with a risk score below 60 can start deployment even with automatic deployment disabled. For a local review, put the following in a fresh root `.env` and check for overriding environment variables.

```dotenv
DATABASE_URL=sqlite:///./var/review.db
SEO_AD_BOT_AUTO_DEPLOY_ENABLED=false
SEO_AD_BOT_ENABLE_BROWSER_CRAWL=false
```

Use [the environment template](.env.example) as a reference and compare it with [the settings actually read](apps/api/seo_ad_autopilot/config.py). To copy the template into a fresh checkout, use `cp .env.example .env` or `Copy-Item .env.example .env` in PowerShell, then review the database URL and deployment settings before running anything.

### 3. Run

Use separate terminals at the repository root. For macOS or Linux with Make, run `make api-dev` in one and `make web-dev` in the other. The manual equivalents also work on Windows after activating the virtual environment.

```sh
python -m uvicorn apps.api.seo_ad_autopilot.app:create_app --factory --reload --host 127.0.0.1 --port 8000
```

```sh
pnpm --dir apps/web dev
```

Open the [console](http://127.0.0.1:3000), [API docs](http://127.0.0.1:8000/docs) and [health check](http://127.0.0.1:8000/healthz). Expect `{"status":"ok"}` from the last one. On Windows the repository also includes [setup](setup.bat), [API](start-api.bat) and [web](start-web.bat) scripts. Seed only a disposable local database with `make seed` or `python -m apps.api.seo_ad_autopilot.seed`.

### Docker Deployment

`docker compose up -d` uses [the development compose file](docker-compose.yml). It defines API 8000, web 3000, Redis 6379, internal visual farm 8010 and runtime edge 8080. Review the compose environment separately, including demo keys, published ports and the API address that the browser can reach.

## Configuration

### Essential

| Setting | Default or purpose |
| --- | --- |
| `DATABASE_URL` | SQLite at `sqlite:///./var/seo-ad-autopilot.db` unless overridden |
| `SEO_AD_BOT_API_KEY` | `dev-key` for development only |
| `SEO_AD_BOT_DEFAULT_WORKSPACE` | `demo-pack` |
| `SEO_AD_BOT_SKILL_REGISTRY_PATH` | `packages/skill-registry/registry.json` |

<a id="providers-optional"></a>
### Optional providers

Configure only the provider you intend to use. GitHub reads `SEO_AD_BOT_GITHUB_ACCESS_TOKEN` and CMS uses `SEO_AD_BOT_CMS_PROVIDER_URL`. Keep credentials out of the repository. Review optional model and research keys such as `OPENAI_API_KEY` and `TAVILY_API_KEY` in the template before connecting a provider.

### Behavior

| Setting | Code default |
| --- | --- |
| `SEO_AD_BOT_ENABLE_BROWSER_CRAWL` | `false` |
| `SEO_AD_BOT_AUTO_DEPLOY_ENABLED` | `true` |
| `SEO_AD_BOT_APPROVAL_REQUIRED_THRESHOLD` | `60` |
| `SEO_AD_BOT_BLOCK_AUTO_DEPLOY_THRESHOLD` | `80` |

## API Reference

### Key Endpoints

For protected endpoints use `X-API-Key` or `Authorization: Bearer <key>`. See [the local OpenAPI UI](http://127.0.0.1:8000/docs) for request bodies and operation-specific permissions.

| Method | Path | Result or effect |
| --- | --- | --- |
| GET | `/api/overview` · `/api/projects` | Workspace and project IDs |
| GET | `/api/skills` | Configured policy definitions |
| POST | `/api/projects/{project_id}/sync` | Start a workflow |
| GET | `/api/projects/{project_id}/content-strategy` | Pillar page and topics |
| GET | `/api/projects/{project_id}/ad-audit` | Ad decision, reasons and connector state |
| GET | `/api/projects/{project_id}/technical-seo` | Health, crawlability and on-page findings |
| POST | `/api/tasks/{task_id}/approve` · `/api/tasks/{task_id}/deploy` | Record a decision or initiate deployment |
| POST | `/api/tasks/{task_id}/rollback` | Request a supported reversal |
| GET | `/api/regressions` · `/api/alerts` | Regressions and alerts |

## CLI

```sh
python seo_ad_cli.py --help
python seo_ad_cli.py version
python seo_ad_cli.py analyze https://example.com
```

[The CLI](seo_ad_cli.py) also offers `config`, `serve`, `web`, `doctor` and `status`. Its `analyze` path supplies placeholder content, 10,000 monthly visits and `has_blog=True`. The command cannot tell you how many visits your site received. Check your own analytics before making a business decision.

## Skill directory

[The policy catalog](packages/skill-registry/registry.json) describes **29 workflow tasks**. Inspect the active list with `GET /api/skills`. Its response uses `skillId`, `requiredApproval`, `rollbackSupported` and `failureContract`. The [loader](apps/api/seo_ad_autopilot/skill_registry.py) has a fallback list if the file is missing or has no skills. These IDs describe planned work. The endpoint lists definitions and does not execute arbitrary IDs.

<details>
<summary>29 policy IDs, names, inputs and limits</summary>

| Policy ID | Name | Use and limit | Approval / rollback |
| --- | --- | --- | --- |
| `read/site-sniffer` | Site Sniffer | Classify a URL and flag missing evidence. | No / No |
| `read/page-snapshotter` | Page Snapshotter | Extract page structure. Mark partial captures. | No / No |
| `seo/style-extractor` | Style Extractor | Infer tone and layout. Use neutral defaults when evidence is thin. | Yes / No |
| `seo/content-opportunity-finder` | Content Opportunity Finder | Find topic gaps in observed pages. Traffic needs separate evidence. | Yes / No |
| `seo/adaptive-component-generator` | Adaptive Component Generator | Draft modules from opportunities. Skip unsafe components. | Yes / Yes |
| `seo/technical-seo-patcher` | Technical SEO Patcher | Prepare metadata and canonical fixes. Preserve critical content. | Yes / Yes |
| `seo/schema-builder` | Schema Builder | Draft structured data from a profile. Omit invalid markup. | Yes / Yes |
| `seo/internal-link-builder` | Internal Link Builder | Suggest links with descriptive anchor text. | Yes / Yes |
| `ad/ad-slot-auditor` | Ad Slot Auditor | Rank placements or recommend keeping a page ad-free. | Yes / No |
| `ad/provider-integrator` | Provider Integrator | Match inventory to compatible providers only. | Yes / Yes |
| `ad/ad-wrapper-renderer` | Ad Wrapper Renderer | Draft containers. Reject CTA overlap or excess density. | Yes / Yes |
| `ad/ad-telemetry-binder` | Ad Telemetry Binder | Plan viewability and click events subject to privacy review. | Yes / Yes |
| `deploy/github-pr-creator` | GitHub PR Creator | Prepare a pull request from a plan and preview. Keep a local artifact on failure. | Yes / Yes |
| `deploy/cms-plugin-applier` | CMS Plugin Applier | Send an approved change to a CMS draft or staging target. | Yes / Yes |
| `deploy/universal-script-injector` | Universal Script Injector | Package a script only with a known insertion point and undo path. | Yes / Yes |
| `deploy/rollback-executor` | Rollback Executor | Use a deployment record to reverse supported changes only. | Yes / Yes |
| `observe/monitoring-binder` | Monitoring Binder | Attach health checks to a task and expose missing metrics. | No / No |
| `observe/alert-router` | Alert Router | Route a metric warning. Verify channel delivery separately. | No / No |
| `ecommerce/amazon-ads-report` | Amazon Ads Report | Request SP, SB or SD reports for an authorized profile. | No / No |
| `ecommerce/amazon-ads-campaign-analyzer` | Amazon Ads Campaign Analyzer | Compare campaign results over a date range. Flag partial reports. | No / No |
| `ecommerce/analysis` | E-commerce Analysis | Review a product and funnel. Check which data was observed. | No / No |
| `seo/dataforseo-keyword-research` | DataForSEO Keyword Research | Look up terms and search volume with DataForSEO credentials. | No / No |
| `seo/ahrefs-site-explorer` | Ahrefs Site Explorer | Check domain and backlink data with an Ahrefs token. | No / No |
| `seo/ahrefs-keyword-explorer` | Ahrefs Keyword Explorer | Check difficulty and related terms with an Ahrefs token. | No / No |
| `ecommerce/amazon-ads-reporter-v2` | Amazon Ads Reporter (Python) | Use the external Python reporting and authentication scripts. | No / No |
| `ecommerce/amazon-ads-node-reporter` | Amazon Ads Node Reporter | Read campaign and keyword reports via configured Node scripts. | No / No |
| `read/web-scraper` | Web Scraper | Send a public URL to Jina Reader. Keep private URLs out. | No / No |
| `read/youtube-transcript` | YouTube Transcript | Read available captions with yt-dlp. | No / No |
| `read/rss-feed` | RSS Feed Reader | Parse an accessible RSS or Atom feed with feedparser. | No / No |

</details>

The [Python registry](apps/api/seo_ad_autopilot/skills/registry.py) loads **20** of the **43** implementation classes by default. Use the exact lookup name with `get_by_name`. Each instance has its own generated ID. The [base contract](apps/api/seo_ad_autopilot/skills/base.py) takes `SkillInput` and returns `SkillOutput` with `success`, `result` and `error`. Direct Python use requires its own authorization checks.

```python
from apps.api.seo_ad_autopilot.skills.registry import create_default_registry

registry = create_default_registry()
print(len(registry.get_all()))
print(registry.get_by_name("KeywordResearch").get_input_schema())
```

<details>
<summary>20 default Python skills with lookup names and source links</summary>

| Lookup name | Implementation | Use and limit |
| --- | --- | --- |
| `Amazon Ads Report` | [`AmazonAdsReportSkill`](apps/api/seo_ad_autopilot/skills/amazon_ads_report.py) | Request a report using the external Amazon Ads helper and authorized profile. |
| `StyleExtractor` | [`StyleExtractorSkill`](apps/api/seo_ad_autopilot/skills/analyze.py) | Read styles from HTML or a crawl. Missing signals limit the profile. |
| `SiteAnalyzer` | [`SiteAnalyzerSkill`](apps/api/seo_ad_autopilot/skills/analyze.py) | Inspect titles, headings and links. Check capture completeness. |
| `SiteCrawler` | [`SiteCrawlerSkill`](apps/api/seo_ad_autopilot/skills/crawl.py) | Collect a page snapshot from an authorized URL. Check diagnostic status. |
| `GitHubPRCreator` | [`GitHubPRCreatorSkill`](apps/api/seo_ad_autopilot/skills/deploy.py) | Hand changes to the GitHub connector. Require the remote PR receipt. |
| `CMSPublisher` | [`CMSPublisherSkill`](apps/api/seo_ad_autopilot/skills/deploy.py) | Pass a draft to the configured CMS connector. Verify the target and result. |
| `EcommerceAnalysis` | [`EcommerceAnalysisSkill`](apps/api/seo_ad_autopilot/skills/ecommerce_analysis.py) | Review product data. POST /api/ecommerce/analyze may return synthetic values. |
| `ContentGenerator` | [`ContentGeneratorSkill`](apps/api/seo_ad_autopilot/skills/generate.py) | Prepare FAQ, article or how-to text. Check model access and verify the copy. |
| `SchemaBuilder` | [`SchemaBuilderSkill`](apps/api/seo_ad_autopilot/skills/generate.py) | Generate JSON-LD. Validate against visible content. |
| `KeywordResearch` | [`KeywordResearchSkill`](apps/api/seo_ad_autopilot/skills/keyword_research.py) | Cluster a seed term. POST /api/keywords/research can use synthetic estimates. |
| `MetricsCollector` | [`MetricsCollectorSkill`](apps/api/seo_ad_autopilot/skills/monitor.py) | Collect configured metrics by URL. Check backend coverage. |
| `AlertManager` | [`AlertManagerSkill`](apps/api/seo_ad_autopilot/skills/monitor.py) | Send through configured notification channels only with approval. |
| `DataForSEO Keyword Research` | [`DataForKeywordResearchSkill`](apps/api/seo_ad_autopilot/skills/real_data.py) | Use the DataForSEO script and credentials for keyword metrics. |
| `Ahrefs Site Explorer` | [`AhrefsSiteExplorerSkill`](apps/api/seo_ad_autopilot/skills/real_data.py) | Query Ahrefs for domain metrics. Requires provider access. |
| `Ahrefs Keyword Explorer` | [`AhrefsKeywordExplorerSkill`](apps/api/seo_ad_autopilot/skills/real_data.py) | Query Ahrefs for related terms. Requires provider access. |
| `Amazon Ads Reporter` | [`AmazonAdsReporterSkill`](apps/api/seo_ad_autopilot/skills/real_data.py) | Read campaign data with the authorized Python reporting helper. |
| `Amazon Ads Node Reporter` | [`AmazonAdsNodeReporterSkill`](apps/api/seo_ad_autopilot/skills/real_data.py) | Analyze campaigns and terms with external Node scripts. |
| `Web Scraper` | [`WebScraperSkill`](apps/api/seo_ad_autopilot/skills/web_scraper.py) | Read public pages through Jina Reader. URLs leave the machine. |
| `YouTube Transcript` | [`YouTubeTranscriptSkill`](apps/api/seo_ad_autopilot/skills/web_scraper.py) | Extract available captions through yt-dlp. Missing subtitles limit coverage. |
| `RSS Feed Reader` | [`RSSFeedSkill`](apps/api/seo_ad_autopilot/skills/web_scraper.py) | Parse accessible feeds with feedparser. Check fetch errors. |

</details>

<details>
<summary>23 additional implementations with direct imports or dedicated routes</summary>

Use the linked module and class. The two implementations in `real_data_v2.py` use asynchronous `execute`. For example, run the following in the same isolated development environment after setup.

```python
from apps.api.seo_ad_autopilot.skills import AdSlotAuditorSkill, SkillInput

page = {"elements": [{"tag": "div", "selector": ".checkout-cta"}]}
out = AdSlotAuditorSkill().execute(
    SkillInput(params={"dom_snapshot": page, "page_type": "content"})
)
print(out.result["total_candidates"], out.result["recommendation"]["action"])
```

Expect `0 no_ads`. Change only the selector to `.article-content` and the fixture returns `1 proceed`. The result describes one synthetic element. Review the actual page and its policies before placing an ad.

| Name | Implementation | Use and limit |
| --- | --- | --- |
| `AdSlotAuditor` | [`AdSlotAuditorSkill`](apps/api/seo_ad_autopilot/skills/ad_slot_auditor.py) | Rank observed blocks and explain selector exclusions. Supply a nonempty snapshot with tags and selectors. |
| `LLMTxtGenerator` | [`LLMTxtGeneratorSkill`](apps/api/seo_ad_autopilot/skills/aio_optimizer.py) | Draft /llm.txt from supplied site data. Review before hosting. |
| `EEATEnhancer` | [`EEATEnhancerSkill`](apps/api/seo_ad_autopilot/skills/aio_optimizer.py) | Draft author and organization markup from verifiable facts. |
| `AIOCitationTracker` | [`AIOCitationTrackerSkill`](apps/api/seo_ad_autopilot/skills/aio_optimizer.py) | Count citations in the supplied responses. Coverage depends on the sample. |
| `CompetitorKeywordGap` | [`CompetitorKeywordGapSkill`](apps/api/seo_ad_autopilot/skills/competitor_analysis.py) | Compare supplied keyword sets. POST /api/competitor/keyword-gap |
| `ContentGapAnalysis` | [`ContentGapAnalysisSkill`](apps/api/seo_ad_autopilot/skills/competitor_analysis.py) | Compare page coverage. POST /api/competitor/content-gap |
| `ContentDecayDetector` | [`ContentDecayDetectorSkill`](apps/api/seo_ad_autopilot/skills/content_decay.py) | Flag changes in historical clicks, impressions and ranks. Supply comparable windows. |
| `CrUXCollector` | [`CrUXCollectorSkill`](apps/api/seo_ad_autopilot/skills/crux_rum.py) | Evaluate CrUX records or prepare a query when data is missing. |
| `RUMSnippetInjector` | [`RUMSnippetInjectorSkill`](apps/api/seo_ad_autopilot/skills/crux_rum.py) | Generate a real-user measurement snippet. Collection needs a consent review and endpoint. |
| `InternalLinkBuilder` | [`InternalLinkBuilderSkill`](apps/api/seo_ad_autopilot/skills/extra.py) | Propose links between supplied pages. Check each destination. |
| `AdWrapperRenderer` | [`AdWrapperRendererSkill`](apps/api/seo_ad_autopilot/skills/extra.py) | Generate ad container markup. Check layout in a preview. |
| `AdTelemetryBinder` | [`AdTelemetryBinderSkill`](apps/api/seo_ad_autopilot/skills/extra.py) | Generate placement event hooks. Validate consent and delivery. |
| `SitemapUpdater` | [`SitemapUpdaterSkill`](apps/api/seo_ad_autopilot/skills/extra.py) | Build sitemap XML from URLs. Publish separately. |
| `ContentModulePublisher` | [`ContentModulePublisherSkill`](apps/api/seo_ad_autopilot/skills/extra.py) | Prepare an insertion script. Its status alone cannot verify publication. |
| `PerfProbeBinder` | [`PerfProbeBinderSkill`](apps/api/seo_ad_autopilot/skills/extra.py) | Create performance probe code. A live collector is separate. |
| `HeaderBiddingConfigGenerator` | [`HeaderBiddingConfigGeneratorSkill`](apps/api/seo_ad_autopilot/skills/header_bidding.py) | Generate a Prebid configuration. Review bidders and consent rules. |
| `FloorPriceOptimizer` | [`FloorPriceOptimizerSkill`](apps/api/seo_ad_autopilot/skills/header_bidding.py) | Estimate price floors from bid history. Validate with real auctions. |
| `AdRefreshStrategy` | [`AdRefreshStrategySkill`](apps/api/seo_ad_autopilot/skills/header_bidding.py) | Draft refresh conditions. Check visibility and provider limits. |
| `RankSnapshot` | [`RankSnapshotSkill`](apps/api/seo_ad_autopilot/skills/rank_tracking.py) | Compare observed positions. POST /api/rank/snapshot |
| `SERPFeatureTracker` | [`SERPFeatureTrackerSkill`](apps/api/seo_ad_autopilot/skills/rank_tracking.py) | Track result features from keyword data. POST /api/rank/track |
| `DataForSEO Keyword Research V2` | [`DataForKeywordResearchSkillV2`](apps/api/seo_ad_autopilot/skills/real_data_v2.py) | Await a DataForSEO volume query with httpx and credentials. Check mock flags. |
| `SerpAPI SERP Fetcher` | [`SerpAPISkill`](apps/api/seo_ad_autopilot/skills/real_data_v2.py) | Await search results with httpx and a SerpAPI key. Check mock flags. |
| `RollbackExecutor` | [`RollbackExecutorSkill`](apps/api/seo_ad_autopilot/skills/rollback_executor.py) | Select an undo path by deployment ID. A local status cannot prove a remote revert. |

</details>

## Development

### Project Structure

The workspace shares [TypeScript contracts](packages/contracts/), [policy metadata](packages/skill-registry/) and [documentation](docs/). See the [Makefile](Makefile) for the commands below.

### Available Commands

| Make target | Manual equivalent with the virtual environment active |
| --- | --- |
| `make api-test` or `make test` | `python -m unittest discover -s apps/api/tests -p "test_*.py" -v` |
| `make worker` | `python -m apps.worker.main` |
| `make web-build` | `pnpm --dir apps/web build` |
| `make web-typecheck` | `pnpm --dir apps/web typecheck` |

### Running Tests

Use `python -m unittest apps.api.tests.test_smoke_unittest -v` for the smoke module. Make uses unittest discovery. The [CI workflow](.github/workflows/) also covers separate checks. Keep external providers disconnected for local fixtures.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md). Fork the project, create a branch, include a reproducer and relevant tests, commit and push to your fork, then open a pull request.

## Visual Farm Acceptance

Use two distinct, authorized URLs and allowlist both hosts. The first command installs Chromium for Playwright. Replace the examples with your own pages.

```sh
make visual-farm-browser-install
SEO_AD_BOT_VISUAL_FARM_ALLOWED_HOSTS=www.example.com,preview.example.com \
SEO_AD_BOT_VISUAL_FARM_SMOKE_BASELINE_URL=https://www.example.com/page \
SEO_AD_BOT_VISUAL_FARM_SMOKE_PREVIEW_URL=https://preview.example.com/page \
SEO_AD_BOT_VISUAL_FARM_SMOKE_MAX_DIFF_PERCENT=2 \
make visual-farm-smoke
```

[The smoke check](apps/visual_farm/smoke.py) writes baseline and preview PNGs plus `report.json` under `var/visual-farm/smoke/` by default. Missing or disallowed targets, browser and capture failures, invalid PNGs or a difference above the threshold cause a nonzero exit.

## Runtime Edge Deployment

[Runtime edge](apps/runtime_edge/main.py) keeps versioned route snapshots and earlier versions under `var/runtime-edge/` in Compose. Project publishes merge into the active snapshot. Routing matches the host and longest `publicPath`, then strips the prefix before proxying.

Point `SEO_AD_BOT_RUNTIME_EDGE_GATEWAY_URL` to `http://runtime-edge:8080/deploy` within Compose. Set `SEO_AD_BOT_RUNTIME_EDGE_GATEWAY_ACCESS_TOKEN` and `SEO_AD_BOT_EDGE_API_KEY` to the same private value. Enable `SEO_AD_BOT_EDGE_VERIFY_DNS_TLS=true` and specify `SEO_AD_BOT_EDGE_EXPECTED_PUBLIC_IPS` when DNS and TLS checks are required. The protected endpoints are `POST /deploy`, `POST /rollback`, `GET /deployments`, `GET /deployments/{deployment_id}` and `GET /readyz`.

## Stripe Connect Settlement

Settlement is separate from the demo. The default gateway adapter uses HTTP. To configure the optional Stripe SDK path for an authorized environment, set `SEO_AD_BOT_BILLING_GATEWAY_STRIPE_ADAPTER=stripe_sdk` and provide `SEO_AD_BOT_BILLING_GATEWAY_STRIPE_SECRET_KEY` through a secret manager. [The service](apps/api/seo_ad_autopilot/service.py) requires `destinationType=connected_account`, a connected account in `destinationRef` and a stable `metadata.idempotencyKey` of at most 255 characters. A blocked or failed transfer requires reconciliation before retrying. Verify actual settlement in the provider account.

## Maintenance status

Use the [main branch history](https://github.com/lilinping/seo-ad-autopilot/commits/main/) and [CI configuration](.github/workflows/) to check the revision under review. Local samples do not establish production readiness.

## Roadmap

Check the [development backlog](TODO_NEXT.md) before planning changes. Browser crawling at scale, shared queues and storage, observability, model routing, screenshot capacity, settlement providers, experiments and DNS cutovers each need validation in their target environment.

## License

[MIT License](LICENSE)

## Acknowledgments

Built with [FastAPI](https://fastapi.tiangolo.com/), [Next.js](https://nextjs.org/) and [Playwright](https://playwright.dev/).

## Citation

Use [CITATION.cff](CITATION.cff) or GitHub’s **Cite this repository**. Include the release tag or commit from `git rev-parse HEAD`. Link the [CLI implementation](seo_ad_cli.py) at that revision for CLI results.
