# v0.13.1 升级指南（0.12.0 / 0.13.0 → 0.13.1）

## 行为升级与注意事项

1. **推荐跨过未发布的 `v0.13.0` 直接升级至 `v0.13.1`**：
   - `v0.13.1` 完整包含 `v0.13.0` 全部准机构生产接线与 6 组 P1 安全/量化加固，并修复了 Linux / Python 3.11 洁净环境 CI 测试与 `StationHistoryStore._read_tail_lines` 跨 64 KB 块边界拼接错位问题。
2. **晋升主链强制密码学双人审批（Fail-Closed）**：
   - `PromotionGateFSM.evaluate_stage_2_to_3()` 与 `ModelRegistry.promote_to_live()` 强制要求经 `sign_human_approval()` 生成且通过 `DualHumanApproval.verify(hmac_key)` 验证的双人签名（两位不同 `approver_id` 与不同 `role`）。
   - 请通过 `approval_hmac_key` 参数或环境变量 `QUANTFLOW_APPROVAL_HMAC_KEY` 提供验签密钥；未提供时晋升 fail-closed。
3. **网关探活接口公开化**：
   - `GatewayBase` 提供默认 `async def fetch_time(self) -> int | None`（`OKXGateway` 与 `PaperGateway` 均已完整实现）；自定义网关如需支持熔断器 `HALF_OPEN` 主动探活，覆写 `fetch_time()` 即可。
4. **`validation_gate` 策略收益矩估计与资金费率归一化**：
   - `validation_gate` 使用策略权益曲线收益计算 DSR / MinTRL 的偏度与超额峰度，并按 bar 时长（`bar_hours / 8.0`）对多空双向对称扣减 `assumed_abs_funding_per_8h`。
5. **Station 监控契约扩展（73 schemas）**：
   - `MonitoringSnapshotResponse` 含 `governance` 字段（`MonitoringGovernanceBlock`），`/api/session/override` 对空白 `reason` 返回 `400`，对并发触发 30 日 `BLOCK` 上限返回 `409`。

## 升级步骤

1. 更新代码与运行依赖：
   ```bash
   git pull
   pip install -e ".[dev]"
   ```
   或直接安装 GitHub Release 产物：
   ```bash
   pip install quantflow-0.13.1-py3-none-any.whl
   ```
2. 若启用实盘晋升门，在 `.env` 中配置 `QUANTFLOW_APPROVAL_HMAC_KEY`（严禁写入仓库 YAML）。
3. 从源码运行前端 Station 时重新构建静态资产：
   ```bash
   cd frontend && npm ci && npm run build
   ```
4. 运行自检确认版本与状态：
   ```bash
   python -c "import quantflow; print(quantflow.__version__)"   # 应输出 0.13.1
   quantflow status
   ```

## 数据兼容性

- Parquet Hive 分区、DuckDB 数据库、WAL、审计哈希链与 JSONL 历史日志格式完全向后兼容，无需数据迁移。
