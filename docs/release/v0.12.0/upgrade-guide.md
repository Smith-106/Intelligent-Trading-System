# v0.12.0 升级指南（0.11.2 → 0.12.0）

## 破坏性变更与行为升级

1. **零 Shim 六层导入路径变更（W1-PR4）**：
   - `quantflow.strategy.engine.TradingSession` 已迁至 `quantflow.trading.session.TradingSession`（也可经 `quantflow.trading.TradingSession` 导入）；`quantflow/strategy/engine.py` 已删除。
   - `quantflow.strategy.research.paper_replay` 已迁至 `quantflow.trading.replay`。
   - `quantflow.signal.wave_signal_generator` 已迁至 `quantflow.strategy.wave_signal_generator`。
2. **严格配置 `ConfigDict(extra="forbid")`（W0-PR5 / W1-PR4）**：
   - `load_config()` 现始终以 `quantflow/config/default.yaml` 为底深合并，指定不存在的自定义配置文件时直接 fail-fast。
   - 未知 YAML 字段将被 Pydantic 拒绝；运营环境变量（如 `QUANTFLOW_STATION_TOKEN`、`QUANTFLOW_AUDIT_HMAC_KEY`）已隔离在 `_OPERATIONAL_ENV_VARS`，不会污染 `AppConfig`。
   - 实盘模式（`execution.mode: live`）强制校验 Kill Switch、对账与 WAL 状态配置。
3. **Redis 容器与 `redis_cache.py` 退役（W1-PR5）**：
   - `quantflow/data/redis_cache.py` 与 `docker/docker-compose.yaml` 中的 Redis 服务已移除，也不再安装 `redis` 依赖。
   - `docker compose up -d` 不再需要 `QUANTFLOW_REDIS_PASSWORD`，仅保留 `GRAFANA_ADMIN_PASSWORD` 为必填项，并新增仅环回绑定的 `alertmanager`（`127.0.0.1:9093`）。
   - `DataConfig.redis_url` 字段作为向后兼容占位保留在 `default.yaml` 中，避免既有用户 YAML 触发 `extra="forbid"`。
4. **Station 安全与契约增强（W3-PR2 / W3-PR3 / W3-PR4）**：
   - 配置 `QUANTFLOW_STATION_TOKEN` 后，GET/POST/SSE 所有 `/api/*` 端点均要求 Bearer Token。
   - 启用零 `unsafe-inline` 严格 CSP；若自行构建前端，需重新运行 `cd frontend && npm ci && npm run build`。
5. **研究与归档脚本目录整理（W2-PR4）**：
   - 12 个基线/研究脚本迁入 `scripts/research/`（例如 `scripts/research/run_baseline0.py`）；33 个历史实验脚本归档至 `scripts/archive/`。

## 升级步骤

1. 更新代码与运行依赖：
   ```bash
   git pull
   pip install -e ".[dev]"
   ```
   或使用锁定依赖安装 wheel：
   ```bash
   pip install -r requirements-lock.txt
   pip install dist/quantflow-0.12.0-py3-none-any.whl
   ```
2. 对照新版 `.env.example` 检查 `.env`：移除不再需要的 `QUANTFLOW_REDIS_PASSWORD`，确认 `GRAFANA_ADMIN_PASSWORD`（使用 Docker Compose 时）与 `QUANTFLOW_AUDIT_HMAC_KEY` 已设置。
3. 若从源码运行前端 Station，重新构建静态产物：
   ```bash
   cd frontend && npm ci && npm run build
   ```
4. 运行自检验证版本与环境：
   ```bash
   python -c "import quantflow; print(quantflow.__version__)"   # 应输出 0.12.0
   python scripts/check_env.py
   quantflow status
   ```

## 数据兼容性

- Parquet Hive 分区数据与现有 DuckDB 文件完全兼容，无需迁移；同时已兼容 DuckDB 2.0.1 与 Pandas 3.1.2。
- 新增 `state.wal_path`（`./data/oms_wal.sqlite`）与 `state.audit_log_path`（`./data/audit/decisions.jsonl`）按需自动创建。
