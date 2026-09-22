# 审查 · Sprint 1 实现自审（2026-09-15）

类型：开发者自审。

## 范围

`src/flowjudge/` 相对规格 `docs/superpowers/specs/2026-09-15-flowjudge-design.md` §5–§9。

## 检查单

| 项 | 结论 |
|---|---|
| 置信度默认：`n < 8` ⇒ insufficient | 通过。`classify(5,5)==insufficient`，`classify(8,8)==high` |
| Naive 未污染 Judge | 通过。`baseline/naive.py` 不调用 `classify`，S1 一正一误 |
| 三路优先级：breaking > inconclusive > compatible | 通过。`overall()` |
| 新字段不单独 inconclusive | 通过。S3 新增 `avatar` → compatible |
| capture 不 import infer/judge | 通过。`tests/test_nfr_imports.py` |
| 脱敏在 ingest，不在 addon | 通过。addon 只 dump；S5 在 CLI ingest |
| 退出码 0/1/2 | 通过。`tests/test_cli_s1.py` |
| 未把「生成测试」写成创新 | 通过。generate 仅骨架，README / 规格均写明创新是三路判定 |

## 问题

- 无 blocking。HTML 报告已扩成调试页。addon 单测不启动代理（TD-001）。

## 测试证据

当时 Sprint 1：`27 passed in 0.08s`。后续全量：`41 passed`。
