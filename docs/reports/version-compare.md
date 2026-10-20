# API 版本对照（精确率 / 召回率）

把 `breaking` 当正类。`inconclusive` 计为 not_breaking：拒绝误报，不抢召回。

| 场景 | 真值 | Naive | FlowJudge |
|---|---|---|---|
| S1 可选 email n=5 | not_breaking | breaking | not_breaking |
| S2 删除 email n=20 | breaking | breaking | breaking |
| S3 新增 avatar | not_breaking | not_breaking | not_breaking |
| S4 id 类型破坏 | breaking | breaking | breaking |
| S6 n=7 仍不足 | not_breaking | breaking | not_breaking |
| S6 n=8 达阈值 | breaking | breaking | breaking |
| S7 请求新增 coupon | breaking | not_breaking | breaking |

| 方法 | TP | FP | TN | FN | 精确率 | 召回率 |
|---|---|---|---|---|---|---|
| Naive | 3 | 2 | 1 | 1 | 0.60 | 0.75 |
| FlowJudge | 4 | 0 | 3 | 0 | 1.00 | 1.00 |

S1 / S6(n=7) 是 Naive 误报、FlowJudge 正确拒绝的主对照。S7 请求新增必填是 Naive 漏报（基线只看旧响应字段）。
