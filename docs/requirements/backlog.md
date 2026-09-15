# 需求 backlog

规格是语义锁：`docs/superpowers/specs/2026-09-15-flowjudge-design.md`。本表只跟踪条目状态，不改判定规则。

| ID | 来源 | 描述 | Sprint | 状态 |
|---|---|---|---|---|
| REQ-01 | 规格 §5 / US-01 | HAR/JSONL 读取，ingest 必须 Sanitize | 1 | 完成 |
| REQ-02 | 规格 §7 / US-01 | 默认敏感键打码；`data/flows/` gitignore | 1 | 完成 |
| REQ-03 | 规格 §6.1 / US-02 | 路径模板 uuid/int/hash | 1 | 完成 |
| REQ-04 | 规格 §6.2–6.3 / US-02 | 字段展开 + 默认置信度（n&lt;8 ⇒ insufficient） | 1 | 完成 |
| REQ-05 | 规格 §6.4 / US-03 | 三路判定，breaking 优先，失败带 old_evidence | 1 | 完成 |
| REQ-06 | 规格 §6.5 / US-04 | Naive 基线独立模块，S1 必须误报 | 1 | 完成 |
| REQ-07 | 规格 §8 / US-04 | CLI 与退出码 0/1/2 | 1 | 完成 |
| REQ-08 | 规格 §7 NFR-1 / US-05 | capture 不得 import infer/judge | 1 | 完成 |
| REQ-09 | 规格 §9 | fixtures S1–S6 | 1 | 完成 |
| REQ-10 | 规格 §4 Sprint 2 | 跨 endpoint 加权、可选声明、请求 breaking | 2 | 提前完成（2026-09-15） |
| REQ-11 | 规格 §4 Sprint 2 | 自身分层、覆盖率、债务看板 | 2 | 分层锁完成；覆盖率 TD-007 |
| REQ-12 | 规格 §4 Sprint 3 | generate pytest 进 CI | 3 | CLI/CI 已挂，生成体骨架 |
| REQ-13 | 规格 §4 Sprint 3 | 失败调试报告 + 版本对照实验 | 3 | fixtures 对照完成 |
| REQ-14 | 时间规划 | 每周活动报告进仓库 | 全程 | W00–W13 已写；汇总 `docs/reports/activity-report.md` |
| REQ-15 | 时间规划 | 期末正文 | 3 | `docs/reports/final-report.md` |

非目标（明确不做，避免范围膨胀）：爬外网、gRPC/GraphQL、训练 ML、重写 mitmproxy、完整 OpenAPI 站点、生产 eBPF。
