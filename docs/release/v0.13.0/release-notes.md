# QuantFlow v0.13.0

发布日期：2026-12-26  
前端版本：QuantFlow Station `v0.5.0`（独立 SemVer）

## 亮点

**准机构北极星（QI-W0..QI-W3）生产接线全量收口与 GitHub Actions CI/Release 绿灯大版本**——在不改动历史 `v0.12.0` 标签的前提下，一次性清偿 Linux/Python 3.11 洁净环境 Mypy 阻塞及 6 组 P1 架构/安全/量化审计遗留项，实现：

1. **Linux / Python 3.11 洁净环境 CI/Release 绿灯**：`pyproject.toml` 补齐 `"PIL"` / `"PIL.*"` Mypy overrides，`model_artifact.py` 消除 `[no-any-return]`，全仓 `mypy quantflow tests` 496 文件零报错。
2. **熔断器 HALF_OPEN 真探活与零跨层私有属性**：`GatewayBase` / `PaperGateway` / `OKXGateway` 统一实现公开 `fetch_time()`；`ExchangeHealthMonitor.probe_half_open` 仅在非 `None` 探活成功时推进恢复并保持单一健康记账人；`TradingSession` 彻底消除 `getattr(gateway, "_exchange", None)`。
3. **密码学双人审批 + ESMA 再校准守卫主链接线**：`PromotionGateFSM.evaluate_stage_2_to_3` 与 `ModelRegistry.promote_to_live` 强制校验 HMAC-SHA256 `DualHumanApproval`（绑定 `role` 与 `notional_cap_usd`，拒绝单人正则 `HumanLiveApproval`），并接入 `EsmaRecalibrationGuard`（未来时间戳直接停机）。
4. **多 Sleeve 资本治理、有符号净敞口与 CVaR 可行集修复接线**：`PendingReservationLedger` 与 `PortfolioManager` 全生命周期同步，`RiskEngine` 按 `PendingView.order_ids` 去重并正确聚合多空有符号净敞口；`TradingSession` 自动装载 `algo_inventory.yaml`、`SleeveRegistry`、`PendingReservationLedger` 与 `LinearCVaRConstraintRepairer`。
5. **诚实统计门与对称资金费率按 Bar 归一化**：`validation_gate` 改为基于单次 `BacktestEngine` 策略权益收益计算 DSR / MinTRL 偏度与峰度并复用至 `Model-5`，按 bar 时长归一化 `assumed_abs_funding_per_8h` 并对多空双向对称扣减。
6. **SRE/灰度治理生产化与边界加固**：Station 监控快照（73 schemas）与 `quantflow status` 输出 RTS 6 算法清单数量、`ErrorBudgetPolicy` 与诚实待演练 `RehearsalDrillReceipt`；`TradingSession` 接入 `HysteresisRollbackPolicy`、`BlueGreenHandoverPlan` 与周期性 `check_canary_rollback()`；加固 `AppConfig` deepcopy/model_copy、人机覆盖并发 409 响应与 `OpenInterestFeatures` 防护。

## 验证摘要

- 全仓 `pytest`：**3,757 passed, 3 skipped, 1 xpassed**（0 failed）
- 行+分支双 100% 覆盖率：**25,564 / 25,564 stmts（100.00%）· 7,220 / 7,220 branches（100.00%）**
- 静态与契约门禁：Ruff、Mypy（496 files）、WCAG（28/28）、OpenAPI/TS（73 schemas）、ML Test Score（7.0/7.0）、Pragma（27 ≤ 31）、AST 架构层门禁、`pip-audit`（0 CVEs）全绿。

完整变更列表见 [CHANGELOG.md](../../../CHANGELOG.md)，详细测试与安全证据见 [test-report.md](test-report.md) 与 [security-report.md](security-report.md)。
