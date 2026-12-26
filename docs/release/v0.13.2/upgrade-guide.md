# v0.13.2 升级指南（0.13.1 → 0.13.2）

## 行为变更与注意事项

1. **实盘蓝绿交接计划改为前置 Fail-Closed 门禁（重要）**：
   - 当 `TradingSession` 通过 `configure_canary_governance(handover_plan=...)` 配置了 `BlueGreenHandoverPlan` 且 `reconciled_before_cutover=False` 时，调用 `start(mode="live")` 或 `start(mode="okx")` 将在连接交易所之前直接抛出 `RuntimeError`。
   - CLI（`quantflow run --mode live`）与 Station 默认构造的 `BlueGreenHandoverPlan` 带有 `reconciled_before_cutover=(mode != "live")`，因此在完成实盘切流前对账并显式传入 `reconciled_before_cutover=True` 之前，默认阻断实盘启动。
2. **Station 与 CLI Error Budget 诚实遥测语义**：
   - `MonitoringSnapshotResponse.governance.error_budget` 不再将离散日志数 `error_events` 折算为 `downtime_minutes`，默认基于 `downtime_minutes=0.0` 评估并在 `reason` 中显式注明 `telemetry=unmeasured_downtime (discrete_error_events=<N> tracked separately)`；OpenAPI 73-schema 字段结构 100% 向后兼容。
3. **`PendingReservationLedger.rekey()` 与 `sign_human_approval()` 严格校验**：
   - `rekey(old_order_id, new_order_id)` 当 `new_order_id` 已存在时抛出 `ValueError`（不再静默覆盖活跃预留）；测试或自定义网关桩须保证不同活跃订单返回唯一 `order_id`。
   - `sign_human_approval()` 与 `DualHumanApproval.verify()` 拒绝空白 `hmac_key`、非正/非有限 `notional_cap_usd`、空字段及含 `|` 的字段值。
4. **`ExchangeHealthMonitor.probe_half_open()` 通用 void 探针恢复**：
   - 无异常返回 `None` 的通用异步探针视为成功；显式返回 `False` 或抛异常则重锚冷却。`TradingSession` 侧 `fetch_time` 探针已内置 `_coerce_server_timestamp()` 包装，仍对 `None`/非法时间戳保持 fail-closed。

## 升级步骤

1. 更新代码或安装 GitHub Release 产物：
   ```bash
   git pull
   pip install -e ".[dev]"
   ```
   或：
   ```bash
   pip install quantflow-0.13.2-py3-none-any.whl
   ```
2. 从源码运行时重建前端静态资产（如已同步 OpenAPI 产物）：
   ```bash
   cd frontend && npm ci && npm run build
   ```
3. 验证版本与状态：
   ```bash
   python -c "import quantflow; print(quantflow.__version__)"   # 应输出 0.13.2
   quantflow status
   ```

## 数据兼容性

- Parquet Hive 分区、DuckDB、SQLite WAL、审计哈希链与 JSONL 日志格式完全向后兼容，无需数据迁移。
