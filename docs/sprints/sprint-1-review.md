# Sprint 1 实现核对

日期：2026-09-15  
说明：Sprint 1 实现已在仓库可跑。自审见 `docs/reviews/2026-09-15-sprint1-self-review.md`。

## 验收场景

| 场景 | 结果 |
|---|---|
| S1 可选字段误报 | Naive=`breaking`，FlowJudge=`inconclusive`（n=5 < 8） |
| S2 真破坏 | FlowJudge=`breaking`，`email.old_evidence.occurrences == 20` |
| S3 兼容演进 | FlowJudge=`compatible`（新增 `avatar`） |
| S4 类型破坏 | FlowJudge=`breaking`（`id` number → string） |
| S5 脱敏 | `ingest fixtures/s5_secret.har` 产物不含 `secret-token-xyz` |
| S6 分层 | `src/flowjudge/capture/` 源码不含 `flowjudge.infer` / `flowjudge.judge` |

## 测试证据

```powershell
cd D:\kuangke\flowjudge
.\.venv\Scripts\python.exe -m pytest -q
# 41 passed
```

Sprint 1 冻结时为 27 passed；41 含 2026-09-15 的 Sprint 2/3 测试。

CLI 对照（`tests/test_cli_s1.py`）：`judge` 退出码 2（inconclusive），`baseline` 退出码 1（breaking）。

过程材料：活动报告 `docs/weekly/W02.md`、汇总 `docs/reports/activity-report.md`；自审 `docs/reviews/2026-09-15-sprint1-self-review.md`；讲解稿 `docs/guides/walkthrough.md`；期末正文 `docs/reports/final-report.md`。
