# v1.0.0 安全报告

审计日期：2026-12-26

## 1. 正式版安全基线与生产治理防线

`QuantFlow v1.0.0` 完整继承并锁定 `v0.13.0` → `v0.13.2` 全部准机构安全与可靠性防线，且本次正式版发布未引入任何代码降级或豁免：

| 类别 | 防线内容 | 覆盖范围 |
|------|----------|----------|
| **不可绕过实盘前置风控与交接门禁** | L5 `PreTradeHardGuard` + `TradingSession.start(mode="live" \| "okx")` 建连前强制校检 `BlueGreenHandoverPlan.reconciled_before_cutover`（未对账时 fail-closed 拒启） | `execution/`, `trading/session.py` |
| **密码学双人审批与重校准保护** | `DualHumanApproval.verify(hmac_key)` 与 `sign_human_approval()` 拒绝空/纯空白密钥、非正/非有限名义额、空字段与 `|` 分隔符注入；主晋升链同步接入 `EsmaRecalibrationGuard` | `common/promotion_governance.py`, `strategy/validation/promotion_fsm.py`, `strategy/model_registry.py` |
| **预留账本并发一致性与多策略敞口预算** | `PendingReservationLedger` 单锁原子 `upsert()` + 碰撞保护 `rekey()` + `PortfolioManager` / `RiskEngine` `PendingView.order_ids` 去重与复合策略 `sleeve_abs` 对齐 | `common/portfolio_governance.py`, `signal/portfolio.py`, `signal/risk_engine.py` |
| **熔断探活、时钟漂移与灰度回滚保护** | 公开 `fetch_time()`（零 `_exchange` 跨层访问）、`_coerce_server_timestamp()` 强校验、健康周期无盘读回滚检查及异常不扣配额 | `execution/exchange_health.py`, `trading/session.py` |
| **诚实 SRE 遥测与 Station 安全边界** | `downtime_minutes=0.0` + `telemetry=unmeasured_downtime` 诚实标注、`pending_quarterly_drill_receipt()`（`passed=False`）、零 `unsafe-inline` 严格 CSP、原子覆写冲突 HTTP 409 | `common/sre_governance.py`, `web/service.py`, `web/history.py`, `web/app.py` |
| **防过拟合与可审计性** | 9 字段 SHA-256 审计哈希链、SQLite WAL 订单日志、哈希链 `TrialLedger`、签名 `ModelArtifact` | `common/`, `execution/`, `strategy/` |

## 2. 依赖漏洞审计（`pip-audit`）

- 执行 `.venv\Scripts\pip-audit.exe --requirement requirements-lock.txt --strict --no-deps --disable-pip` 与 `--local`：**No known vulnerabilities found（0 CVEs）**。
- GitHub Actions 全部工作流动作维持完整 40 位 Commit SHA 锁定，Release 工作流坚持最小权限 `contents: write`。

## 3. 非阻塞外部扫描与实盘前密钥要求

- 定时工作流 `Gitleaks full history`（非 PR/Release 阻塞门禁）既有历史告警留待 OSS Scheme C 开源可见性人工裁决时按批准流程处置，本版本不执行未授权历史重写。
- 实盘部署前须通过环境变量配置 `QUANTFLOW_AUDIT_HMAC_KEY`、`QUANTFLOW_APPROVAL_HMAC_KEY` 及 `QUANTFLOW_STATION_TOKEN`（禁止硬编码至代码或提交 `.env`）。
