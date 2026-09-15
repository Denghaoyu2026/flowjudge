# 用户故事

用户：写 HTTP JSON API 的后端开发者，以及做回归 / 代码审查的人。  
形态：CLI + 本地 HTML 报告。不是给普通人用的网站。

完成定义（每条故事）：失败测试先写 → `.\.venv\Scripts\python.exe -m pytest -q` 通过 → 周报留下命令摘要 → 新债务写入 `docs/tech-debt.md`。本机 Windows 没有 Docker。

## Sprint 1（第 2–5 周）

### US-01 脱敏摄入流量
作为开发者，我能把 HAR 或 JSONL 交给 `flowjudge ingest`，得到脱敏 JSONL，以便密钥不会进 Git。  
验收：S5，`secret-token-xyz` 不出现在产物里。  
状态：已完成（W02）

### US-02 带证据的字段契约
作为开发者，我能从脱敏流量推断 endpoint 字段契约，看到 presence、types、confidence、evidence。  
验收：S1 旧快照 `email.confidence == insufficient` 且 `presence == 1.0`。  
状态：已完成（W02）

### US-03 三路判定
作为开发者，我能对两个快照（或快照 vs 单条新响应）得到 `breaking` / `compatible` / `inconclusive`，失败能指到旧流量证据。  
验收：S1 inconclusive、S2 breaking、S3 compatible、S4 breaking。  
状态：已完成（W02）

### US-04 报告与 Naive 对照
作为开发者，我能生成 HTML 报告，并用同一 fixtures 跑 Naive 基线，以便向审查者证明「不是红绿两档」。  
验收：S1 上 Naive 退出码 1、FlowJudge 退出码 2；报告含 `inconclusive`。  
状态：已完成（W02）

### US-05 代理只落盘
作为开发者，我能把 mitmproxy 串在本地链路，addon 只把原始 flow 追加到 `data/flows/`（gitignore），分析在另一进程。  
验收：S6，capture 源码不出现 `flowjudge.infer` / `flowjudge.judge`。  
状态：已完成。addon 只落盘；单测不启动代理（TD-001）

## Sprint 2（第 6–9 周）

### US-06 降误报
作为开发者，我能对 Naive 会误报、本工具不应误报的案例收紧判定，而不改规格默认阈值的测试锁。  
状态：提前完成（2026-09-15）；n=7/n=8 fixtures 锁默认阈值

### US-07 跨 endpoint 升置信
作为开发者，当同一字段（如 `user.email`）在多条路径出现时，我希望支持度被加权，以免单路径样本不足一直 inconclusive。  
状态：提前完成（2026-09-15）；infer 合并多样本后再 classify

### US-08 声明可选字段
作为开发者，我能白名单明确可选的字段，避免合法缺席被当成疑似必填。  
状态：提前完成（2026-09-15）；`judge --optional`

### US-09 请求体破坏
作为开发者，当新版本给请求新增高置信必填字段时，工具应判 breaking（破坏客户端）。  
状态：提前完成（2026-09-15）；TD-003 closed

### US-10 工具自身质量
作为维护者，我能看到分层测试、覆盖率门槛和循环依赖检查，用本工具的工程纪律约束本工具。  
状态：部分完成；分层源码锁已有，覆盖率门槛仍 TD-007

## Sprint 3（第 10–13 周）

### US-11 契约测试进 CI
作为开发者，我能从快照生成 pytest 并在 CI 里跑。  
状态：CLI + GitHub Actions 已挂；生成体仍是 `pass`（TD-004 partial）

### US-12 失败调试
作为开发者，判定失败时我能看到字段路径、旧 evidence、新 body 摘录、以及为何不是 inconclusive。  
状态：提前完成 HTML 调试页与截图；整包新 body 原文仍可加强

### US-13 版本对照表
作为审查者，我能看到 2–3 个 API 版本对上的精确率 / 召回率。  
状态：已完成。对照输入是本仓库 fixtures（S1–S4、S6、S7）
