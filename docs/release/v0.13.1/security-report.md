# v0.13.1 安全报告

审计日期：2026-12-26

## 1. 安全与治理加固摘要（继承 v0.13.0 并补齐多块日志读取完整性）

| 类别 | 加固内容 | 覆盖范围 |
|------|----------|----------|
| **审计/历史日志跨块读取完整性修复** | 修复 `StationHistoryStore._read_tail_lines` 跨越 64 KB 块边界时误拼 `parts[0]` 导致首行丢失与跨块 JSON 行损坏的缺陷，确保大体积 JSONL 审计与会话事件尾读完整性 | `history.py`, `test_coverage_web_tail.py` |
| **密码学双人审批强约束** | `DualHumanApproval.verify(hmac_key)` 绑定 `model_id` / `notional_cap_usd` / `approver_id` / `role` / `signed_at_utc`，拒绝分隔符注入 `|`、空白字段、同人双签与同角色双签；`PromotionGateFSM` 与 `ModelRegistry.promote_to_live` 拒绝单人正则 `HumanLiveApproval`（fail-closed） | `promotion_governance.py`, `promotion_fsm.py`, `model_registry.py` |
| **ESMA 累积再校准防漂移与时钟防篡改** | `EsmaRecalibrationGuard` 对未来时间戳（`timestamp_ms > now_ms`）直接返回 `HALT_RECALIBRATION` 并已接入 `STAGE_2_SHADOW → STAGE_3_CANARY_LIVE` 晋升主链 | `ml_governance.py`, `promotion_fsm.py` |
| **消除跨层私有属性与单记账人探活** | 移除 `TradingSession` 中 `getattr(gateway, "_exchange", None)` 跨层抓取；`OKXGateway.fetch_time()` 加 `CALL_TIMEOUT` 且不双计健康状态；`ExchangeHealthMonitor.probe_half_open` 在 `None` 响应时 fail-closed 返回 `False` | `gateway_base.py`, `okx_gateway.py`, `exchange_health.py`, `session.py` |
| **严格配置深拷贝不变量与路径穿越保护** | `AppConfig.__deepcopy__` 与 `model_copy(deep=True)` 自动重绑 `_parent_app_ref`；`resolve_config_path_safe` 跨 Windows/Linux 实测拦截绝对路径、`..` 遍历与越界解析 | `config.py`, `test_common_coverage.py` |
| **人机覆盖审计防损坏与并发防绕过** | `StationHistoryStore` 剔除缺失/非字符串/不可解析 `created_at` 行，新增 `_io_lock` 原子 `append_human_override_checked()` 防止并发超限竞态；`HumanOverrideRequest.reason` 拒绝空白输入；HTTP `/api/session/override` 并发拒绝对外返回 `409 Conflict` | `history.py`, `schemas.py`, `service.py`, `app.py` |
| **诚实运维门禁（零伪造）** | `MonitoringSnapshotResponse` 与 `quantflow status` 如实报告 `kill_switch_quarterly` 演练为 `PENDING`（`passed=False`），不伪造演练回执或跳过 28 天影子浸泡 | `service.py`, `cli/main.py` |

## 2. 依赖漏洞审计（`pip-audit`）

- 执行 `.venv\Scripts\pip-audit.exe --requirement requirements-lock.txt --strict --no-deps --disable-pip`：**No known vulnerabilities found（0 CVEs）**。
- GitHub Actions 全部工作流动作均维持完整 40 位 Commit SHA 锁定（防供应链篡改）。

## 3. 非阻塞外部扫描说明

- 定时工作流 `Gitleaks full history`（每周扫描全量历史，非 PR/Release 阻塞门禁）存在 1 条既有历史提交告警，将在 OSS Scheme C 开源可见性人工裁决时按既定流程处理，本版本不执行未授权历史重写。
- 实盘部署前须配置 `QUANTFLOW_AUDIT_HMAC_KEY`、`QUANTFLOW_APPROVAL_HMAC_KEY` 及 `QUANTFLOW_STATION_TOKEN`（如非纯本机环回使用）。
