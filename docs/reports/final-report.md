# FlowJudge 项目总结（期末报告正文）

课程项目：研一软件工程工具 · 方案 R2  
正式题目：**面向不完整开发流量的 API 破坏性变更检测与契约回归工具**  
仓库：本机 Windows `D:\kuangke\flowjudge`  
日期：2026-09-15

本文是时间规划「项目总结」对应的期末正文。过程证据见 [`activity-report.md`](activity-report.md) 与 [`docs/weekly/`](../weekly/)。规格锁在 [`docs/superpowers/specs/2026-09-15-flowjudge-design.md`](../superpowers/specs/2026-09-15-flowjudge-design.md)。

---

## 1. 背景

后端开发者改 HTTP JSON 接口时，单元测试常常仍然全绿，联调才发现少字段、改类型、改状态码。Pact 和 OpenAPI 契约测试能拦住这类回归，但要人手维护一份完整、正确的契约；小团队写不起，写了也会漂。

另一条路是从开发流量推断契约（mitmproxy2swagger、Optic）。书写成本下来了，却把「样本里每次都出现」直接当成「协议规定必填」。可选字段前几次碰巧都在，下一次合法缺席就被报成破坏性变更。样本不够时，真删除必填字段也可能漏报。

FlowJudge 面向的是**写接口的人**，形态是 CLI + 本地 HTML 报告，不是给普通人用的网站，也不爬外网。

## 2. 相关工作

| 工作 | 能做什么 | 缺口 |
|---|---|---|
| Pact / Spring Cloud Contract | 消费者驱动的契约测试 | 要先写出契约 |
| OpenAPI + schemathesis 等 | 有文档就能生成测试 | 文档本身要维护 |
| mitmproxy2swagger、Optic | 流量 → 契约 / diff | 把出现率 100% 当必填 |
| Habib et al., ISSTA 2021 | JSON Schema inclusion / subschema 兼容 | **假定 schema 已经正确** |

流量推断出来的 schema 天生带噪声，不能当事实做 schema diff。本工具填的是中间这块：流量不完整时，输出带证据的三路判定，而不是红/绿两档。

## 3. 挑战

1. **不完整开发流量。** 本地联调样本少、分布偏。`n=5` 且每次都有 `email`，统计上不能证明必填。
2. **误报 vs 漏报。** Naive 基线（出现率 100% → 必填）在 S1 / S6(n=7) 误报；真删除（S2，n=20）又必须召回。
3. **失败必须能解释。** 审查者要看到字段路径、旧流量 `occurrences` / `total_samples`、以及为何是 breaking 而不是 inconclusive。
4. **非功能。** 代理不能拖慢开发流量（NFR-1）；密钥不能进 Git（NFR-2）。

非目标（明确不做）：爬外网、gRPC/GraphQL、训练模型、重写 mitmproxy、完整 OpenAPI 站点、生产 eBPF。

## 4. 方案

### 4.1 创新点（报告用一句话）

**面向不完整开发流量的兼容性判定：每条字段带支持度（evidence），只对高置信必填触发 Breaking；输出 Breaking / Compatible / Inconclusive 三路结果，失败必须能解释到旧流量证据。**

不是「会录包、会生成测试」。`generate` 只是契约回归骨架。

### 4.2 对照

| 方法 | 行为 |
|---|---|
| Naive | `n ≥ 1` 且 presence=1.0 当必填；新样本缺席 → breaking。没有 inconclusive。 |
| FlowJudge | presence=1.0 **且** `n ≥ 8` 才是高置信必填；`n < 8` 一律 insufficient → inconclusive。 |

主场景 S1：旧流量 5 条都有 `email`，新流量合法没有。Naive → breaking（误报）。FlowJudge → inconclusive。

### 4.3 架构（解决非功能）

采集与分析分进程（ADR-001）。mitmproxy addon 只把原始 flow 追加到 `data/flows/`（gitignore），不 import `infer` / `judge`。`flowjudge ingest` 是另一进程，Sanitize 是入库唯一入口（ADR-002）。默认敏感键见规格 §7。

```
Capture（只落盘）→ Sanitize → Infer → Store
                              ├─ Judge（三路）
                              ├─ Baseline（Naive，独立模块）
                              ├─ Report（HTML 调试页）
                              └─ Generate（pytest 骨架）
```

分层验收：`tests/test_nfr_imports.py`、`tests/test_layers.py`。Naive 不调用 `classify`，不污染 `flowjudge.judge`。

### 4.4 算法（规格 §6，测试锁默认）

路径模板：UUID → `{uuid}`，整段十进制整数 → `{id}`，长度 ≥ 16 的十六进制 → `{hash}`，否则字面量。`v1` 保持字面量。

置信度（`n = total_samples`，`presence = occurrences / n`）：

```
if n < 8:              insufficient
elif presence == 1.0:  high
elif presence >= 0.9:  low
elif presence > 0:     optional
```

判定：high + 缺失 / 类型去 null 后交集为空 → breaking；low + 缺失 → inconclusive；insufficient → inconclusive。总结果 breaking > inconclusive > compatible。新字段是兼容演进。状态码不同视为不同契约。退出码：compatible=0，breaking=1，inconclusive=2。

Sprint 2 起：请求 JSON 以 `$request` 为 path 前缀收集；新版本新增高置信请求必填 → breaking（破坏客户端）。删除请求字段不报 breaking。可选字段可经 `judge --optional` 白名单跳过。同一字段跨 endpoint 出现时，infer 合并样本再 classify，Judge 规则不变。

## 5. 评估

本机 Windows 没有 Docker。命令一律仓库内 `.venv`：`.\.venv\Scripts\python.exe -m pytest -q` 与 `.\.venv\Scripts\flowjudge.exe`，不要往全局环境 pip install。

### 5.1 固定场景

| 场景 | 真值 | FlowJudge | Naive |
|---|---|---|---|
| S1 可选 email n=5 | not_breaking | inconclusive | breaking |
| S2 删除 email n=20 | breaking | breaking（occurrences=20） | breaking |
| S3 新增 avatar | not_breaking | compatible | compatible |
| S4 id number→string | breaking | breaking | breaking |
| S5 Authorization Bearer | 产物无原始 token | ingest 打码为 `***` | — |
| S6 分层 | capture 不分析 | 源码锁通过 | — |
| S6 n=7 / n=8 | 阈值边界 | inconclusive / breaking | breaking / breaking |
| S7 请求新增 coupon | breaking | breaking | compatible（漏报） |

S5 fixture 含 `secret-token-xyz`，ingest 后产物不得出现该串。

### 5.2 精确率 / 召回率（本仓库 fixtures）

正类 = breaking。`inconclusive` 计为 not_breaking：拒绝误报，不抢召回。

| 方法 | TP | FP | TN | FN | 精确率 | 召回率 |
|---|---|---|---|---|---|---|
| Naive | 3 | 2 | 1 | 1 | 0.60 | 0.75 |
| FlowJudge | 4 | 0 | 3 | 0 | 1.00 | 1.00 |

S1 / S6(n=7) 是 Naive 误报。S7 是 Naive 漏报（基线只看旧响应字段）。完整表：[`version-compare.md`](version-compare.md)。这是最小实证集，不是外部开源 API 的生产评估。

### 5.3 测试与演示

```powershell
cd D:\kuangke\flowjudge
.\.venv\Scripts\Activate.ps1
pytest -q
# 41 passed
```

HTML 报告与 playwright-cli 截图：[`demo-html/`](demo-html/)、[`screenshots/`](screenshots/)。讲解命令：[`docs/guides/walkthrough.md`](../guides/walkthrough.md)。

## 6. 过程反思

时间规划要求每周五段周报（计划 / 完成 / 测试证据 / 审查 / 债务）进 Git，禁止期末一次性补故事。本仓库把 Sprint 1–3 能在仓库完成的编码落地，周报按活动类型分文件。活动汇总见 [`activity-report.md`](activity-report.md)。

做得对的：

- 先锁规格再写代码。默认 `n < 8` 由测试锁死，没有为了「更好看的精确率」改阈值。
- TDD：新行为先失败测试。本机 Windows 依赖只走仓库内 `.venv`，不要全局 pip。
- Naive 单独成包，创新点可对照，而不是口说「我们比流量工具更准」。
- Sanitize 先于 Store；capture 禁止分析。两条 NFR 都有 ADR 和测试。

仍开放的工程债见 [`docs/tech-debt.md`](../tech-debt.md)：slug 路径模板（TD-002）、生成测试仍是 `pass`（TD-004）、覆盖率门槛未进 CI（TD-007）。对照实验目前只用仓库 fixtures。

审查材料：[`docs/reviews/`](../reviews/)（实现自审）。用户故事：[`docs/requirements/user-stories.md`](../requirements/user-stories.md)。

## 7. 附录

- 架构图：[`docs/architecture/overview.md`](../architecture/overview.md)
- NFR ADR：[`docs/architecture/nfr-decisions.md`](../architecture/nfr-decisions.md)
- 用户故事 / backlog：[`docs/requirements/`](../requirements/)
- 债务账本：[`docs/tech-debt.md`](../tech-debt.md)
- 演示脚本与截图：[`demo-and-video.md`](demo-and-video.md)
- 过程目录总表：[`docs/README.md`](../README.md)
