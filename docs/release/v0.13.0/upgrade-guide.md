# v0.13.0 升级指南（0.12.0 → 0.13.0）

## 行为升级与注意事项

1. **晋升主链强制密码学双人审批（Fail-Closed）**：
   - `PromotionGateFSM.evaluate_stage_2_to_3()` 与 `ModelRegistry.promote_to_live()` 不再接受仅做正则格式校验的单人 `HumanLiveApproval`，必须传入经 `sign_human_approval()` 生成且通过 `DualHumanApproval.verify(hmac_key)` 验证的双人签名（两位不同 `approver_id` 与不同 `role`）。
   - 请通过 `approval_hmac_key` 参数或环境变量 `QUANTFLOW_APPROVAL_HMAC_KEY` 提供验签密钥；未提供时晋升 fail-closed。
2. **网关探活接口公开化**：
   - `GatewayBase` 新增默认 `async def fetch_time(self) -> int | None`（默认返回 `None`）；`OKXGateway` 与 `PaperGateway` 均已提供完整实现。自定义第三方网关如需支持熔断器 `HALF_OPEN` 主动探活，覆写 `fetch_time()` 即可。
3. **`validation_gate` 策略收益矩估计与资金费率归一化**：
   - `validation_gate` 现使用真实策略权益曲线收益计算 DSR / MinTRL 的偏度与超额峰度，并按 bar 时长（`bar_hours / 8.0`）对多空双向对称扣减 `assumed_abs_funding_per_8h`。高偏度/重尾策略的 `MinTRL` 要求可能较旧版更严格，属诚实统计行为修正。
4. **Station 监控契约扩展（70 → 73 schemas）**：
   - `MonitoringSnapshotResponse` 新增 `governance` 字段（`MonitoringGovernanceBlock`），前端 `api-types.ts` 与 `station-openapi.json` 已同步生成。
   - `/api/session/override` 对空白 `reason` 返回 `400`，对并发触发 30 日 `BLOCK` 上限返回 `409`。
5. **CLI 与 Station 自动装配灰度治理**：
   - `TradingSession` 默认自动加载 `quantflow/config/algo_inventory.yaml`、`PendingReservationLedger` 与 `LinearCVaRConstraintRepairer`，并支持 `configure_canary_governance(rollback_policy=..., handover_plan=...)`。

## 升级步骤

1. 更新代码与运行依赖：
   ```bash
   git pull
   pip install -e ".[dev]"
   ```
   或直接安装发布产物：
   ```bash
   pip install dist/quantflow-0.13.0-py3-none-any.whl
   ```
2. 若启用实盘晋升门，在 `.env` 中配置 `QUANTFLOW_APPROVAL_HMAC_KEY`（严禁写入仓库 YAML）。
3. 从源码运行前端 Station 时重新构建静态资产：
   ```bash
   cd frontend && npm ci && npm run build
   ```
4. 运行自检确认版本与状态：
   ```bash
   python -c "import quantflow; print(quantflow.__version__)"   # 应输出 0.13.0
   quantflow status
   ```

## 数据兼容性

- Parquet Hive 分区、DuckDB 数据库、WAL 与审计哈希链格式与 v0.12.0 完全兼容，无需数据迁移。
