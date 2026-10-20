# 项目总结 / 期末报告大纲

正文已写：[`final-report.md`](final-report.md)。本文件只保留章节索引。

1. **背景** — 联调才发现接口破坏；Pact/OpenAPI 写不起；流量推断把样本当必填。
2. **相关工作** — mitmproxy2swagger、Optic；Habib et al. JSON Schema inclusion（假定 schema 正确）。
3. **挑战** — 不完整开发流量；可选字段误报 vs 真删除漏报。
4. **方案** — 分进程采集；Sanitize 入口；evidence + 三路判定；Naive 对照。
5. **评估** — S1–S7；fixtures 精确率/召回率表。
6. **过程反思** — 引用 `activity-report.md` 与每周五段周报；TDD、债务、自审。
7. **附录** — 架构图、用户故事、债务账本、演示命令与截图。
