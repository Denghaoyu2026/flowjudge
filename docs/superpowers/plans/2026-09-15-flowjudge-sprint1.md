# FlowJudge Sprint 1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Do **not** use subagent-driven-development. Do **not** create git worktrees. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 交付可在本机 Windows `.venv` 运行的 CLI：脱敏摄入 HAR/JSONL、推断带 evidence 的字段契约、三路判定（breaking / compatible / inconclusive）、Naive 基线对照、HTML 报告；固定 fixtures 覆盖规格 §9 的 S1–S6。本机没有 Docker。

**Architecture:** Capture 只读流量文件（mitmproxy addon 可写 gitignored jsonl，分析不得在 addon 内发生）。Sanitize 是 Infer/Store 的唯一入口。Judge 只读快照。Naive 基线独立模块，不得污染 Judge 语义。

**Tech Stack:** Python 3.13, pytest, Typer, SQLite, mitmproxy（addon 源码在库内；单测不启动代理）；本机 Windows 用仓库 `.venv`

**Spec:** `docs/superpowers/specs/2026-09-15-flowjudge-design.md`

## Global Constraints

- Python in repo `.venv` only; never `pip install` into the global Windows environment. This machine has no Docker.
- Test command: `.\.venv\Scripts\python.exe -m pytest -q`（本机 Windows 没有 Docker）
- App command: `.\.venv\Scripts\flowjudge.exe ...`
- Capture package must not import `flowjudge.infer` or `flowjudge.judge`
- Default confidence: `n < 8` ⇒ `insufficient`; `presence == 1.0` and `n >= 8` ⇒ `high`
- Judge exit codes: breaking=1, compatible=0, inconclusive=2
- Git author/committer: `狂客 <214109721@qq.com>` via env vars; never `git config --local user.name/email`
- No `.worktrees/` / `.worktree/`
- Chinese commit messages are acceptable; keep them conventional (`feat:` / `test:` / `docs:`)
- Do not train ML models; do not crawl the network in tests

### 文件地图（将创建）

```
src/flowjudge/__init__.py
src/flowjudge/models.py
src/flowjudge/sanitize.py
src/flowjudge/capture/reader.py
src/flowjudge/capture/addon.py
src/flowjudge/infer/paths.py
src/flowjudge/infer/fields.py
src/flowjudge/infer/confidence.py
src/flowjudge/infer/pipeline.py
src/flowjudge/judge/engine.py
src/flowjudge/baseline/naive.py
src/flowjudge/store/db.py
src/flowjudge/report/html.py
src/flowjudge/generate/pytest_gen.py
src/flowjudge/cli.py
tests/test_sanitize.py
tests/test_paths.py
tests/test_fields.py
tests/test_confidence.py
tests/test_judge.py
tests/test_baseline.py
tests/test_store.py
tests/test_cli_s1.py
tests/test_nfr_imports.py
tests/test_generate.py
fixtures/s1_optional_email_old.jsonl
fixtures/s1_optional_email_new.jsonl
fixtures/s2_true_break_old.jsonl
fixtures/s2_true_break_new.jsonl
fixtures/s3_compatible_old.jsonl
fixtures/s3_compatible_new.jsonl
fixtures/s4_type_break_old.jsonl
fixtures/s4_type_break_new.jsonl
fixtures/s5_secret.har
```

---

### Task 1: 健康检查与包可导入

**Files:**
- Create: `tests/test_health.py`
- Modify: `src/flowjudge/__init__.py`
- Modify: `pyproject.toml`（若缺少 pytest 配置则补 `testpaths`）

**Interfaces:**
- Produces: `flowjudge` 包可 `import flowjudge`，`__version__ == "0.1.0"`

- [x] **Step 1: Write the failing test**

```python
# tests/test_health.py
import flowjudge

def test_version():
    assert flowjudge.__version__ == "0.1.0"
```

- [x] **Step 2: Run test to verify it fails**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_health.py -v`

Expected: FAIL（`__version__` 缺失）或现有骨架已有版本则 PASS——若已 PASS，不要改版本号，直接进入 Step 5。

- [x] **Step 3: Write minimal implementation**

```python
# src/flowjudge/__init__.py
__version__ = "0.1.0"
```

- [x] **Step 4: Run test to verify it passes**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_health.py -v`

Expected: PASS

- [x] **Step 5: Commit**

```bash
git add tests/test_health.py src/flowjudge/__init__.py
git commit --author="狂客 <214109721@qq.com>" -m "test: package health check for flowjudge 0.1.0"
```

提交前后用 `GIT_AUTHOR_NAME='狂客' GIT_AUTHOR_EMAIL='214109721@qq.com' GIT_COMMITTER_NAME='狂客' GIT_COMMITTER_EMAIL='214109721@qq.com'` 包裹，若仓库 hook 已处理 author 则不要 `git config --local`。

---

### Task 2: 数据模型

**Files:**
- Create: `src/flowjudge/models.py`
- Create: `tests/test_models.py`

**Interfaces:**
- Produces: `EndpointKey`, `FieldEvidence`, `InferredField`, `ContractSnapshot`, `Judgment` 与规格 §5.2 字段名完全一致；`Confidence` / `Verdict` 为字面量类型。

- [x] **Step 1: Write the failing test**

```python
from flowjudge.models import EndpointKey, FieldEvidence, InferredField

def test_endpoint_key_frozen():
    k = EndpointKey(method="GET", path_template="/users/{id}", status=200)
    assert k.method == "GET"
    try:
        k.method = "POST"
        raised = False
    except Exception:
        raised = True
    assert raised
```

- [x] **Step 2: Run test to verify it fails**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_models.py -v`

Expected: FAIL `ModuleNotFoundError: flowjudge.models`

- [x] **Step 3: Write minimal implementation**

按规格 §5.2 原样实现 dataclasses（`frozen=True`）。`Confidence = Literal["high", "low", "optional", "insufficient"]`。`Verdict = Literal["breaking", "compatible", "inconclusive"]`。

- [x] **Step 4: Run test to verify it passes**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_models.py -v`

Expected: PASS

- [x] **Step 5: Commit**

```bash
git add src/flowjudge/models.py tests/test_models.py
git commit --author="狂客 <214109721@qq.com>" -m "feat: add frozen contract dataclasses"
```

---

### Task 3: Sanitize

**Files:**
- Create: `src/flowjudge/sanitize.py`
- Create: `tests/test_sanitize.py`

**Interfaces:**
- Produces: `SENSITIVE_KEYS: frozenset[str]`；`def mask_headers(headers: dict[str, str]) -> dict[str, str]`；`def mask_json(value: object) -> object`；`def sanitize_record(record: dict) -> dict`
- `record` 形状：`{"method","url","status","request_headers","response_headers","request_json","response_json"}`。缺省键保持缺省。headers 键大小写不敏感匹配规格 §7 默认列表。

- [x] **Step 1: Write the failing test**

```python
from flowjudge.sanitize import mask_headers, mask_json, sanitize_record

def test_masks_authorization_header():
    out = mask_headers({"Authorization": "Bearer secret-token-xyz"})
    assert "secret-token-xyz" not in str(out)
    assert out["Authorization"] == "***"

def test_masks_nested_password():
    out = mask_json({"user": {"password": "hunter2", "name": "a"}})
    assert out["user"]["password"] == "***"
    assert out["user"]["name"] == "a"

def test_sanitize_record_strips_token_everywhere():
    rec = {
        "method": "GET",
        "url": "http://localhost/x",
        "status": 200,
        "request_headers": {"authorization": "Bearer secret-token-xyz"},
        "response_headers": {},
        "request_json": None,
        "response_json": {"token": "secret-token-xyz"},
    }
    out = sanitize_record(rec)
    assert "secret-token-xyz" not in str(out)
```

- [x] **Step 2: Run test to verify it fails**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_sanitize.py -v`

Expected: FAIL import

- [x] **Step 3: Write minimal implementation**

默认键（大小写折叠后匹配）：`authorization, cookie, set-cookie, x-api-key, token, access_token, refresh_token, password, secret, api_key, passwd`。匹配后字符串值改为 `"***"`。递归 dict/list。非 dict/list/str 原样返回。

- [x] **Step 4: Run test to verify it passes**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_sanitize.py -v`

Expected: PASS

- [x] **Step 5: Commit**

```bash
git add src/flowjudge/sanitize.py tests/test_sanitize.py
git commit --author="狂客 <214109721@qq.com>" -m "feat: sanitize secrets before any persist"
```

---

### Task 4: HAR / JSONL 读取（Capture，无推断）

**Files:**
- Create: `src/flowjudge/capture/reader.py`
- Create: `tests/test_reader.py`
- Create: `fixtures/s5_secret.har`
- Create: `fixtures/one_ok.jsonl`

**Interfaces:**
- Produces: `def load_jsonl(path: str) -> list[dict]`；`def load_har(path: str) -> list[dict]`
- 每条 dict 必须含：`method`（大写）、`url`（完整 URL 字符串）、`status`（int）、`request_headers`（dict[str,str]）、`response_headers`、`request_json`（object|None）、`response_json`（object|None）
- JSONL 一行一个上述 dict。HAR 用 HAR 1.2：`log.entries[].request/response`。body 若 `mimeType` 含 `json` 则 `json.loads(text)`，失败则 `None`。
- 本模块不得 import infer/judge/sanitize（读取保持原始；脱敏在 ingest）。

- [x] **Step 1: Write fixtures and failing tests**

`fixtures/one_ok.jsonl` 一行：

```json
{"method":"GET","url":"http://localhost/users/1","status":200,"request_headers":{},"response_headers":{"Content-Type":"application/json"},"request_json":null,"response_json":{"id":1,"email":"a@b.c"}}
```

`fixtures/s5_secret.har` 做一个最小 HAR：GET `http://localhost/x`，request header `Authorization: Bearer secret-token-xyz`，response json `{"ok":true}`，status 200。

```python
from flowjudge.capture.reader import load_jsonl, load_har

def test_load_jsonl_one():
    rows = load_jsonl("fixtures/one_ok.jsonl")
    assert rows[0]["method"] == "GET"
    assert rows[0]["response_json"]["id"] == 1

def test_load_har_keeps_raw_secret():
    rows = load_har("fixtures/s5_secret.har")
    assert "secret-token-xyz" in str(rows[0]["request_headers"])
```

- [x] **Step 2: Run test to verify it fails**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_reader.py -v`

Expected: FAIL import

- [x] **Step 3: Write minimal implementation**

只解析文件。不要调用 sanitize。

- [x] **Step 4: Run test to verify it passes**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_reader.py -v`

Expected: PASS

- [x] **Step 5: Commit**

```bash
git add src/flowjudge/capture/reader.py tests/test_reader.py fixtures/one_ok.jsonl fixtures/s5_secret.har
git commit --author="狂客 <214109721@qq.com>" -m "feat: load HAR and JSONL without analyzing"
```

---

### Task 5: NFR-1 导入红线

**Files:**
- Create: `tests/test_nfr_imports.py`

**Interfaces:**
- Produces: 扫描 `src/flowjudge/capture/` 下 `.py` 文本，禁止出现 `flowjudge.infer` 与 `flowjudge.judge`

- [x] **Step 1: Write the failing test**

```python
from pathlib import Path

def test_capture_does_not_import_infer_or_judge():
    root = Path("src/flowjudge/capture")
    blob = "\n".join(p.read_text(encoding="utf-8") for p in root.glob("*.py"))
    assert "flowjudge.infer" not in blob
    assert "flowjudge.judge" not in blob
```

- [x] **Step 2: Run it**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_nfr_imports.py -v`

Expected: PASS（当前 capture 只有 reader）。此测试是锁，不是先失败再写生产代码；保留。

- [x] **Step 3: 无生产代码**

不要为了「有实现」去改 capture。

- [x] **Step 4: 确认仍 PASS**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_nfr_imports.py -v`

- [x] **Step 5: Commit**

```bash
git add tests/test_nfr_imports.py
git commit --author="狂客 <214109721@qq.com>" -m "test: lock capture process isolation NFR"
```

---

### Task 6: 路径模板

**Files:**
- Create: `src/flowjudge/infer/paths.py`
- Create: `tests/test_paths.py`

**Interfaces:**
- Produces: `def template_path(url: str) -> str`
- 规则见规格 §6.1。输入可以是完整 URL，只取 `urlsplit(url).path`。空 path 返回 `/`。

- [x] **Step 1: Write the failing test**

```python
from flowjudge.infer.paths import template_path

def test_int_id():
    assert template_path("http://localhost/users/12") == "/users/{id}"

def test_uuid():
    u = "http://localhost/orders/123e4567-e89b-12d3-a456-426614174000"
    assert template_path(u) == "/orders/{uuid}"

def test_keeps_v1():
    assert template_path("http://localhost/api/v1/users") == "/api/v1/users"

def test_hash():
    h = "a" * 16
    assert template_path(f"http://localhost/blob/{h}") == "/blob/{hash}"
```

- [x] **Step 2: Run test to verify it fails**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_paths.py -v`

Expected: FAIL import

- [x] **Step 3: Write minimal implementation**

UUID 正则：`^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$`  
整数：`^-?\d+$`  
hash：`^[0-9a-fA-F]{16,}$`

- [x] **Step 4: Run test to verify it passes**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_paths.py -v`

Expected: PASS

- [x] **Step 5: Commit**

```bash
git add src/flowjudge/infer/paths.py tests/test_paths.py
git commit --author="狂客 <214109721@qq.com>" -m "feat: templatize URL paths for endpoints"
```

---

### Task 7: JSON 字段展开

**Files:**
- Create: `src/flowjudge/infer/fields.py`
- Create: `tests/test_fields.py`

**Interfaces:**
- Produces: `def walk_fields(value: object) -> dict[tuple[str, ...], str]`
- 返回 path → 类型名。类型名集合：`{"object","array","string","number","boolean","null"}`。整数与浮点都是 `"number"`。数组元素 path 插入 `"*"`；同一 path 多元素时，本函数只用于单值类型标注——若数组内类型不同，调用方在更高层用 frozenset 合并。`walk_fields` 对数组每个元素都 yield，测试用「单元素数组」即可。对象键顺序不影响 path。

- [x] **Step 1: Write the failing test**

```python
from flowjudge.infer.fields import walk_fields

def test_nested_array():
    got = walk_fields({"items": [{"id": 1}]})
    assert got[("items",)] == "array"
    assert got[("items", "*", "id")] == "number"
```

- [x] **Step 2: Run test to verify it fails**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_fields.py -v`

Expected: FAIL import

- [x] **Step 3: Write minimal implementation**

递归。`list`/`tuple` → 当前 path 类型 array，然后对每个元素 `path+("*",)`。`dict` → object。`bool` 必须先于 `int` 判断。`int`/`float` → number。`str` → string。`None` → null。

- [x] **Step 4: Run test to verify it passes**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_fields.py -v`

Expected: PASS

- [x] **Step 5: Commit**

```bash
git add src/flowjudge/infer/fields.py tests/test_fields.py
git commit --author="狂客 <214109721@qq.com>" -m "feat: walk JSON field paths"
```

---

### Task 8: 置信度

**Files:**
- Create: `src/flowjudge/infer/confidence.py`
- Create: `tests/test_confidence.py`

**Interfaces:**
- Produces: `def classify(occurrences: int, total_samples: int) -> str` 返回 `high|low|optional|insufficient`
- `presence = occurrences / total_samples`；`total_samples == 0` 返回 `insufficient`
- 默认规则锁死规格 §6.3：`n < 8` → insufficient；`presence == 1.0` → high；`presence >= 0.9` → low；否则若 `presence > 0` → optional；`presence == 0` → optional（调用方不应把未出现字段送进来，若送来也当 optional）

- [x] **Step 1: Write the failing test**

```python
from flowjudge.infer.confidence import classify

def test_n5_all_present_is_insufficient():
    assert classify(5, 5) == "insufficient"

def test_n8_all_present_is_high():
    assert classify(8, 8) == "high"

def test_n10_nine_present_is_low():
    assert classify(9, 10) == "low"

def test_n10_one_present_is_optional():
    assert classify(1, 10) == "optional"
```

- [x] **Step 2: Run test to verify it fails**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_confidence.py -v`

Expected: FAIL import

- [x] **Step 3: Write minimal implementation**

严格按上面规则，不要「四舍五入」。`presence >= 0.9` 用浮点除法。

- [x] **Step 4: Run test to verify it passes**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_confidence.py -v`

Expected: PASS

- [x] **Step 5: Commit**

```bash
git add src/flowjudge/infer/confidence.py tests/test_confidence.py
git commit --author="狂客 <214109721@qq.com>" -m "feat: confidence from support counts"
```

---

### Task 9: Infer 流水线

**Files:**
- Create: `src/flowjudge/infer/pipeline.py`
- Create: `tests/test_pipeline.py`
- Create: `fixtures/s1_optional_email_old.jsonl`（5 条 GET `/users/{id}` status 200，body `{"id":n,"email":"a@b.c"}`，url 分别为 `/users/1`…`/users/5`）
- Create: `fixtures/s1_optional_email_new.jsonl`（1 条 GET `/users/6` body `{"id":6}` 无 email）
- Create: `fixtures/s2_true_break_old.jsonl`（20 条含 email）
- Create: `fixtures/s2_true_break_new.jsonl`（20 条仅 `{"id":n}`）
- Create: `fixtures/s3_compatible_old.jsonl`（20 条 `id,name`）
- Create: `fixtures/s3_compatible_new.jsonl`（20 条 `id,name,avatar`）
- Create: `fixtures/s4_type_break_old.jsonl`（20 条 `id` number）
- Create: `fixtures/s4_type_break_new.jsonl`（20 条 `id` string）

**Interfaces:**
- Consumes: `load_jsonl` 或已 sanitize 的 list[dict]；`template_path`；`walk_fields`；`classify`
- Produces: `def infer_snapshots(records: list[dict]) -> list[ContractSnapshot]`
- 分组键：`(method, template_path(url), status)`。`sample_count` = 该组记录数。某字段 `occurrences` = 该组中 `walk_fields(response_json)` 含该 path 的记录数。`types` = 出现过的类型 frozenset。`example_values`：最多 3 个、字符串化截断 32、来自已给记录（pipeline 假定输入已脱敏）。`snapshot_id` 此处填 `""`，由 Store 赋值。`created_at` 用固定可注入时钟：`def infer_snapshots(records, now: str = "2026-09-15T00:00:00Z")`。

- [x] **Step 1: Write fixtures + failing test**

fixtures 用 JSONL，每行一个 Task 4 的 record 形状。email 场景不要含真实密钥。

```python
from flowjudge.capture.reader import load_jsonl
from flowjudge.infer.pipeline import infer_snapshots

def test_s1_old_email_is_insufficient():
    recs = load_jsonl("fixtures/s1_optional_email_old.jsonl")
    snaps = infer_snapshots(recs)
    assert len(snaps) == 1
    snap = snaps[0]
    assert snap.endpoint.path_template == "/users/{id}"
    assert snap.sample_count == 5
    email = next(f for f in snap.fields if f.path == ("email",))
    assert email.confidence == "insufficient"
    assert email.presence == 1.0
```

- [x] **Step 2: Run test to verify it fails**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_pipeline.py -v`

Expected: FAIL import

- [x] **Step 3: Write minimal implementation**

只看 `response_json`。`response_json is None` 的记录仍计入 `sample_count`，但不增加任何字段 occurrences。

- [x] **Step 4: Run test to verify it passes**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_pipeline.py -v`

Expected: PASS

- [x] **Step 5: Commit**

```bash
git add src/flowjudge/infer/pipeline.py tests/test_pipeline.py fixtures/s1_optional_email_old.jsonl fixtures/s1_optional_email_new.jsonl fixtures/s2_true_break_old.jsonl fixtures/s2_true_break_new.jsonl fixtures/s3_compatible_old.jsonl fixtures/s3_compatible_new.jsonl fixtures/s4_type_break_old.jsonl fixtures/s4_type_break_new.jsonl
git commit --author="狂客 <214109721@qq.com>" -m "feat: infer field contracts with evidence"
```

---

### Task 10: Judge 引擎

**Files:**
- Create: `src/flowjudge/judge/engine.py`
- Create: `tests/test_judge.py`

**Interfaces:**
- Consumes: `ContractSnapshot`
- Produces: `def judge_snapshots(old: ContractSnapshot, new: ContractSnapshot) -> list[Judgment]` 以及 `def overall(verdicts: list[Judgment]) -> str`
- `overall`：存在 breaking → `"breaking"`；否则存在 inconclusive → `"inconclusive"`；空列表或全 compatible → `"compatible"`
- 字段对比规则严格规格 §6.4。path 用 tuple 相等。缺失 = new.fields 中无该 path。
- 单条新响应：`def snapshot_from_response(endpoint: EndpointKey, response_json: object, now: str = "2026-09-15T00:00:00Z") -> ContractSnapshot`，`sample_count=1`，出现字段 presence=1.0 且 classify(1,1)==insufficient（因为 n=1）。注意：用「单条新响应」判旧高置信字段缺失时，把新响应当成 sample_count=1 的快照**仍然可以**检测 path 缺失——Judge 看的是 new 里 path 在不在，不看 new 的 confidence。S1 的「新」应使用 `infer_snapshots` 对 1 条记录的结果（email 不在 fields 里）。

- [x] **Step 1: Write the failing test**

```python
from flowjudge.capture.reader import load_jsonl
from flowjudge.infer.pipeline import infer_snapshots
from flowjudge.judge.engine import judge_snapshots, overall

def test_s1_inconclusive_not_breaking():
    old = infer_snapshots(load_jsonl("fixtures/s1_optional_email_old.jsonl"))[0]
    new = infer_snapshots(load_jsonl("fixtures/s1_optional_email_new.jsonl"))[0]
    js = judge_snapshots(old, new)
    assert overall(js) == "inconclusive"
    assert all(j.verdict != "breaking" for j in js)

def test_s2_breaking_on_deleted_email():
    old = infer_snapshots(load_jsonl("fixtures/s2_true_break_old.jsonl"))[0]
    new = infer_snapshots(load_jsonl("fixtures/s2_true_break_new.jsonl"))[0]
    js = judge_snapshots(old, new)
    assert overall(js) == "breaking"
    email = next(j for j in js if j.field_path == ("email",))
    assert email.verdict == "breaking"
    assert email.old_evidence is not None
    assert email.old_evidence.occurrences == 20

def test_s3_compatible_added_field():
    old = infer_snapshots(load_jsonl("fixtures/s3_compatible_old.jsonl"))[0]
    new = infer_snapshots(load_jsonl("fixtures/s3_compatible_new.jsonl"))[0]
    assert overall(judge_snapshots(old, new)) == "compatible"

def test_s4_type_break():
    old = infer_snapshots(load_jsonl("fixtures/s4_type_break_old.jsonl"))[0]
    new = infer_snapshots(load_jsonl("fixtures/s4_type_break_new.jsonl"))[0]
    assert overall(judge_snapshots(old, new)) == "breaking"
```

- [x] **Step 2: Run test to verify it fails**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_judge.py -v`

Expected: FAIL import

- [x] **Step 3: Write minimal implementation**

类型兼容：`old.types - {"null"}` 与 `new.types - {"null"}` 交集非空则兼容；若 old 去掉 null 后为空（全是 null）则视为 inconclusive 而不是 breaking。reason 用简体中文短句，例如 `高置信必填字段缺失`。

- [x] **Step 4: Run test to verify it passes**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_judge.py -v`

Expected: PASS

- [x] **Step 5: Commit**

```bash
git add src/flowjudge/judge/engine.py tests/test_judge.py
git commit --author="狂客 <214109721@qq.com>" -m "feat: three-way breaking judgment with evidence"
```

---

### Task 11: Naive 基线

**Files:**
- Create: `src/flowjudge/baseline/naive.py`
- Create: `tests/test_baseline.py`

**Interfaces:**
- Produces: `def naive_overall(old: ContractSnapshot, new: ContractSnapshot) -> str` 只返回 `"breaking"` 或 `"compatible"`（永不 `"inconclusive"`）
- 规则：old 中 `presence == 1.0` 的字段（无视 n 与 confidence）在 new 中缺失或类型交集为空（同样去掉 null）→ breaking，否则 compatible

- [x] **Step 1: Write the failing test**

```python
from flowjudge.capture.reader import load_jsonl
from flowjudge.infer.pipeline import infer_snapshots
from flowjudge.baseline.naive import naive_overall
from flowjudge.judge.engine import judge_snapshots, overall

def test_s1_naive_false_positive():
    old = infer_snapshots(load_jsonl("fixtures/s1_optional_email_old.jsonl"))[0]
    new = infer_snapshots(load_jsonl("fixtures/s1_optional_email_new.jsonl"))[0]
    assert naive_overall(old, new) == "breaking"
    assert overall(judge_snapshots(old, new)) == "inconclusive"
```

- [x] **Step 2: Run test to verify it fails**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_baseline.py -v`

Expected: FAIL import

- [x] **Step 3: Write minimal implementation**

不要调用 `classify`。不要修改 `judge.engine`。

- [x] **Step 4: Run test to verify it passes**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_baseline.py -v`

Expected: PASS

- [x] **Step 5: Commit**

```bash
git add src/flowjudge/baseline/naive.py tests/test_baseline.py src/flowjudge/baseline/__init__.py
git commit --author="狂客 <214109721@qq.com>" -m "feat: naive presence baseline for evaluation"
```

---

### Task 12: SQLite 快照存储

**Files:**
- Create: `src/flowjudge/store/db.py`
- Create: `tests/test_store.py`

**Interfaces:**
- Produces: `def init_db(path: str) -> None`；`def save_snapshot(path: str, snapshot: ContractSnapshot) -> None`；`def load_snapshot(path: str, snapshot_id: str) -> ContractSnapshot`
- 表 `snapshots(snapshot_id TEXT PRIMARY KEY, payload TEXT NOT NULL)`。payload 为 JSON。tuple path 序列化为 list。`save` 使用 `snapshot.snapshot_id`，调用方必须先设好 id；若空字符串，`save_snapshot` raise `ValueError("snapshot_id required")`。
- JSON 编解码必须能还原 `frozenset` types 与 `tuple` path。

- [x] **Step 1: Write the failing test**

```python
from flowjudge.capture.reader import load_jsonl
from flowjudge.infer.pipeline import infer_snapshots
from flowjudge.store.db import init_db, save_snapshot, load_snapshot
from dataclasses import replace

def test_roundtrip(tmp_path):
    db = str(tmp_path / "t.db")
    init_db(db)
    snap = infer_snapshots(load_jsonl("fixtures/s2_true_break_old.jsonl"))[0]
    snap = replace(snap, snapshot_id="old20")
    save_snapshot(db, snap)
    got = load_snapshot(db, "old20")
    assert got.sample_count == 20
    email = next(f for f in got.fields if f.path == ("email",))
    assert email.confidence == "high"
```

- [x] **Step 2: Run test to verify it fails**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_store.py -v`

Expected: FAIL import

- [x] **Step 3: Write minimal implementation**

标准库 `sqlite3` + `json`。不要引入 ORM。

- [x] **Step 4: Run test to verify it passes**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_store.py -v`

Expected: PASS

- [x] **Step 5: Commit**

```bash
git add src/flowjudge/store/db.py tests/test_store.py
git commit --author="狂客 <214109721@qq.com>" -m "feat: persist contract snapshots in sqlite"
```

---

### Task 13: CLI ingest / infer / snapshot / judge / baseline / report

**Files:**
- Create: `src/flowjudge/cli.py`
- Create: `src/flowjudge/report/html.py`
- Create: `tests/test_cli_s1.py`

**Interfaces:**
- Produces: Typer app `app`；函数 `def serialize_judgment(verdict: str, judgments: list) -> dict`
- CLI 子命令与规格 §8 一致。`ingest`：读 HAR/JSONL（按后缀 `.har` 或 `.jsonl`）→ sanitize 每条 → 写 JSONL 到 `--out`。
- `infer`：读 JSONL → `infer_snapshots` → 把 list[ContractSnapshot] 以 JSON 写入 `--out`（path 用 list）。
- `snapshot`：读 inferred JSON，给每个 endpoint 的 snapshot 设 `--name`；若多 endpoint，id 为 `{name}::{method}::{path}::{status}`；单 endpoint 则 id 就是 `--name`。写入 `--db`。
- `judge --old --new --db --out`：load 两个快照，写 `{"overall":..., "judgments":[...]}`。进程 exit code 按 overall。
- `baseline`：同样输入，overall 用 naive，exit code breaking=1 compatible=0。
- `report`：读 judgment JSON，写一份极简 HTML，必须含 overall 字符串、每个 field_path、reason。S1 报告含 `inconclusive`。
- pytest 里用 `typer.testing.CliRunner`，不要 `subprocess` 调全局 python。

- [x] **Step 1: Write the failing test**

```python
from typer.testing import CliRunner
from flowjudge.cli import app

def test_cli_s1_and_s5(tmp_path):
    runner = CliRunner()
    san = tmp_path / "san.jsonl"
    r = runner.invoke(app, ["ingest", "--input", "fixtures/s5_secret.har", "--out", str(san)])
    assert r.exit_code == 0
    assert "secret-token-xyz" not in san.read_text(encoding="utf-8")

    old_json = tmp_path / "old.json"
    new_json = tmp_path / "new.json"
    db = tmp_path / "t.db"
    assert runner.invoke(app, ["ingest", "--input", "fixtures/s1_optional_email_old.jsonl", "--out", str(tmp_path / "o.jsonl")]).exit_code == 0
    assert runner.invoke(app, ["ingest", "--input", "fixtures/s1_optional_email_new.jsonl", "--out", str(tmp_path / "n.jsonl")]).exit_code == 0
    assert runner.invoke(app, ["infer", "--input", str(tmp_path / "o.jsonl"), "--out", str(old_json)]).exit_code == 0
    assert runner.invoke(app, ["infer", "--input", str(tmp_path / "n.jsonl"), "--out", str(new_json)]).exit_code == 0
    assert runner.invoke(app, ["snapshot", "--input", str(old_json), "--name", "old", "--db", str(db)]).exit_code == 0
    assert runner.invoke(app, ["snapshot", "--input", str(new_json), "--name", "new", "--db", str(db)]).exit_code == 0
    outj = tmp_path / "j.json"
    r = runner.invoke(app, ["judge", "--old", "old", "--new", "new", "--db", str(db), "--out", str(outj)])
    assert r.exit_code == 2
    html = tmp_path / "r.html"
    assert runner.invoke(app, ["report", "--judgment", str(outj), "--out", str(html)]).exit_code == 0
    assert "inconclusive" in html.read_text(encoding="utf-8")
    r2 = runner.invoke(app, ["baseline", "--old", "old", "--new", "new", "--db", str(db), "--out", str(tmp_path / "b.json")])
    assert r2.exit_code == 1
```

- [x] **Step 2: Run test to verify it fails**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_cli_s1.py -v`

Expected: FAIL import app

- [x] **Step 3: Write minimal implementation**

`pyproject.toml` 的 `[project.scripts] flowjudge = "flowjudge.cli:app"` 已存在则不要改入口名。HTML 用普通字符串拼接即可，禁止引入前端框架。

- [x] **Step 4: Run test to verify it passes**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_cli_s1.py -v`

Expected: PASS

- [x] **Step 5: Commit**

```bash
git add src/flowjudge/cli.py src/flowjudge/report/html.py tests/test_cli_s1.py
git commit --author="狂客 <214109721@qq.com>" -m "feat: CLI ingest infer snapshot judge report"
```

---

### Task 14: mitmproxy addon 只写 jsonl

**Files:**
- Create: `src/flowjudge/capture/addon.py`
- Create: `tests/test_addon.py`

**Interfaces:**
- Produces: class `FlowDumpAddon`，构造 `__init__(self, out_path: str)`；方法 `def response(self, flow) -> None` 将一条 record append 到 jsonl。为了单测不依赖 mitmproxy 类型，`flow` 用简单 namespace：`flow.request.method`, `flow.request.pretty_url` 或 `flow.request.url`, `flow.request.headers`（可迭代 `items()`）, `flow.request.text`, `flow.response.status_code`, `flow.response.headers`, `flow.response.text`。body 解析失败则 json=None。
- addon.py 顶部允许 `try: from mitmproxy import http` except：单测不需要真正 import 成功。
- 文件仍不得出现 `flowjudge.infer` / `flowjudge.judge` 字符串。

- [x] **Step 1: Write the failing test**

```python
from types import SimpleNamespace
from flowjudge.capture.addon import FlowDumpAddon

def test_addon_appends_jsonl(tmp_path):
    p = tmp_path / "f.jsonl"
    addon = FlowDumpAddon(str(p))
    req = SimpleNamespace(method="GET", pretty_url="http://localhost/users/1", url="http://localhost/users/1", headers={"h": "1"}, text="")
    resp = SimpleNamespace(status_code=200, headers={"Content-Type": "application/json"}, text='{"id":1}')
    addon.response(SimpleNamespace(request=req, response=resp))
    text = p.read_text(encoding="utf-8")
    assert "/users/1" in text
    assert "flowjudge.infer" not in open("src/flowjudge/capture/addon.py", encoding="utf-8").read()
```

- [x] **Step 2: Run test to verify it fails**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_addon.py tests\test_nfr_imports.py -v`

Expected: FAIL import FlowDumpAddon

- [x] **Step 3: Write minimal implementation**

不要 sanitize（原始 dump；脱敏走 ingest）。这对应 ADR-001：代理只落盘。

- [x] **Step 4: Run tests**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_addon.py tests\test_nfr_imports.py -v`

Expected: PASS

- [x] **Step 5: Commit**

```bash
git add src/flowjudge/capture/addon.py tests/test_addon.py
git commit --author="狂客 <214109721@qq.com>" -m "feat: mitmproxy addon dumps flows only"
```

---

### Task 15: 最小 pytest 生成器骨架

**Files:**
- Create: `src/flowjudge/generate/pytest_gen.py`
- Create: `tests/test_generate.py`

**Interfaces:**
- Produces: `def render_test_module(snapshot: ContractSnapshot) -> str`
- 生成的字符串必须含 `def test_contract_` 以及 path_template。Sprint 1 只生成「高置信字段存在」的断言注释和函数名，不执行网络。目的是占位 Sprint 3，并偿还部分 TD-004 的「完全没有 generate」。

- [x] **Step 1: Write the failing test**

```python
from flowjudge.capture.reader import load_jsonl
from flowjudge.infer.pipeline import infer_snapshots
from flowjudge.generate.pytest_gen import render_test_module

def test_renders_function_name():
    snap = infer_snapshots(load_jsonl("fixtures/s2_true_break_old.jsonl"))[0]
    src = render_test_module(snap)
    assert "def test_contract_" in src
    assert "/users/{id}" in src
```

- [x] **Step 2: Run test to verify it fails**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_generate.py -v`

Expected: FAIL import

- [x] **Step 3: Write minimal implementation**

字符串模板即可。

- [x] **Step 4: Run test to verify it passes**

Run: `.\.venv\Scripts\python.exe -m pytest tests\test_generate.py -v`

Expected: PASS

- [x] **Step 5: Commit**

```bash
git add src/flowjudge/generate/pytest_gen.py tests/test_generate.py
git commit --author="狂客 <214109721@qq.com>" -m "feat: skeleton pytest generator from snapshot"
```

---

### Task 16: 全量回归与周报

**Files:**
- Modify: `docs/weekly/W00.md`（补充测试证据）
- Create: `docs/sprints/sprint-1-review.md`（若 Task 1–15 已完成则写「Sprint 1 实现已在仓库可跑；课程日历到 W5 再做正式 review」）
- Modify: `docs/superpowers/plans/2026-09-15-flowjudge-sprint1.md` 把已完成 Task 的 checkbox 勾上

**Interfaces:**
- Produces: `.\.venv\Scripts\python.exe -m pytest -q` 全绿

- [x] **Step 1: Run full suite**

Run: `.\.venv\Scripts\python.exe -m pytest -q`

Expected: 全部 PASS。若失败，只修当前失败测试对应模块，不要顺手重构。

- [x] **Step 2: 写 sprint-1-review 草稿**

内容必须包含：S1 Naive=breaking 且 FlowJudge=inconclusive；S2 breaking；S5 无 secret；S6 capture 无 infer import。贴上 pytest 汇总行。

- [x] **Step 3: Commit docs**

```bash
git add docs/weekly/W00.md docs/sprints/sprint-1-review.md docs/superpowers/plans/2026-09-15-flowjudge-sprint1.md
git commit --author="狂客 <214109721@qq.com>" -m "docs: record sprint 1 verification evidence"
```

---

## Spec coverage（self-review）

| 规格条目 | Task |
|---|---|
| HAR/JSONL + addon 落盘 | 4, 14 |
| Sanitize 唯一入口 / S5 | 3, 13 |
| 路径模板 / 字段 / 置信度 | 6, 7, 8, 9 |
| 三路判定 S1–S4 | 10 |
| Naive 对照 | 11 |
| SQLite 快照 | 12 |
| CLI + HTML | 13 |
| NFR 导入隔离 S6 | 5, 14 |
| generate 骨架 | 15 |
| 证据周报 | 16 |

无 TBD。阈值、退出码、函数名在任务间一致。
