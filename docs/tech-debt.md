# 技术债务账本

格式：ID | 引入周 | 状态 | 描述 | 偿还计划

| ID | 周 | 状态 | 描述 | 偿还计划 |
|---|---|---|---|---|
| TD-001 | W0 | open | mitmproxy addon 只落盘 JSONL 已实现，单测不启动代理。 | 需要真实浏览器链路时再接线 |
| TD-002 | W0 | open | 路径模板只有 uuid/int/hash 三类，真实 API 的 slug（`/users/alice`）会当成字面量，契约碎片化。 | 后续深化路径模板 |
| TD-003 | W0 | closed | 请求新增高置信必填字段已判定 breaking（`$request` path，US-09）。删除请求字段不报 breaking。 | 2026-09-15 偿还 |
| TD-004 | W0 | partial | `flowjudge generate` 已挂 CLI，CI 会生成并跑骨架测试。生成体仍是 `pass`，不能替代完整契约断言。 | 继续充实断言 |
| TD-007 | W9 | open | 自身覆盖率门槛、循环依赖工具未进 CI。目前只有分层源码锁 `tests/test_layers.py`。 | 后续加 pytest-cov / import-linter |
