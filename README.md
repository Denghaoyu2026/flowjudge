# FlowJudge

面向不完整开发流量的 API 破坏性变更检测与契约回归工具。

开发者在本地调 HTTP JSON API 时，工具从流量推断带证据的契约快照，并在版本之间给出三种判定：

- **breaking**：高置信必填字段消失或类型不兼容
- **compatible**：合法演进（例如新增可选字段）
- **inconclusive**：样本不足，拒绝误报为破坏性变更

这不是爬虫，也不是给普通人用的网站。采集默认只针对开发者自己的流量文件或本机代理。

## 创新点（报告用一句话）

现有流量→OpenAPI 工具把「样本里每次都出现」当成必填，可选字段会大量误报。FlowJudge 给每个字段支持度，只对高置信部分判 Breaking，并用旧流量证据解释失败。

仓库路径（本机 Windows）：`D:\kuangke\flowjudge`

## 快速开始

这台 Windows 没有 Docker。演示和测试走仓库内 `.venv`，在 **PowerShell** 里执行。不要用 cmd 敲 `docker compose`（本机没有这个命令）。

```powershell
cd D:\kuangke\flowjudge
.\.venv\Scripts\Activate.ps1
pytest -q
flowjudge --help
```

若尚未创建 `.venv`：

```powershell
cd D:\kuangke\flowjudge
python -m venv .venv
.\.venv\Scripts\python -m pip install -U pip setuptools wheel -i https://mirrors.aliyun.com/pypi/simple --trusted-host mirrors.aliyun.com
.\.venv\Scripts\python -m pip install --no-build-isolation -e ".[dev]" -i https://mirrors.aliyun.com/pypi/simple --trusted-host mirrors.aliyun.com
```

本机访问 `pypi.org` 会超时，清华源会 403，用阿里云源。`--no-build-isolation` 避免构建环境再去拉 `setuptools`。

实机演示逐步命令：`docs/guides/walkthrough.md`（PowerShell）。

本机 mitmproxy 采集（Sprint 1 末可选）：venv 需安装 extra `capture`。单测不启动代理，不依赖该 extra。

## 文档

过程证据总表（对照课程时间规划）：`docs/README.md`

- 实机演示流程（对着做完）：`docs/guides/walkthrough.md`
- 用户故事：`docs/requirements/user-stories.md`
- 架构 / NFR：`docs/architecture/overview.md`、`docs/architecture/nfr-decisions.md`
- 每周活动报告：`docs/weekly/`（W00–W13）
- 期末正文：`docs/reports/final-report.md`
- 期末活动报告汇总：`docs/reports/activity-report.md`
- 设计规格：`docs/superpowers/specs/2026-09-15-flowjudge-design.md`
- Sprint 1 实现计划：`docs/superpowers/plans/2026-09-15-flowjudge-sprint1.md`
- 13 周路线图：`docs/sprints/13-week-roadmap.md`
- Git 过程证据：`docs/process/github-evidence.md`

## 许可

课程作业仓库，未单独声明许可证前仅供该课程使用。
