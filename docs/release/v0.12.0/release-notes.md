# QuantFlow v0.12.0

发布日期：2026-12-26  
前端版本：QuantFlow Station `v0.5.0`（独立 SemVer）

## 亮点

**四波次全维度架构重构、量化保真收口与 DuckDB 2.0 / Pandas 3.1 兼容大版本**——完整落地审计蓝图 `Wave 0` 至 `Wave 3` 共 20 个工程 PR，实现：

1. **零 Shim 六层单向架构 + 严格配置**：`TradingSession` / `PaperReplay` 迁入 `quantflow/trading/`，15/15 处 L3 向上导入与 5/5 处 `scripts.*` 运行时耦合归零，启用 `ConfigDict(extra="forbid")` 与 AST `LAYER_RANK` 架构门禁。
2. **不可绕过硬风控 + WAL 幂等 OMS + 确定性内核**：落地 `Clock` / 确定性 `EventBus`、`SqliteOrderWal`（下单前写意图 + `(venue, exec_id)` 去重）、L5 `PreTradeHardGuard`、9 字段 SHA-256 哈希链审计、4 级优雅降级与可重试 Kill Switch 状态机。
3. **单一特征管道 + 诚实统计门 + 差异化漂移自愈**：落地 `CanonicalFeaturePipeline` 单 DAG、哈希链 SQLite `TrialLedger`、逐期 DSR/MinTRL/CSCV-PBO/Purged-WFO/`Model-5`、Perold 4 分量 Implementation Shortfall、签名 `ModelArtifact`、`DriftMonitor` 自动降险与 4-Stage `PromotionGateFSM`。
4. **QuantFlow Station v0.5.0**：OpenAPI→TS 单源契约（70 schemas）、零 `unsafe-inline` 严格 CSP、WCAG 28/28 对比度达标、全端点 Bearer 鉴权、What-If 试算、持久化工作台、SSE 实时流与 30 日人机 Override Rate（8%/15%）闭环。
5. **最新依赖栈与全门禁全绿**：完整适配 DuckDB 2.0.1 与 Pandas 3.1.2，恢复 `branch = true` + `fail_under = 100` 行+分支双 100% 覆盖率（3,712 passed，24,633 stmts / 6,926 branches 全 0 缺失），`mypy quantflow tests` 485 文件 0 errors，`requirements-lock.txt` 刷新且 `pip-audit` 0 已知漏洞。

## 主要变更摘要

- **Wave 0（止血修复）**：全链路 CWE-532 脱敏与 KOL SSRF/OOM 防御；OKX 空头平仓方向/撤单 fail-closed/累计费双扣/ms-s 对账修复；RiskEngine SHORT/NaN fail-open 与熔断滞回保护；策略不可达退出/0-fill/样本内泄漏修复；解除 `scripts.*` 打包耦合与严格配置 Step 1。
- **Wave 1（核心主干）**：确定性 `Clock` / `EventBus` / `Decimal` 辅助；Single-DAG 特征与 PIT 多源规范 `OpenInterestRecord`；SQLite WAL + `PreTradeHardGuard` + 9 字段审计链；零 Shim 六层迁移 + `extra="forbid"` + `branch = true`；L6 34+ 指标 1:1 对齐、ISA-18.2 告警与 Alertmanager、退役未使用 Redis 容器。
- **Wave 2（保真回测与防过拟合）**：逐根 MtM 回测 + 保守 `PaperGateway` + 4 分量 IS；哈希链 `SQLiteTrialLedger`；修正逐期 DSR/MinTRL/CSCV-PBO/Purged-WFO/`Model-5`；CI/Release 补全前端构建、洁净 venv wheel 冒烟、`pragma <= 31` 棘轮与 `scripts/` 治理。
- **Wave 3（Station UX 与治理闭环）**：签名模型包 + 差异化 `DriftMonitor`；Pydantic→OpenAPI→TS 单源契约与 100x 敞口修复；零 `unsafe-inline` 严格 CSP 与 WCAG 达标；抗崩溃 Kill Switch FSM 与全端点 Bearer 鉴权；工作台持久化/What-If/Override Rate/SSE；4-Stage `PromotionGateFSM` 与 Google ML Test Score 28 项 CI 门禁（7.0/7.0）。
- **兼容与发布收口**：修复 DuckDB 2.0 `execute()`/别名冲突与 Pandas 3.1 `datetime64[us]` 毫秒转换；清零 `mypy quantflow tests`；刷新 `requirements-lock.txt` 并清理过时文档与配置残留。

完整变更列表见 [CHANGELOG.md](../../../CHANGELOG.md)。

## 验证摘要

详情见 [test-report.md](test-report.md) 与 [security-report.md](security-report.md)。
