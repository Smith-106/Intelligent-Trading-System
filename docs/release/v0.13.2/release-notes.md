# QuantFlow v0.13.2

发布日期：2026-12-26  
前端版本：QuantFlow Station `v0.5.0`（独立 SemVer）

## 亮点

**独立双轴审查硬缺陷清零与核心治理不变量加固补丁版本**——基于 `v0.13.1` 绿灯基线，全面关闭独立双轴审查（Spec + Standards）识别的全部 11 项可执行硬缺陷（`STD-001..STD-008`、`SPEC-001`、`SPEC-004`、`SPEC-005`）及关联项 `STD-009` / `STD-010` 共享演练回执工厂：

1. **诚实 SRE Error Budget 遥测（`STD-001` / `SPEC-004` / `STD-010`）**：
   - 修复 `quantflow/web/service.py` 将离散错误事件计数 `error_events` 直接传作 `ErrorBudgetSnapshot(downtime_minutes=...)` 导致 4 条错误日志即误触 30 天 99.99% SLO（4.32 分钟）`FREEZE` 的缺陷。
   - Station 监控快照与 `quantflow status` CLI 统一汇报诚实未测量停机时间（`downtime_minutes=0.0`，并在 `reason` / 输出文本中显式标注 `telemetry=unmeasured_downtime` 与独立的 `discrete_error_events`），并复用 `quantflow/common/sre_governance.py` 的 `pending_quarterly_drill_receipt()` 工厂（维持 `passed=False`）。
2. **预留账本原子性、碰撞防护与多策略敞口对齐（`STD-002` / `STD-003` / `STD-007`）**：
   - `PendingReservationLedger` 新增单锁原子 `upsert()`；`rekey()` 在移除旧键前检查目标键碰撞并抛 `ValueError`，消除静默覆盖与瞬时零敞口竞态。
   - `PortfolioManager.reserve()` 改用原子 `upsert()` 并在 `notional <= 0` 或非有限值时 `release()` 清理陈旧账本记录；`rekey_pending()` 先执行账本重键再变更内存表；`_resolve_sleeve_id()` 与 `RiskEngine._check_book_risk_budget()` 对齐复合策略子段与 ledger-only `strategy_abs` / `sleeve_abs` 累计。
3. **密码学审批输入加固（`STD-008`）**：
   - `DualHumanApproval.verify()` 与 `sign_human_approval()` 均拒绝空字符串及纯空白 `hmac_key`；`sign_human_approval()` 签名前严格校验有限正数 `notional_cap_usd`、非空字段与无 `|` 分隔符。
4. **熔断器探活契约、时钟漂移强校验、灰度回滚无盘读与实盘交接门禁（`STD-004` / `STD-005` / `STD-006` / `STD-009` / `SPEC-001` / `SPEC-005`）**：
   - `ExchangeHealthMonitor.probe_half_open()` 恢复通用 void 探针（返回 `None` 无异常视为健康，返回 `False` 或抛异常重锚冷却），`TradingSession` 通过 `_coerce_server_timestamp()` 封装 `fetch_time` 探针并同步防护 `check_clock_drift()` 拒绝 `bool`/非数值/非有限/`<= 0`。
   - `TradingSession.check_canary_rollback()` 在健康周期直接返回而不调用 `ModelRegistry.retire_on_rollback` 同步读盘；在触发回滚时仅在 `retire_on_rollback` 成功返回后才计入 24h 回滚配额。
   - `TradingSession.start(mode="live" | "okx")` 在建立交易所连接前强制校检 `BlueGreenHandoverPlan.reconciled_before_cutover`（未对账时 fail-closed 抛出 `RuntimeError`）。

## 验证摘要

- 全仓 `pytest`：**3,761 passed, 3 skipped, 1 xpassed**（0 failed）
- 行+分支双 100% 覆盖率：**25,597 / 25,597 stmts（100.00%）· 7,238 / 7,238 branches（100.00%）**
- 静态与契约门禁：Ruff（560 files）、Mypy（496 files）、前端 Station（Oxlint 71 files · Vitest 27/27 · Vite build）、WCAG（28/28）、OpenAPI/TS（73 schemas）、ML Test Score（7.0/7.0）、Pragma（27 ≤ 31）、AST 架构层门禁（6/6）、`pip-audit`（0 CVEs）全绿。

完整变更列表见 [CHANGELOG.md](../../../CHANGELOG.md)，详细测试与安全证据见 [test-report.md](test-report.md) 与 [security-report.md](security-report.md)。
