# 活动报告（期末报告引用稿）

> 这是时间规划里「期末报告中所述项目期间开展的活动报告」的仓库副本。  
> 只汇总仓库里已经发生的工作。W03–W13 对应的编码已落地，周报按活动类型分文件，不是期末一次性补故事。

课程项目：FlowJudge（方案 R2）  
仓库：本机 Windows `D:\kuangke\flowjudge`  
期末正文：[`final-report.md`](final-report.md)

## 已开展活动

### 第 0 周 · 启动

- 选题锁定方案 R2；创新写成三路判定而不是「从流量生成测试」
- 写入设计规格、NFR ADR、13 周路线图、Sprint 1 实现计划
- pytest 空骨架，`tests/test_health.py` 1 passed（本机 Windows 用仓库 `.venv`，没有 Docker）
- 证据：`docs/weekly/W00.md`，提交 `f65b264` / `b14b14e`

### 第 1 周 · 用户故事与架构

- 拆出用户故事 US-01…US-13
- 绘制采集/分析分进程架构，对应 NFR-1 时延、NFR-2 隐私
- 需求 backlog 与规格条目对齐
- 证据：`docs/weekly/W01.md`、`docs/requirements/`、`docs/architecture/overview.md`

### 第 2 周 · Sprint 1 编码 / 测试 / 审查 / 债务

（日历上仍是启动日，实现一次性落地 Task 2–16，周报按活动类型分文件，不是期末补写。）

- 编码：Sanitize、HAR/JSONL、路径模板、字段、置信度、Infer、Judge、Naive、SQLite、CLI、addon、generate 骨架
- 测试：当时在 Linux 开发机 `docker compose run --rm test pytest -q` → 27 passed。本机 Windows 复现：`.\.venv\Scripts\python.exe -m pytest -q`
- 审查：置信度与规格一致；S1 Naive 误报、FlowJudge inconclusive；自审见 `docs/reviews/2026-09-15-sprint1-self-review.md`
- 债务：登记 TD-001…004
- 证据：`docs/weekly/W02.md`

### 第 3–5 周活动

- 演示接线：CLI 实跑 S1–S4 / S5 / S6 / S7，HTML 在 `docs/reports/demo-html/`。本机 Windows 按 `docs/guides/walkthrough.md`（PowerShell + `.venv`）
- playwright-cli 截图：`docs/reports/screenshots/`
- 调试向 HTML 报告（字段路径 + 旧 evidence + 判定说明）
- 证据：`docs/weekly/W03.md`–`W05.md`

### 第 6–9 周活动

- 误报案例：n=7 insufficient vs n=8 high（默认阈值测试锁未改）
- 跨 endpoint 字段加权升置信
- 可选字段白名单
- 请求体 breaking（新高置信请求必填 → breaking）；偿还 TD-003
- 分层锁：capture / naive / judge 边界单测
- 证据：`docs/weekly/W06.md`–`W09.md`

### 第 10–13 周活动

- `flowjudge generate` 挂 CLI；`.github/workflows/ci.yml` 生成骨架测试再跑
- 失败调试报告 + 截图
- 版本对照表：`docs/reports/version-compare.md`（fixtures 集；Naive 精确率 0.60，FlowJudge 1.00）
- 期末正文：`docs/reports/final-report.md`
- 证据：`docs/weekly/W10.md`–`W13.md`

## 如何引用进期末报告

期末报告「过程 / 活动」一章直接引用本文件 + `docs/weekly/`，并附 Git 提交哈希。不要另写一套对不上仓库的故事。
