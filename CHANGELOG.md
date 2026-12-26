# Changelog

All notable changes to this project will be documented in this file.

The format is based on Keep a Changelog, and this project follows Semantic Versioning.

## [Unreleased]

## [1.0.0] — 2026-12-26

> **首个正式版（GA）发布**（后端 `quantflow` `0.13.2 → 1.0.0`，前端 `quantflow-station` `0.5.0 → 1.0.0` 同步对齐 1.0.0）：建立在 `v0.13.2` 全量双 100% 覆盖率（25,597 stmts / 7,238 branches，3,761 tests）、零审查硬缺陷（独立双轴复核 `0 critical / 0 high`）与 Linux/Python 3.11 洁净环境双绿 CI 基线之上的软件工程正式里程碑。本版本坚持**非破坏性兼容**（保留 `DataConfig.redis_url` 兼容占位字段）并**完整保留 P3 实盘安全门禁与诚实状态声明**（实盘切流仍强制要求 28 天 `STAGE_2_SHADOW` 浸泡、OKX 沙箱联调、季度 KillSwitch 演练回执、蓝绿对账交接与密码学双人 HMAC 审批）。

### Changed
- **前后端正式版号同步至 `1.0.0`**：同步更新 `pyproject.toml`、`quantflow/__init__.py`、`frontend/package.json`、`frontend/package-lock.json`、`frontend/src/lib/generated/station-openapi.json`（73 schemas）及内置 Station 前端静态包 `quantflow/web/static/dist/`。
- **非破坏性配置兼容承诺**：继续保留 `DataConfig.redis_url` 向后兼容占位字段（无运行时 Redis 连接），确保既有 `0.12.x` / `0.13.x` YAML 配置在 `ConfigDict(extra="forbid")` 下平滑升级至 `v1.0.0` 零破坏。
- **正式版文档与发布标准定稿**：补齐 `docs/release/v1.0.0/` 完整 7 份发布文档（发布说明、升级指南、回滚计划、已知问题、测试报告、安全报告、发布标准）并更新 `README.md` 正式版入口链接。

## [0.13.2] — 2026-12-26

> **双轴审查硬缺陷清零与治理不变量加固补丁版本**（后端 `0.13.1 → 0.13.2`，前端 Station 维持 `0.5.0` 独立 SemVer）：全面关闭 `v0.13.1` 独立双轴审查（Spec + Standards）发现的全部 11 项可执行硬缺陷（`STD-001..STD-008`、`SPEC-001`、`SPEC-004`、`SPEC-005`）及关联项 `STD-009` / `STD-010` 共享演练回执工厂；全仓保持双 100% 覆盖率（25,597 stmts / 7,238 branches，3,761 tests passed，0 新增 `# pragma:`）与 73 schemas OpenAPI→TS 契约同步。

### Fixed
- **诚实 SRE Error Budget 遥测与共享待演练回执工厂（`STD-001` / `SPEC-004` / `STD-010`）**：`quantflow/web/service.py` 不再将离散告警计数 `error_events` 误传为 `ErrorBudgetSnapshot(downtime_minutes=...)`（防止 4 条日志误触 99.99% 30 天 SLO 的 4.32 分钟冻结线）；Station 与 `quantflow status` 统一使用 `ErrorBudgetSnapshot(downtime_minutes=0.0)` 并在 `reason` / 输出行显式标注 `telemetry=unmeasured_downtime`（`discrete_error_events` 单独展示），同时复用 `quantflow/common/sre_governance.py` 新增的 `pending_quarterly_drill_receipt()` 工厂（维持 `passed=False`）。
- **预留账本碰撞防护、原子更新与组合策略敞口对齐（`STD-002` / `STD-003` / `STD-007`）**：
  - `PendingReservationLedger` 新增单锁原子 `upsert()`，且 `rekey()` 在弹出旧键前先检查目标 `new_order_id` 碰撞并抛出 `ValueError`，杜绝静默覆盖活跃预留。
  - `PortfolioManager.reserve()` 改为调用单锁 `upsert()`，在非正/非有限 `notional` 重试时主动 `release()` 清理陈旧账本记录；`rekey_pending()` 先执行账本重键再变更内存字典；`_resolve_sleeve_id()` 遍历全部复合策略子段与 `RiskEngine` 对齐。
  - `RiskEngine._check_book_risk_budget()` 对仅存在于 `reservation_ledger` 的未去重条目补齐 `strategy_abs` 与复合策略 `sleeve_abs` 累计。
- **密码学审批空白密钥拦截与签名前参数校验（`STD-008`）**：`DualHumanApproval.verify()` 与 `sign_human_approval()` 统一拒绝空字符串及纯空白 `hmac_key`；`sign_human_approval()` 签名前强制校验正有限 `notional_cap_usd`、非空字段与禁止 `|` 分隔符。
- **熔断器通用 void 探针语义、时钟漂移强校验、灰度回滚无盘读与实盘交接门禁（`STD-004` / `STD-005` / `STD-006` / `STD-009` / `SPEC-001` / `SPEC-005`）**：
  - `ExchangeHealthMonitor.probe_half_open()` 恢复通用 void `Awaitable[Any]` 探针语义（无异常返回 `None` 视为健康，返回 `False` 或抛异常则重锚冷却）；`TradingSession` 侧通过 `_coerce_server_timestamp()` 封装 `fetch_time` 探针，对 `None`/`bool`/非数值/非有限/`<= 0` 严格 fail-closed 并同步防护 `check_clock_drift()`。
  - `TradingSession.check_canary_rollback()` 在健康周期直接快速返回而不触发 `ModelRegistry.retire_on_rollback` 同步读盘，且仅在 `retire_on_rollback` 成功返回后才记录 24h 回滚配额时间戳。
  - `TradingSession.start(mode="live" | "okx")` 在建立实盘连接前新增 fail-closed 门禁：若已配置 `BlueGreenHandoverPlan` 且 `reconciled_before_cutover=False` 则直接拒绝启动。

## [0.13.1] — 2026-12-26

> **Linux / Python 3.11 洁净环境 CI/Release 绿灯补丁版本**（后端 `0.13.0 → 0.13.1`，前端 Station 维持 `0.5.0` 独立 SemVer）：在不改写或删除历史标签 `v0.12.0` / `v0.13.0` 的前提下，清偿 `v0.13.0` 解除 Mypy 阻塞后首次在 Linux / Python 3.11 洁净环境暴露的 3 处跨平台测试失败、6 文件分支覆盖差异以及 `StationHistoryStore._read_tail_lines` 多块拼接边界缺陷；全仓维持双 100% 覆盖率（25,558 stmts / 7,214 branches，3,757 tests passed）并发布完整 GitHub Release 资产。

### Fixed
- **修复 `StationHistoryStore._read_tail_lines` 多块尾部拼接错位与首行丢失**：`quantflow/web/history.py` 将多块回读拼接修正为 `parts[-1] = parts[-1] + lines[0]` 与 `lines = parts + lines[1:]`（原实现误拼 `parts[0]` 并丢弃首个 64 KB 块之外的首行），同时移除循环内冗余 `if pos == 0: break`，消除 Python 3.11 下 `570->585` 分支覆盖缺口。
- **消除 Python 3.11 `async with` 尾随 `if` 分支弧差异**：`quantflow/web/session_manager.py` 的 `events()` 与 `session_history()` 在 `async with self._lock:` 块末尾改用等价条件表达式，兼容 Python 3.11 与 3.14 的 `coverage.py` 字节码分支统计（0 `# pragma:` 新增）。
- **修复 Linux / Python 3.11 无 Pillow 洁净环境的 3 处跨平台测试失败**：
  - `tests/unit/test_common_coverage.py`：`test_config_path_safe_rejects_absolute_and_parent_paths` 改用跨平台 `(tmp_path / ...).resolve()` 绝对路径，并补充 `resolve_config_path` 不存在相对路径分支断言（补齐 `config.py:507->510, 526, 528, 540-541`）。
  - `tests/unit/test_coverage_kol_discord_ocr.py`：`test_tesseract_success_mocked` 改为在 `sys.modules` 中同时 mock `pytesseract` 与 `PIL`/`PIL.Image`，不再依赖未安装的可选包 Pillow（补齐 `chart_ocr.py:123`）。
  - `tests/unit/test_coverage_web_tail.py`：`test_append_rotate_oserror` 将 `Path.stat` monkeypatch 限定在 `monkeypatch.context()` 内，避免 Python 3.11 下 `Path.is_file()` 触发未恢复的补丁抛出 `OSError`。
- **消除对本地 gitignored `data/` 目录的隐式覆盖率依赖**：在 `tests/unit/test_w1_pr4_branch_coverage_closure.py` 与 `tests/unit/test_coverage_web_tail.py` 中补充 `tmp_path` 自包含用例，覆盖 `DataStore.resolve_symbol` 共存分区告警（`store.py:478`）、`DataStore.symbol_summary` 旧分区非零回退（`store.py:532`）、`multi_tf` `include_candles=False`（`multi_tf.py:148->152`）及 `_read_tail_lines` 空文件与 >96 KB 跨块读（`history.py:570->585`）。

## [0.13.0] — 2026-12-26

> **准机构北极星（QI-W0..QI-W3）生产接线收口与 CI/Release 绿灯大版本**（后端 `0.12.0 → 0.13.0`，前端 Station 维持 `0.5.0` 独立 SemVer）：修复 Linux/Python 3.11 洁净环境 Mypy 3 处报错，关闭 6 组 P1 架构与安全审计遗留项并全部接线至生产主路径；全仓维持 `branch = true` + `fail_under = 100` 双 100% 覆盖率（25,564 stmts / 7,220 branches，3,757 tests passed）与 73 schemas OpenAPI→TS 单源契约同步。

### Fixed (P0 CI/Release Blocker)
- **Linux / Python 3.11 洁净环境 Mypy 清零**：`pyproject.toml` `[tool.mypy.overrides]` 补齐 `"PIL"` / `"PIL.*"` 缺失 stub 豁免，消除 `chart_ocr.py:120` 与 `test_coverage_kol_discord_ocr.py:168` 在未装 Pillow 环境下的 `[import-not-found]`；`quantflow/strategy/model_artifact.py:135` 显式转为 `np.asarray(..., dtype=float)` 消除 `[no-any-return]`。

### Added & Hardened (QI-W0..QI-W3 & P1 Audit Closure)
- **熔断器 HALF_OPEN 探活与零跨层私有属性**：`GatewayBase` / `PaperGateway` / `OKXGateway` 新增公开 `async fetch_time() -> int | None`（`OKXGateway.fetch_time` 受 `CALL_TIMEOUT` 约束且不双计健康账）；`ExchangeHealthMonitor.probe_half_open` 在探针返回 `None` 时严格返回 `False`；`TradingSession` 彻底移除 `getattr(gateway, "_exchange", None)` 跨层私有属性抓取。
- **密码学双人审批与 ESMA 累积再校准守卫接入主晋升链**：`quantflow/common/promotion_governance.py` 新增 `sign_human_approval()` 并加固 `DualHumanApproval.verify(hmac_key)`（角色绑定、分隔符/空白/同人/同角色校验）；`PromotionGateFSM.evaluate_stage_2_to_3` 与 `ModelRegistry.promote_to_live` 强制校验 HMAC-SHA256 双人签名（拒绝仅正则校验的单人 `HumanLiveApproval`，fail-closed），并接入 `EsmaRecalibrationGuard`（含未来时间戳立即停机防护）。
- **多 Sleeve 资本治理、有符号净敞口与共享预留账本**：`PendingReservationLedger` 补齐 `direction`、重复 `order_id` 拒绝、`rekey` / `partial_update` / `clear` / `entries` / `order_ids` 与有符号净敞口查询；`PortfolioManager` 与 `PendingReservationLedger` 全生命周期同步；`RiskEngine` 接入有符号净敞口与 `PendingView.order_ids` 去重；`TradingSession` 自动装载 `algo_inventory.yaml`（`SleeveRegistry`）、共享 `PendingReservationLedger` 与 `LinearCVaRConstraintRepairer`。
- **统计门诚实矩估计与对称资金费率按 Bar 归一化**：`validation_gate` 改为基于单次 `BacktestEngine` 策略权益收益计算 DSR / MinTRL 偏度与超额峰度（并复用至 `Model-5`）；新增 `_infer_bar_hours()` 按 bar 时长将 `assumed_abs_funding_per_8h` 归一化为 `funding_abs_drag_per_bar`，并在 `BacktestEngine` 中对多空双向对称扣减，消除 1h 周期 8 倍计费与空头反向补贴偏差。
- **生产运维与灰度治理接线**：`quantflow/web/service.py`（`MonitoringGovernanceBlock`）与 `quantflow status` CLI 实时展示 RTS 6 `algo_inventory.yaml` 数量、`ErrorBudgetPolicy` 与诚实待演练的 `RehearsalDrillReceipt`（`passed=False`）；`TradingSession` 接线 `HysteresisRollbackPolicy`、`BlueGreenHandoverPlan` 与 `_periodic_maintenance()` 周期性 `check_canary_rollback()` 评估，CLI 与 Station 启动入口同步配置。
- **边界与并发安全加固**：`AppConfig` 实现 `__deepcopy__` 与 `model_copy(deep=True)` 自动重绑 `_parent_app_ref`；`StationHistoryStore` 剔除缺失/损坏 `created_at` 记录并提供 `_io_lock` 原子 `append_human_override_checked()`，`HumanOverrideRequest.reason` 拒绝纯空白字符串，`/api/session/override` 将并发超限 `ValueError` 转为 HTTP `409`；`OpenInterestFeatures.compute` 拒绝缺 USD 列并清理零除 `±inf`。

## [0.12.0] — 2026-12-26

> **四波次全维度架构重构与可靠性收口大版本**（后端 `0.11.2 → 0.12.0`，前端 Station `0.4.0 → 0.5.0`）：落地 `W0-PR1` 至 `W3-PR6` 全部 20 项重构 PR、DuckDB 2.0 / Pandas 3.1 兼容修复、`mypy quantflow tests` 零报错、`branch = true` 行+分支双 100% 覆盖率门禁（24,633 stmts / 6,926 branches，3,712 tests）与 `requirements-lock.txt` 依赖锁刷新。

### Security & Compliance (Wave 0 & Wave 3)
- **CWE-532 全链路脱敏与输入防御（W0-PR1）**：`SECRET_ENV_NAMES` 补齐 `QUANTFLOW_REDIS_PASSWORD`/`QUANTFLOW_AUDIT_HMAC_KEY`/`LINE_NOTIFY_TOKEN`/`OPENAI_API_KEY`/`LITELLM_API_KEY`；修复 `rediss?://` 正则；`logger.py` 调整 `format_exc_info` 顺序并递归脱敏嵌套载荷；Telegram HTML 告警转义；`validators.py` 增加有限数/价格校验并拒绝 `bool`；封堵 `kol_signals/chart_ocr.py` SSRF/OOM 与 `parser.py` 误匹配、`store.py` 补 `FileLock`
- **零 `unsafe-inline` 严格 CSP 与 WCAG 28/28 达标（W3-PR3）**：外置 `theme-init.js`、服务端每请求随机 nonce + `lightweight-charts` 关闭内联 logo、移除 `wcag_audit.py` 暗黑 destructive 豁免
- **全端点 Bearer 鉴权与抗崩溃 Kill Switch（W3-PR4）**：配置 token 时 GET/POST/SSE 全端点纳入鉴权；Kill Switch 升级为可重试状态机并解除限流阻塞，HTTP 错误态不再以 200 掩盖失败

### Architecture & Core Engine (Wave 0 & Wave 1)
- **零 Shim 六层架构收口与严格配置（W0-PR5 / W1-PR4）**：`TradingSession` 与 `PaperReplay` 迁入 `quantflow/trading/`，`wave_signal_generator.py` 迁入 `quantflow/strategy/`，彻底清零 15/15 处 L3 向上导入与 5/5 处 `scripts.*` 运行时导入；新增 AST `LAYER_RANK` 全量架构门禁；完成三步安全配置迁移并启用 `ConfigDict(extra="forbid")` 与 live 跨字段约束
- **确定性内核、SQLite WAL 与不可绕过硬风控（W0-PR2 / W0-PR3 / W1-PR1 / W1-PR3）**：落地 `Clock`（含 OKX NTP 漂移监控）、不可变 `Event` 与确定性 `EventBus`；落地 `SqliteOrderWal`（下单前写 `INTENT_LOGGED` + `(venue, exec_id)` 去重）、L5 不可绕过 `PreTradeHardGuard`、9 字段 SHA-256 哈希链 `DecisionAuditSink`、4 级 `DegradationTier` 降级与滞回熔断（`min_samples` + `CANCEL_ONLY` / `HALF_OPEN`）；修复 OKX 空头平仓方向、撤单 fail-closed、累计手续费双扣、ms/s 对账错乱、RiskEngine SHORT/NaN fail-open
- **Single-DAG 特征管道与 PIT 数据主干（W1-PR2）**：落地 `CanonicalFeaturePipeline` 单 DAG（淘汰 5 套手写特征器）；`FeatureStore` 按 `(symbol, timeframe, feature_group)` 分区；规范 `OpenInterestRecord` 消除三所单位冲突；因果滚动 MAD 清洗与 MTF 异步/非移位修复；`dq_monitor.py` 移除直接 `prometheus_client` 依赖
- **L6 1:1 指标对齐、ISA-18.2 与精简 Docker（W1-PR5）**：34+ Prometheus 指标与告警/Grafana 面板 1:1 同步；新增本地环回 Alertmanager 与 24×7 99.99% 多窗烧蚀率 SLO 规则；退役无生产调用者的 `redis_cache.py` 与 Docker Redis 容器，锁定 `Dockerfile` 基础镜像 SHA-256 digest

### Quantitative Research, Anti-Overfitting & ML Health (Wave 0, Wave 2 & Wave 3)
- **策略正确性与高保真回测/TCA（W0-PR4 / W2-PR1）**：修复 `TrendFollowing` 不可达退出、`FundingRate` 旧切片与空头方向、`LiuYudongWaveStrategy` 0-fill 伪通过与 Rule-4 不等式、`tpsl.py` 盘中记账与 `AITrainingPipeline` 样本内泄漏；`BacktestEngine` 升级逐根 MtM 权益、资金费率计提、空头爆仓 0 地板；`PaperGateway` 修复 `reduceOnly`/部分成交/限价撮合；落地 Perold 4 分量 `ImplementationShortfallReport`
- **全量试验账本与诚实统计门（W2-PR2 / W2-PR3）**：落地哈希链 SQLite WAL `SQLiteTrialLedger`（Optuna/RD-Agent/AI 训练/AutoLoop 全量入账，杜绝抽屉效应）；修正逐期 DSR、接线 `MinTRL` 与 `triple_barrier_labels`、分段 `CPCV`、多策略矩阵 `CSCV-PBO`、`Purged-WFO` 与 `Model-5` 净超额门
- **签名模型包、差异化漂移自愈与 4-Stage 晋级门（W3-PR1 / W3-PR6）**：落地 `ModelArtifactManifest`（SHA-256 + `pipeline_dag_hash` 验签）、`DriftMonitor`（PSI/KS/Wasserstein/Label-Shift/Page-Hinkley Concept Drift 自动触发 `THROTTLE_50 → DETERMINISTIC_FALLBACK`）、`PromotionGateFSM` 四阶段晋级状态机与 Google ML Test Score 28 项 CI 门禁（当前 4 支柱全 7.0/7.0）

### Station Frontend v0.5.0 & Calibrated Human-AI Trust (Wave 3)
- **OpenAPI→TS 单源契约与 100x 敞口修复（W3-PR2）**：建立 `quantflow/web/schemas.py` → `station-openapi.json` → `station-types.ts` 自动导出与 `--check` 门禁（70 schemas）；修复前端持仓敞口 100x 低报并补全 `ErrorBoundary`
- **持久化工作台、What-If 与 Override Rate（W3-PR5）**：落地 `/api/workbench/state`、`/api/session/what-if`、`/api/session/override`、`/api/session/stream`（SSE）；新增工作台状态持久化、校准置信区间与归因展示、滚动 30 日人机 Override Rate（8% `LIMIT` / 15% `BLOCK`）闭环

### Compatibility & Engineering Gates (W2-PR4 & Release Hardening)
- **DuckDB 2.0 & Pandas 3.1.2 兼容**：`quantflow/data/store.py` 全部 5 处 `self._db.query(...)` 迁移至 `self._db.execute(...)` 并消除 `COALESCE(data_source, 'unknown')` 别名自引用冲突；`meta_features.py` / `canonical_pipeline.py` 新增 `timestamp_series_to_ms` 统一 `datetime64[us/ms/ns]` 毫秒转换
- **全仓质量门禁全绿**：`pyproject.toml` 正式开启 `branch = true` + `fail_under = 100`（3,712 passed，24,633 stmts / 6,926 branches 100.00%）；`pragma` 棘轮收紧至 `27 <= 31`；`mypy quantflow tests` 全仓 485 文件 0 errors（`quantflow/` 保持 100% strict）；`scripts/` 分类整理（`research/` 12 项 + `archive/` 33 项）与根路径清理；CI 补全前端 lint/test/build、洁净 venv wheel 安装冒烟与 `pip-audit` 零 CVE 校验
- **依赖锁与打包修复**：`requirements-lock.txt` 更新至 v0.12.0 精确 59 项运行依赖闭包（移除 `redis`，新增 `filelock` 等，纯 ASCII 编码），`pip-audit --strict --no-deps --disable-pip` 0 已知漏洞；补齐 `pyproject.toml` `[tool.hatch.build.targets.sdist]` `artifacts = ["quantflow/web/static/dist/**"]`，确保从 `sdist` 二次构建的 `wheel` 完整携带 Station 前端静态产物

## [0.11.2] — 2026-09-18

### Engineering
- **知识归一化收尾（knowledge audit 643→1 findings）**：`.workflow/repository.json` 仓库身份清单创建（repo_id UUID）——解除 `legacy-unscoped→current-repo-id` 归一化对全部 302 条目的阻塞；`knowledge normalize` 两轮 apply（28 + 39 files）
- **非法字段规范化**：40 个 knowhow 文件 `type: knowhow` → `document`（canonical enum `session|tip|template|recipe|reference|decision|asset|blueprint|document`）；11 个 spec entry 自由 category（pattern/antipattern/gotcha/quality/technique）→ canonical `learning|debug|test`
- **语义 category 分配**：26 个 knowhow + `specs/learnings.md` 按内容归入 `arch|coding|debug|test|review|learning|ui`（此前 `legacy-free-category` 阻塞）
- **state.json 重建**：v2.0 结构对齐历史模板（M5 完成、`current_task=ISS-006-rdagent-paper-pipeline`）——本地运行时状态在 `.gitignore` 内属设计，不入库
- **ISS-006 语义校正**：project.md 区分「skeleton/CLI 接线已 resolved（ISS-20260803-006/ISS-20260804-001）」与「全 LLM 管道 research→train→register(paper) 在途」

### Docs
- **README**：`web/static/dist/` 构建产物说明（`npm run build` 生成，Station 运行与 `test_station_root_and_strategy_api` 依赖 `index.html`，勿删）
- **版本**：0.11.1 → 0.11.2

## [0.11.1] — 2026-09-18

### Fixed
- **4 个 F841 未用变量 lint 清零**：`data/fetcher.py` 残留 `since` 赋值（已被 `fetch_ohlcv_paginated` 取代）、`data/resample.py` 未用 `period`、`data/trades_store.py` 未累加的 `written`、`web/service.py` 重复死赋值的 `registry_values`（`_monitoring_internal_metrics` 已抽出为独立方法）
- **Station 前端 dist 构建产物误删恢复**：`quantflow/web/static/dist/` 重建（`test_station_root_and_strategy_api` 依赖 `index.html` SPA fallback）

### Engineering
- **知识图谱修复（Wiki Health 0→92/100）**：85 条死链清零——68 条 `DOC-*`/`kh-*` 前缀漂移批量规范化为 `knowhow-doc-*`/`knowhow-kh-*` 索引 id；9 个 spec 文件 related 引用同步修正；19 个文件移除 20 条已删除 `session-*` 死引用
- **孤儿条目收敛 63→8**：12 个孤立 knowhow 链回 `knowledge-hub`；剩余 8 个均为 `spec:global:*` 容器（设计性孤立）
- **Drift Realign 手动扫描**：roadmap.md / project.md 版本漂移 v0.5.0→v0.11.0（4 处）；新报告 `.workflow/.drift-realign/drift-report-2026-09-18.md`（10 项 findings 处置）
- **本地仓库清理**：`no/` 空目录壳、`.pytest_cache`、`.ruff_cache`、全部 `__pycache__`（21 目录）、`*.pyc`、coverage 产物、frontend `dist`/`.vite`/`node_modules/.cache`、误跟踪的 `.workflow/codebase/doc-index.json.bak-refresh-20260725`
- **ruff format 规范化**：16 个文件行长/空行重排（行为不变）

### Docs
- **版本对齐**：roadmap/project.md 当前版本与里程碑焦点同步至 v0.11.0

## [0.11.0] — 2026-08-23

### Security
- **限频键伪造绕过（HIGH，SEC-REV020）**：`X-Forwarded-For` 不再被无条件采信为限频桶键——仅当直连 peer 位于 `STATION_TRUSTED_PROXIES` 白名单时生效；桶键折叠 Bearer 凭据 SHA-256 摘要（按凭据分桶替代共享 per-IP 桶）、陈旧桶惰性驱逐、尾斜杠规范化封堵 `/download/` 变体；新增不变量测试保证所有 mutation 路由均在限流名单内
- **同源策略收紧（SEC-REV020）**：未配置 token 时，非回环来源且缺失 Origin 头的变更请求一律 403；持有效 token 时 Origin 缺失放行（Bearer 已证明非浏览器意图），跨域携带 token 仍 403
- **响应安全头强化（REV-010 + SEC-REV020）**：全部响应携带 `X-Content-Type-Options: nosniff`、`X-Frame-Options: DENY`、CSP（`frame-ancestors 'none'` + 显式 `script-src/style-src 'self'` + `object-src 'none'` + Permissions-Policy）、`Referrer-Policy: no-referrer`；未知 API 404 不再回显请求路径
- **对账审计签名密钥外置（SEC-REV020）**：移除硬编码 `"test-only-reconciliation"` HMAC 密钥，改读 `QUANTFLOW_AUDIT_HMAC_KEY` 环境变量；未配置时降级为「不签名 + 明确警告」
- **配置样例防凭证泄漏（SEC-REV020）**：`default.yaml` 移除 `${TELEGRAM_BOT_TOKEN}` 插值示例——加载器从不展开环境变量，该示例诱导将真实 token 提交进受跟踪 YAML
- **web 入口安全基线（REV-010）**：run_station 前置 structlog 脱敏链；`--mode okx` 遗留别名并入 Kill-Switch 强制启用门；reconciliation 异常日志与 redis 连接串脱敏（密码不再入日志）；`SessionStartRequest.symbol` 过 web 边界符号校验；rdagent 子进程改白名单环境变量
- **错误码语义修正（SEC-REV020）**：未知策略 id 由 KeyError→500 归一为 ValueError→400（research/validate 双入口）

### Fixed
- **回撤符号契约（Critical，REV-025）**：后端恒定输出 drawdown ≤ 0，前端 `drawdown > 0.05` 危险分级为死代码——会话面板改按 `Math.abs(drawdown)` 阈值分级、执行面板回撤红色高亮与百分号修正、overview max_drawdown 阈值比较修正（原逻辑恒绿）
- **净值指标恒绿（REV-022）**：权益指标原「equity > 0 即绿色」（即使 -50% 回撤也绿）——改为对照初始资本的 go/warn/danger 分级；执行面板按未实现盈亏符号着色
- **实盘确认双因子（REV-022）**：LiveModeConfirmDialog 由「勾选确认 **或** 口令任一即解锁」改为两者同时满足
- **告警静默失效（REV-024）**：文档记载的 `TELEGRAM_BOT_TOKEN`/`TELEGRAM_CHAT_ID` 环境变量此前从未到达 AlertManager——sink 启动时回落读取环境变量装配（含 3 个回归测试）
- **CLI 读不到自己的下载数据（HIGH，REV-024）**：research/optimize/validate 按裸 symbol 查询而 download 默认写 `-OKX` 分区——三命令统一接入 `store.resolve_symbol`
- **web validate 忽略时间窗（REV-024）**：start/end 参数此前被丢弃（恒回全历史）——字段接入 `_query_symbol_frame`
- **Bybit 线性永续下载路径损坏（REV-013）**：`bybit_market_id` 将全部 `BTC/USDT:USDT` 永续误入交割合约解析分支而报错——永续改按现货方式映射共享原生 id；附带 `_normalize_epoch_ms` numpy 输入崩溃加固
- **管理台冷启动雪崩（REV-021/025）**：并发冷请求各自触发全量 parquet 扫描（实测 ~1.6–2.3s × N）——TTLCache single-flight 合并 + 重算迁出存储锁（一次扫描服务全部请求且不再阻塞普通读写）；`/api/strategies` ~340ms → ~2ms
- **数据面板全局刷新失效（REV-012）**：三方 queryKey 各自漂移致 data 面板任何全局路径都无法刷新——收敛为单一映射表；后台标签页停止轮询
- **持仓/订单字段漂移渲染 NaN%（UI2-REV014）**：前端接口与后端 payload 漂移（`return_pct/type` vs `pnl_pct/order_type`）导致 PnL 显示 NaN%、订单类型徽章空白——已对齐
- **可靠性批次（DEF-REV011）**：OKX 网关瞬断后以匿名凭据进入重连循环；emergency 级风控事件真正拉起 Kill Switch；optimize/validate 失败退出码 0→1；interval=0 忙轮询钳制；trades/feature store 写入并入统一分区锁协议
- **multi_tf 资源治理（REV-017/019）**：每 symbol DuckDB 连接泄漏（try/finally 包裹）；50-symbol 无界扇出钳制到 8 并发；event_bus 派发期间订阅变更 RuntimeError（迭代快照化）

### Changed
- **无障碍加固（REV-022，WCAG 映射）**：约 22 个表单字段 label 编程关联；策略卡键盘可操作；失败 `role=alert`、成功 `role=status` 播报；面板切换焦点迁移 + skip-to-content；数据表 `th scope="col"`
- **枚举展示中文化收敛（REV-022/025）**：`lib/labels.ts` 统一六类枚举映射，原始枚举不再漏出中文界面；补齐后端实际值 `demo-ready`
- **操作反馈统一（REV-023/026）**：`useMutationFeedback` 单钩子契约——即时 toast + 可追溯内联提示 8 秒自清（错误驻留）；六个 mutation 面 DOM 契约一致
- **可复制 ID 与格式层（REV-023/026）**：CopyableText 应用于 session_id/订单号/config_path/存储路径；`lib/format.ts` 统一日期/金额/百分比格式
- **配置面修复（REV-024）**：`.env.example` 对照穷尽式审计重写（删 6 幽灵变量、补 compose 必填与安全变量、文档化覆盖语法）；活跃风控参数 `risk.cvar_limit` 补入 default.yaml；`status` 策略列表改读活目录
- **日志降噪（REV-024/025）**：约 330 调用点审计后的低风险批次——例行 info→debug、重叠错误合并、自愈连接失败降级、session 崩溃补日志并防刷屏
- **前端测试基建从 0 到 1（REV-026）**：vitest@4 + Testing Library + jsdom（`npm test`），首批 7 个组件/hook 测试；共享 FakeDataStore + Protocol 收集期契约测试
- **结构工程（REV-013/014，行为不变）**：OKX/Bybit 分页循环去重；四个 meta 回补命令骨架合一；monitoring_snapshot 三段拆分


### Features
- **多时间框架并行分析（PERF-REV015）**：`data/resample.py` 本地重采样层——仅下载 {5m, 1d} 基础网格即可派生全部 24 档周期（5m…30d，含交易所不原生支持的 45m/7h/16h/32h）；UTC floor 锚定 + leak-safe 尾桶丢弃 + 幂等性测试
- **新端点 `POST /api/analysis/multi-tf`**：每 symbol 单次 base 读取 → 内存重采样全部请求周期；部分成功语义；已接入限流白名单
- **overview TTL 缓存**：data/monitoring/execution 三快照共用一次 parquet 全扫（原每轮询周期重复 2-3 次），命中返回深拷贝
- **行情图表面板（UI-REV016）**：lightweight-charts v4 蜡烛图 + 成交量副图，24 周期切换（分段+分组弹层），symbol/TF/成交量开关持久化，主题翻转自动重配色

### Fixed
- multi-tf 端点 start/end 参数透传缺失（fields=full 返回全历史）；ISO 日期→epoch-ms 归一化
- `_analyze_symbol` DuckDB 连接泄漏（每 symbol 一条未关闭）
- 重采样单 base bar 尾桶泄漏（1 根 bar 冒充完整大周期 K 线）+ 回归测试
- 图表双重 ms→s 时间换算（渲染必崩，上线前拦截）；主题切换后成交量柱颜色滞留
- 验证门禁 NO-GO 结果误渲染为绿色徽章（"no-go".includes("go") 判断顺序反转）
- session 停止零确认（紧邻刷新按钮，误触即终止会话）；数值表单 NaN/清空静默归零

## [0.10.0] — 2026-08-22

### Features
- **web station 异步化**：全部同步 handler 经 `asyncio.to_thread` 下放（含 download 落盘段与 monitoring/execution 快照），kill-switch/session 控制面不再被 parquet 扫描阻塞；overview 单次聚合 SQL 替代每符号双全史扫描（约 2x）
- **下载并发骨架**：OKX `download --concurrency N`（默认 1 零行为变化，>1 待限频门禁验证）；`DataFetcher.fetch_ohlcv_multi` 与 Bybit 对齐
- **CLI 冷启动优化**：策略目录懒加载导入，1.90s → 0.59s

### Fixed
- **并发写丢行**（ISS-REV007-01）：分区写改为 per-partition 线程锁 + 跨进程 FileLock + tmp 原子替换；tag_data_source 与 save 共用同一锁协议
- **resolver 补齐**：`-BYBIT` 入链；多候选时按后缀优先级决策并告警共存（回退 RV-010 earliest-start 方案——其会永久遮蔽干净分区）
- **分页硬顶 fail-loud**：OKX/Bybit K线、funding/mark/OI 分页达上限改抛 `DataError`（不再静默截断入库）
- **裸 query 收口**：rdagent/ml-train 等 4 处接入 resolver；空目录/坏分区不再使 overview 500（probe + fallback 保护 + COALESCE unknown）
- **archive 迁移工具修复**：候选分区按规范化存储名探测（原斜杠路径永不命中致 `--apply` 永久 BLOCKED）；补 `-BYBIT` 候选
- **私有符号解耦**（ISS-REV007-05）：重试/限频原语上收 `quantflow/common/netretry.py`

### Engineering
- **结构拆分第一批**：`cli/render.py`（12 渲染辅助）、`common/netretry.py`、`indicators compute_all` 表驱动化（21 重 if → 声明式 spec 表）、`data/store.store_scope` 生命周期上下文管理器（幂等 close）
- **安全网先行**：CLI 20 命令注册顺序 golden + validate 契约测试冻结，为 commands/ 分包铺路
- **三模型共识审查两轮**（REV-008 性能改动对抗审查 / REV-009 结构设计），TOP 缺陷全部闭环

## [0.9.0] — 2026-08-21

### Features
- **多交易所历史数据接入**：Binance 公共归档（`download-binance`，月度 CSV 免鉴权）+ Bybit V5（`download-bybit`，CCXT，spot/linear/inverse 含交割合约）
- **OKX 多标的批量**：`download --symbols BTC/USDT,ETH/USDT,SOL/USDT`（共享单实例串行限速 + 逐 symbol 失败隔离，M4-1.2 不变量）
- **元数据扩展**：Bybit funding/OI 历史（`download-bybit-funding/-oi`，原生 V5 端点 + mark-price-kline 折算 `open_interest_usd`，偏差 0.51% 实测验证）
- **交易所后缀分区隔离**：`BTC_USDT-OKX` / `-BINANCE` / `-BYBIT` 物理隔离；交割合约确定性映射 `BTC/USDT:USDT-260904` → 原生 id `BTCUSDT-04SEP26`（validator 零改动）

### Engineering
- **读侧解析层**：`DataStore.resolve_symbol()` 显式优先级链 `(-OKX, -BINANCE, bare)`——web 读路径自动优先干净源、无后缀时零行为变化；否决透明 fallback（防混源静默污染回测）
- **web 写侧对齐**：station 下载落 `-OKX` 分区；tag/查询复用同一 resolver
- **时间戳单位自适应**：修复 Binance archive 近期月份 `openTime` 毫秒→微秒变更导致的未来泄漏误报（`_normalize_epoch_ms` 幅值判别）
- **生产数据迁移**：Binance 存量全量重跑至 `-BINANCE` 分区（5 组：BTC 1d+1h / ETH/SOL/XRP 1h，重叠率 100%、close 中位偏差 ≤0.013%）
- **迁移工具**：`scripts/archive_legacy_partitions.py`（dry-run 默认、显式映射表、归档目的地在 parquet_dir 外、meta relabel 保住不可再生 OKX 元数据历史）

### Docs
- README 数据源章节重写（三所命令矩阵）；知识库沉淀 Binance 时间戳陷阱与后缀隔离架构决策

## [0.8.0] — 2026-08-18

### Features
- **覆盖率 100/100 达成**：`quantflow/**` 行覆盖 100% + 分支覆盖 100%（18568 stmts / 5386 branches 全 0 缺失）
- 新增 35 个覆盖率测试文件（约 1400 用例）：common/indicators/data/signal/strategy/web/cli 全层覆盖
- `cli/main.py`（1787 行 Typer 应用）行+分支双 100%，含 `_display_*` 辅助、ai/kol 命令全分支
- 测试套件 3423 passed（基线 2421 → 3423），无回归

### Engineering
- `pyproject.toml` coverage `fail_under` 75 → **100**（行+分支双维度）
- pragma 豁免仅用于真正不可达/外部 IO 路径：35 处（21 个文件），全部附理由注释
- 移除 14 个错误断言测试（10 templates + 4 engine），直接删除而非 @skip 掩盖

### Docs / Hygiene
- README 版本徽标 v0.8.0 + 覆盖率 100% 数据
- Release notes: docs/release/v0.8.0.md
- .gitignore 补充 `data/station_history_test_*/` 运行时产物规则
- 清理本地临时/缓存/构建产物（.venv_old、no/、coverage.json、__pycache__ 等）


## [0.7.2] — 2026-08-12

### Features
- L6 research GO export: loader + Prometheus gauges + MonitoringSink + `scripts/export_research_go_panel.py`
- Engineering uplift: paper session lifecycle / reconcile / kill-switch integration tests
- Coverage floor fail_under 75; CLI paths measured (omit only tests/*)
- Optional full-history gitleaks workflow (pinned v8.24.3; not a PR gate)

### Fixes
- W14 GO fixtures/scripts stamp `execution_path=paper_replay` + data_fingerprint
- L1 CVD helpers moved to `quantflow.common.cvd` (no data→indicators import)
- paper_day_streak late-bind SESSIONS_DIR/LEDGER_PATH for test monkeypatch

### Docs / Hygiene
- AGENTS/CLAUDE parity = paper↔live only; docker/docker-compose.yaml; coverage ≥75
- requirements-lock refreshed for 0.7.x surface
- .gitignore: `.workflow/tmp-*`
- Release notes: docs/release/v0.7.2.md


## [0.7.0] — 2026-08-11

### Features
- IMP-01: dual-path / path_b_oos attach honest vectorized promotion_path + data_fingerprint (not fake paper_replay GO)
- IMP-02: Path B multi-window OOS default n_windows=6 + cost_attachment (fee_slip_grid + funding_tca)
- IMP-03: Feature Store PIT audit helper (`pit_audit`) fail-closed on lookahead
- IMP-04: multi-symbol dual-path research report (≥2 OKX symbols; no combined_score)
- IMP-05: session health Prometheus gauges + alert taxonomy ops doc

### Research docs
- OSS adversarial residual improvement plan + team-swarm map
- dual-path research OS IMP status sections
- docs/ops/alert-taxonomy-session-health.md
- Release notes: docs/release/v0.7.0.md

### Cleanup
- Untrack `.workflow/scratch/` runtime logs/screenshots (~153 files)
- .gitignore: workflow tmp/archive/scratch/search-daemon artifacts
- Local cache purge (__pycache__, pytest/ruff)

### Tests
- Focused suites: dual_path/path_b_oos/promotion_path, pit_audit, multi_symbol_dual_path, session_health

## [0.6.0] — 2026-08-10

### Features
- W18: ZigZag real high/low pivots, confirmed-only default, degraded consensus flag; bar BBO feed path; dormant factors wired (supertrend/DEMA/stochRSI/Keltner/Donchian)
- W19: WaveInvalidationChecker exits, RSI divergence vs W1 peak, FeatureStore save keep-first; ticker BBO API; session_vwap + obv_slope
- W20: opt-in ticker BBO poll; bar-level cvd_proxy; Elliott WFO smoke (vectorized_smoke, not GO)
- W21: funding risk gate (pause / optional KillSwitch, default off); Elliott paper_replay smoke; fetch_trades + cvd_from_trades scaffold
- W14–W16 / OSS uplift already on main: promotion_path discipline, paper BBO fill opt-in, AI validation bypass, PauseReasonSet/ghost/preflight

### Research docs
- W17 research pack (small-team edge, wave repaint, antifuture/factors, orderbook micro)
- W18–W21 implementation notes under docs/research/
- Release notes: docs/release/v0.6.0.md

### Cleanup
- Untrack local DuckDB probes and station_history_probe JSONL
- .gitignore: data/*.duckdb, meta_merged, .workflow/recovery
- Local cache purge (__pycache__, pytest/ruff, gitleaks reports)

### Tests
- Focused suites for W18–W21 (wave/BBO/factors/funding/paper_replay/CVD)

## [0.5.0] — 2026-08-08

### Features
- Shared-book symbol-level Risk Parity (opt-in, default strategy-level)
- multi_symbol_replay / wfo_shared_rp research toolchain
- Honest WFO OOS comparison equal vs shared_risk_parity

### Docs
- docs/release/v0.5.0.md; public demo pack positioning

## [0.4.0] 鈥?2026-08-03

### Features (Wave 1: s1-integrity-foundation + s2-multisource-data)
- Checkpoint state store (quantflow/execution/state_store.py): crash-recovery persistence for trading sessions (atomic tmp+replace, schema versioning, fail-closed restore) 鈥?resolves ISS-20260803-004
- Exchange health monitor (quantflow/execution/exchange_health.py): single-exchange circuit breaker with sliding window error rate + rate-limit streak detection, hysteretic cooldown recovery 鈥?resolves ISS-20260803-003
- Market meta-data fetcher (quantflow/data/market_meta_fetcher.py): funding rate & open interest collection with self rate-limiting + polling floors + exponential backoff 鈥?resolves ISS-20260803-001
- FundingRateStrategy production feed wiring: OKX funding-rate-history 90-day cap + incremental accumulation

### Reliability & Integrity
- ReconciliationEngine production runtime integration (ISS-20260803-002): drift detection enforced in live/paper session lifecycle
- Session recovery: TradingSession.start restores checkpoint + verifies via ReconciliationEngine before new entries (fail-closed)
- Paper/live parity convergence (ISS-20260803-005): partial-fill, regime gate, params parity covered by new integration tests
- RiskEngine exchange-circuit-open interception: single signal-entry blocking point

### Testing
- Integration: test_backtest_paper_parity, test_funding_feed, test_meta_backfill, test_session_recovery (20 tests)
- Unit: test_dq_monitor, test_exchange_health, test_market_meta_fetcher, test_state_store, test_store (68 tests)
- Regression: execution/risk/reconciliation/alert-routing/order-manager (89 tests)
- Total: 177 tests passing

### Knowledge & Harvest
- benchmark-evolve session harvested: 5 wiki entries + S-BM2603-RD0 spec + 6 new issues (ISS-20260803-001..006)
- New knowhow: gap-grading methodology, data-single-source, HighFlyer principles, benchmark methodology, evolution DAG

## [0.3.1] 鈥?2026-08-02

### Features
- ReconciliationEngine comprehensive unit tests (20 tests)
- DQ Monitor InMemoryStateStore Redis fallback (14 tests)
- ALERT_ROUTING matrix + AlertDeduplicator + send_routed() (18 tests)
- OrderManager thread-safety tests (5 tests)

### Security & Reliability
- DQ Monitor graceful degradation: in-memory fallback when Redis unavailable (ISS-20260802-010)
- Smart alert routing prevents alert fatigue (ISS-20260802-005)

### Cleanup
- Removed stale dist/ build artifacts from version control
- Deduplicated issues.jsonl (53 unique issues, all resolved)

## [0.3.0] 鈥?2026-08-02

### Features
- Reconciliation layer (`quantflow/reconciliation/`): position drift detection, orphan order discovery, audit logging
- `GatewayBase.query_open_orders()` abstract method + `OpenOrder` model for exchange-side order visibility
- Data quality monitor (`quantflow/data/dq_monitor.py`): real-time data feed health checks
- Distributed tracing support (`quantflow/common/tracing.py`)
- Strategy factory (`quantflow/strategy/factory.py`): centralized strategy instantiation
- React + Vite frontend (`frontend/`) replaces legacy static web assets

### Security & Reliability
- OrderManager thread-safety hardening (REL-H7): RLock + atomic context manager for concurrent order access
- OKX/Paper gateway implement `query_open_orders()` for reconciliation
- Fail-closed gateway contract enforcement

### Monitoring
- Enhanced alerting pipeline (`quantflow/monitoring/alerts.py`): expanded alert types
- Operational Grafana dashboards (alert-rules-ops, operational-integrity)
- WCAG accessibility audit script (`scripts/wcag_audit.py`)

### Documentation
- Operations guide (`docs/operations-guide.md`)
- Release docs for v0.2.0
- Qoder integration docs (`docs/qoder/`)

### Tests
- New: `test_order_manager_thread_safety.py` 鈥?concurrent order lifecycle validation
- Removed: `test_innerhtml_choke_point.py` (superseded by frontend migration)
- Updated execution, gateway, and web app tests for new architecture

### Chores
- Migrated web UI from `quantflow/web/static/` to dedicated `frontend/` React app
- Repository cleanup: added ignore rules for backups, trash, temp files, PID files
- Workflow knowledge base expansion (6 new knowhow entries)

## [0.2.0] 鈥?2026-08-01

### Security
- ISS-004: Global `_redact_processor` in structlog pipeline prevents credential leakage
- ISS-006-retro: Adversarial redaction tests (near-miss, benign-collision, env-unset)

### Architecture
- ISS-002: `IndicatorComputer` Protocol injection eliminates L1鈫扡2 layer violation
- ISS-011: CLI benchmark extracted to `BenchmarkService` (401鈫?5 lines thin shell)
- ISS-010: Strategy metadata migrated from hardcoded Python to YAML config

### Features
- ISS-003: OKXGateway WebSocket support via ccxt.pro (watch_ohlcv, watch_orders, reconnection)
- ISS-002-recursive: Recursive indicator dependency analysis CLI (`validate --method recursive`)
- Schema exposure module for LLM-safe data interface
- Mean reversion stop_loss_pct parameter (on_bar + vectorized paths)

### Performance
- ISS-001: CPCV O(n虏) memory optimization (peak memory halved)
- P0-verify: 4-strategy byte-for-byte regression guard baseline established

### Bug Fixes
- ISS-005: CLI research/optimize/validate now pass date filters to DataStore
- ISS-007: ZigZag low-volatility fallback when consensus pivots empty
- ISS-001-vectorbt: Spec contradiction resolved (deprecated, numpy vectorization confirmed)

### Tests
- 100+ new tests across all fixes
- 1690 total tests passing
- M4 Phase 6 multi-symbol integration tests (65 tests)
- Architecture guard tests (data layer import, redaction processor, catalog YAML)

### Workflow
- 17 open issues resolved (17鈫?)
- Roadmap P0-verify passed
- State blockers cleared

## [0.1.3] - 2026-06-07

### Added
- Added `quantflow/strategy/templates/_runtime.py` to share numeric helpers across event-driven strategy hot paths.
- Added `runtime.three_strategy_bars_per_sec` to `quantflow benchmark` so the three-strategy `on_bar()` path can be checked as a release gate.
- Added the `docs/release/v0.1.3/` release-candidate documentation set.

### Changed
- Promoted project version metadata from `0.1.2` to `0.1.3` so source, tag, and release assets can align with the current `HEAD`.
- Reworked `trend_following`銆乣mean_reversion` 鍜?`volatility_breakout` 鐨?event-driven path to use incremental calculations instead of rebuilding a DataFrame on every bar.
- Regenerated `requirements-lock.txt` from a clean installed-wheel environment and removed the stale editable Git entry plus host-only development dependencies.
- Raised the minimum `aiohttp` requirement to `3.14.0`.
- Restricted Hatch `sdist` selection to release-safe files only, excluding `.workflow`銆乣.codegraph`銆乣tests` and other non-release artifacts from source packages.

### Fixed
- Refreshed release checksum and manifest generation against the `v0.1.3` artifact names.
- Expanded CLI and strategy tests so the incremental runtime path stays aligned with the vectorized signal path.

## [0.1.2] - 2026-06-03

### Fixed
- Fixed the release workflow so GitHub Release assets include only the current version's package and checksum files.
- Fixed release metadata generation so manifest entries carry explicit checksum file paths for the active version.

### Changed
- Promoted the clean release candidate from `v0.1.1` to `v0.1.2` after detecting that the previous release mixed in historical checksum assets.

## [0.1.1] - 2026-06-03

### Added
- Added `scripts/build_release.py` to build release artifacts, checksums, and a release manifest from one command.
- Added `.github/workflows/release.yml` to publish GitHub Release assets from a `vX.Y.Z` tag.
- Added `dist/SHA256SUMS.txt` and `dist/release-manifest.json` as release metadata outputs.

### Changed
- Promoted the release process from manual artifact collection to a tag-driven, repeatable workflow.
- Updated release documentation to treat automated release publication as part of the delivery standard.
- Reserved `v0.1.0` as the historical baseline and moved the current release candidate to `v0.1.1` for source/tag consistency.

## [0.1.0] - 2026-06-03

### Added
- Added four new strategy templates: `volatility_breakout`, `funding_rate`, `momentum_rotation`, and `ml_ensemble`.
- Added package build verification and CLI smoke checks to GitHub Actions CI.
- Added release documentation set under `docs/release/v0.1.0/`.
- Added `requirements-lock.txt` for reproducible environment capture.
- Added SHA256 checksum files for source and wheel distributions.

### Changed
- Hardened Docker packaging and compose deployment flow for clean install and health checks.
- Improved installed-package runtime path handling for CLI config resolution.
- Improved environment preflight checks in `scripts/check_env.py`.
- Tightened backtest correctness around equity continuity and trade PnL handling.
- Raised release readiness with packaging, deployment, and verification artifacts.

### Fixed
- Fixed release-chain runtime issues affecting packaged CLI execution.
- Fixed transient data fetch failure handling so the trading loop retries instead of terminating.
- Fixed `ruff format` drift caught by CI.
- Fixed missing runtime dependency on `scikit-learn`.

### Security
- Verified no hard-coded live credentials are present in tracked source files.

### Known Issues
- Real exchange execution still requires operator-provided environment variables such as `OKX_API_KEY`, `OKX_SECRET`, and `OKX_PASSPHRASE`.
- Optional ML extras such as `torch` and `transformers` are not installed by default and must be added explicitly when enabling the corresponding strategy path.

