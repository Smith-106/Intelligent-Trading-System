# v0.13.2 安全报告

审计日期：2026-12-26

## 1. 本次审查硬缺陷安全与可靠性加固摘要

| 类别 | 加固内容 | 覆盖范围 |
|------|----------|----------|
| **实盘蓝绿交接前置 Fail-Closed 门禁（`SPEC-001` / `STD-009`）** | `TradingSession.start(mode="live" \| "okx")` 在调用 `ExecutionEngine.start()` 建连前强制检查 `BlueGreenHandoverPlan.reconciled_before_cutover`，未完成对账前拒绝启动实盘 | `trading/session.py` |
| **密码学双人审批空白密钥与签名前参数拦截（`STD-008`）** | `DualHumanApproval.verify()` 与 `sign_human_approval()` 统一拒绝空字符串与纯空白 `hmac_key`；签名前强校验正有限 `notional_cap_usd`、非空字段与禁止 `|` 分隔符注入 | `common/promotion_governance.py` |
| **预留账本碰撞防护与单锁原子化（`STD-002` / `STD-003` / `STD-007`）** | `PendingReservationLedger.rekey()` 在移除旧键前拦截 `new_order_id` 碰撞并抛 `ValueError`；`PortfolioManager.reserve()` 改用单锁 `upsert()` 并在无效 `notional` 时主动 `release()`；`RiskEngine` 补全 ledger-only `strategy_abs` 与复合策略 `sleeve_abs` | `common/portfolio_governance.py`, `signal/portfolio.py`, `signal/risk_engine.py` |
| **时钟漂移异常值防护与熔断探针语义分离（`STD-004` / `STD-005`）** | `_coerce_server_timestamp()` 统一拒绝 `bool`、非数值、NaN/±inf 与 `<= 0`；`ExchangeHealthMonitor.probe_half_open()` 区分 void 成功（`None`）与显式失败（`False`，重锚冷却），`TradingSession` 侧 `fetch_time` 探针包装保持 fail-closed | `execution/exchange_health.py`, `trading/session.py` |
| **灰度回滚配额一致性与事件循环保护（`STD-006` / `SPEC-005`）** | 健康周期不再触发 `ModelRegistry.retire_on_rollback` 同步读盘；回滚异常时不消耗 24h 配额 | `trading/session.py` |
| **诚实 SRE Error Budget 与待演练状态（`STD-001` / `SPEC-004` / `STD-010`）** | 不再把离散告警计数伪装为停机分钟数；统一通过 `pending_quarterly_drill_receipt()` 诚实展示 `passed=False` | `common/sre_governance.py`, `web/service.py`, `cli/main.py` |

## 2. 依赖漏洞审计（`pip-audit`）

- 执行 `.venv\Scripts\pip-audit.exe --requirement requirements-lock.txt --strict --no-deps --disable-pip` 与 `--local`：**No known vulnerabilities found（0 CVEs）**。
- GitHub Actions 全部工作流动作维持完整 40 位 Commit SHA 锁定。

## 3. 非阻塞外部扫描与实盘前密钥说明

- 定时工作流 `Gitleaks full history`（非 PR/Release 阻塞门禁）既有历史告警留待 OSS Scheme C 开源可见性人工裁决时按批准流程处置，严禁未经授权重写历史。
- 实盘部署前须配置 `QUANTFLOW_AUDIT_HMAC_KEY`、`QUANTFLOW_APPROVAL_HMAC_KEY` 及 `QUANTFLOW_STATION_TOKEN`（如非纯本机环回使用）。
