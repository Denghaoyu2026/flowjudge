# FlowJudge 实机演示流程

对着本文从第 0 步做到结束检查单，演示就做完。  
听众是后端开发者。

本机仓库路径：`D:\kuangke\flowjudge`。  
这台 Windows **没有 Docker**：命令全部在 **PowerShell** 里对着敲。  
不要执行 `docker compose`，cmd 里也没有 `docker` 命令。不要在全局环境 `pip install`。依赖已经装在仓库内 `.venv`。

> 创新不是「会录包、会生成测试」。创新是 Breaking / Compatible / Inconclusive + 旧流量证据。

退出码（给 CI，**1 和 2 是预期，不是程序崩了**）：

| overall | 退出码 |
|---|---|
| compatible | 0 |
| breaking | 1 |
| inconclusive | 2 |

PowerShell 里看退出码用 `$LASTEXITCODE`。不要用 `$?`（那是 True/False，不是 0/1/2）。

---

## 开始前（只做一次）

1. 打开 **Windows PowerShell**（不要用 cmd）。
2. 工作目录必须是仓库根（能看见 `docker-compose.yml`、`fixtures/`、`.venv\`）：

```powershell
cd D:\kuangke\flowjudge
```

3. 激活仓库内虚拟环境：

```powershell
.\.venv\Scripts\Activate.ps1
```

提示符前面应出现 `(.venv)`。若报「无法加载，因为在此系统上禁止运行脚本」，先执行一次：

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\.venv\Scripts\Activate.ps1
```

激活后 `python`、`pytest`、`flowjudge` 都指向 `.venv`。

4. 准备产物目录：

```powershell
New-Item -ItemType Directory -Force -Path data | Out-Null
```

5. 产物写在 `data/`（gitignore）。HTML 用资源管理器或浏览器打开。

若尚未创建 `.venv`（全新拷贝、还没装过依赖），先做一次：

```powershell
cd D:\kuangke\flowjudge
python -m venv .venv
.\.venv\Scripts\python -m pip install -U pip setuptools wheel -i https://mirrors.aliyun.com/pypi/simple --trusted-host mirrors.aliyun.com
.\.venv\Scripts\python -m pip install --no-build-isolation -e ".[dev]" -i https://mirrors.aliyun.com/pypi/simple --trusted-host mirrors.aliyun.com
.\.venv\Scripts\Activate.ps1
```

本机访问 `pypi.org` 会超时，清华源会 403，用阿里云源。`--no-build-isolation` 避免构建环境再去拉 `setuptools`。

---

## 你要当场证明的三件事

1. **S1**：旧流量 5 条都有 `email`，新流量合法没有。Naive → breaking（误报）。FlowJudge → inconclusive。
2. **S5**：`Authorization: Bearer secret-token-xyz` 经 ingest 变成 `***`，产物里没有原始 token。
3. **分层**：`src/flowjudge/capture/` 不 import `infer` / `judge`；代理只落盘。

其余场景（S2–S4、S6、S7、白名单、generate、对照表）用来把故事讲完整。

---

## 第 0 步 · 全量测试先绿

```powershell
pytest -q
```

期望最后一行类似：

```
41 passed in 0.86s
```

秒数因机器而异，关键是 `41 passed`。  
讲：依赖和测试都在仓库 `.venv` 里，没有往 Windows 全局装 Python 包。

---

## 第 1 步 · S5 脱敏（密钥不得进产物）

先给审查者看 HAR 里确实有明文 token：

```powershell
Select-String -Path fixtures\s5_secret.har -Pattern 'secret-token-xyz' -SimpleMatch
```

期望能搜到 `Bearer secret-token-xyz`。

再 ingest：

```powershell
flowjudge ingest --input fixtures\s5_secret.har --out data\s5.sanitized.jsonl
Write-Host "ingest exit=$LASTEXITCODE"
```

期望：`ingest exit=0`。

确认原始 token 不在产物里：

```powershell
if (Select-String -Path data\s5.sanitized.jsonl -Pattern 'secret-token-xyz' -SimpleMatch -Quiet) { 'FAIL' } else { 'OK' }
python -c "import json; print(json.loads(open('data/s5.sanitized.jsonl', encoding='utf-8').readline())['request_headers'])"
```

期望：先打印 `OK`，再打印 `{'Authorization': '***'}`。

讲：Sanitize 是 Infer / Store 的唯一入口。addon 不做打码，打码发生在 `flowjudge ingest`。

---

## 第 2 步 · S1 主场景（Naive 误报，FlowJudge 拒绝误报）

旧流量：5 条 `GET /users/{id}`，每条响应都有 `email`。  
新流量：1 条合法没有 `email`。

```powershell
flowjudge ingest --input fixtures\s1_optional_email_old.jsonl --out data\s1.old.jsonl
flowjudge ingest --input fixtures\s1_optional_email_new.jsonl --out data\s1.new.jsonl
flowjudge infer  --input data\s1.old.jsonl --out data\s1.old.inferred.json
flowjudge infer  --input data\s1.new.jsonl --out data\s1.new.inferred.json
flowjudge snapshot --input data\s1.old.inferred.json --name old --db data\s1.db
flowjudge snapshot --input data\s1.new.inferred.json --name new --db data\s1.db
```

看旧快照：出现率 100%，但 n=5 → `insufficient`：

```powershell
python -c @"
import json
snaps = json.load(open('data/s1.old.inferred.json', encoding='utf-8'))
for snap in snaps:
    print(snap['endpoint'])
    for f in snap['fields']:
        ev = f['evidence']
        print(f['path'], 'confidence=', f['confidence'],
              'presence=', f['presence'],
              'occ/n=', ev['occurrences'], '/', ev['total_samples'])
"@
```

期望看到：

```
{'method': 'GET', 'path_template': '/users/{id}', 'status': 200}
['email'] confidence= insufficient presence= 1.0 occ/n= 5 / 5
['id'] confidence= insufficient presence= 1.0 occ/n= 5 / 5
```

判定（退出码 2 是预期）：

```powershell
flowjudge judge --old old --new new --db data\s1.db --out data\s1.judgment.json
Write-Host "judge exit=$LASTEXITCODE"
python -c "import json; print(json.load(open('data/s1.judgment.json', encoding='utf-8'))['overall'])"
```

期望：`judge exit=2`，`inconclusive`。

Naive 对照（退出码 1 是预期）：

```powershell
flowjudge baseline --old old --new new --db data\s1.db --out data\s1.baseline.json
Write-Host "baseline exit=$LASTEXITCODE"
python -c "import json; print(json.load(open('data/s1.baseline.json', encoding='utf-8'))['overall'])"
```

期望：`baseline exit=1`，`breaking`。

生成 HTML：

```powershell
flowjudge report --judgment data\s1.judgment.json --out data\s1.report.html
Write-Host "report exit=$LASTEXITCODE"
```

期望：`report exit=0`。

讲：Naive 把 presence=1.0 当必填，不管 n。FlowJudge 默认 `n < 8` 一律 insufficient，所以拒绝把这 5 条样本报成破坏性变更。

---

## 第 3 步 · 打开 S1 HTML

另开资源管理器或浏览器（仓库根）：

```powershell
Invoke-Item data\s1.report.html
# 或
python -m http.server 8765 --directory data
# 浏览器打开 http://127.0.0.1:8765/s1.report.html
```

页面必须出现：

- 总判定 `overall: inconclusive`
- `email · inconclusive`
- `occurrences: 5`、`total_samples: 5`
- 「判定说明」写明：样本不足，拒绝把合法缺席报成破坏性变更

指给审查者看完再回到 PowerShell 继续。

---

## 第 4 步 · 分层红线（代理不做分析）

```powershell
$hits = Select-String -Path src\flowjudge\capture\*.py -Pattern 'flowjudge.infer|flowjudge.judge'
if ($hits) { $hits } else { 'OK' }
Get-Content src\flowjudge\capture\addon.py | Select-Object -Skip 15 -First 16
```

期望：先打印 `OK`（capture 源码没有 infer/judge）。  
`Get-Content` 打出的 `response()` 只拼一条 JSON、`append` 到文件，没有 sanitize，也没有判定。

单测锁同一条红线：

```powershell
pytest tests\test_nfr_imports.py tests\test_layers.py -q
```

期望 PASS。

讲：采集进程只落盘。分析是另一条 CLI 进程。这是 NFR-1（代理不拖慢开发流量）和 NFR-2（密钥不进 Git）的架构答案。

---

## 第 5 步 · S2 真破坏（n=20 删除 email）

旧 20 条都有 `email`，新 20 条没有。这回应该 breaking。

```powershell
flowjudge ingest --input fixtures\s2_true_break_old.jsonl --out data\s2.old.jsonl
flowjudge ingest --input fixtures\s2_true_break_new.jsonl --out data\s2.new.jsonl
flowjudge infer  --input data\s2.old.jsonl --out data\s2.old.inferred.json
flowjudge infer  --input data\s2.new.jsonl --out data\s2.new.inferred.json
flowjudge snapshot --input data\s2.old.inferred.json --name old --db data\s2.db
flowjudge snapshot --input data\s2.new.inferred.json --name new --db data\s2.db
flowjudge judge --old old --new new --db data\s2.db --out data\s2.judgment.json
Write-Host "s2 judge exit=$LASTEXITCODE"
flowjudge baseline --old old --new new --db data\s2.db --out data\s2.baseline.json
Write-Host "s2 baseline exit=$LASTEXITCODE"
flowjudge report --judgment data\s2.judgment.json --out data\s2.report.html
python -c @"
import json
j = json.load(open('data/s2.judgment.json', encoding='utf-8'))
print('overall', j['overall'])
for item in j['judgments']:
    if item['verdict'] == 'breaking':
        ev = item['old_evidence']
        print(item['field_path'], item['reason'], 'occ/n=', ev['occurrences'], '/', ev['total_samples'])
"@
```

期望：

- `s2 judge exit=1`，overall `breaking`
- `s2 baseline exit=1`，Naive 也是 breaking（这次基线没错）
- 字段 `['email']`，reason「高置信必填字段缺失」，`occ/n= 20 / 20`

打开 `data\s2.report.html`：判定说明应写 n=20 且 presence=1.0，所以是 breaking 而不是 inconclusive。

---

## 第 6 步 · S2 + 可选白名单（显式声明才跳过）

同一对快照，加上 `fixtures\optional_email.txt`（内容一行：`email`）：

```powershell
flowjudge judge --old old --new new --db data\s2.db --optional fixtures\optional_email.txt --out data\s2w.judgment.json
Write-Host "s2 whitelist judge exit=$LASTEXITCODE"
python -c "import json; print(json.load(open('data/s2w.judgment.json', encoding='utf-8'))['overall'])"
flowjudge report --judgment data\s2w.judgment.json --out data\s2w.report.html
```

期望：`s2 whitelist judge exit=0`，`compatible`。

讲：白名单是开发者显式声明，不是悄悄放宽默认 `n < 8`。没有 `--optional` 时 S2 仍是 breaking（上一步已经跑过）。

---

## 第 7 步 · S3 兼容演进（新快照多了 avatar）

```powershell
flowjudge ingest --input fixtures\s3_compatible_old.jsonl --out data\s3.old.jsonl
flowjudge ingest --input fixtures\s3_compatible_new.jsonl --out data\s3.new.jsonl
flowjudge infer  --input data\s3.old.jsonl --out data\s3.old.inferred.json
flowjudge infer  --input data\s3.new.jsonl --out data\s3.new.inferred.json
flowjudge snapshot --input data\s3.old.inferred.json --name old --db data\s3.db
flowjudge snapshot --input data\s3.new.inferred.json --name new --db data\s3.db
flowjudge judge --old old --new new --db data\s3.db --out data\s3.judgment.json
Write-Host "s3 judge exit=$LASTEXITCODE"
flowjudge baseline --old old --new new --db data\s3.db --out data\s3.baseline.json
Write-Host "s3 baseline exit=$LASTEXITCODE"
python -c "import json; print('FJ', json.load(open('data/s3.judgment.json', encoding='utf-8'))['overall']); print('Naive', json.load(open('data/s3.baseline.json', encoding='utf-8'))['overall'])"
```

期望：两边都是 `compatible`，退出码都是 0。  
讲：新响应多出来的字段是兼容演进，不单独产生 inconclusive。

---

## 第 8 步 · S4 类型破坏（id number → string）

```powershell
flowjudge ingest --input fixtures\s4_type_break_old.jsonl --out data\s4.old.jsonl
flowjudge ingest --input fixtures\s4_type_break_new.jsonl --out data\s4.new.jsonl
flowjudge infer  --input data\s4.old.jsonl --out data\s4.old.inferred.json
flowjudge infer  --input data\s4.new.jsonl --out data\s4.new.inferred.json
flowjudge snapshot --input data\s4.old.inferred.json --name old --db data\s4.db
flowjudge snapshot --input data\s4.new.inferred.json --name new --db data\s4.db
flowjudge judge --old old --new new --db data\s4.db --out data\s4.judgment.json
Write-Host "s4 judge exit=$LASTEXITCODE"
flowjudge baseline --old old --new new --db data\s4.db --out data\s4.baseline.json
Write-Host "s4 baseline exit=$LASTEXITCODE"
python -c @"
import json
j = json.load(open('data/s4.judgment.json', encoding='utf-8'))
print('overall', j['overall'])
for item in j['judgments']:
    if item['verdict'] == 'breaking':
        print(item['field_path'], item['reason'], 'new_types=', item['new_types'])
"@
```

期望：`s4 judge exit=1`，`breaking`，reason「高置信字段类型不兼容」，`new_types=['string']`。

---

## 第 9 步 · S6 阈值边界（n=7 仍不足，n=8 才 breaking）

先 n=7（和 S1 同类，只是样本多了 2 条，仍不够）：

```powershell
flowjudge ingest --input fixtures\s6_n7_optional_old.jsonl --out data\s6n7.old.jsonl
flowjudge ingest --input fixtures\s6_n7_optional_new.jsonl --out data\s6n7.new.jsonl
flowjudge infer  --input data\s6n7.old.jsonl --out data\s6n7.old.inferred.json
flowjudge infer  --input data\s6n7.new.jsonl --out data\s6n7.new.inferred.json
flowjudge snapshot --input data\s6n7.old.inferred.json --name old --db data\s6n7.db
flowjudge snapshot --input data\s6n7.new.inferred.json --name new --db data\s6n7.db
flowjudge judge --old old --new new --db data\s6n7.db --out data\s6n7.judgment.json
Write-Host "s6n7 judge exit=$LASTEXITCODE"
flowjudge baseline --old old --new new --db data\s6n7.db --out data\s6n7.baseline.json
Write-Host "s6n7 baseline exit=$LASTEXITCODE"
```

期望：FlowJudge `exit=2` / `inconclusive`；Naive `exit=1` / `breaking`。

再 n=8（刚达默认阈值）：

```powershell
flowjudge ingest --input fixtures\s6_n8_required_old.jsonl --out data\s6n8.old.jsonl
flowjudge ingest --input fixtures\s6_n8_required_new.jsonl --out data\s6n8.new.jsonl
flowjudge infer  --input data\s6n8.old.jsonl --out data\s6n8.old.inferred.json
flowjudge infer  --input data\s6n8.new.jsonl --out data\s6n8.new.inferred.json
flowjudge snapshot --input data\s6n8.old.inferred.json --name old --db data\s6n8.db
flowjudge snapshot --input data\s6n8.new.inferred.json --name new --db data\s6n8.db
flowjudge judge --old old --new new --db data\s6n8.db --out data\s6n8.judgment.json
Write-Host "s6n8 judge exit=$LASTEXITCODE"
flowjudge baseline --old old --new new --db data\s6n8.db --out data\s6n8.baseline.json
Write-Host "s6n8 baseline exit=$LASTEXITCODE"
python -c @"
import json
j = json.load(open('data/s6n8.judgment.json', encoding='utf-8'))
print('overall', j['overall'])
for item in j['judgments']:
    if item.get('field_path') == ['email']:
        ev = item['old_evidence']
        print(item['verdict'], item['reason'], 'occ/n=', ev['occurrences'], '/', ev['total_samples'])
"@
```

期望：两边都是 `breaking` / `exit=1`；email 的 `occ/n= 8 / 8`。

讲：默认阈值由 `tests/test_confidence.py` 锁死。`classify(7,7)==insufficient`，`classify(8,8)==high`。没有为了好看的精确率去改 n。

---

## 第 10 步 · S7 请求新增必填（Naive 漏报）

新版本给 `POST /orders/{id}` 的请求体加了高置信 `coupon`。这破坏客户端，应判 breaking。Naive 只看旧响应字段，会漏。

```powershell
flowjudge ingest --input fixtures\s7_request_break_old.jsonl --out data\s7.old.jsonl
flowjudge ingest --input fixtures\s7_request_break_new.jsonl --out data\s7.new.jsonl
flowjudge infer  --input data\s7.old.jsonl --out data\s7.old.inferred.json
flowjudge infer  --input data\s7.new.jsonl --out data\s7.new.inferred.json
flowjudge snapshot --input data\s7.old.inferred.json --name old --db data\s7.db
flowjudge snapshot --input data\s7.new.inferred.json --name new --db data\s7.db
flowjudge judge --old old --new new --db data\s7.db --out data\s7.judgment.json
Write-Host "s7 judge exit=$LASTEXITCODE"
flowjudge baseline --old old --new new --db data\s7.db --out data\s7.baseline.json
Write-Host "s7 baseline exit=$LASTEXITCODE"
python -c @"
import json
j = json.load(open('data/s7.judgment.json', encoding='utf-8'))
b = json.load(open('data/s7.baseline.json', encoding='utf-8'))
print('FJ', j['overall'], 'Naive', b['overall'])
for item in j['judgments']:
    if item['verdict'] == 'breaking':
        print(item['field_path'], item['reason'])
"@
flowjudge report --judgment data\s7.judgment.json --out data\s7.report.html
```

期望：

- `s7 judge exit=1`，FlowJudge `breaking`
- `s7 baseline exit=0`，Naive `compatible`（漏报，预期）
- 字段 `['$request', 'coupon']`，reason「新版本新增高置信请求必填字段」

讲：删除请求字段不报 breaking；只有新版本新增高置信请求必填才 breaking。

---

## 第 11 步 · generate（骨架，不是创新点）

用 S2 的旧快照生成 pytest：

```powershell
flowjudge generate --snapshot old --db data\s2.db --out data\test_contract_s2.py
Write-Host "generate exit=$LASTEXITCODE"
Get-Content data\test_contract_s2.py
pytest data\test_contract_s2.py -q
```

期望：`generate exit=0`；文件里有 `def test_contract_get_users_id_200` 和 `pass`；`1 passed`。

讲：生成体仍是骨架。创新仍是三路判定，不是「会生成测试」。

---

## 第 12 步 · 版本对照表

```powershell
flowjudge compare --out data\version-compare.md
Write-Host "compare exit=$LASTEXITCODE"
Get-Content data\version-compare.md
```

期望 `compare exit=0`，表里是：

| 方法 | TP | FP | TN | FN | 精确率 | 召回率 |
|---|---|---|---|---|---|---|
| Naive | 3 | 2 | 1 | 1 | 0.60 | 0.75 |
| FlowJudge | 4 | 0 | 3 | 0 | 1.00 | 1.00 |

正类 = breaking；inconclusive 计 not_breaking。  
S1 / S6(n=7) 是 Naive 误报。S7 是 Naive 漏报。  
讲清楚：这是本仓库 fixtures 的最小实证，不是生产 API 评估。

仓库里已提交的副本：`docs/reports/version-compare.md`。

---

## 第 13 步 · 打开演示索引（可选）

仓库已提交一套 HTML 和截图，答辩时若现场生成的页来不及切，直接打开索引：

```powershell
python -m http.server 8765 --directory docs\reports\demo-html
```

浏览器：`http://127.0.0.1:8765/`  
截图：`docs/reports/screenshots/01-index.png` … `10-version-compare.png`。

---

## 结束检查单

做到这里演示结束。对照下面全部勾上再散场：

- [ ] `pytest -q` → 41 passed
- [ ] S5 产物无 `secret-token-xyz`，请求头是 `***`
- [ ] S1：`judge exit=2` inconclusive，`baseline exit=1` breaking；HTML 有 n=5 证据
- [ ] capture 源码搜不到 `flowjudge.infer` / `flowjudge.judge`；addon 只 append
- [ ] S2：两边 breaking，email occ/n=20/20
- [ ] S2 + `--optional`：FlowJudge compatible / exit=0
- [ ] S3：两边 compatible / exit=0
- [ ] S4：breaking，类型不兼容
- [ ] S6 n=7：FlowJudge inconclusive；n=8：breaking
- [ ] S7：FlowJudge breaking（`$request.coupon`），Naive compatible
- [ ] generate 写出带 `pass` 的 pytest 且能跑
- [ ] compare 表 Naive 0.60/0.75 vs FlowJudge 1.00/1.00

PowerShell 里收工：

```powershell
deactivate
```

`data/` 已 gitignore，不必提交。

---

## 开场 30 秒（第 0 步之前说）

改接口时单元测试能过，联调才发现少字段、改类型。Pact / OpenAPI 要人手维护完整文档；mitmproxy2swagger、Optic 能从流量推断契约，但会把「样本里每次都出现」当成「协议规定必填」。可选字段前几次碰巧都在，下一次合法缺席就被报成破坏性变更。

FlowJudge 填的是中间这块：**流量不完整时，输出带证据的三路判定**，而不是红/绿两档。

| 方法 | 行为 |
|---|---|
| Naive 基线 | 出现率 = 100% 就当必填；新样本缺席 → breaking。没有 inconclusive。 |
| FlowJudge | 出现率 = 100% **且** `n ≥ 8` 才是高置信必填；`n < 8` 一律 insufficient → inconclusive。 |

---

## 算法（讲解时不要改口）

### 架构

```
开发者 HTTP 客户端
        │
        ▼
[Capture]  HAR/JSONL 读取，或 mitmproxy addon 只把原始 flow 追加到 data/flows/（gitignore）
        │
        ▼
[Sanitize]  密钥打码。这是 Infer / Store 的唯一入口
        │
        ▼
[Infer]  路径模板 + 字段 evidence + 置信度
        │
        ▼
[Store]  SQLite 快照
        ├─► [Judge]    breaking / compatible / inconclusive
        ├─► [Baseline] Naive 对照，不进默认判定路径
        ├─► [Report]   HTML / CLI
        └─► [Generate] pytest 骨架
```

两道红线：capture 不得出现 `flowjudge.infer` / `flowjudge.judge`；原始 token 不得进可提交产物。

### 路径模板

对 URL path 按 `/` 分段，去掉 query，按顺序：整段 UUID → `{uuid}`；整段十进制整数 → `{id}`；整段长度 ≥ 16 的十六进制 → `{hash}`；否则字面量。  
`/api/v1/users/12` → `/api/v1/users/{id}`，`v1` 不会变成 `{id}`。

### 置信度（默认阈值，测试锁死）

`n = total_samples`，`presence = occurrences / n`：

```
if n < 8:                 insufficient
elif presence == 1.0:     high
elif presence >= 0.9:     low
elif presence > 0:        optional
```

`n < 8` 时即使 presence=1.0 也是 insufficient。

### 三路判定

对 old 中每个字段：

1. old=`high` 且 new 缺失 → **breaking**（字段删除）
2. old=`high` 且类型去掉 `null` 后交集为空 → **breaking**（类型不兼容）
3. old=`low` 且 new 缺失 → **inconclusive**（不得判 breaking）
4. old=`insufficient` → **inconclusive**
5. 新版本 `$request.*` 高置信且 old 没有 → **breaking**（破坏客户端）
6. 其余继续

全部看完：breaking > inconclusive > compatible。  
新快照多出来的**响应**字段是兼容演进。删除请求字段不报 breaking。状态码不同视为不同契约。

---

## 问答预备

**为什么 n=8？**  
默认阈值，测试锁死。样本太少时「每次都出现」没有统计意义。可以加配置，但默认语义不能悄悄改。

**为什么不直接做 JSON Schema diff？**  
Habib et al. 的 subschema 兼容假定 schema 已经正确。流量推断出来的 schema 天生带噪声，不能当事实做 diff。

**为什么判定看请求 body？**  
Sprint 1 只对响应做破坏性检查。现在：新版本给请求新增高置信必填字段才判 breaking。删除请求字段不报 breaking。

**生成测试算创新吗？**  
不算。`generate` 已挂 CLI/CI，生成体仍是 `pass`。创新仍是三路判定。

**对照表 1.00/1.00 是不是过拟合？**  
是本仓库 fixtures 的最小实证，不是外部生产 API。报告里必须这么说。

---

## 仓库地图（讲解时指文件）

| 问题 | 文件 |
|---|---|
| 数据模型 | `src/flowjudge/models.py` |
| 脱敏 | `src/flowjudge/sanitize.py` |
| 读流量 | `src/flowjudge/capture/reader.py` |
| 代理只落盘 | `src/flowjudge/capture/addon.py` |
| 路径模板 | `src/flowjudge/infer/paths.py` |
| 字段展开 | `src/flowjudge/infer/fields.py` |
| 置信度 | `src/flowjudge/infer/confidence.py` |
| 推断流水线 | `src/flowjudge/infer/pipeline.py` |
| 三路判定 | `src/flowjudge/judge/engine.py` |
| 可选白名单 | `src/flowjudge/judge/whitelist.py` |
| Naive 基线 | `src/flowjudge/baseline/naive.py` |
| 快照库 | `src/flowjudge/store/db.py` |
| HTML 报告 | `src/flowjudge/report/html.py` |
| 对照表 | `src/flowjudge/report/compare.py` |
| 生成骨架 | `src/flowjudge/generate/pytest_gen.py` |
| CLI | `src/flowjudge/cli.py` |
| 规格（语义锁） | `docs/superpowers/specs/2026-09-15-flowjudge-design.md` |
| 期末正文 | `docs/reports/final-report.md` |
