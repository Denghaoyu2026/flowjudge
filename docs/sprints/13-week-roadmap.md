# 13 周路线图（对齐课程冲刺）

课程日历按老师：Sprint 1 = 第 2–5 周，Sprint 2 = 第 6–9 周，Sprint 3 = 第 10–13 周。本仓库第 0 周只建项目与规格。  
过程文件总表：`docs/README.md`。

## 第 0 周（启动）

- 选题 R2，规格与 Sprint 1 实现计划入库
- 测试骨架（本机 Windows 用仓库 `.venv`）、周报模板、技术债务账本
- 本地 Git 提交作为过程证据；remote 说明见 `docs/process/github-evidence.md`

## Sprint 1 · 第 2–5 周

目标：可演示三路判定 + Naive 对照 + 脱敏 + 分层。  
时间规划原文：**开发用户故事，绘制架构以解决非功能问题；需求、编码、测试、审查、识别/跟踪/解决技术债务。**

| 周 | 用户故事 | 过程证据 |
|---|---|---|
| W1 | 用户故事 + NFR 架构 | `docs/weekly/W01.md`、`docs/requirements/`、`docs/architecture/` |
| W2 | 编码/测试落地 US-01…US-05 | `docs/weekly/W02.md`、`tests/` |
| W3 | 带 confidence 的字段契约（巩固/审查） | `docs/weekly/W03.md` |
| W4 | 两个快照得到三路判定（验收 S1–S4） | `docs/weekly/W04.md` |
| W5 | HTML 报告 + Naive 在 S1 误报 + 正式 review | `docs/weekly/W05.md`、`docs/reviews/` |

对应实现计划：`docs/superpowers/plans/2026-09-15-flowjudge-sprint1.md`。

## Sprint 2 · 第 6–9 周

时间规划原文：**Sprint 1 + 代码质量中的活动。**  
清单：`docs/sprints/sprint-2-activities.md`。

- 跨 endpoint 升置信、可选字段声明、阈值配置
- 请求体 breaking 规则（新增高置信请求必填字段）
- 自身代码质量：分层测试、覆盖率门槛、循环依赖检查
- 误报案例集扩充，更新精确率

## Sprint 3 · 第 10–13 周

时间规划原文：**Sprint 2 + 自动化测试、调试和维护支持中的活动；项目总结；演示、视频、报告撰写。**  
清单：`docs/sprints/sprint-3-activities.md`。

- `flowjudge generate` 产出 pytest，CI 跑契约
- 失败调试页（字段路径 + 旧 evidence + 新 body 摘录）
- 2–3 个 API 版本对照实验表（本仓库 fixtures）
- 期末正文：`docs/reports/final-report.md`
- 演示脚本与截图：`docs/guides/walkthrough.md`、`docs/reports/demo-and-video.md`
- 活动报告：`docs/reports/activity-report.md`（由 weekly 汇总）

## 每项用户故事的完成定义

1. 有失败测试再写实现（TDD）
2. `.\.venv\Scripts\python.exe -m pytest -q` 通过（本机 Windows 没有 Docker）
3. 周报记录命令与结果摘要
4. 新债务写入 `docs/tech-debt.md`，禁止只改代码不记账
