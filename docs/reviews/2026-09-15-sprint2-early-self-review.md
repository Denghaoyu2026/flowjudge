# 审查 · Sprint 2 自审（2026-09-15）

类型：开发者自审。

## 范围

US-06…US-10 相对规格 §4 Sprint 2、§6 默认语义。

## 检查单

| 项 | 结论 |
|---|---|
| 默认 n&lt;8 测试锁 | 通过。`classify(7,7)==insufficient`，`classify(8,8)==high` |
| Naive 仍独立 | 通过。S1/S6n7 Naive=breaking，FlowJudge=inconclusive |
| 请求 breaking 不改响应规则 | 通过。S2/S4 仍 breaking；删除请求字段不 breaking |
| 白名单显式 | 通过。无文件时 S2 仍 breaking |
| 跨 endpoint 加权在 infer | 通过。单路径 n=5 仍 insufficient，除非另一路径合并 |
| 未把生成测试当创新 | 通过 |

## 问题

- 无 blocking。TD-002 slug 未做。覆盖率门槛未做（TD-007）。

## 测试证据

`.\.venv\Scripts\python.exe -m pytest -q` → `41 passed`。本机 Windows 没有 Docker。
