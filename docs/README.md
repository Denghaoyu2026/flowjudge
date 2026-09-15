# 课程过程证据目录

对照老师时间规划。所有活动必须进 Git 提交，禁止期末补周报。

## 对照表（截图条目 → 本仓库文件）

| 时间规划要求 | 本仓库位置 | 当前状态 |
|---|---|---|
| 冲刺 1：开发用户故事 | [`docs/requirements/user-stories.md`](requirements/user-stories.md) | Sprint 1–3 故事已写并实现（US-10/US-11 部分） |
| 冲刺 1：绘制架构以解决非功能问题 | [`docs/architecture/overview.md`](architecture/overview.md)、[`docs/architecture/nfr-decisions.md`](architecture/nfr-decisions.md) | 分层图 + ADR-001/002 |
| 需求 | [`docs/requirements/backlog.md`](requirements/backlog.md)、[`docs/superpowers/specs/2026-09-15-flowjudge-design.md`](superpowers/specs/2026-09-15-flowjudge-design.md) | 规格锁死算法；backlog 跟踪条目 |
| 编码 | `src/flowjudge/`，计划 [`docs/superpowers/plans/2026-09-15-flowjudge-sprint1.md`](superpowers/plans/2026-09-15-flowjudge-sprint1.md) | Sprint 1 落地；Sprint 2/3 可仓库完成项已提前 |
| 测试 | `tests/`，本机 Windows 命令 `.\.venv\Scripts\python.exe -m pytest -q` | 41 passed |
| 审查 | [`docs/reviews/`](reviews/) | S1/S2/S3 实现自审 |
| 识别/跟踪/解决技术债务 | [`docs/tech-debt.md`](tech-debt.md) | TD-003 closed；TD-004 partial；TD-002/007 open |
| 冲刺 2：Sprint 1 + 代码质量活动 | [`docs/sprints/sprint-2-activities.md`](sprints/sprint-2-activities.md) | 误报案例、跨 endpoint、白名单、请求 breaking、分层锁 |
| 冲刺 3：自动化测试、调试、维护 | [`docs/sprints/sprint-3-activities.md`](sprints/sprint-3-activities.md) | generate CLI、调试报告、fixtures 对照表 |
| 项目总结 | [`docs/reports/final-report.md`](reports/final-report.md) | 期末正文已写；大纲仅作索引 |
| 演示、报告撰写 | [`docs/reports/demo-and-video.md`](reports/demo-and-video.md)、[`docs/guides/walkthrough.md`](guides/walkthrough.md)、[`docs/reports/screenshots/`](reports/screenshots/) | 演示脚本 + playwright 截图 |
| 每周活动作为证据 | [`docs/weekly/`](weekly/) | W00–W13 均有五段 |
| 期末报告中的活动报告 | [`docs/reports/activity-report.md`](reports/activity-report.md) | 由 weekly 汇总 |

## 周报怎么用

每周五（或该周最后一次提交）更新对应 `docs/weekly/Wxx.md` 五段：**计划 / 完成 / 测试证据 / 审查 / 技术债务**。
