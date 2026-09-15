# 架构总览（解决非功能问题）

对应时间规划：「绘制架构以解决非功能问题」。NFR 决策正文见 [`nfr-decisions.md`](nfr-decisions.md)。

## 运行时：两个进程

```
┌──────────────────────────┐     不得同步分析
│  开发者 HTTP 客户端       │
└────────────┬─────────────┘
             │ HTTP
             ▼
┌──────────────────────────┐
│ Capture 进程              │  mitmproxy addon
│ FlowDumpAddon.response() │  只 append data/flows/*.jsonl
└────────────┬─────────────┘     gitignore，含原始密钥
             │ 事后、另一进程
             ▼
┌──────────────────────────┐
│ flowjudge CLI 进程        │
│ ingest → Sanitize         │  唯一入库入口
│ infer  → 契约+evidence    │
│ snapshot → SQLite         │
│ judge / baseline / report │
└──────────────────────────┘
```

**NFR-1 拦截时延：** 代理 hook 尽快返回。推断、判定、SQLite 禁止出现在 capture 包。验收：`tests/test_nfr_imports.py`。

**NFR-2 隐私：** 原始 flow 永不提交。可提交的只有脱敏快照与报告。验收：S5。

## 模块边界

```
flowjudge.capture  ──x──►  infer / judge     （禁止）
flowjudge.sanitize ──►  infer / store        （唯一入口）
flowjudge.infer    ──►  models
flowjudge.judge    ──►  models（只读快照）
flowjudge.baseline ──►  models（实验对照，不进默认 CLI 判定语义）
flowjudge.store    ──►  SQLite
flowjudge.cli      ──►  上述各层
```

## 为何这样切

| 非功能问题 | 架构手段 | 若不这样 |
|---|---|---|
| 代理拖慢开发流量 | 采集与分析分进程 | 每次 JSON 展开都加在请求路径上 |
| 密钥进 Git 洗不掉 | Sanitize 先于 Store | 先入库再删日志会漏 |
| 判定不可复现 | Judge 只读快照 | 边采边判，fixtures 锁不住 |
| 把 Naive 误报当成产品行为 | baseline 独立包 | 三路判定被 100% 出现率污染 |
