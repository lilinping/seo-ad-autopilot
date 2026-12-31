# SEO-AD AutoPilot 中文使用指南

**站长想让人从搜索结果找到正确的页面，也要让访客能顺利阅读、注册或购买。** SEO-AD AutoPilot 把搜索优化和广告位置检查放在同一个工作台。编辑和开发者能看到哪些页面难以抓取、哪里不适合放广告，以及拟议的修改会怎样影响页面。

给出网址和目标，你可以拿到带页面依据的检查报告、广告位置建议和修改前后的 HTML 对照。接好发布渠道后，可以审批改动、追踪发布结果，并在渠道支持时回退。

[English](README.md) · [试用视频工坊的单片链接](https://video.morain.xin/?workId=case-ferry24-night#works) · [看工作台截图](docs/audit-screenshots/10-project-workspace-fixed.png) · [本地启动](#快速开始) · [技能目录](#技能目录) · [接口说明](#接口速查)

## 怎样交给助手

| 站长要做的决定 | 在工作台里看什么 |
| --- | --- |
| 搜索引擎能找到这篇文章、看懂它写什么吗？ | 对照原页面检查网页标题、站内链接和可能妨碍抓取或收录的设置。 |
| 广告会不会挡住注册或付款？ | 逐项看哪些位置可以考虑、哪些被排除以及原因。没有合适的位置，就整页不放广告。 |
| 批准后会发生什么？ | 并排看原始和拟改的 HTML，核对警告和发布目标，再到[审批页](docs/audit-screenshots/07-approvals-fixed.png)做决定。批准可能直接触发部署。 |

**先查一页。** 安装后，建项目时写明网址、目标和要检查的页面。同步项目生成任务，先确认报告用的是实际抓取结果还是示例数据。交给助手时可以这样说。

> 检查本地示例中的一个页面。找出一处可能影响收录的问题，列出依据和改法。标出哪些位置放广告会影响订阅，说明怎么复测、怎么撤回。只做预览，不发布。

**哪些还要自己核实？** 项目希望把改动一直跟到上线、监测和必要时的撤回。目前不同发布渠道要分别配置和授权。批准前先确认渠道支持这次修改和撤回，操作后核对服务商回执和目标页面。排名、流量和订阅变化都要另查实际数据。

[功能覆盖与验收说明](docs/功能完善与验收说明.md)

**实际应用**　[视频工坊](https://video.morain.xin/#works)原来复制的是列表地址，重开后可能换片。检查发现缺少带片号的链接。用[《断后》专属链接](https://video.morain.xin/?workId=case-ferry24-night#works)重开，手机和桌面都能看到正确的首片，咨询表单也带对了片名。

试用时看到片名就停下，避免提交真实咨询。自动生成链接只在本地验证过，收录、流量和成交变化未知。

## 架构与功能

| 层级 | 用途 |
| --- | --- |
| [Next.js 控制台](apps/web/) | 项目总览、策略、审批队列、验收和设置 |
| [FastAPI](apps/api/seo_ad_autopilot/app.py) 和[工作流服务](apps/api/seo_ad_autopilot/service.py) | 项目配置、报告、策略、任务、部署历史和撤回 |
| [后台任务](apps/worker/)和[连接器](apps/api/seo_ad_autopilot/connectors.py) | 队列、服务商调用和交付证据 |
| [视觉比对](apps/visual_farm/)和[边缘服务](apps/runtime_edge/) | 比较页面截图，按保存的路由版本分发请求 |

- **分析流程**　通过 HTTP 或配置好的浏览器读取网页的元数据、各级标题、链接和图片。检查抓取条件、结构化数据、搜索可见性和遗漏的选题。对照原页查看修改建议，判断哪些位置适合广告、哪些该排除。
- **控制台**　对比项目，打开任务预览，检查排版有没有意外变化。支持单项和批量审批，也能查看告警。部署失败时先查失败码和撤回条件，撤回后再到目标页面确认是否恢复。
- **集成**　[搜索适配器](apps/api/seo_ad_autopilot/search_engines/)覆盖搜索和 AI 检索，[广告模块](apps/api/seo_ad_autopilot/ad_platforms/)列出渠道选项。GitHub、CMS、脚本投递、分析、通知和模型服务依赖配置与授权。使用结果前，先看哪些服务已经连通、哪些数据来自模拟、哪些字段还缺。外部调用可能消耗付费额度。

## 怎样让广告避开注册表单

我们用一篇罗勒换盆指南的示例页，在本地分别跑了两项检查。搜索检查用一份示例页面记录，广告检查用仓库里的[示例文章布局](examples/placements.json#L2-L12)。每项只改一个输入。

| 检查项 | 修改前 | 修改后 |
| --- | --- | --- |
| 搜索 | 正文有大标题，浏览器标签页用的网页标题（`<title>`）却为空。报告提示缺少标题标签。 | 把网页标题填为 `How to Repot Basil`（罗勒怎么换盆），这条提示消失了。缺少实际抓取证据的提醒仍在。 |
| 广告 | 只用 `.panel` 标识订阅区，正文和订阅区都进了候选名单。 | 改用 `.signup-form`，程序以 `Lead generation form`（收集用户信息的表单）为由排除订阅区，只剩正文（`.post-content`）。 |

**正文大标题可以保留。** 补上网页标题后，在浏览器标签页里核对。订阅表单里不放广告，正文的候选位置再用手机看一遍。两次广告检查都排除了侧栏，也都返回 `proceed`，因为正文一直在候选名单里。只有展开位置清单，才能看出订阅区的变化。

[看演示输出](#在本地试一次) · [看示例工作台](docs/audit-screenshots/10-project-workspace-fixed.png)

复现广告对比时，先用下方命令检查原文件，看到的就是修改后结果。再复制一份，把 `.signup-form` 换成 `.panel`，用同一命令检查副本，就能看到修改前结果。这条命令只查广告位。两项检查都没有改站、投放广告或测量收录、流量和注册率。

## 在本地试一次

在仓库根目录用 Python 3.11 执行下面这条命令。[检查程序](apps/api/seo_ad_autopilot/skills/ad_slot_auditor.py)只用标准库，离线读取[两个虚构页面的布局](examples/placements.json)。它不会抓取网站、使用账号或投放广告。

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

文章页还有一处可以复核。结账页只提供了购买按钮和付款表单，两个位置都要避开，所以结果是 `no_ads`。

**如果正文也不想放广告呢？** 复制 JSON 文件，把文章的 `exclude_selectors` 改成 `[".sidebar", ".post-content"]`，将命令末尾的路径换成副本再运行。两页都会返回 `no_ads`。

`proceed` 表示有位置值得人工复核。分数来自输入的布局信息。选择器是用来标识页面元素的文字。程序只匹配这段文字，所以元素如果在表单或付款区里，选择器也要写明它所在的区域。实际页面、平台规则和流量数据还要单独核实。缺少页面元素或选择器为空会中止检查并返回非零退出码。仅有网址无法判断广告位置。

<details>
<summary>比较两处位置的得分，再看整页禁投的例子</summary>

另一个[评分函数](apps/api/seo_ad_autopilot/ad_analyzer.py)使用百分制比较常见位置。在仓库根目录启动 Python，把同一篇文章的两种位置交给它。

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

按本例的内置规则，正文位综合分更高，转化风险分更低。它没有抓取或修改网页，也没有测量真实流量或收入。

完成[本地安装](#快速开始)后，在临时工作区留空服务商凭证，再跑一项更严格的检查。

```sh
python -m unittest -v apps.api.tests.test_smoke_unittest.SmokeWorkflowTests.test_ad_audit_report_includes_negative_conditions
```

[测试](apps/api/tests/test_smoke_unittest.py)把虚构的诊所页面交给本地工作流。预期禁止投放，并在报告中给出原因。通过时末尾为 `OK`。

</details>

[两个示例页面的数据](examples/placements.json) · [Google 搜索优化入门指南](https://developers.google.com/search/docs/fundamentals/seo-starter-guide?hl=zh-cn)

## 快速开始

按 CI 使用 Python 3.11，另备 Node.js 18+ 与 [package.json](package.json) 固定的 pnpm 10.32.1。[pyproject.toml](pyproject.toml) 声明的 Python 下限为 3.9。默认队列使用内存，可选 Redis。以下命令从干净的仓库副本开始。

### 1. 克隆与安装

```sh
git clone https://github.com/lilinping/seo-ad-autopilot.git
cd seo-ad-autopilot
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
pnpm install
```

Windows 克隆并进入仓库后，在 PowerShell 运行下列命令。

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
pnpm install
```

### 2. 配置

请使用隔离副本，移除生产凭证。API 遇到空库会初始化并运行演示分析，部分示例在策略允许时可自动批准。导入 API 包也可能触发初始化。试用时请断开生产服务。即使关掉自动部署，批准风险分低于 60 的任务也可能启动部署。本地评审可在仓库根目录新建 `.env`，并确认外部环境变量没有覆盖它。

```dotenv
DATABASE_URL=sqlite:///./var/review.db
SEO_AD_BOT_AUTO_DEPLOY_ENABLED=false
SEO_AD_BOT_ENABLE_BROWSER_CRAWL=false
```

对照[环境变量模板](.env.example)和[实际读取的配置](apps/api/seo_ad_autopilot/config.py)。若从模板开始，首次使用 `cp .env.example .env` 或 PowerShell 的 `Copy-Item .env.example .env`，运行前先检查数据库地址和部署开关。

### 3. 运行

在仓库根目录打开两个终端。macOS 或 Linux 有 Make 时分别执行 `make api-dev` 和 `make web-dev`。手动命令如下，Windows 激活虚拟环境后也可使用。

```sh
python -m uvicorn apps.api.seo_ad_autopilot.app:create_app --factory --reload --host 127.0.0.1 --port 8000
```

```sh
pnpm --dir apps/web dev
```

打开[控制台](http://127.0.0.1:3000)、[接口文档](http://127.0.0.1:8000/docs)和[健康检查](http://127.0.0.1:8000/healthz)。健康检查应返回 `{"status":"ok"}`。Windows 另有[安装](setup.bat)、[启动 API](start-api.bat) 和[启动网页](start-web.bat)脚本。仅在临时本地数据库执行 `make seed` 或 `python -m apps.api.seo_ad_autopilot.seed` 写入示例。

### Docker 部署

`docker compose up -d` 使用[开发环境配置](docker-compose.yml)，包含 API 8000、网页 3000、Redis 6379、内部视觉服务 8010 和边缘服务 8080。单独核对 Compose 环境中的演示密钥、暴露端口以及浏览器能否访问所填 API 地址。

## 配置速查

| 环境变量 | 代码默认值或用途 |
| --- | --- |
| `DATABASE_URL` | SQLite，默认 `sqlite:///./var/seo-ad-autopilot.db` |
| `SEO_AD_BOT_API_KEY` | 仅限开发的 `dev-key` |
| `SEO_AD_BOT_DEFAULT_WORKSPACE` | `demo-pack` |
| `SEO_AD_BOT_SKILL_REGISTRY_PATH` | `packages/skill-registry/registry.json` |
| `SEO_AD_BOT_ENABLE_BROWSER_CRAWL` | `false` |
| `SEO_AD_BOT_AUTO_DEPLOY_ENABLED` | `true` |
| `SEO_AD_BOT_APPROVAL_REQUIRED_THRESHOLD` | `60` |
| `SEO_AD_BOT_BLOCK_AUTO_DEPLOY_THRESHOLD` | `80` |

仅配置计划使用的服务。GitHub 使用 `SEO_AD_BOT_GITHUB_ACCESS_TOKEN`，CMS 使用 `SEO_AD_BOT_CMS_PROVIDER_URL`。凭证不要提交到仓库。接入前检查模板中的可选模型与调研密钥，如 `OPENAI_API_KEY`、`TAVILY_API_KEY`。

## 接口速查

受保护接口可使用 `X-API-Key` 或 `Authorization: Bearer <key>`。请求体及各操作的权限见[本地 OpenAPI 文档](http://127.0.0.1:8000/docs)。

| 方法 | 路径 | 结果或影响 |
| --- | --- | --- |
| GET | `/api/overview` · `/api/projects` | 工作区与项目编号 |
| GET | `/api/skills` | 已配置的工作流定义 |
| POST | `/api/projects/{project_id}/sync` | 启动工作流 |
| GET | `/api/projects/{project_id}/content-strategy` | 核心页和选题 |
| GET | `/api/projects/{project_id}/ad-audit` | 广告决策、原因和连接状态 |
| GET | `/api/projects/{project_id}/technical-seo` | 健康度、抓取与页面问题 |
| POST | `/api/tasks/{task_id}/approve` · `/api/tasks/{task_id}/deploy` | 记录审批或发起部署 |
| POST | `/api/tasks/{task_id}/rollback` | 请求撤回渠道支持的变更 |
| GET | `/api/regressions` · `/api/alerts` | 回归和告警 |

## 命令行

```sh
python seo_ad_cli.py --help
python seo_ad_cli.py version
python seo_ad_cli.py analyze https://example.com
```

[命令行程序](seo_ad_cli.py)还提供 `config`、`serve`、`web`、`doctor` 和 `status`。`analyze` 使用占位正文、每月一万次访问和 `has_blog=True` 的假设。这条命令无法告诉你网站实际有多少访问。做经营决策前，请核对自己网站的统计。

## 技能目录

要知道工作流能做什么、哪一步需要批准，先看[策略清单](packages/skill-registry/registry.json)。其中列出 **29 项工作流任务**。用 `GET /api/skills` 查看实际生效的清单，返回字段包括 `skillId`、`requiredApproval`、`rollbackSupported` 和 `failureContract`。文件缺失或技能列表为空时，[加载器](apps/api/seo_ad_autopilot/skill_registry.py)使用备用清单。这个接口只列出定义，不能传入任意编号执行任务。

<details>
<summary>29 个策略编号、名称、输入和限制</summary>

| 策略编号 | 名称 | 用途与限制 | 需审批 / 支持撤回 |
| --- | --- | --- | --- |
| `read/site-sniffer` | Site Sniffer | 按网址识别站点类型，标出证据缺口。 | 否 / 否 |
| `read/page-snapshotter` | Page Snapshotter | 提取页面结构，标出不完整的快照。 | 否 / 否 |
| `seo/style-extractor` | Style Extractor | 归纳语气和布局，线索不足时用中性风格。 | 是 / 否 |
| `seo/content-opportunity-finder` | Content Opportunity Finder | 从现有页面找选题缺口，流量需另证。 | 是 / 否 |
| `seo/adaptive-component-generator` | Adaptive Component Generator | 按机会清单起草模块，略过高风险组件。 | 是 / 是 |
| `seo/technical-seo-patcher` | Technical SEO Patcher | 拟定元数据和规范链接修补，保留关键正文。 | 是 / 是 |
| `seo/schema-builder` | Schema Builder | 按站点画像拟结构化数据，舍弃无效标记。 | 是 / 是 |
| `seo/internal-link-builder` | Internal Link Builder | 建议内链，锚文本应准确描述落地页。 | 是 / 是 |
| `ad/ad-slot-auditor` | Ad Slot Auditor | 评估广告位，必要时建议整页不投。 | 是 / 否 |
| `ad/provider-integrator` | Provider Integrator | 按库存匹配符合站点政策的渠道。 | 是 / 是 |
| `ad/ad-wrapper-renderer` | Ad Wrapper Renderer | 草拟广告容器，避免遮挡按钮或密度过高。 | 是 / 是 |
| `ad/ad-telemetry-binder` | Ad Telemetry Binder | 规划可见性和点击事件，须先核隐私要求。 | 是 / 是 |
| `deploy/github-pr-creator` | GitHub PR Creator | 将方案与预览整理成拉取请求，失败保留本地产物。 | 是 / 是 |
| `deploy/cms-plugin-applier` | CMS Plugin Applier | 将已批准变更送到指定 CMS 草稿或预发布环境。 | 是 / 是 |
| `deploy/universal-script-injector` | Universal Script Injector | 有明确插入点和撤回办法后才能封装脚本。 | 是 / 是 |
| `deploy/rollback-executor` | Rollback Executor | 依据部署记录撤回支持逆向操作的变更。 | 是 / 是 |
| `observe/monitoring-binder` | Monitoring Binder | 给任务关联健康检查，注明缺失指标。 | 否 / 否 |
| `observe/alert-router` | Alert Router | 按指标发送告警，另核渠道实际送达。 | 否 / 否 |
| `ecommerce/amazon-ads-report` | Amazon Ads Report | 为已授权档案请求 SP、SB 或 SD 报告。 | 否 / 否 |
| `ecommerce/amazon-ads-campaign-analyzer` | Amazon Ads Campaign Analyzer | 按日期比较广告活动，注明不完整的报告。 | 否 / 否 |
| `ecommerce/analysis` | E-commerce Analysis | 检查商品与转化漏斗，核实数据来源。 | 否 / 否 |
| `seo/dataforseo-keyword-research` | DataForSEO Keyword Research | 用 DataForSEO 凭证查词和搜索量。 | 否 / 否 |
| `seo/ahrefs-site-explorer` | Ahrefs Site Explorer | 用 Ahrefs 令牌查域名和外链。 | 否 / 否 |
| `seo/ahrefs-keyword-explorer` | Ahrefs Keyword Explorer | 用 Ahrefs 令牌查难度和相关词。 | 否 / 否 |
| `ecommerce/amazon-ads-reporter-v2` | Amazon Ads Reporter (Python) | 依赖外部 Python 报告和鉴权脚本。 | 否 / 否 |
| `ecommerce/amazon-ads-node-reporter` | Amazon Ads Node Reporter | 通过已配置的 Node 脚本取活动与关键词报告。 | 否 / 否 |
| `read/web-scraper` | Web Scraper | 交给 Jina Reader 读取公开网址，勿传私密链接。 | 否 / 否 |
| `read/youtube-transcript` | YouTube Transcript | 通过 yt-dlp 读取可用字幕。 | 否 / 否 |
| `read/rss-feed` | RSS Feed Reader | 用 feedparser 解析可访问的 RSS 或 Atom 订阅。 | 否 / 否 |

</details>

[Python 注册表](apps/api/seo_ad_autopilot/skills/registry.py)在 **43 个实现类中默认载入 20 个**。用 `get_by_name` 按下表准确名称获取实例。每个实例有独立生成的 ID。[基础接口](apps/api/seo_ad_autopilot/skills/base.py)使用 `SkillInput`，返回含 `success`、`result`、`error` 的 `SkillOutput`。直接在 Python 调用时需另行核实授权。

```python
from apps.api.seo_ad_autopilot.skills.registry import create_default_registry

registry = create_default_registry()
print(len(registry.get_all()))
print(registry.get_by_name("KeywordResearch").get_input_schema())
```

<details>
<summary>20 个默认 Python 技能、查找名和源码入口</summary>

| 查找名 | 实现类 | 用途与限制 |
| --- | --- | --- |
| `Amazon Ads Report` | [`AmazonAdsReportSkill`](apps/api/seo_ad_autopilot/skills/amazon_ads_report.py) | 用外部 Amazon Ads 工具和授权档案请求报告。 |
| `StyleExtractor` | [`StyleExtractorSkill`](apps/api/seo_ad_autopilot/skills/analyze.py) | 从 HTML 或抓取结果提取样式，缺少线索会影响画像。 |
| `SiteAnalyzer` | [`SiteAnalyzerSkill`](apps/api/seo_ad_autopilot/skills/analyze.py) | 查标题、层级和链接，先核快照完整性。 |
| `SiteCrawler` | [`SiteCrawlerSkill`](apps/api/seo_ad_autopilot/skills/crawl.py) | 抓取授权页面快照，核对诊断状态。 |
| `GitHubPRCreator` | [`GitHubPRCreatorSkill`](apps/api/seo_ad_autopilot/skills/deploy.py) | 把改动交给 GitHub 连接器，核对远端 PR 回执。 |
| `CMSPublisher` | [`CMSPublisherSkill`](apps/api/seo_ad_autopilot/skills/deploy.py) | 向已配置 CMS 交稿，核对目标和结果。 |
| `EcommerceAnalysis` | [`EcommerceAnalysisSkill`](apps/api/seo_ad_autopilot/skills/ecommerce_analysis.py) | 分析商品。POST /api/ecommerce/analyze 可能返回合成值。 |
| `ContentGenerator` | [`ContentGeneratorSkill`](apps/api/seo_ad_autopilot/skills/generate.py) | 准备 FAQ、文章或教程，核对模型权限并审稿。 |
| `SchemaBuilder` | [`SchemaBuilderSkill`](apps/api/seo_ad_autopilot/skills/generate.py) | 生成 JSON-LD，并与可见正文核对。 |
| `KeywordResearch` | [`KeywordResearchSkill`](apps/api/seo_ad_autopilot/skills/keyword_research.py) | 按种子词聚类。POST /api/keywords/research 可能使用合成估算。 |
| `MetricsCollector` | [`MetricsCollectorSkill`](apps/api/seo_ad_autopilot/skills/monitor.py) | 按网址取已配置的指标，核对后端覆盖范围。 |
| `AlertManager` | [`AlertManagerSkill`](apps/api/seo_ad_autopilot/skills/monitor.py) | 获准后通过已配置的渠道发送通知。 |
| `DataForSEO Keyword Research` | [`DataForKeywordResearchSkill`](apps/api/seo_ad_autopilot/skills/real_data.py) | 用 DataForSEO 脚本和凭证查关键词指标。 |
| `Ahrefs Site Explorer` | [`AhrefsSiteExplorerSkill`](apps/api/seo_ad_autopilot/skills/real_data.py) | 从 Ahrefs 查域名指标，需要服务权限。 |
| `Ahrefs Keyword Explorer` | [`AhrefsKeywordExplorerSkill`](apps/api/seo_ad_autopilot/skills/real_data.py) | 从 Ahrefs 查相关词，需要服务权限。 |
| `Amazon Ads Reporter` | [`AmazonAdsReporterSkill`](apps/api/seo_ad_autopilot/skills/real_data.py) | 通过授权的 Python 报告工具读活动数据。 |
| `Amazon Ads Node Reporter` | [`AmazonAdsNodeReporterSkill`](apps/api/seo_ad_autopilot/skills/real_data.py) | 依赖外部 Node 脚本分析活动和关键词。 |
| `Web Scraper` | [`WebScraperSkill`](apps/api/seo_ad_autopilot/skills/web_scraper.py) | 通过 Jina Reader 读取公开页面，网址会传出本机。 |
| `YouTube Transcript` | [`YouTubeTranscriptSkill`](apps/api/seo_ad_autopilot/skills/web_scraper.py) | 通过 yt-dlp 提取现有字幕，缺字幕时结果受限。 |
| `RSS Feed Reader` | [`RSSFeedSkill`](apps/api/seo_ad_autopilot/skills/web_scraper.py) | 用 feedparser 解析可访问的订阅，检查抓取错误。 |

</details>

<details>
<summary>23 个需要直接导入或使用独立路由的实现</summary>

按表中链接导入对应模块和类。`real_data_v2.py` 里的两个实现使用异步 `execute`。完成安装后，在同一隔离开发环境执行下面的示例。

```python
from apps.api.seo_ad_autopilot.skills import AdSlotAuditorSkill, SkillInput

page = {"elements": [{"tag": "div", "selector": ".checkout-cta"}]}
out = AdSlotAuditorSkill().execute(
    SkillInput(params={"dom_snapshot": page, "page_type": "content"})
)
print(out.result["total_candidates"], out.result["recommendation"]["action"])
```

预期为 `0 no_ads`。仅把选择器换成 `.article-content`，示例返回 `1 proceed`。这里使用单个模拟元素，真实投放前还需核对页面和政策。

| 名称 | 实现类 | 用途与限制 |
| --- | --- | --- |
| `AdSlotAuditor` | [`AdSlotAuditorSkill`](apps/api/seo_ad_autopilot/skills/ad_slot_auditor.py) | 给观测到的区块排序并说明排除原因。快照需包含元素标签和选择器。 |
| `LLMTxtGenerator` | [`LLMTxtGeneratorSkill`](apps/api/seo_ad_autopilot/skills/aio_optimizer.py) | 按站点资料拟 /llm.txt，发布前复核。 |
| `EEATEnhancer` | [`EEATEnhancerSkill`](apps/api/seo_ad_autopilot/skills/aio_optimizer.py) | 按可核事实起草作者和组织标记。 |
| `AIOCitationTracker` | [`AIOCitationTrackerSkill`](apps/api/seo_ad_autopilot/skills/aio_optimizer.py) | 在给定回答中统计引用，覆盖面取决于样本。 |
| `CompetitorKeywordGap` | [`CompetitorKeywordGapSkill`](apps/api/seo_ad_autopilot/skills/competitor_analysis.py) | 比对给定词表。POST /api/competitor/keyword-gap |
| `ContentGapAnalysis` | [`ContentGapAnalysisSkill`](apps/api/seo_ad_autopilot/skills/competitor_analysis.py) | 比对页面覆盖。POST /api/competitor/content-gap |
| `ContentDecayDetector` | [`ContentDecayDetectorSkill`](apps/api/seo_ad_autopilot/skills/content_decay.py) | 按可比时段的点击、曝光和排名查衰退。 |
| `CrUXCollector` | [`CrUXCollectorSkill`](apps/api/seo_ad_autopilot/skills/crux_rum.py) | 评估 CrUX 数据，数据缺失时生成查询说明。 |
| `RUMSnippetInjector` | [`RUMSnippetInjectorSkill`](apps/api/seo_ad_autopilot/skills/crux_rum.py) | 生成真实用户监测片段，采集前核对同意机制和接收端。 |
| `InternalLinkBuilder` | [`InternalLinkBuilderSkill`](apps/api/seo_ad_autopilot/skills/extra.py) | 在给定页面间拟内链，逐条检查目标。 |
| `AdWrapperRenderer` | [`AdWrapperRendererSkill`](apps/api/seo_ad_autopilot/skills/extra.py) | 生成广告容器标记，在预览中查布局。 |
| `AdTelemetryBinder` | [`AdTelemetryBinderSkill`](apps/api/seo_ad_autopilot/skills/extra.py) | 生成广告位事件代码，另验授权和送达。 |
| `SitemapUpdater` | [`SitemapUpdaterSkill`](apps/api/seo_ad_autopilot/skills/extra.py) | 根据网址生成站点地图 XML，另行发布。 |
| `ContentModulePublisher` | [`ContentModulePublisherSkill`](apps/api/seo_ad_autopilot/skills/extra.py) | 准备插入脚本，仅看状态不能确认发布。 |
| `PerfProbeBinder` | [`PerfProbeBinderSkill`](apps/api/seo_ad_autopilot/skills/extra.py) | 生成性能探针代码，另接实际采集端。 |
| `HeaderBiddingConfigGenerator` | [`HeaderBiddingConfigGeneratorSkill`](apps/api/seo_ad_autopilot/skills/header_bidding.py) | 生成 Prebid 配置，检查竞价方与同意规则。 |
| `FloorPriceOptimizer` | [`FloorPriceOptimizerSkill`](apps/api/seo_ad_autopilot/skills/header_bidding.py) | 按历史出价估算底价，用实际竞价验证。 |
| `AdRefreshStrategy` | [`AdRefreshStrategySkill`](apps/api/seo_ad_autopilot/skills/header_bidding.py) | 起草刷新条件，检查可见性和渠道限制。 |
| `RankSnapshot` | [`RankSnapshotSkill`](apps/api/seo_ad_autopilot/skills/rank_tracking.py) | 对比已知排名。POST /api/rank/snapshot |
| `SERPFeatureTracker` | [`SERPFeatureTrackerSkill`](apps/api/seo_ad_autopilot/skills/rank_tracking.py) | 按词表追踪搜索结果特征。POST /api/rank/track |
| `DataForSEO Keyword Research V2` | [`DataForKeywordResearchSkillV2`](apps/api/seo_ad_autopilot/skills/real_data_v2.py) | 用 httpx 和凭证异步查词量，检查模拟标志。 |
| `SerpAPI SERP Fetcher` | [`SerpAPISkill`](apps/api/seo_ad_autopilot/skills/real_data_v2.py) | 用 httpx 和 SerpAPI 密钥异步取搜索结果，检查模拟标志。 |
| `RollbackExecutor` | [`RollbackExecutorSkill`](apps/api/seo_ad_autopilot/skills/rollback_executor.py) | 按部署 ID 选择撤回路径，本地状态不能证明远端已恢复。 |

</details>

## 开发和测试

各工程共享 [TypeScript 类型](packages/contracts/)、[策略元数据](packages/skill-registry/)和[文档](docs/)。以下命令来自 [Makefile](Makefile)。

| Make 目标 | 激活虚拟环境后的手动命令 |
| --- | --- |
| `make api-test` 或 `make test` | `python -m unittest discover -s apps/api/tests -p "test_*.py" -v` |
| `make worker` | `python -m apps.worker.main` |
| `make web-build` | `pnpm --dir apps/web build` |
| `make web-typecheck` | `pnpm --dir apps/web typecheck` |

运行冒烟模块使用 `python -m unittest apps.api.tests.test_smoke_unittest -v`。Make 使用 unittest 发现用例，[CI](.github/workflows/) 还包含其他检查。本地样例保持外部服务断开。

## 参与贡献

阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。派生仓库、创建分支、附上复现步骤和相关测试，提交并推送到个人分支后发起拉取请求。

## 视觉回归验收

使用两个不同且已授权的网址，把两台主机都加入允许清单。第一条命令安装 Playwright 需要的 Chromium。将示例替换为自己的页面。

```sh
make visual-farm-browser-install
SEO_AD_BOT_VISUAL_FARM_ALLOWED_HOSTS=www.example.com,preview.example.com \
SEO_AD_BOT_VISUAL_FARM_SMOKE_BASELINE_URL=https://www.example.com/page \
SEO_AD_BOT_VISUAL_FARM_SMOKE_PREVIEW_URL=https://preview.example.com/page \
SEO_AD_BOT_VISUAL_FARM_SMOKE_MAX_DIFF_PERCENT=2 \
make visual-farm-smoke
```

[冒烟检查](apps/visual_farm/smoke.py)默认把基线与预览 PNG 和 `report.json` 写入 `var/visual-farm/smoke/`。目标缺失或未获准、浏览器或抓取失败、PNG 无效、差异超过阈值时返回非零退出码。

## 边缘部署

Compose 下的[边缘服务](apps/runtime_edge/main.py)将路由快照和旧版本存入 `var/runtime-edge/`。单项目发布会合并到当前快照。路由根据主机名和最长 `publicPath` 匹配，代理前移除该前缀。

在 Compose 网络内把 `SEO_AD_BOT_RUNTIME_EDGE_GATEWAY_URL` 指向 `http://runtime-edge:8080/deploy`。`SEO_AD_BOT_RUNTIME_EDGE_GATEWAY_ACCESS_TOKEN` 和 `SEO_AD_BOT_EDGE_API_KEY` 使用同一私密值。需要 DNS 和 TLS 验证时启用 `SEO_AD_BOT_EDGE_VERIFY_DNS_TLS=true` 并填写 `SEO_AD_BOT_EDGE_EXPECTED_PUBLIC_IPS`。受保护的入口包括 `POST /deploy`、`POST /rollback`、`GET /deployments`、`GET /deployments/{deployment_id}` 与 `GET /readyz`。

## Stripe Connect 结算

演示流程无需结算。默认网关适配器使用 HTTP。已授权环境若需 Stripe SDK，可设置 `SEO_AD_BOT_BILLING_GATEWAY_STRIPE_ADAPTER=stripe_sdk` 并由密钥管理器提供 `SEO_AD_BOT_BILLING_GATEWAY_STRIPE_SECRET_KEY`。[服务端](apps/api/seo_ad_autopilot/service.py)要求 `destinationType=connected_account`，`destinationRef` 填入关联账户，`metadata.idempotencyKey` 使用不超过 255 个字符的稳定值。受阻或失败时，重试前先核对原操作和服务商记录。实际结算以服务商账户为准。

## 维护与后续工作

查看[主分支历史](https://github.com/lilinping/seo-ad-autopilot/commits/main/)和 [CI 配置](.github/workflows/)以确认所用版本。规划变更前先看[开发待办](TODO_NEXT.md)。规模化浏览器抓取、共享队列与存储、可观测性、模型路由、截图容量、结算渠道、实验和域名切换都需在目标环境验证。

## 许可、致谢与引用

使用 [MIT 许可](LICENSE)。基于 [FastAPI](https://fastapi.tiangolo.com/)、[Next.js](https://nextjs.org/) 和 [Playwright](https://playwright.dev/) 构建。

引用请用 [CITATION.cff](CITATION.cff) 或 GitHub 的 **Cite this repository**，注明版本标签或 `git rev-parse HEAD` 给出的提交号。引用命令行结果时，请附上对应版本的[实现](seo_ad_cli.py)链接。
