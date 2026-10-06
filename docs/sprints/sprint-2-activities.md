# 冲刺 2 活动清单（第 6–9 周）

时间规划：**Sprint 1 + 代码质量中的活动**。编码于 2026-09-15 落地。

## 继承 Sprint 1

- 继续每周五段周报
- 继续跟踪 `docs/tech-debt.md`
- 不改规格默认判定语义；阈值可配置但测试锁默认

## 代码质量活动

| 活动 | 用户故事 | 产出 |
|---|---|---|
| 误报案例集与阈值配置 | US-06 | n=7/n=8 fixtures；默认测试仍锁 n=8 |
| 跨 endpoint 字段支持度加权 | US-07 | infer 层加权，Judge 语义不变 |
| 可选字段白名单 | US-08 | 声明文件 + `judge --optional` |
| 请求体 breaking | US-09 | 新增高置信请求必填 → breaking（TD-003 closed） |
| 分层 / 覆盖率 / 循环依赖 | US-10 | 分层源码锁已有；覆盖率门槛 TD-007 |
| 偿还 TD-002、TD-003 | 债务 | TD-003 已还；TD-002 slug 仍 open |

## 审查

实现自审：`docs/reviews/2026-09-15-sprint2-early-self-review.md`。对照表见 `docs/reports/version-compare.md`。
