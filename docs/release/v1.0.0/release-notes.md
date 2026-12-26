# QuantFlow v1.0.0

发布日期：2026-12-26  
前端版本：QuantFlow Station `v1.0.0`（与后端同步对齐 1.0.0 GA）

## 里程碑说明

**QuantFlow v1.0.0 正式版（General Availability）**——面向个人与小团队的 Crypto（OKX）量化研究与交易操作系统正式版。本版本建立在 `v0.13.2` 全量双 100% 覆盖率、独立双轴代码审查零硬缺陷与 Ubuntu Linux / Python 3.11 洁净环境双绿 CI 基线之上，将后端 `quantflow`（`0.13.2 → 1.0.0`）与前端 `quantflow-station`（`0.5.0 → 1.0.0`）同步升级至 `1.0.0` 正式版本，同时保持对既有 `0.12.x` / `0.13.x` 配置的完全向后兼容。

## 核心能力总览

1. **六层单向确定性架构与事件驱动内核**：
   - 完整覆盖 L1 数据（OKX / Binance Archive / Bybit V5 + Parquet Hive + DuckDB + PIT 特征管道）→ L2 指标因子 → L3 策略研发（纯向量化 `BacktestEngine` + Optuna）→ L4 信号风控（半 Kelly、VaR/CVaR、多策略/多成分 `SleeveRegistry`、`PendingReservationLedger` 原子预留账本、`LinearCVaRConstraintRepairer`）→ L5 交易执行（`TradingSession` 统一 `paper↔live` 路径、不可绕过 `PreTradeHardGuard`、SQLite WAL 订单日志、9 字段 SHA-256 哈希链审计、滞回熔断器 `HALF_OPEN` 公开 `fetch_time` 探活、可重试状态机 Kill Switch）→ L6 监控运维（Prometheus / Grafana / ISA-18.2 Alertmanager）。
2. **防过拟合与准机构治理主链**：
   - 哈希链 SQLite `TrialLedger`（零抽屉效应）+ 策略收益 DSR / MinTRL + CSCV-PBO + Purged-WFO + 按 bar 周期归一化多空对称 Funding 建模 + 4-Stage `PromotionGateFSM`。
   - 主晋升链强制接入密码学双人审批 `DualHumanApproval.verify(hmac_key)` 与 `EsmaRecalibrationGuard`；实盘启动前强制校检 `BlueGreenHandoverPlan.reconciled_before_cutover`（fail-closed）；灰度回滚 `check_canary_rollback()` 具备零盘读健康快路径与异常不扣配额保护。
3. **QuantFlow Station v1.0.0 业务工作台**：
   - React 19 + Vite + TypeScript 现代前端 + aiohttp 后端，25 个 REST/SSE API 端点，OpenAPI 3.1 → TypeScript 单源契约（73 schemas），零 `unsafe-inline` 严格 CSP，WCAG 28/28 对比度门禁，What-If 试算、30 日人机 Override Rate（原子冲突检测返回 HTTP 409）及诚实 SRE Error Budget / RTS 6 治理视图。
4. **非破坏性配置兼容**：
   - `v1.0.0` 显式保留 `DataConfig.redis_url` 向后兼容占位字段（无运行时 Redis 连接），确保旧版 YAML 在 `ConfigDict(extra="forbid")` 下零改动平滑升级。

## 重要实盘安全声明（P3 红线保留）

> `v1.0.0` 为**软件工程正式版（GA）**，**绝不跳过实盘前运营与墙钟安全门禁**。  
> 在切换真实资金实盘（`--mode live`）前，操作者仍须按准机构标准完成：
> - 28 天 `STAGE_2_SHADOW` 模拟盘浸泡（当前旧 `T023/T024` 维持 `4/7` 诚实记录）
> - OKX 沙箱真实接口联调与对账切流验证（满足 `BlueGreenHandoverPlan.reconciled_before_cutover=True`）
> - 季度 KillSwitch 实操演练签收（当前系统诚实标记 `RehearsalDrillReceipt.passed=False` / `PENDING`）
> - 真密码学双人 HMAC 审批签发（配置 `QUANTFLOW_APPROVAL_HMAC_KEY`、`QUANTFLOW_AUDIT_HMAC_KEY`）

## 验证摘要

- 全仓 `pytest`：**3,761 passed, 3 skipped, 1 xpassed**（0 failed）
- 行+分支双 100% 覆盖率：**25,597 / 25,597 stmts（100.00%）· 7,238 / 7,238 branches（100.00%）**
- 静态、契约与安全门禁：Ruff（560 files）、Mypy（496 files，含无 Pillow 洁净 Linux/Python 3.11 环境）、前端 Station v1.0.0（Oxlint 71 files · Vitest 27/27 · Vite build）、WCAG（28/28）、OpenAPI/TS（73 schemas）、ML Test Score（7.0/7.0）、Pragma（27 ≤ 31）、AST 架构层门禁（6/6）、`pip-audit`（0 CVEs）全绿。

完整变更列表见 [CHANGELOG.md](../../../CHANGELOG.md)，详细测试、安全与已知边界见 [test-report.md](test-report.md)、[security-report.md](security-report.md) 与 [known-issues.md](known-issues.md)。
