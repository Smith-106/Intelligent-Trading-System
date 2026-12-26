# v1.0.0 升级指南（0.13.2 → 1.0.0）

## 兼容性说明

- **完全非破坏性升级**：后端 `quantflow`（`0.13.2 → 1.0.0`）与前端 `quantflow-station`（`0.5.0 → 1.0.0`）无破坏性 API、CLI 或配置 Schema 变更。
- **`DataConfig.redis_url` 兼容占位继续保留**：既有 `0.12.x` / `0.13.x` YAML 配置文件中若仍含 `redis_url` 字段，在 `ConfigDict(extra="forbid")` 下可继续零修改加载（运行时不建立 Redis 连接）。
- **OpenAPI 契约完全兼容**：`frontend/src/lib/generated/station-openapi.json` 仅将 `info.version` 同步更新为 `1.0.0`，全部 73 个 Schema 与 25 个 REST/SSE 端点保持 100% 向后兼容。
- **实盘安全门禁不变**：`v0.13.2` 启用的 `BlueGreenHandoverPlan.reconciled_before_cutover` 实盘前置 fail-closed 门禁、密码学双人 HMAC 审批及诚实 SRE 遥测语义在 `v1.0.0` 中完全延续。

## 升级步骤

1. 更新代码或安装 GitHub Release 产物：
   ```bash
   git pull
   pip install -e ".[dev]"
   ```
   或直接安装正式版 Wheel：
   ```bash
   pip install quantflow-1.0.0-py3-none-any.whl
   ```
2. 如从源码运行 Station 工作台，重建前端静态资产：
   ```bash
   cd frontend && npm ci && npm run build
   ```
3. 验证版本与系统状态：
   ```bash
   python -c "import quantflow; print(quantflow.__version__)"   # 应输出 1.0.0
   quantflow status
   ```

## 数据兼容性

- Parquet Hive 分区、DuckDB 查询、SQLite WAL、审计哈希链、TrialLedger 与 JSONL 日志格式 100% 向后兼容，无需任何数据迁移。
