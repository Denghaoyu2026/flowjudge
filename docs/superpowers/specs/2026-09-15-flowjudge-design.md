# FlowJudge 设计规格

日期：2026-09-15  
项目路径：`D:\kuangke\flowjudge`  
课程定位：研一软件工程工具课程项目（方案 R2）  
正式题目：**面向不完整开发流量的 API 破坏性变更检测与契约回归工具**

---

## 1. 背景与问题

后端开发者改接口时，单元测试常能通过，联调才发现少字段、改类型、改状态码。Pact / OpenAPI 契约测试有效，但要人手维护完整文档，小团队往往写不起。

从开发流量推断契约（mitmproxy2swagger、Optic）能降低书写成本，但有一个结构性缺陷：

> 把「样本里每次都出现」直接当成「协议规定必填」。  
> 可选字段在前几次请求里碰巧都在，下一次合法缺席就会被报成破坏性变更（误报）。  
> 样本不足时，真删除必填字段也可能漏报。

学术上 JSON Schema inclusion / subschema（Habib et al., ISSTA 2021）能判断两个 schema 是否兼容，但**假定 schema 已经正确**。流量推断出来的 schema 天生带噪声，不能直接当事实做 diff。

FlowJudge 填的是中间这块：在流量不完整、字段时有时无时，输出带证据的三路判定，而不是红/绿两档。

## 2. 用户与非目标

**用户：** 写 HTTP JSON API 的开发者、做回归测试和代码审查的人。

**形态：** CLI + 本地 HTML 报告（Sprint 3 可加极简本地网页）。不是手机 App，不是爬虫，不访问第三方站点。

**非目标（明确不做）：**

- 爬取外部网站
- gRPC / GraphQL / 二进制协议（第一期只做 HTTP JSON）
- 训练机器学习模型
- 重写 mitmproxy
- 生成完整 OpenAPI 文档网站
- 生产集群 eBPF 采集

## 3. 核心贡献（必须写进报告的创新）

不是「会录包、会生成测试」。贡献是：

**面向不完整开发流量的兼容性判定：每条字段带支持度（evidence），只对高置信必填触发 Breaking；输出 Breaking / Compatible / Inconclusive 三路结果，失败必须能解释到旧流量证据。**

对照实验是验收的一部分，不是装饰：

| 方法 | 行为 |
|---|---|
| 基线 Naive | 某字段在旧样本中出现率 = 100% 则视为必填；新样本缺席 → Breaking |
| FlowJudge | 出现率 = 100% 且样本数达标才视为高置信必填；否则 Inconclusive 或 Optional |

## 4. 范围按冲刺切分

### Sprint 1（第 2–5 周）— 必须可演示

- 从 HAR 或 JSONL 流量文件加载请求/响应（不依赖老师现场开浏览器）
- mitmproxy addon：只把流量异步落到 `data/flows/`（gitignored）
- 脱敏后再进入证据库
- 路径模板化（`/users/1` → `/users/{id}`）
- 推断带 evidence 的字段契约，打快照
- 三路判定：快照 vs 快照、快照 vs 单条新响应
- CLI：`ingest / infer / snapshot / judge / report`
- Naive 基线同输入可跑，便于对照
- 一个可变 demo API + 固定 fixtures
- 仓库开始记录 weekly / tech-debt / ADR

### Sprint 2（第 6–9 周）— 代码质量 / 误报治理

- 调置信阈值，减少 Naive 会误报、本工具不应误报的案例
- 跨 endpoint 的字段支持度加权（同一 `user.email` 在多个路径出现则升置信）
- 白名单 / 明确声明的可选字段
- 工具自身分层、测试覆盖、债务看板（dogfooding）

### Sprint 3（第 10–13 周）— 自动化测试、调试、维护

- 从快照生成 pytest 契约测试，可进 CI
- 失败调试报告：旧证据、新响应、字段路径、为何不是 Inconclusive
- 快照随 Git 版本演进的维护报告
- 2–3 个开源/自建 API 版本对上的精确率/召回率表

## 5. 架构

四层断开，禁止在代理进程里做推断或判定。

```
[开发者 HTTP 客户端]
        │  HTTP
        ▼
[Capture] mitmproxy addon
        │  只写原始 flow 文件（gitignored）
        ▼
[Sanitize] 密钥/Cookie/password 打码
        │  只有脱敏后的记录可以进仓库/SQLite
        ▼
[Infer]  路径模板 + 字段 evidence + 置信度
        │
        ▼
[Store]  SQLite 快照（契约事实 + 证据）
        │
        ├─► [Judge]   Breaking / Compatible / Inconclusive
        ├─► [Generate] pytest 测试（Sprint 3 为主，Sprint 1 出最小骨架）
        └─► [Report]  HTML / CLI 解释失败
```

### 5.1 模块与文件职责

| 包 | 职责 |
|---|---|
| `flowjudge.capture` | mitmproxy addon、HAR/JSONL 读取。不推断。 |
| `flowjudge.sanitize` | 默认敏感键脱敏。原始 flow 不得传入 Infer。 |
| `flowjudge.infer` | 路径模板、字段遍历、evidence、置信度。 |
| `flowjudge.judge` | 三路判定。只读快照与新样本。 |
| `flowjudge.baseline` | Naive 基线，实验对照用，不在生产 CLI 默认路径。 |
| `flowjudge.store` | SQLite 读写快照。 |
| `flowjudge.report` | 文本 + HTML 报告。 |
| `flowjudge.generate` | 由快照生成 pytest。 |
| `flowjudge.cli` | Typer CLI。 |

### 5.2 关键数据模型（实现必须与此一致）

```python
from dataclasses import dataclass
from typing import Literal

Confidence = Literal["high", "low", "optional", "insufficient"]
Verdict = Literal["breaking", "compatible", "inconclusive"]

@dataclass(frozen=True)
class EndpointKey:
    method: str          # 大写 GET/POST/...
    path_template: str   # /users/{id}
    status: int          # HTTP 状态码，契约按状态分组

@dataclass(frozen=True)
class FieldEvidence:
    path: tuple[str, ...]
    occurrences: int
    total_samples: int
    types: frozenset[str]
    example_values: tuple[str, ...]  # 已脱敏、截断到 32 字符，最多 3 个

@dataclass(frozen=True)
class InferredField:
    path: tuple[str, ...]
    presence: float
    types: frozenset[str]
    confidence: Confidence
    evidence: FieldEvidence

@dataclass(frozen=True)
class ContractSnapshot:
    snapshot_id: str
    endpoint: EndpointKey
    sample_count: int
    fields: tuple[InferredField, ...]
    created_at: str  # ISO-8601 UTC

@dataclass(frozen=True)
class Judgment:
    verdict: Verdict
    endpoint: EndpointKey
    field_path: tuple[str, ...] | None
    reason: str
    old_evidence: FieldEvidence | None
    new_types: frozenset[str] | None
```

`path` 约定：对象键用字符串；数组元素用 `"*"`。例如 `{"items":[{"id":1}]}` 中 `id` 的 path 是 `("items", "*", "id")`。

## 6. 算法（锁定，实现不得擅自改语义）

### 6.1 路径模板

对 URL path 按 `/` 分段，去掉 query。规则按顺序：

1. 整段匹配 UUID（含连字符的 8-4-4-4-12）→ `{uuid}`
2. 整段为十进制整数 → `{id}`
3. 整段为长度 ≥ 16 的十六进制 → `{hash}`
4. 否则保留字面量

`/api/v1/` 中的 `v1` 是字面量，不得变成 `{id}`（因为规则 2 只匹配「整段都是整数」，`v1` 不是）。

### 6.2 字段收集

只分析 `Content-Type` 含 `json` 的响应 body。请求 body 在 Sprint 1 也收集，但判定默认**只对响应**做破坏性检查（请求破坏性规则留到 Sprint 2：新增必填请求字段才是对客户端的 breaking）。

嵌套 JSON 递归展开。`null` 记类型 `"null"`，该字段仍算「出现」。

### 6.3 置信度（默认阈值，配置可覆盖但测试锁默认）

对某 endpoint 下某字段：

- `n = total_samples`（该 endpoint 的响应条数）
- `presence = occurrences / n`

```
if n < 8:
    confidence = insufficient
elif presence == 1.0:
    confidence = high          # 高置信必填
elif presence >= 0.9:
    confidence = low           # 疑似必填，不能单独让 CI 失败
elif presence > 0:
    confidence = optional
```

`n < 8` 时即使 presence=1.0 也是 `insufficient`。这是压 Naive 误报的核心。

### 6.4 三路判定（快照 old vs 快照 new，或 old vs 单条新响应）

将单条新响应视为 `n=1` 的临时快照：出现的字段 presence=1.0，未出现的字段 presence=0。

对 old 中每个字段：

1. old.confidence == `high` 且 new 中该 path 缺失（presence=0）→ **breaking**（字段删除）
2. old.confidence == `high` 且 new 中存在，但 `old.types - {"null"}` 与 `new.types - {"null"}` 交集为空 → **breaking**（类型不兼容）
3. old.confidence == `low` 且 new 中缺失 → **inconclusive**（不得判 breaking）
4. old.confidence == `insufficient` → **inconclusive**
5. 其余（字段仍在且类型可兼容，或 old 为 optional）→ 继续看下一个字段

全部字段看完无 breaking：

- 若存在至少一条 inconclusive 规则被触发 → 总结果 **inconclusive**
- 否则 **compatible**

多字段时：只要有一条 breaking，总结果就是 breaking（先报第一条，报告里列出全部）。

新快照多出来的字段：compatible，不单独产生 inconclusive。

状态码：new 的 `EndpointKey.status` 与 old 不同视为不同契约，不做跨状态码对比。CLI `judge` 若找不到对应 endpoint+status 的 old 快照 → **inconclusive**（证据不足），reason 写明缺失快照。

### 6.5 Naive 基线

与 Infer 同一套字段展开，但：

- `n >= 1` 且 `presence == 1.0` → 当作必填
- 新样本缺席 → breaking
- 无 Inconclusive

实验必须用同一 fixtures 跑 Naive 与 FlowJudge。

## 7. 非功能需求与架构选项

### NFR-1 拦截时延：代理进程不做分析

**选项 A：** 代理内同步推断（拒绝：拖慢开发流量）。  
**选项 B（采用）：** addon 只把 flow 序列化到 `data/flows/*.jsonl`，用 mitmproxy 的 hook 尽快返回；`flowjudge ingest` 是另一个进程。

验收：addon 模块不得 import `flowjudge.infer` / `flowjudge.judge`。测试用 grep/AST 或契约测试锁住。

### NFR-2 隐私：密钥不得进 Git

**选项 A：** 先入库再手工删日志（拒绝：会漏）。  
**选项 B（采用）：** Sanitize 是 Infer/Store 的唯一入口。默认敏感键（大小写不敏感）：

`authorization, cookie, set-cookie, x-api-key, token, access_token, refresh_token, password, secret, api_key, passwd`

JSON 对象键匹配则值变为 `"***"`。HTTP 头匹配则值变为 `***`。

`data/flows/` 必须在 `.gitignore`。可提交的只有脱敏快照与报告。测试：含 `Bearer abcd` 的 fixture 经过 Sanitize 后不得出现 `abcd`。

## 8. CLI 契约

```
flowjudge ingest  --input <har或jsonl> --out data/sanitized.jsonl
flowjudge infer   --input data/sanitized.jsonl --out data/inferred.json
flowjudge snapshot --input data/inferred.json --name <snapshot_id> --db data/flowjudge.db
flowjudge judge   --old <id> --new <id> --db data/flowjudge.db --out data/judgment.json
flowjudge judge   --old <id> --response data/new_response.json --db ...
flowjudge report  --judgment data/judgment.json --out data/report.html
flowjudge baseline --old ... --new ...    # 只跑 Naive
```

退出码：`breaking` → 1；`compatible` → 0；`inconclusive` → 2。便于 CI 把 inconclusive 配成「警告但不红」。

## 9. 验收场景（实证评估最小集）

固定 fixtures，禁止用随机网络。

**S1 可选字段误报（创新主场景）**  
旧流量：`GET /users/{id}` 响应 5 条，每条都有 `email`。  
新流量：第 6 条合法响应无 `email`。  
Naive → breaking。FlowJudge → inconclusive（n=5 < 8）。

**S2 真破坏（召回）**  
旧流量：20 条全部含 `email`。新快照 20 条全部无 `email`。  
FlowJudge → breaking，报告含 occurrences=20。

**S3 兼容演进**  
旧 20 条有 `id,name`。新 20 条有 `id,name,avatar`。  
FlowJudge → compatible。

**S4 类型破坏**  
旧 20 条 `id` 为 number。新 20 条 `id` 为 string。  
FlowJudge → breaking。

**S5 脱敏**  
请求头 `Authorization: Bearer secret-token-xyz` 经 ingest 后，产物与快照不得含 `secret-token-xyz`。

**S6 分层**  
`src/flowjudge/capture/` 源码不得出现 `flowjudge.infer` 或 `flowjudge.judge` 的 import。

## 10. 技术栈与约束

- Python 3.13，本机 Windows 没有 Docker；依赖与测试只进仓库 `.venv`，不要全局 pip
- 测试：pytest
- CLI：Typer
- 存储：SQLite 标准库
- 采集：mitmproxy（addon）；单测不启动 mitmproxy，用 HAR/JSONL
- 禁止往 Windows 全局环境 pip / 换 Python 版本；用仓库内 `.venv`
- 提交作者必须是 `狂客 <214109721@qq.com>`，禁止设置仓库 local `user.name` / `user.email`
- 不创建 git worktree
- 实现计划用 `executing-plans` 顺序落地，不派审查子 agent

## 11. 仓库证据（课程硬性）

```
docs/weekly/Wxx.md          # 每周计划/完成/测试证据/审查/债务
docs/architecture/nfr-decisions.md
docs/tech-debt.md
docs/sprints/
docs/superpowers/specs/
docs/superpowers/plans/
```

每周至少一次提交留下证据，禁止期末补周报。
