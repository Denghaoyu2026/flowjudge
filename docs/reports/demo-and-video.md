# 演示与报告撰写

时间规划冲刺 3 条目。实机逐步命令以 [`docs/guides/walkthrough.md`](../guides/walkthrough.md) 为准：本机 Windows 没有 Docker，在 PowerShell 激活 `.venv` 后从第 0 步做到结束检查单即演示结束。

## 演示（检查单摘要）

1. `cd D:\kuangke\flowjudge` 后 `.\.venv\Scripts\Activate.ps1`（不要执行 `docker compose`）
2. `pytest -q`（41 passed）
3. S5 ingest，产物无 `secret-token-xyz`
4. S1：`judge` 退出码 2，`baseline` 退出码 1；打开 `data/s1.report.html`
5. `src/flowjudge/capture/` 不含 `flowjudge.infer` / `flowjudge.judge`
6. S2 breaking（n=20）；加 `--optional` 后 compatible
7. S3 compatible；S4 类型 breaking；S6 n=7 inconclusive / n=8 breaking
8. S7 请求新增 coupon：FlowJudge breaking，Naive compatible
9. `flowjudge generate` 骨架能跑；`flowjudge compare` 表 Naive 0.60/0.75 vs FlowJudge 1.00/1.00

本地预览：

```powershell
python -m http.server 8765 --directory docs\reports\demo-html
```

截图（playwright-cli，2026-09-15）：

| 文件 | 内容 |
|---|---|
| [`screenshots/01-index.png`](screenshots/01-index.png) | 演示索引 |
| [`screenshots/02-s1-inconclusive.png`](screenshots/02-s1-inconclusive.png) | S1 inconclusive + n=5 证据 |
| [`screenshots/03-s2-breaking.png`](screenshots/03-s2-breaking.png) | S2 真破坏 |
| [`screenshots/04-s2-whitelisted.png`](screenshots/04-s2-whitelisted.png) | S2 白名单后 compatible |
| [`screenshots/05-s3-compatible.png`](screenshots/05-s3-compatible.png) | S3 兼容演进 |
| [`screenshots/06-s4-type-break.png`](screenshots/06-s4-type-break.png) | S4 类型破坏 |
| [`screenshots/07-s6-n7-inconclusive.png`](screenshots/07-s6-n7-inconclusive.png) | S6 n=7 inconclusive |
| [`screenshots/08-s6-n8-breaking.png`](screenshots/08-s6-n8-breaking.png) | S6 n=8 breaking |
| [`screenshots/09-s7-request-breaking.png`](screenshots/09-s7-request-breaking.png) | S7 请求新增必填 |
| [`screenshots/10-version-compare.png`](screenshots/10-version-compare.png) | Naive vs FlowJudge 对照表 |

HTML 源：[`demo-html/`](demo-html/)。
