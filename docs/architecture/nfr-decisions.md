# 架构决策记录：非功能需求

分层总图见 [`overview.md`](overview.md)。

## ADR-001 代理进程与分析进程分离

- 状态：已采纳
- 对应 NFR-1：拦截时延
- 上下文：开发者把 mitmproxy 串在本地 HTTP 链路上。若在 addon 里做 JSON 展开、路径模板、SQLite 写入，会拉长每次请求。
- 决策：Capture 只把 flow 追加写入 `data/flows/`（gitignore）。Infer / Judge / Store 由 `flowjudge` CLI 在另一进程运行。
- 备选：代理内同步分析 — 拒绝，因为无法保证时延，也违反「采集与判定断开」的可测试性。
- 验收：capture 包不得 import infer/judge。

## ADR-002 脱敏是入库唯一入口

- 状态：已采纳
- 对应 NFR-2：隐私，密钥不得进 Git
- 上下文：HAR/mitmproxy 原始记录含 Authorization、Cookie、密码字段。若先存再洗，Git 历史洗不干净。
- 决策：`ingest` 必须经过 Sanitize 才能产出可提交文件与 SQLite 快照。`data/flows/` 永不提交。默认敏感键见规格 §7。
- 备选：约定「不要提交 raw」— 拒绝，人会忘。
- 验收：S5 固定 fixture，产物中不得出现原始 token。
