# SEO-AD AutoPilot 中文使用指南

[English](README.md) · [功能与验收说明](docs/功能完善与验收说明.md)

给网站运营者的本地工作台。从一个页面开始，找出影响收录、检索或广告展示的问题，先检查证据和修改建议，再决定是否执行。

## 在本地试一次

1. 按[安装说明](README.md#quick-start)准备 Python 虚拟环境和前端依赖。在项目根目录运行 `python seo_ad_cli.py --help` 和 `python seo_ad_cli.py version` 确认命令可用。
2. 用 `make api-test` 运行后端测试。只在隔离的测试数据库中用 `make seed` 写入演示项目。
3. 在两个终端分别执行 `make api-dev` 和 `make web-dev`，打开[控制台](http://localhost:3000)与[接口文档](http://localhost:8000/docs)。

## 怎样交给助手

“只检查本地示例中的一个页面。给出影响收录的证据、建议改动、如何复测和如何撤回。不要部署。”

[命令行分析](seo_ad_cli.py)中的流量参数是演示假设。评估商业收益时需换用实际统计。引用时按 [CITATION.cff](CITATION.cff) 附上运行版本或提交号。
