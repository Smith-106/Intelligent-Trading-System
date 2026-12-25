---
kind: swarm-best-solution
schema: swarm-best-solution/1.0
role: primary
---
# Swarm Result — Intelligent-Trading-System (QuantFlow) 全维度审计与四波次重构总蓝图

## Best Solution

**Path**: `ml_tech_debt_drift` → `data_pit_contracts` → `backtest_live_parity` → `anti_overfit_stat_gates`
**Verified Score**: `0.95`
**Iteration**: `3 of 5`
**Ant**: `ANT-3-2`

### Summary

`ANT-3-2` 以 0% 行号漂移（盲审抽检 18 个文件、55+ 处 `file:line` 锚点全中，完整证据链共 151 处源码锚点）贯通了 QuantFlow 从 AI/ML 技术债、L1 多源加密数据 PIT 契约、L3/L5 回测与实盘一致性到防过拟合统计门禁的核心量化因果主链。其产出的 5 组强类型 Python 架构接缝（`SEAM-01` 至 `SEAM-05`）、完整的 28 项 Google ML Test Score 弱项诊断（当前弱项 `0.5/7.0` → 目标 `5.0/7.0`，超过 `> 3.0` 基线）、数学精确的 Bailey–López de Prado DSR / MinTRL / CSCV-PBO 修正方案与四波次无冲突迁移 DAG，严格守住了六层单向依赖、`mypy --strict`、`ruff`、行+分支双 100% 覆盖率底线及个人长期维护精简版 Proportionality 原则。鉴于单一 4-node 路径无法覆盖全部 10 个审计节点，下文 `Cross-Pillar Master Refactoring Blueprint` 将 `ANT-3-2`（0.95）与覆盖其余 6 个正交节点的经盲审高分精英蚂蚁（`ANT-2-5` 0.94、`ANT-4-2` 0.94、`ANT-3-1` 0.93、`ANT-5-4` 0.93、`ANT-4-3` 0.91、`ANT-4-1` 0.88、`ANT-5-3` 0.88、`ANT-5-5` 0.86、`ANT-5-1` 0.83、`ANT-4-4` 0.81）进行冲突仲裁与源码级行号校准，输出可直接按 PR 执行的全维度四波次总蓝图。

### Evidence Chain

以下精选自 `ANT-3-2` 原始证据链（完整 151 条锚点见 `outputs/ant-3-2.json`），按其 4 跳访问顺序逐条列出已核验的 `file:line` 证据：

- **`ml_tech_debt_drift`（6 条脱节特征管道、未拟合静默降级、70% 训练泄漏与零漂移监控）**：
  - `quantflow/data/feature_store.py:52,75,153` + `quantflow/indicators/engine.py:217` + `quantflow/strategy/templates/ml_ensemble.py:315,329,344,357` + `quantflow/strategy/templates/ai_factor_strategy.py:186` + `quantflow/strategy/rd_agent.py:518` + `quantflow/strategy/elliott_wave_strategy.py:486` — 6 套互不联通的特征计算管线（`ml_ensemble.py` 手写 13 特征含非 True Range 的 `atr_14`、SMA 版 `rsi_14` 与 `.dropna()` 截断索引；`FeatureStore` 未接入任何策略）。
  - `quantflow/strategy/templates/ai_factor_strategy.py:100,164,181,196` — `_instantiate_model` 新建未拟合 sklearn 估计器，每次 `predict_proba` 抛 `NotFittedError` 后静默降级为 SMA 交叉。
  - `quantflow/strategy/ai_training.py:51,59,150,151,154,164` — 仅在 `X[:split]`（70%）拟合却对全量 `X` 预测并送入 `validation_gate`（70% 样本内泄漏）；`threshold=0.5` 导致 `exits` 恒全零；`_features_hash` 仅哈希 `features.shape`；训练权重被丢弃未落盘。
  - `quantflow/cli/main.py:1448,1450,1457` — 解析 `resolved_ml` 却向 `compute_features` 传未解析 `symbol`，且因 `close` 存在跳过非数值列剔除导致 `sklearn.fit()` 崩溃。
  - `quantflow/strategy/templates/ml_ensemble.py:29,45,94,271,310,401` + `quantflow/strategy/ai_factors.py:34,79,166` — `compute_meta_labels` 将标签写入**退出** K 线 `meta.iloc[i]` 而非入场 K 线；CV 无 purge/embargo；硬编码 `sqrt(252)`（4h 加密配置在 `ml_ensemble.yaml:12`）；`_retrain_interval` 为死代码；裸 `joblib.load` 缺少 SHA-256 与特征哈希校验。
  - `quantflow/strategy/model_registry.py:85,160` + `quantflow/common/monitoring_sink.py:36` + `quantflow/strategy/sentiment.py:125,154,253,297` — 全仓零 PSI/KS/Wasserstein/Label-Shift/Concept-Drift 检测与自动降险；`promote_to_live` 在 Shadow 浸泡中途将模型永久标为 `STATUS_REJECTED`；`SentimentAnalyzer` 忽略 `id2label`、异步内阻塞 `feedparser.parse`、按日历日期聚合引发日内未来函数。
- **`data_pit_contracts`（多周期混存污染、OI 三重单位冲突、非因果清洗与 KOL 安全漏洞）**：
  - `quantflow/data/feature_store.py:75,153` + `quantflow/data/store.py:196` + `quantflow/data/trades_store.py:154,185` — `ParquetDataStore` 同文件混存多周期，而 `FeatureStore.compute_features` 传入 `timeframe=None` 混入多周期 K 线；`save_features` 仅按 `timestamp` 去重导致 OHLCV 与 CVD 特征互覆。
  - `quantflow/data/market_meta_fetcher.py:331,391` + `quantflow/data/bybit_meta_fetcher.py:398` + `quantflow/indicators/meta_features.py:88,127,135` + `quantflow/data/pit_audit.py:117,144` — `open_interest` 列混存张数（OKX 实时）、USD 名义额（OKX 历史）与币本位数量（Bybit 历史）；`_asof_merge` 丢弃索引、无过期 `tolerance` 且未输出 `meta_max_funding_ts`/`meta_max_oi_ts`。
  - `quantflow/data/cleaner.py:67,71,191` + `quantflow/data/mtf_aligner.py:20,130,153,213` + `quantflow/data/dq_monitor.py:502,554` — 全序列 z-score 未来函数、`ffill` 后记录 NaN 恒为 0 且不拒绝 `<=0` 价格；`MTFAligner` 映射非法 CCXT 周期、漏 `await` 异步抓取、对 `minor` 周期错移 +1 bar；`DQMonitor` 未拒绝未来时间戳与非有限 OI。
  - `quantflow/strategy/kol_signals/chart_ocr.py:35,58` + `parser.py:35,68` + `aggregator.py:75` + `store.py:22` — 无协议/域名/体积限制的 `urlopen`（`file://` SSRF + OOM DoS）；`'sol' in text.lower()` 将 `"consolidate"`/`"solution"` 误判为 `SOL/USDT`；`and` 误写绕过 `min_confidence`；JSONL 追加无 `FileLock`。
  - `quantflow/data/binance_fetcher.py:140,204,262` + `bybit_meta_fetcher.py:251,314,378` + `bybit_fetcher.py:125` + `market_meta_fetcher.py:156,338` — Binance 资金费率缺列/CSV 表头崩溃/静默吞 `BadZipFile`；Bybit V5 倒序 K 线翻页正向推进丢历史与 `defaultType` 并发改写竞争。
- **`backtest_live_parity`（实盘策略静默失效、0 成交伪通过、回测无 MtM/IS 与 15 处向上导入）**：
  - `quantflow/strategy/templates/funding_rate.py:48,116,128,193,240,247` + `quantflow/strategy/engine.py:1363,1405,1431,1461` — `_build_signal_df` 切片 `[:n]` 取最旧样本而非 `[-n:]`，且将 60s/30s 轮询值按位置 zip 对齐到 K 线；`generate_signals` 合并多空无 `direction` 导致空头按多头回测；`_stop_loss_pct` 死代码；`engine.py:1405,1431` 全局单键 `funding_risk_gate` 跨标的互相覆盖。
  - `quantflow/strategy/elliott_wave_strategy.py:28,148,175` + `elliott_paper_replay_smoke.py:72` + `elliott_paper_replay_contract.py:130` + `elliott_cost_grid_contract.py:163` + `quantflow/indicators/elliott_wave.py:56,194,258` + `quantflow/strategy/templates/elliott_wave.py:27,43,60,131` — `LiuYudongWaveStrategy.on_bar` 查 `getattr(self, 'emit_signal', None)` 而非 `ctx.emit_signal`，致 3 个 paper_replay 契约套件全以 **0 fills** 通过；`indicators/elliott_wave.py:194` Rule-4 重叠不等式反向；模板空头按 +8% 止盈（即亏 8% 平仓）。
  - `quantflow/strategy/research/backtest.py:66,96,144,147` + `paper_replay.py:36,178,407,496` + `strategy/engine.py:33,195,1123` + `kol_signals/reference_weight.py:299` — `BacktestEngine` 注释称次根开盘成交实则按 `close[i]`，持仓期 `equity` 拉平缺 MtM 与 4 分量 IS，`entries.astype(bool)` 把 `-1` 转多头；`paper_replay` 忽略 `capital`、`_DirectionGateWrapper` 阻塞平仓并冻结状态、`_nested_allow` 在 `DatetimeIndex` 崩溃；KOL 权重读盘调用壁钟 `time.time()`。
  - `quantflow/strategy/engine.py:33` + `elliott_wave_strategy.py:28` + `paper_replay.py:36` + `multi_symbol_dual_path.py:47` + `cli/main.py:1686,1717,1753,1813` + `pyproject.toml:90` — 15 处 L3→L4/L5 向上导入破坏六层单向依赖，5 处未打包 `scripts.*` 导入破坏 wheel 安装。
- **`anti_overfit_stat_gates`（抽屉效应、DSR/MinTRL 尺度错乱、CPCV/WFO 泄漏与晋级门割裂）**：
  - `quantflow/strategy/research/n_trials_budget.py:13` + `optimizer.py:73` + `validation/gate.py:98` + `rd_agent.py:399` — 仅内存态预算、未设随机种子、无持久试验账本，`gate.py` 手传 `n_trials=100` 掩盖内部 ~1,900 次隐式评估。
  - `quantflow/strategy/validation/dsr.py:24,45,49,91` + `barriers.py:18,68,86` — `annualize_factor` 未使用，年化 SR 误代入逐期方差公式（1h 加密 `sr_std` 偏差 ~93.6x），缺跨试验 SR 方差与 Fisher 超额峰度，`n_trials<=1` 错返 `DSR=0.0`；`MinTRL` 与 `triple_barrier_labels` 未接线且同样混用年化 SR。
  - `quantflow/strategy/validation/gate.py:109` + `cpcv.py:122,335` + `pbo.py:106` + `wfo.py:136,254,437,475` + `iaf_prune_cpcv.py:166` + `benchmark_excess.py:80` — `gate.py:109` 默认幽灵 `oos_win_rate=0.5`；`cpcv.py` 固定 1% embargo 且非连续拼接；`pbo.py` 缺多策略 CSCV 秩-对数几率；`wfo.py` OOS 忽略 `best_params`、缺 purge、负 IS 触发 `+1e6` 爆炸、异常静默归 `0.0`；`iaf_prune_cpcv` 切分前选特征且读错键名；`Model-5` 基线超额未入校验门。

### Candidate Artifact

`ANT-3-2` 输出 5 组强类型架构接缝与 Google ML Test Score 提升路线（完整 Python 协议签名见 `outputs/ant-3-2.json`）：

| Seam ID | 优先级 | 架构落点 | 核心契约与目标能力 |
| :--- | :---: | :--- | :--- |
| `SEAM-01` | P0 | `L0 common/feature_protocol.py` + `L2 indicators/canonical_pipeline.py` + `L1 data/feature_store.py` | Single-DAG `CanonicalFeaturePipeline`（`FeatureSpec` / `FeatureFrame` / `pipeline_dag_hash`）；`FeatureStore` 按 `(symbol, timeframe, feature_group)` 分区；`MetaFeatureEngine` 强制 `tolerance` 并输出 `meta_max_*_ts`；删除 5 套重复手写特征器 |
| `SEAM-02` | P0 | `L1 data/{store,*_fetcher,cleaner,mtf_aligner,dq_monitor,trades_store}.py` + `L3 kol_signals/` | 规范 `OpenInterestRecord(oi_contracts, oi_base_ccy, oi_usd)` 消除三源单位冲突；修 Bybit 倒序翻页、Binance CSV/资金费率、因果滚动 MAD、MTF 异步与非移位；封堵 KOL SSRF/OOM/分词/锁缺陷 |
| `SEAM-03` | P0 | `L0 common/{drift_protocol,monitoring_sink}.py` + `L3 strategy/{drift_monitor,model_artifact,ai_training,model_registry}.py` | 签名 `ModelArtifactManifest`（SHA-256 + `pipeline_dag_hash` + 基线分箱/Brier）；差异化 `DriftMonitor`（PSI `<0.10/0.10-0.20/>=0.20`、KS、Wasserstein、Label Shift、Page-Hinkley/IC Concept Drift）驱动 `THROTTLE_50` / `DETERMINISTIC_FALLBACK`（严禁盲目在线重训） |
| `SEAM-04` | P0 | `L0 common/{clock,tca_models}.py` + `L3 strategy/{templates,research}/` + `L5 trading/{session,paper_replay}.py` | 策略全链路一致化（`FundingRate`/`Elliott`/`BacktestEngine` 逐根 MtM + 4 分量 `ImplementationShortfallReport`）；将 `TradingSession` 与 `paper_replay` 迁出 L3 彻底清零 15 处向上导入与 5 处 `scripts.*` 导入 |
| `SEAM-05` | P0 | `L0 common/trial_ledger.py` + `L3 strategy/validation/{trial_ledger_sqlite,dsr,barriers,cpcv,pbo,wfo,gate,promotion_fsm}.py` | 哈希链 SQLite WAL `TrialLedger`（零抽屉效应）；修正逐期 DSR/MinTRL/CSCV-PBO/Purged-WFO；接入 `Model-5` 简单基线净超额门与 4-Stage `PromotionGateFSM` |

**Google ML Test Score 28 项诊断（`ANT-3-2`）**：`Data 1.5 → 6.0`、`Model 1.5 → 5.0`、`Infra 1.0 → 5.5`、`Monitor 0.5 → 5.5`，系统木桶短板（`min`）由 **`0.5 / 7.0`** 提升至 **`5.0 / 7.0`**（显著高于 `> 3.0` 基线）。配套 5 个 100% 行+分支覆盖单元测试规范（`test_canonical_feature_pipeline.py`、`test_multi_source_and_kol_contracts.py`、`test_drift_monitor_and_artifacts.py`、`test_parity_is_and_layer_arch.py`、`test_trial_ledger_stat_gates_fsm.py`）。

---

## Cross-Pillar Master Refactoring Blueprint (全维度四波次 PR 级总蓝图)

本蓝图融合全部 10 个审计节点与 4 大支柱（**支柱 1** 数据/ML/量化研究与一致性：**`ANT-3-2` / `ANT-2-5` / `ANT-5-3` / `ANT-4-4`**；**支柱 2** L4 风控与 L5 OMS/安全/配置/对账：**`ANT-4-2` / `ANT-3-1` / `ANT-4-1` / `ANT-5-1`**；**支柱 3** Station 运维 UX、人机校准信任与 L6 告警观测：**`ANT-4-3` / `ANT-5-5` / `ANT-5-4`**；**支柱 4** DevEx、六层架构、CLI/脚本/CI/Docker：**`ANT-5-4` / `ANT-4-2`**）。所有 `file:line` 锚点均已结合 `scores/iter-1..5-scores.json` 盲审记录并核对当前仓库源码，**零已知漂移行号**。

### A. 全局不可违反约束与反模式清单（Guardrails）

1. **六层单向依赖零例外（含零临时 Shim）**：层序固定为 `L0 (common/, config/) → L1 (data/) → L2 (indicators/) → L3 (strategy/) → L4 (signal/) → L5 (execution/, reconciliation/) → L6 (monitoring/) → 应用组合根 (trading/) → 表现/入口层 (web/, cli/)`。L0 仅承载纯 `Protocol`/不可变 `dataclass`/公共安全原语；严禁 L1 直接导入 `prometheus_client`（`dq_monitor.py:184` 改走 `MonitoringSink`）；严禁保留 `strategy/engine.py` 临时重导出垫片造成 `L3 → L7` 漏洞；CI 必须用 AST `LAYER_RANK` 同时扫描顶层及函数内延迟导入，并禁止 `quantflow/` 任何模块导入 `scripts.*`。
2. **代码质量与双 100% 覆盖率铁律**：严格执行 `ruff format --check`、`ruff check`、`mypy --strict`；**永不将 `pyproject.toml` 的 `fail_under = 100` 放宽至 95% 或 90%**（明确否决 `ANT-2-2`/`ANT-2-3`/`ANT-2-4` 的临时放宽提议），反而必须在 `[tool.coverage.run]` 补齐 `branch = true` 以真正落实 `AGENTS.md` 规定的**行+分支双 100% 门禁**；对 `# pragma:` 实施只降不升的棘轮限制（`40 → 31`）。
3. **三步安全严格配置（规避朴素 `extra='forbid'` 启动雪崩）**：当前 `common/config.py:424-477` 存在三处前置雷区——`load_config()` 未合并 `default.yaml` 且文件不存在时静默回退 `{}`、`_load_env_overrides()` 抓取所有 `QUANTFLOW_*`（包含 `QUANTFLOW_STATION_TOKEN`/`QUANTFLOW_REDIS_PASSWORD`/`QUANTFLOW_AUDIT_HMAC_KEY` 等运营密钥）、`_parse_env_value()` 先解析 `"1"/"0"` 为 `bool` 再试 `int`。**严禁直接给 `AppConfig` 加 `extra='forbid'`**，必须按「Step 1：修基线合并 + 补 `ExecutionConfig` overlay 字段 + 隔离 `_OPERATIONAL_ENV_VARS` 并修 `int`-before-`bool` → Step 2：warn-only 校验所有仓库 YAML/测试 → Step 3：启用 `ConfigDict(extra='forbid')` 与 live 跨字段约束」三步推进。
4. **真实前端技术栈与零 `unsafe-inline` 严格 CSP**：经 `frontend/package.json:1-57` 实证，Station 真实技术栈为 **`Recharts ^2.15.0`**（`equity-chart.tsx`、`drawdown-chart.tsx`）+ **`lightweight-charts ^4.2.0`**（`candle-chart.tsx`）+ **`@radix-ui/react-dialog ^1.1.0`**，**仓内完全不存在 ECharts**（严禁采用 `ANT-4-5` 虚构的 ECharts 方案）。零 `unsafe-inline` 严格 CSP 落地路径：外置 `frontend/public/theme-init.js` + `lightweight-charts` 配置 `attributionLogo: false` + 服务端每请求随机 nonce 配合 `get-nonce` + Recharts 自定义无内联样式 Tooltip + 自托管字体 + `candle-chart.tsx` OKLCH→sRGB 转换 + 修正 `globals.css:198-199` 暗黑模式 `destructive` 对比度并取消 `wcag_audit.py:240-267` 豁免。
5. **个人长期维护精简版 Proportionality（显式非目标）**：**绝不引入** IEEE 1588 PTP 硬件网卡、TIBER-EU TLPT、物理 WORM 设备、Rust/C++ 引擎重写、多活集群、Kubernetes、独立 MLflow/SHAP 微服务、OIDC/Keycloak 或无实际调用者的 Redis 容器；全部使用轻量软件等价物（OKX `fetch_time` NTP 漂移监控、SQLite WAL + SHA-256 哈希链账本、单进程 aiohttp SSE + `BroadcastChannel`、本地环回精简 Docker Compose）。**绝不允许任何 AI/LLM/未校验 ML 直接下单**，所有策略仅产出结构化 `Signal`/`Intent` 经独立 L4/L5 确定性风控与执行门禁。
6. **严禁触碰 8 处用户未提交工作区路径**：`AGENTS.md`、已删除的 `CLAUDE.md`、`scripts/kol_export_loop.ps1`、`scripts/kol_near_realtime_tick.ps1`、`scripts/kol_notify_watch_folder.ps1`、`scripts/kol_on_notify_pull.ps1`、`.codegraph/`、`wiki/`。

### B. 与《智能交易系统长期目标设计》四层闭环对齐矩阵

#### 1. 四条工程底线与四层闭环对齐表

| 目标层级 / 底线 | 长期目标要求（`goal-baseline.md`） | 现存差距与经核验源码锚点 | 目标 Wave & PR |
| :--- | :--- | :--- | :--- |
| **底线 1** 单一特征管道 & PIT 洁净数据 | 零训练-服务偏移、PIT 无前视、因果 MAD 异常值过滤、加密合约单位规范 | 6 套脱节特征器（`ml_ensemble.py:315-357`、`ai_factor_strategy.py:186`、`rd_agent.py:518`）；`feature_store.py:75,153` 多周期混读与 CVD 覆盖；`open_interest` 3 种物理单位混存；`cleaner.py:191` 全序列 z-score；`mtf_aligner.py:130,153` 错移与漏 `await` | `W0-PR4`、`W1-PR2` |
| **底线 2** 不可绕过网关硬风控 & 双确认 Kill Switch | 独立于策略的 L5 价格笼子/名义/日损/回撤/频率硬门禁；可重试 Kill Switch 状态机与冗余触发 | 无独立 L5 `PreTradeHardGuard`；`risk_engine.py:203,260,326` SHORT/NaN fail-open 与硬编码 0 名义额；`okx_gateway.py:524` `abs(qty)` 抹除空头符号致 KillSwitch 反向卖单；`okx_gateway.py:308-323` 撤单 fail-open；`kill_switch.py:57-61` `partial/failed` 后重试死锁；`rate_limit.py:42` 限流 Kill Switch；`app.py:384` HTTP 200 掩盖失败 | `W0-PR2`、`W0-PR3`、`W1-PR3`、`W3-PR4` |
| **底线 3** 确定性重放 & WAL 幂等 OMS 对账 | 封堵 6 类确定性泄漏；下单前 WAL + 幂等 `ClOrdID` + `(venue, exec_id)` 去重；断线停新单直至对账完成 | 5 处热路径壁钟 + 无序 `EventBus.publish`；`order_manager.py:150-229` RLock TOCTOU；`order_router.py:80` 丢 `clientOrderId`；`execution/engine.py:488-496` 累计费双扣；`okx_gateway.py:406` vs `reconciliation/engine.py:392` ms/s 单位错乱致 0% 孤单检出；无 pre-dispatch WAL；`default.yaml:122,131` 对账/状态默认关闭 | `W0-PR2`、`W1-PR1`、`W1-PR3` |
| **底线 4** 全量试验账本 DSR 门 & Shadow 浸泡 | 记录全部试验（含废弃/AI）、诚实 DSR ≥ 0.95、CPCV/PBO/MinTRL/Model-5、4 分量 IS、4–8 周 Shadow Soak | 无持久 `TrialLedger`；`dsr.py:24-55` ~94x 日内尺度错算与缺跨试验方差；`barriers.py:68` 未接线；`gate.py:109` 幽灵胜率 0.5；`wfo.py:136,475` 忽略 `best_params` 且负 IS `+1e6` 爆炸；无 4 分量 IS；`model_registry.py:160` 浸泡中途永久标 `REJECTED` | `W0-PR4`、`W2-PR1`、`W2-PR2`、`W2-PR3`、`W3-PR6` |
| **Layer 0** 安全合规底板 | 9 字段哈希链决策审计、全链路 CWE-532 脱敏、统一输入/XSS/CSRF 咽喉点、时钟漂移监控 | `redaction.py:25-41,55` 漏 4 密钥与 `redis://:pass@`；`logger.py:87-114` 异常栈未脱敏；`kol_signals/chart_ocr.py:58` SSRF/OOM；`audit_logger.py` 缺哈希链且默认关盘；`security.py:90-94` CSP 与 `index.html:8-16` 冲突；GET 端点缺 Bearer 校验 | `W0-PR1`、`W1-PR3`、`W3-PR3`、`W3-PR4` |
| **Layer 1A** 业务与量化严谨性 | Paper↔Live 严格一致、Backtest 保真（MtM/滑点/资金费/IS）、策略无前视与死退出 | `trend_following.py:147-168` 实盘/模拟盘 100% 不可达退出；`funding_rate.py:240,247` 取最旧切片；`elliott_wave_strategy.py:148` 0 fills；`paper_gateway.py:165-214` `reduceOnly` 与部分成交先记全量；`backtest.py:144,147` 非 MtM；`tpsl.py:163-205` 收盘价覆写止损权益 | `W0-PR4`、`W2-PR1`、`W2-PR3` |
| **Layer 1B** SRE 稳定性与 ML 技术债 | 4 级优雅降级（`CANCEL_ONLY`）、滞回熔断、严格配置即代码、ML Test Score > 3.0、差异化漂移自动降险 | `exchange_health.py:178-232` 缺 `min_samples`（1 次报错即触发 KillSwitch）且无半开探活死锁；`config.py:424-477` 配置陷阱；`ai_factor_strategy.py:181` 静默退化 SMA；零 PSI/KS/Concept-Drift；ML Test Score 弱项 0.5/7.0；无用 Redis 容器税 | `W0-PR3`、`W0-PR5`、`W1-PR4`、`W1-PR5`、`W3-PR1`、`W3-PR6` |
| **Layer 1C** 运维 UX、人机校准信任与内部 DevEx | 高密度持久化工作台、服务端延迟徽章、`whatIf` 预览、校准置信区间+2–3 归因、Override Rate 8%/15%、ISA-18.2、CI 全门禁 | `execution.tsx:176` 100x 敞口低报；`research`/`validation` 契约失配；零 `ErrorBoundary`；`/api/workbench/state` 与 `whatIf` 未接线；`service.py:1942` 告警截断 6 条；`alert-rules-ops.yml` 0/10 生效；`alerts.py:337` 未转义 HTML；无前端 CI 与 `branch=true` | `W0-PR5`、`W1-PR5`、`W2-PR4`、`W3-PR2`–`W3-PR6` |

#### 2. GQM 核心量化指标目标表

| 维度 | 核心指标 | 当前基线 | 目标门禁 | 触发动作与落点 |
| :--- | :--- | :--- | :--- | :--- |
| **防过拟合** | `DSR` / `CSCV-PBO` / `MinTRL` / `Model-5` | 尺算错 ~94x；无 `TrialLedger`；`MinTRL`/`Model-5` 未接线 | `DSR >= 0.95`、`PBO < 0.25`、`T >= MinTRL`、净超额基准 `> 0` | 任一不达标阻断 `STAGE_0 → STAGE_1`（`W2-PR2`/`W2-PR3`） |
| **执行成本（TCA）** | 4 分量 `Implementation Shortfall`（显性/延迟/冲击/踏空） | 未计量 | `< 25%`（优）/ `25–50%`（调执行）/ `> 50%`（停信号研发） | `> 50%` 阻断 `STAGE_2 → STAGE_3` 并告警（`W2-PR1`） |
| **ML 健康度** | Google ML Test Score 28 项木桶短板（`min`） | **`0.5 / 7.0`**（Monitor 瓶颈） | `>= 3.5 / 7.0`（规划达成 `5.0 / 7.0`） | CI 检查器门控 `STAGE_1`（`W3-PR6`） |
| **漂移自愈** | Covariate `PSI` / Label Shift / Concept Drift（IC/Brier/Page-Hinkley） | 0 监控、静默退化 SMA | `PSI < 0.10` 正常；`0.10–0.20` 降仓 50%；`>= 0.20` 或概念漂移切确定性基线 | 自动 `THROTTLE_50 → DETERMINISTIC_FALLBACK`，绝不盲目在线重训（`W3-PR1`） |
| **人机校准信任** | 滚动 30 日 `Human Override Rate` | 无记录 | `<= 8%` 正常；`> 8%` `LIMIT`（降权复核）；`> 15%` `BLOCK`（阻断自动交易） | `StationHistoryStore` 哈希链账本 + Prometheus 指标（`W3-PR5`） |
| **控制室告警** | ISA-18.2 告警密度 / 洪泛 / 延迟 / 24×7 SLO Error Budget | 0/10 运维规则生效；`send_routed` 未接线 | 稳态 `<= 1/10min`、洪泛 `< 1%`、延迟 `<= 5s`、99.99%（`4.32 min/30d`）多窗烧蚀率 | 永不放宽阈值消噪；非可执行事件降级为 Journal（`W1-PR5`） |
| **工程质量** | 架构层违例 / `scripts.*` 导入 / 覆盖率 / `pragma` | 15 处向上导入 / 5 处 `scripts.*` / 行 100%（分支关）/ 40 pragma | 0 违例 / 0 `scripts.*` / **行+分支双 100%** / `pragma <= 31` | CI 强门禁（`W1-PR4`、`W2-PR4`） |

#### 3. 四阶段晋级门 FSM（`PromotionGateFSM`）

```text
STAGE_0_RESEARCH (PIT 截断不变性 + 确定性重放 + TrialLedger DSR>=0.95 + CSCV-PBO + MinTRL + Model-5 净超额)
       │ [自动校验全通过]
       ▼
STAGE_1_CONFORMANCE (Chaos/KillSwitch 演练 + PreTradeHardGuard 契约 + Google ML Test Score 弱项 > 3.0)
       │ [自动校验全通过]
       ▼
STAGE_2_SHADOW (4–8 周 Paper/Shadow 浸泡：4 分量 IS < 25–50%、PSI < 0.20、Paper↔Research 偏移核验；
                浸泡未满 PaperReadinessError 保持 STAGE_2_SHADOW，严禁永久标 STATUS_REJECTED)
       │ [浸泡达标 + 显式人工签名授权 + Override Rate <= 8%]
       ▼
STAGE_3_CANARY_LIVE (名义限额金丝雀实盘 + Error Budget / Drift / Override 双闭环自动降级 → Blue/Green 秒级回滚至 RETIRED)
```

### C. 冲突仲裁与统一依赖图（Wave 0 → Wave 1 → Wave 2 → Wave 3 PR-by-PR 路线图）

#### 1. 跨蚂蚁设计冲突仲裁表

| 冲突点 | 备选方案对比 | 仲裁结论与理由 |
| :--- | :--- | :--- |
| **`TradingSession` 迁出 L3 是否保留 `strategy/engine.py` 兼容 shim** | `ANT-3-1`/`ANT-5-4` 倾向短期保留薄 shim 或收缩 AST 白名单 vs `ANT-4-2`/`ANT-5-1` 给出 38+22+4 文件零 shim 原子迁移清单 | **采纳零 Shim 原子迁移（`W1-PR4`）**：保留 shim 仍遗留 `L3 → trading` 向上导入，AST 门禁无法归零；38+22+4 清单已精确定位所有调用点，单 PR 原子切换无外部下游破坏。 |
| **何时启用 `AppConfig` `ConfigDict(extra='forbid')`** | `ANT-2-1` 直接加 `extra='forbid'` vs `ANT-3-1`/`ANT-5-1`/`ANT-5-4` 三步安全迁移 | **采纳三步安全迁移（`W0-PR5 → W1-PR4`）**：`_load_env_overrides()` 当前会吞入 `QUANTFLOW_STATION_TOKEN` 等运营变量且 `load_config()` 漏合并 `default.yaml`，直接启用将导致现网与 CI 立即崩溃。 |
| **Station 严格 CSP 改造路径** | `ANT-4-5` 声称改造 6 个 ECharts 实例（**幻觉**） vs `ANT-3-4` 妥协保留 `style-src 'unsafe-inline'` vs `ANT-4-3`/`ANT-5-5` 针对真实 `Recharts + lightweight-charts + Radix` 实现零 `unsafe-inline` | **彻底剔除 `ANT-4-5`，采纳 `ANT-4-3`/`ANT-5-5` 零 `unsafe-inline` 方案（`W3-PR3`）**：`theme-init.js` + `attributionLogo: false` + per-request nonce + `get-nonce` + Recharts 自定义 Tooltip 已针对实际 `node_modules` 验证可行。 |
| **开启 `branch = true` 后是否临时放宽 `fail_under`** | `ANT-2-2`/`ANT-2-3`/`ANT-2-4` 建议临时放宽至 90%–95% vs `ANT-3-2`/`ANT-4-2`/`ANT-5-4` 坚守双 100% | **严禁放宽，坚守 `branch = true` + `fail_under = 100`（`W1-PR4`）**：先在 Wave 0–1 逐 PR 按 DI 补齐分支单测并清理 9 处可测 `pragma`，在 `W1-PR4` 一步切入双 100% 门禁。 |

#### 2. 四波次 PR 依赖总图

```mermaid
flowchart LR
  subgraph W0["Wave 0 — 止血修复 (P0 安全/正确性/Wheel)"]
    W0P1["W0-PR1: L0 原语与 CWE-532 全脱敏"]
    W0P2["W0-PR2: L5 OKX/KillSwitch/OMS/对账止血"]
    W0P3["W0-PR3: L4 风控/组合与熔断滞回"]
    W0P4["W0-PR4: L3 策略/ML/统计/回测止血"]
    W0P5["W0-PR5: Wheel 解耦与 Config Step 1"]
  end
  subgraph W1["Wave 1 — 确定性内核、数据主干与架构收口"]
    W1P1["W1-PR1: Clock/EventBus/Tracing/Decimal"]
    W1P2["W1-PR2: Single-DAG 特征与 PIT 多源数据"]
    W1P3["W1-PR3: SQLite WAL + HardGuard + 审计链"]
    W1P4["W1-PR4: 零 Shim 六层迁移 + Config Step 3 + AST/Branch CI"]
    W1P5["W1-PR5: L6 1:1 指标对齐 + ISA-18.2 + 精简 Docker"]
  end
  subgraph W2["Wave 2 — 保真回测、4 分量 IS 与诚实统计门"]
    W2P1["W2-PR1: MtM 回测 + 保守 PaperGateway + 4 分量 IS"]
    W2P2["W2-PR2: 哈希链 SQLite TrialLedger"]
    W2P3["W2-PR3: 逐期 DSR/MinTRL/CSCV-PBO/Purged-WFO/Model-5"]
    W2P4["W2-PR4: 前端 CI/Release + Wheel 冒烟 + 69 Scripts 治理"]
  end
  subgraph W3["Wave 3 — Station UX、人机校准信任与 4-Stage 闭环"]
    W3P1["W3-PR1: 签名模型包 + 差异化 DriftMonitor + Signal 信任契约"]
    W3P2["W3-PR2: Pydantic-OpenAPI-TS 契约与 100x 敞口修复"]
    W3P3["W3-PR3: 零 unsafe-inline 严格 CSP 与 WCAG 修复"]
    W3P4["W3-PR4: 抗崩溃 KillSwitch FSM + 全端点 Bearer"]
    W3P5["W3-PR5: 工作台持久化 + whatIf + Override Rate + SSE"]
    W3P6["W3-PR6: 4-Stage PromotionGateFSM + ML Test Score CI"]
  end

  W0P1 --> W0P2 --> W1P1 --> W1P3 --> W1P4
  W0P1 --> W0P3 --> W1P3
  W0P5 --> W1P4
  W0P1 --> W1P5
  W0P4 --> W1P2 --> W2P1 --> W2P2 --> W2P3 --> W3P6
  W1P4 --> W2P4 --> W3P2
  W1P2 --> W3P1 --> W3P6
  W1P3 --> W3P4
  W1P5 --> W3P5
  W3P2 --> W3P3 --> W3P4 --> W3P5 --> W3P6
```

#### 3. Wave 0 — Stop-the-Bleeding 止血修复（零破坏性 API 变更）

| PR 编号 | 优先级 | 经核验缺陷锚点（0 漂移） | 目标改动文件 | 核心契约 / 手术动作 | 退出门禁（Exit Gate） |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **`W0-PR1`** | P0 | `redaction.py:25-41,55`；`logger.py:32-39,87-114`；`tracing.py:120,153,266`；`validators.py:19-81`；`alerts.py:337`；`kol_signals/chart_ocr.py:35,58`、`parser.py:35,68`、`aggregator.py:75`、`store.py:22` | `common/{redaction,tracing,validators,models}.py`、`monitoring/logger.py`、`monitoring/alerts.py`、`strategy/kol_signals/{chart_ocr,parser,aggregator,store}.py` | `SECRET_ENV_NAMES` 补齐 `QUANTFLOW_REDIS_PASSWORD`/`QUANTFLOW_AUDIT_HMAC_KEY`/`LINE_NOTIFY_TOKEN`/`OPENAI_API_KEY`/`LITELLM_API_KEY`；修 `rediss?://[^:/@]*:` 正则；`logger.py` 调整 `format_exc_info` 顺序并递归脱敏嵌套载荷；`alerts.py:337` 加 `html.escape()`；`validators.py` 增 `is_finite_number`/`validate_price` 并拒绝 `bool`；`Order`/`OrderRequest` 增向后兼容默认字段 `client_order_id`/`applied_fee`/`correlation_id`；`chart_ocr` 强制 `https` + Discord CDN 白名单 + 10MB 限流，`parser` 用 ASCII 词边界防 `"consolidate"` 误命中 SOL，`aggregator` 修 `and→or`，`store` 加 `FileLock` | `ruff check . && mypy quantflow/ && pytest tests/unit/test_redaction*.py tests/unit/test_validators*.py tests/unit/test_kol*.py --cov=quantflow.common.redaction --cov=quantflow.strategy.kol_signals --cov-branch --cov-fail-under=100` |
| **`W0-PR2`** | P0 | `okx_gateway.py:217-218,308-323,398-411,520-528`；`kill_switch.py:57-61,114-127,153-157`；`order_manager.py:150-195,205-229`；`order_router.py:80`；`execution/engine.py:122-140,178-190,243,469-498`；`reconciliation/engine.py:293-336,345-415`（含 L392） | `execution/{okx_gateway,kill_switch,order_manager,order_router,engine}.py`、`reconciliation/engine.py` | `okx_gateway._query_swap_positions` 保留带符号 `qty`（不再 `abs(qty)` 抹除空头，让 `kill_switch.py:114` 空头平仓发 `BUY`）；`cancel_all_orders` 异常改抛 `GatewayError`（fail-closed）；`query_open_orders` 统一将 CCXT ms 转秒（与 `reconciliation/engine.py:392` 单位一致）；`kill_switch.activate` 引入 `IDLE→ACTIVATING→ACTIVE_COMPLETE/PARTIAL/FAILED` 允许对 `PARTIAL/FAILED` 重试平仓，`deactivate` 同步清理 `pause_reasons`；`order_manager.update`/`check_timeouts` 全程持 `self._lock`；`order_router.build_order` 透传 `client_order_id`；`execution/engine.py:122-140` 使 `mode=='sandbox'` 路由 `OKXGateway(sandbox=True)`；`_handle_fill` 计算 `delta_fee = max(0.0, order.fee - order.applied_fee)` 杜绝部分成交双扣费；`_compare_snapshots` 补 `local_amount==0 and exchange_amount!=0` 检测 | `mypy quantflow/ && pytest tests/unit/test_okx_gateway.py tests/unit/test_execution*.py tests/unit/test_order_manager.py tests/unit/test_reconciliation*.py --cov=quantflow.execution --cov=quantflow.reconciliation --cov-branch --cov-fail-under=100` |
| **`W0-PR3`** | P0 | `risk_engine.py:189-265,326,408-421`；`portfolio.py:428-498`；`funding_risk_gate.py:45-95`；`position_sizer.py`；`optimizer.py`（L4）；`risk_metrics.py`；`exchange_health.py:178-186,188-232`；`strategy/engine.py:722,875-893,1405,1431,1651-1665` | `signal/{risk_engine,portfolio,funding_risk_gate,position_sizer,optimizer,risk_metrics,book_risk_budget}.py`、`execution/exchange_health.py`、`strategy/engine.py` | 封堵 `RiskEngine` SHORT 与 NaN fail-open；`_check_book_risk_budget` 计算真实持仓+在途 `strategy/sleeve` 名义额；`_check_strategy_budget` 纳入 `pending.by_strategy` 并把 `_check_var` 移至动态预算缩放前；`PortfolioManager.partial_confirm` 记录 `original_notional` 杜绝二次扣减，`update_market_prices` 刷新回撤；`FundingRiskGate` 对 NaN 返回 fail-closed，`engine.py:1405,1431` 按 `f"{REASON}:{symbol}"` 隔离暂停键；`ExchangeHealthMonitor._should_trip` 增加 `min_samples=5`，`_trip` 不再直接广播 KillSwitch 紧急强平而切入 `CANCEL_ONLY` 并加半开 `fetch_time` 探活；`engine.py:722` 为策略 `on_bar` 加单策略异常隔离，`engine.py:875-893` 统一预留账本 ID 消除 `local_order_id` vs `exchange_id` 泄漏；修 `risk_metrics` Sortino 目标下行偏差与 CVaR 符号统一 | `mypy quantflow/ && pytest tests/unit/test_risk*.py tests/unit/test_portfolio*.py tests/unit/test_exchange_health*.py --cov=quantflow.signal --cov=quantflow.execution.exchange_health --cov-branch --cov-fail-under=100` |
| **`W0-PR4`** | P0 | `trend_following.py:147-168,442`；`mean_reversion.py:85,126-128,181-183`；`funding_rate.py:48,116,128,193,240,247`；`elliott_wave_strategy.py:148,175`；`indicators/elliott_wave.py:194`；`templates/elliott_wave.py:131`；`tpsl.py:163-205`；`ai_training.py:51,59,150-164`；`ml_ensemble.py:310`；`ai_factor_strategy.py:100,164,181`；`gate.py:109`；`wfo.py:136,475`；`iaf_prune_cpcv.py:166`；`paper_replay.py:178,407,496`；`engine.py:695-698` | `strategy/templates/{trend_following,mean_reversion,funding_rate,elliott_wave,ml_ensemble,ai_factor_strategy,momentum_rotation}.py`、`strategy/{elliott_wave_strategy,ai_training,engine}.py`、`indicators/elliott_wave.py`、`strategy/research/{tpsl,paper_replay,iaf_prune_cpcv}.py`、`strategy/validation/{gate,cpcv,wfo}.py` | `TrendFollowing` 用 `_entered_this_bar` 修复 100% 不可达退出，且 `engine.py:695-698` 在 regime 切换时仍放行持仓策略平仓；`MeanReversion` 按持仓方向门控多/空退出；`FundingRate` 切片改 `[-n:]`、统一 EMA 方向、输出 `direction` 与接线 `_stop_loss_pct`；`LiuYudongWaveStrategy.on_bar` 改调 `ctx.emit_signal(...)` 并在 smoke/contract 断言 `n_fills > 0`，修正 `indicators/elliott_wave.py:194` Rule-4 与模板空头止盈反向；`tpsl.py` 盘中触发止损/止盈按 `exit_px` 记账并防同根重入；`AITrainingPipeline` 严格在 purged OOS 切分上跑 `validation_gate` 并支持 `[exit_thr, entry_thr]` 死区；`ml_ensemble.py:310` 元标签改写入场索引 `entry_idx`；`AIFactorStrategy` 未拟合时 fail-closed；`gate.py:109` 输出真实 `oos_win_rate`；`wfo.py` OOS 应用 `best_params` 且 `is_mean<=0` 返回 `NO-GO`；修 `iaf_prune_cpcv.py:166` 键名与 `paper_replay.py:496` `DatetimeIndex` 位置分桶及 `_DirectionGateWrapper` 放行平仓 | `mypy quantflow/ && pytest tests/unit/test_strategies*.py tests/unit/test_validation*.py tests/unit/test_paper_replay*.py tests/unit/test_elliott*.py --cov-branch --cov-fail-under=100` |
| **`W0-PR5`** | P0 | `cli/main.py:1068,1448-1457,1686,1717,1753,1813,1893`；`multi_symbol_dual_path.py:47`；`common/config.py:424-477` | `strategy/validation/{elliott_cost_package,b4_freeze}.py`（新增）、`config/research/baseline4-adjudication-freeze-template.json`（新增）、`strategy/research/beta_overlay.py`（新增）、`cli/services/btc_overlay_eval.py`（新增）、`strategy/kol_signals/cli_service.py`（新增）、`cli/main.py`、`common/config.py`、4 个 `scripts/*.py`（薄壳） | 迁入 5 处 `scripts.*` 生产逻辑至 `quantflow/`，消除 `sys.argv` 改写；B4 模板改 `importlib.resources` 读取；`cli/main.py:1068` 接线 `--capital` 到 `TradingSession(initial_capital=capital)`；修 `ai train` `resolved_ml` 与仅选数值列；异常与未知策略返回 `typer.Exit(1)`；`status` 动态读版本；**严格配置 Step 1**：`load_config()` 始终以 `default.yaml` 为底深合并（缺文件 fail-fast），`ExecutionConfig` 补齐 `orderbook_fill_enabled`/`ws_order_stream`/`partial_fill_ratio`，`_load_env_overrides()` 隔离 `_OPERATIONAL_ENV_VARS` 且 `_parse_env_value()` 改为先 `int` 后 `bool`（避免 `"1"/"0"` 错转 `bool`） | `ruff check . && mypy quantflow/ && pytest tests/unit/test_cli*.py tests/unit/test_config.py --cov=quantflow.cli --cov=quantflow.common.config --cov-branch --cov-fail-under=100` |

#### 4. Wave 1 — 确定性内核、Single-DAG 数据主干、WAL 硬风控与零 Shim 六层收口

| PR 编号 | 优先级 | 依赖 | 目标改动文件 | 核心契约 / 架构升级 | 退出门禁（Exit Gate） |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **`W1-PR1`** | P0 | `W0-PR1`, `W0-PR2` | `common/{clock,numeric,event_bus,tracing}.py`（`clock` 新增）、`execution/{order_manager,paper_gateway,exchange_health}.py`、`signal/portfolio.py`、`reconciliation/{engine,audit_logger}.py`、`strategy/engine.py` | 落地 `Clock` Protocol（`SystemClock` + `ReplayClock` + OKX `fetch_time` >500ms 告警 / >2000ms `CANCEL_ONLY`）与确定性 `IdProvider`；冻结 `Event(frozen=True, slots=True)` 含 `seq_id`/`timestamp_ms`/`correlation_id` 与 `MappingProxyType` 载荷；`EventBus` 支持异步可调用对象、有界任务队列、`done_callback` 异常提取脱敏、`drain()` 与 `deterministic_replay=True` 顺序 `publish_async`；修 `tracing.py:120` `SPAN_ID_VAR.reset` 并包裹 `on_bar()`；在 `common/numeric.py` 增加 `Decimal` 资金/仓位量化边界辅助 | 确定性重放黄金测试（同一 K 线流两次回放产出逐比特一致订单/权益/审计流）+ `--cov-branch --cov-fail-under=100` |
| **`W1-PR2`** | P0 | `W0-PR1`, `W0-PR4` | `common/feature_protocol.py`（新增）、`indicators/{canonical_pipeline,meta_features}.py`、`data/{feature_store,store,pit_audit,cleaner,mtf_aligner,dq_monitor,trades_store,market_meta_fetcher,bybit_meta_fetcher,bybit_fetcher,binance_fetcher}.py`、`strategy/templates/{ml_ensemble,ai_factor_strategy}.py`、`strategy/{rd_agent,elliott_wave_strategy}.py` | 落地 `SEAM-01` & `SEAM-02`：统一 `CanonicalFeaturePipeline` 单 DAG（输出 `pipeline_dag_hash`）；`FeatureStore` 强制 `timeframe` 并按 `(symbol, timeframe, feature_group)` 分区；`MetaFeatureEngine._asof_merge` 保索引、加 `tolerance`、产 `meta_max_*_ts`；规范 `OpenInterestRecord` 消除 3 单位冲突；修 Bybit V5 倒序翻页、Binance CSV 表头/资金费率 4 列/BadZip 抛 `DataError`；`cleaner.py:191` 改因果滚动 MAD 且对 `<=0`/NaN 硬失败；`mtf_aligner` 改合法 CCXT 周期、`await` 抓取且永不偏移 `minor`；L1 `dq_monitor.py:182-205` 移除 `prometheus_client` 改经 `MonitoringSink` 上报，修 `dq_monitor.py:380` 真壁钟过期判定并接线 `validate_bar`；删除 5 套重复手写特征器 | PIT 截断不变性测试（截断于 `T` 对 `t<=T` 逐比特一致）+ 离线/在线特征偏移 `< 1e-9` + `--cov-branch --cov-fail-under=100` |
| **`W1-PR3`** | P0 | `W0-PR2`, `W0-PR3`, `W1-PR1` | `common/{pretrade,audit}.py`（新增）、`execution/{wal,pretrade_guard,degradation,engine,kill_switch,okx_gateway}.py`、`reconciliation/{engine,audit_logger}.py`、`execution/state_store.py`、`config/default.yaml` | 落地 `SqliteOrderWal`（stdlib `sqlite3` WAL + `synchronous=FULL` + `(venue, exec_id)` 去重表 + 持久化 `KillSwitchState`），严格先写 `INTENT_LOGGED` 再 `send_order`；落地不可绕过 L5 `PreTradeHardGuard`（价格笼子、单笔/总名义、日损、回撤、频控、跨标的聚合）；落地 9 字段 SHA-256 哈希链 `DecisionAuditSink`；断线重连后强制停新单直至 `ReconciliationEngine` 通过；4 级优雅降级控制器（P1 风控+`CANCEL_ONLY`、P2 持仓同步、先丢面板/辅助 AI）；`StateStore` v2 `fsync` 持久化高水位/日损/冷却消除重启失忆；实盘默认开启对账与状态落盘 | 断电/断网/重复回调混沌单测 + 哈希链防篡改验证 + `--cov-branch --cov-fail-under=100` |
| **`W1-PR4`** | P0 | `W0-PR5`, `W1-PR1`, `W1-PR3` | `trading/{session,replay,elliott_replay_smoke}.py`（由 `strategy/engine.py`、`strategy/research/paper_replay.py` 迁移）、`strategy/wave_signal_generator.py`（由 `signal/` 迁入）、38+22+4 处调用/测试文件、`common/config.py`、`pyproject.toml`、`tests/unit/test_architecture_layers.py`（新增） | **零 Shim 六层架构原子收口**：删除 `strategy/engine.py`、`strategy/research/paper_replay.py` 与 `signal/wave_signal_generator.py`，彻底清零 15/15 处 L3 向上导入；启用 AST `LAYER_RANK` 全量（含函数体）导入门禁 + `scripts.*` 禁用门禁；执行**严格配置 Step 2/3**（启用 `ConfigDict(extra='forbid')` + live 模式必填 KillSwitch/对账/WAL 跨字段校验）；在 `pyproject.toml:155` 开启 **`branch = true`** 并坚守 **`fail_under = 100`** | `ruff check . && mypy quantflow/ && pytest tests/unit/test_architecture_layers.py && pytest tests/ --cov=quantflow --cov-branch --cov-fail-under=100` |
| **`W1-PR5`** | P0 | `W0-PR1`, `W1-PR2`, `W1-PR3` | `common/monitoring_sink.py`、`monitoring/{metrics,sink,alerts}.py`、`docker/{prometheus.yml,alert_rules.yml,alertmanager.yml,docker-compose.yaml,Dockerfile}`、`docker/grafana/provisioning/dashboards/{alert-rules-ops.yml,operational-integrity.json,quantflow.json,strategy-factory.json}`、`data/redis_cache.py` | 补齐 `metrics.py` 缺失规范指标并与 `alert-rules-ops.yml` / `operational-integrity.json`（修复外层 `{dashboard:{}}` 非法包装）实现 **34+ 指标 1:1 对齐**；将 `alert-rules-ops.yml` 迁至 Prometheus 规则目录并加载；`DefaultMonitoringSink` 全面改调 `AlertManager.send_routed` + `AlertDeduplicator`；接线 `update_session_health`；ISA-18.2 理性化（将 `NoSignalsGenerated` 降级为 Journal，收紧 `CriticalDrawdown` 延迟 `<= 5s`，新增 24×7 99.99% 多窗烧蚀率 SLO 规则与本地环回精简 `alertmanager`）；退役无生产调用者的 `redis_cache.py` 与 `docker-compose.yaml` Redis 容器税，锁定 `Dockerfile` 基础镜像 digest | 静态 PromQL-指标 1:1 校验单测 + `promtool check rules` / JSON 校验 + `--cov=quantflow.monitoring --cov-branch --cov-fail-under=100` |

#### 5. Wave 2 — 保真回测、4 分量 IS、防过拟合试验账本与 CI/资产治理

| PR 编号 | 优先级 | 依赖 | 目标改动文件 | 核心契约 / 架构升级 | 退出门禁（Exit Gate） |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **`W2-PR1`** | P0 | `W1-PR1`, `W1-PR2`, `W1-PR4` | `common/tca_models.py`（新增）、`strategy/research/{backtest,tca_is}.py`、`execution/paper_gateway.py`、`trading/replay.py`、`strategy/validation/cost_fidelity.py` | `BacktestEngine` 实现逐根 MtM 权益、周期资金费率计提、次根开盘/收盘枚举成交、滑点与参与率上限、空头爆仓 0 地板、`direction=0` 无交易、`calmar` 保号、目标下行偏差 Sortino、SHA-256 参数扫键；修复 `PaperGateway`（`paper_gateway.py:165-214,234-247,345-351`：`reduceOnly` 拒同向加仓、先算 `partial_fill_ratio` 再入账、`limit` 单真实触价与使用 `_maker_fee`、`query_open_orders` 返回挂单）；落地 Perold 4 分量 `ImplementationShortfallReport`（`<25% / 25–50% / >50%`）并接入 `MonitoringSink.record_is_bps` | 数值黄金单测（MtM/空头爆仓/4 分量 IS 诊断带/PaperGateway 部分成交）+ `--cov-branch --cov-fail-under=100` |
| **`W2-PR2`** | P0 | `W1-PR1`, `W2-PR1` | `common/trial_ledger.py`（新增）、`strategy/validation/trial_ledger_sqlite.py`（新增）、`strategy/research/{optimizer,n_trials_budget}.py`、`strategy/{rd_agent,ai_training,auto_loop}.py`、`strategy/validation/gate.py` | 落地哈希链 SQLite WAL `SQLiteTrialLedger`（精简版 WORM）；`StrategyOptimizer` 固定可复现种子并自动落账所有 Optuna 试验（含 `completed`/`pruned`/`failed`）；`rd_agent`（隔离独立工作目录 + 严格 70/30 OOS）、`ai_training`、`auto_loop`（JSONL 加 `FileLock`）全量入账，彻底根除抽屉效应 | 账本篡改检测 `verify_chain()==False` + 全生命周期试验计数校验 + `--cov-branch --cov-fail-under=100` |
| **`W2-PR3`** | P0 | `W2-PR2` | `strategy/validation/{dsr,barriers,cpcv,pbo,wfo,gate}.py`、`strategy/research/{iaf_prune_cpcv,benchmark_excess}.py` | 修正 `DSR`（逐期 Sharpe、从 `TrialLedger` 读取真实 `(N_trials, V[{SR_n}])`、Fisher 超额峰度、`N=1` 退化为 PSR）；修正并接线 `MinTRL` 与 `triple_barrier_labels`；`CPCV` 改独立分段评估禁止跨月拼接、purge/embargo 耦合 `max(label_horizon, max_warmup)`；实现真正 Bailey et al. (2015) 多策略 `(T × M)` 矩阵 `CSCV-PBO`；`WFO` 增 purge/embargo、异常 fail-loud；将 `iaf_prune_cpcv` 特征剪枝迁入训练折内；将 `Model-5`（`benchmark_excess.py:80` 净算力/延迟/IS 超额）接入 `validation_gate` | DSR/MinTRL/CSCV 数学参考值单测（覆盖 `N=1,10,1000` 及高偏度/厚尾噪声矩阵）+ `--cov-branch --cov-fail-under=100` |
| **`W2-PR4`** | P1 | `W1-PR4`, `W1-PR5` | `.github/workflows/{ci.yml,release.yml}`、`scripts/build_release.py`、`docker/Dockerfile`、9 处可测 `pragma` 源码及单测、`scripts/` 整理、根路径清理 | CI 与 Release 补全前端 `npm ci && npm run lint && npm test && npm run build`，将 `quantflow/web/static/dist/` 打包进 wheel 与 Docker 镜像；增加洁净 venv wheel 安装冒烟门禁；移除 9 处可单测 `pragma` 并将 `pragma` 棘轮上限由 40 锁定至 31；按 D 节清单整理 69 个 `scripts/`（严守 4 个未提交 `kol_*.ps1` 零改动），清理根路径 `normalize-dry6.json` 路径泄漏与无效 `no/such/` 空目录 | `ci.yml` 全链路绿灯（Python 双 100% + AST 门 + pragma<=31 + Wheel 冒烟 + Frontend lint/test/build） |

#### 6. Wave 3 — Station 运维控制面、人机校准信任、差异化漂移自愈与 4-Stage 晋级门

| PR 编号 | 优先级 | 依赖 | 目标改动文件 | 核心契约 / 架构升级 | 退出门禁（Exit Gate） |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **`W3-PR1`** | P0 | `W1-PR2`, `W1-PR5` | `common/{drift_protocol,models}.py`、`strategy/{model_artifact,drift_monitor,ai_training,model_registry,sentiment}.py`、`strategy/templates/{ai_factor_strategy,ml_ensemble}.py`、`trading/session.py` | 落地签名 `ModelArtifactManifest` + `ModelArtifactLoader`（校验 SHA-256、`pipeline_dag_hash`、过期 TTL，淘汰裸 `joblib.load`）；落地 `DriftMonitor`（PSI `<0.10/0.10-0.20/>=0.20` + KS + Wasserstein + Label Shift + 滚动 IC/Brier/Page-Hinkley Concept Drift）联动 `THROTTLE_50` / `DETERMINISTIC_FALLBACK` 并上报 `MonitoringSink.record_drift`；扩展 `Signal` 可选校准信任字段（`confidence_interval`、2–3 项 `top_attributions`、`model_version`、`ai_lane`）替换硬编码 `0.8/0.5`；加固 `SentimentAnalyzer`（读 `id2label`、pad token、`asyncio.to_thread(feedparser.parse)`、按 bar 时间戳因果对齐） | 合成漂移注入证明自动 `THROTTLE_50 → DETERMINISTIC_FALLBACK` 且 0 次盲目重训 + 篡改权重拒载 + `--cov-branch --cov-fail-under=100` |
| **`W3-PR2`** | P0 | `W2-PR4` | `web/{schemas,service,session_manager,app}.py`（`schemas.py` 新增）、`scripts/export_station_openapi.py`（新增）、`frontend/src/lib/{generated/api-types.ts,api-client.ts}`、`frontend/src/panels/{execution,research,validation,overview,data-hub,session}.tsx` | 建立 Pydantic v2 → OpenAPI 3.1 → `openapi-typescript` 单一事实源契约并入 CI 漂移校验；修复 **100x 敞口低报**（`session_manager.py:760` 比例 `0.50` → `execution.tsx:176` `fmtPct` 正确显示 `50.0%` 而非 `0.5%`）；对齐 `Research`/`Validation` 嵌套响应契约（`service.py:2312-2506`）；修复 `api-client.ts:539` `source` vs `service.py:169-172` `data_source` 丢弃；修复 `session_manager.py:73-76` `validate_symbol` 将 `BTC/USDT` 错改为 `BTC_USDT` 的 bug | `python scripts/export_station_openapi.py --check && cd frontend && npm run build && npm test` + `pytest tests/unit/test_web_contracts.py --cov-branch --cov-fail-under=100` |
| **`W3-PR3`** | P0 | `W3-PR2` | `web/{security,app}.py`、`frontend/index.html`、`frontend/public/theme-init.js`（新增）、`frontend/src/{main.tsx,lib/color.ts,styles/globals.css}`、`frontend/src/components/charts/{candle,equity,drawdown}-chart.tsx`、`scripts/wcag_audit.py` | 针对真实 **`Recharts + lightweight-charts + Radix`** 技术栈实现零 `unsafe-inline` 严格 CSP：外置 `theme-init.js`、`lightweight-charts` 设 `attributionLogo: false`、服务端注入每请求 nonce + `get-nonce`、Recharts 自定义 Tooltip 清除内联样式、自托管字体、`candle-chart.tsx:34-86` OKLCH→sRGB 转换修复 Canvas 渲染；修复 `globals.css:198-199` 暗黑模式 `destructive` 对比度并删除 `wcag_audit.py:240-267` 豁免项 | `python scripts/wcag_audit.py` 0 豁免通过 + CSP nonce 单测 + Vitest 图表测试 |
| **`W3-PR4`** | P0 | `W1-PR3`, `W3-PR3` | `web/{rate_limit,security,app,session_manager}.py`、`frontend/src/lib/api-client.ts`、`frontend/src/components/{AuthTokenDialog,PanelErrorBoundary,KillSwitchButton}.tsx`、`frontend/src/app/{topbar,layout}.tsx`、`frontend/src/App.tsx` | `rate_limit.py:42` 豁免 `/api/session/kill-switch` 避免运维紧急操作被限流；`app.py:371-385` 对 `failed/partial` 返回 HTTP `503`/`207` 拒绝用 200 掩盖残余仓位；Kill Switch 升级为 4 态 UI 状态机（`armed → confirm-required → killing → killed/partial/failed` 允许一键重试）；`security.py` 将 Bearer 鉴权统一扩展至敏感 GET + 变更端点，`api-client.ts` 修复 Header 合并、自动注入 Bearer、传递 `AbortSignal` 与分层超时（控制面 15s / 研究 180s）；新增两级 React `ErrorBoundary` 确保任意面板崩溃时顶栏与紧急 Kill Switch 100% 可交互 | Vitest KillSwitch 状态机与 ErrorBoundary 测试 + `pytest tests/unit/test_web_killswitch_auth_parity.py --cov-branch --cov-fail-under=100` |
| **`W3-PR5`** | P1 | `W1-PR5`, `W3-PR4` | `signal/risk_engine.py`、`web/{history,service,app,session_manager}.py`、`monitoring/metrics.py`、`frontend/src/stores/{ui,workbench}-store.ts`、`frontend/src/hooks/use-session-stream.ts`（新增）、`frontend/src/components/{FreshnessBadge,WhatIfPreviewCard,DecisionTrustDrawer,OverrideRateMeter,LiveModeConfirmDialog}.tsx`、`frontend/src/panels/{monitoring,execution,session}.tsx` | 接线 `GET/POST /api/workbench/state` 实现 Bloomberg 默认持久化工作台；新增服务端时间戳延迟徽章（`live/slow/stale/disconnected`）；新增无副作用 `RiskEngine.dry_run_check` + `POST /api/session/what-if` 并强制嵌于 `LiveModeConfirmDialog`（阻断 `ai_live_blocked` 与不达标配置，修正 L82 误导文案）；新增 `POST/GET /api/session/override` 哈希链账本与 `Human Override Rate`（`>8% LIMIT` / `>15% BLOCK`）；新增单进程 aiohttp SSE `/api/session/stream` + `BroadcastChannel` 多标签协同；解除 `service.py:1942` `alerts[:6]` 硬截断，完整展示信号不确定区间与 2–3 因子局部归因 | `pytest tests/unit/test_whatif_and_override_ledger.py --cov-branch --cov-fail-under=100` + `cd frontend && npm test && npm run build` |
| **`W3-PR6`** | P0 | `W2-PR3`, `W3-PR1`, `W3-PR5` | `strategy/validation/{promotion_fsm,paper_readiness}.py`、`strategy/model_registry.py`、`scripts/ml_test_score_gate.py`（新增）、`.github/workflows/ci.yml` | 落地统一 4-Stage `PromotionGateFSM`，修复 `model_registry.py:160`（浸泡未满保持 `STAGE_2_SHADOW` 而非永久 `STATUS_REJECTED`），强制 `STAGE_3_CANARY_LIVE` 人工签名审批 + 名义上限 + Error Budget/Drift/Override 自动回滚；落地 Google ML Test Score 28 项自动检查器并入 CI（断言弱项 `> 3.0`） | 全仓 `ruff check . && mypy quantflow/ && pytest tests/ --cov=quantflow --cov-branch --cov-fail-under=100 && python scripts/ml_test_score_gate.py && cd frontend && npm run lint && npm test && npm run build` |

### D. 遗留资产清理与运维基线清单

#### 1. 20 个 CLI 命令与 5 处 `scripts.*` 解耦清单（`ANT-5-4` 实证）

- **AGENTS.md 一致性**：`quantflow/cli/main.py` 20/20 子命令（6 核心 + 14 扩展）已全部登记，参考典范为 `benchmark`（`cli/main.py:1177`，薄壳委托 `quantflow.cli.services.benchmark`）。
- **必须修复的 5 处 Wheel 断裂 `scripts.*` 导入**：`cli/main.py:1686`（`assert-elliott`）、`cli/main.py:1717`（`freeze-b4`，另读取仓根模板 JSON）、`cli/main.py:1753`（`eval-btc-overlay`，另篡改 `sys.argv`）、`cli/main.py:1813`（`kol-ingest`，另篡改 `sys.argv`）、`multi_symbol_dual_path.py:47`（`scripts.run_btc_beta_overlay_eval`）。全部于 `W0-PR5` 迁入 `quantflow/` 并在原 `scripts/` 保留 ~10 行兼容薄壳。
- **其余 CLI 缺陷**：`run`（`cli/main.py:1068`）`--capital` 为死参数且异常（L1147–1152）返回 exit 0；`research`/`optimize`/`validate`/`ai` 对未知策略/动作均返回 exit 0；`status`（L1893）硬编码过时 `"v0.6 paper-first"` 与 `"21 factors"`；`download`/`download-binance`/`download-bybit` 使用本地 `datetime.fromtimestamp` 而非 UTC。

#### 2. 69 个 `scripts/` 文件分类治理表（`ANT-5-4` 实证）

| 类别 | 数量 | 治理动作 | 代表文件 |
| :--- | :---: | :--- | :--- |
| **A. 生产被导入** | 4 | 逻辑迁入 `quantflow/`，原文件改为 10 行薄壳（`W0-PR5`） | `assert_elliott_cost_package.py`、`freeze_baseline4_adjudication.py`、`run_btc_beta_overlay_eval.py`、`kol_discord_ingest.py` |
| **B. CI / Release 门禁** | 4 | 保留于 `scripts/`，增强前端 dist 核验与取消 WCAG 豁免 | `build_release.py`、`wcag_audit.py`、`oss_c_gate.py`、`demo_public_pack.py` |
| **C1. 用户未提交 KOL** | 4 | **严格禁止触碰（STRICT DO-NOT-TOUCH）** | `kol_export_loop.ps1`、`kol_near_realtime_tick.ps1`、`kol_notify_watch_folder.ps1`、`kol_on_notify_pull.ps1` |
| **C2. 运维 Runbook 工具** | 12 | 保留整理；修 `check_env.py:28` 遗留 `vectorbt` 引用 | `kol_channels.txt`、`path_a_daily.ps1`、`check_env.py`、`resilience_drill.py`、`preflight_baseline0_paper.py`、`paper_day_*.py`、`universe_expand_pipeline.py` 等 |
| **D. 测试绑定研究契约** | 12 | 移至 `scripts/research/` 并同步测试引用 | `run_baseline0..5*.py`、`batch_gate_pipeline.py`、`establish_p0_baseline.py`、`run_dual_path_*.py`、`run_path_b_oos.py` |
| **E. 一次性/已替代脚本** | 33 | 移入 `scripts/archive/` 或随 PR 清理 | `backfill_funding_oi.py`、`benchmark_multi_symbol.py`、`download_mtf.py`、`reframe_sensitivity_1h.py` 等 |

#### 3. 40 处 `# pragma:` 覆盖率豁免审计（`ANT-5-4` 实证）

全仓 `quantflow/` 共 **40 处**（分布于 26 个文件：**30 处 `pragma: no cover`** + **10 处 `pragma: no branch`**）：
- **合理保留（31 处）**：核心可选依赖导入守卫 3 处（`common/jsonable.py:85`、`common/numeric.py:39`、`kol_signals/registry.py:20`）；AST/代数不可达防御 18 处（`cli/services/benchmark.py:393,396,402`、`indicators/causal.py:142,170,173,178,179`、`indicators/zigzag.py:256,348`、`signal/optimizer.py:198,199` 等）；循环不变量 `no branch` 10 处（`strategy/ai_factors.py:45`、`elliott_wave_strategy.py:164,290`、`validation/wfo.py:168`、`web/service.py:1662,1666,1856` 等）。
- **应以单测替换（9 处，`W2-PR4` 清除后 CI 棘轮锁定 `<= 31`）**：`data/market_meta_fetcher.py:157,166`、`kol_signals/chart_ocr.py:62,100`、`templates/ai_factor_strategy.py:106`、`templates/ml_ensemble.py:38`、`templates/non_ma_signal.py:176,200`、`templates/trend_following.py:193`。

#### 4. Prometheus 34 指标 1:1 对齐与 ISA-18.2 告警理性化表（`ANT-5-4` 实证）

当前共定义 **34 个指标**（31 个在 `monitoring/metrics.py`，3 个非法在 L1 `data/dq_monitor.py:182-205`）；`docker/grafana/provisioning/dashboards/alert-rules-ops.yml` **0/10 生效**（目录错误且 7/10 名称或标签失配、3/10 被 `engine.py:1303` 禁用）；`operational-integrity.json` **0/8 面板生效**。

| 现存失效规则 / 指标 | 规范化指标（统一 `quantflow_` 前缀） | 负责模块与路由 |
| :--- | :--- | :--- |
| `reconciliation_drift_bps` / `reconciliation_orphan_orders_total` | `quantflow_reconciliation_drift_bps`（Gauge）、`quantflow_reconciliation_orphan_orders_total`（Counter） | `ReconciliationEngine → MonitoringSink` |
| `reconciliation_last_run_timestamp` / `status` | `quantflow_reconciliation_last_run_timestamp_seconds`、`quantflow_reconciliation_last_run_ok` | `ReconciliationEngine → MonitoringSink` |
| `dq_data_staleness_seconds` / `dq_quality_score` / `dq_monitor_violations_total` | 迁入 `metrics.py` 为 `quantflow_dq_*`，L1 彻底移除 `prometheus_client` | `DataQualityMonitor → MonitoringSink` |
| `rate(orders_timed_out_total[5m]) / rate(orders_submitted_total[5m])` | `sum(rate(quantflow_orders_timed_out_total[5m])) / clamp_min(sum(rate(quantflow_orders_total[5m])), 1e-9)` | 修复前缀与标签基数失配（`metrics.py:23,83`） |
| `order_manager_pending_count` / `gateway_connected` | `quantflow_session_open_orders`（接线 `record_session_health`）、`quantflow_gateway_connected` | `TradingSession` / `OKXGateway` |
| `kill_switch_active` / `alerts_sent_total` | 新增 `quantflow_kill_switch_active`（Gauge 0/1）与 `quantflow_alerts_sent_total` / `suppressed_total` | `KillSwitch` / `AlertManager` |
| **ISA-18.2 理性化** | 降级 `NoSignalsGenerated`（`alert_rules.yml:32`）为 Journal；收紧 `CriticalDrawdown` 延迟至 `<= 5s`；新增 24×7 99.99%（5m/1h 与 30m/6h）多窗烧蚀率 SLO 规则；移除无用 Redis 服务，挂载本地环回精简 `alertmanager` | `docker/prometheus.yml` + `docker/alert_rules.yml` + `docker/alertmanager.yml` |

---

## Why This Path Won

`ANT-3-2` 在第 3 轮获评全场最高 **`0.95`**（D1=0.97 / D2=0.95 / D3=0.95 / D4=0.95），其胜出关键在于「顺势借力信息素起跳 + 关键第 2 跳逆势沿证据深挖冷边 + 第 3 跳闭环高信息素统计门禁」：

| Decision | Pheromone-guided? | Why it mattered |
| :--- | :--- | :--- |
| `start = ml_tech_debt_drift` | weighted（Iter 2 后 `node_tau = 3.735`，位居第 2 高） | 从 ML 技术债切入直接命中 QuantFlow 最深的结构性盲区（6 套特征管线、未拟合静默降级、70% 训练泄漏、ML Test Score 弱项 0.5/7.0），成为向下追根溯源的最佳杠杆点。 |
| `ml_tech_debt_drift → data_pit_contracts` | **yes**（`guided_by: "pheromone"`，Iter 2 后边 `tau = 2.986`，决策权重 `0.2002`） | 顺应前两轮高分走廊，将 ML 偏移的物理根因精准追溯到 L1/L2 多源契约（`FeatureStore` 多周期混读、OI 3 单位冲突、非因果 z-score、Bybit/Binance 翻页与 KOL SSRF）。 |
| `data_pit_contracts → backtest_live_parity` | **NO — 证据驱动冷边突破**（`guided_by: "evidence"`，Iter 2 后边 `tau = 0.640`，显著低于均值 `1.255`） | **决定性胜负手**：`ANT-3-2` 未被低信息素劝退，直接追踪资金费率/OI/Elliott/KOL 数据契约在 L3/L5 接缝处的爆裂，捕获 `FundingRateStrategy [:n]` 旧切片、`LiuYudongWaveStrategy` 0-fill 伪通过、15 处 L3 向上导入与 5 处 `scripts.*` 导入，事后将该边信息素由 `0.640` 推升至 Iter 3 `2.412`、Iter 5 `4.014`。 |
| `backtest_live_parity → anti_overfit_stat_gates` | **evidence（与主干重合）**（`guided_by: "evidence"`，边 `tau = 4.568` 为 Iter 2 全图最高） | 将执行一致性和 4 分量 IS 收口至诚实 `SQLiteTrialLedger`、逐期 DSR/MinTRL/CSCV-PBO、`Model-5` 与 4-Stage 晋级门，形成端到端零断点的量化闭环并达成 0% 行号漂移，最终将此主干边 `tau` 推至全图峰值 `7.5528`。 |

---

## Runner-Up Solutions

全 5 轮共 25 只蚂蚁中，前 10 名及各支柱代表性次优解对照如下（所有分数严格采信 `trails/1..5.jsonl` 与 `swarm-report.json#top_k` 中的 `verified_score`）：

| Rank | Ant | Iter | Path | Verified Score | Diff from Best | 与 `ANT-3-2` 的差异及正交互补价值 |
| :---: | :--- | :---: | :--- | :---: | :---: | :--- |
| **1** | `ANT-3-2` | 3 | `ml_tech_debt_drift → data_pit_contracts → backtest_live_parity → anti_overfit_stat_gates` | **0.95** | — | 冠军：量化/ML/数据/防过拟合全链 0% 漂移 + 5 强类型 Seam + 28 项 ML Test Score |
| **2** | `ANT-2-5` | 2 | `backtest_live_parity → anti_overfit_stat_gates → ml_tech_debt_drift → determinism_replay_oms` | **0.94** | -0.01 | 语义深度并列顶尖（首发现 `paper_replay.py:496` DatetimeIndex 崩溃与 WAL 合约），因 `okx_gateway.py`（-14/-51）及 `execution/engine.py`（-6..-12）次要偏移扣分 |
| **2 (tie)** | `ANT-4-2` | 4 | `determinism_replay_oms → sre_resilience_config → data_pit_contracts → devex_architecture_gates` | **0.94** | -0.01 | **正交支柱冠军（L0/L5/架构）**：20/20 行号全中，贡献完整 38+22+4 零 shim 迁移清单、AST `LAYER_RANK`、EventBus/RLock TOCTOU 与 `branch=true` 门禁 |
| **4** | `ANT-3-1` | 3 | `determinism_replay_oms → sre_resilience_config → pretrade_risk_killswitch → devex_architecture_gates` | **0.93** | -0.02 | **正交支柱（L5 安全/配置）**：50+ 锚点 0% 漂移，首创三步安全配置迁移、`PreTradeHardGuard`、KillSwitch FSM 与累计费双扣修复；因保留临时 `strategy/engine.py` shim 略低于 `0.95` |
| **4 (tie)** | `ANT-5-4` | 5 | `data_pit_contracts → sre_resilience_config → devex_architecture_gates → alarm_observability_ops` | **0.93** | -0.02 | **正交支柱（DevEx/运维/L6）**：22/23 行号全中，贡献 20 CLI / 69 Scripts / 40 Pragma / 34 Prometheus 指标全仓精确盘点、Redis 去税与 CWE-532 全链路脱敏 |
| **6** | `ANT-1-1` | 1 | `anti_overfit_stat_gates → backtest_live_parity → ml_tech_debt_drift → data_pit_contracts` | **0.91** | -0.04 | 首轮锚定同一 4-node 集合（逆序），早期首发现 `gate.py:109`/`wfo.py:472`/`cleaner.py` 等 P0；接缝接口粒度不如 `ANT-3-2` |
| **6 (tie)** | `ANT-4-3` | 4 | `station_ux_calibrated_trust → pretrade_risk_killswitch → alarm_observability_ops → devex_architecture_gates` | **0.91** | -0.04 | **正交支柱（Station UX/CSP/信任）**：20+ 前后端锚点 ~98% 精确，实证真实 `Recharts+lightweight-charts+Radix` 栈、零 `unsafe-inline` CSP、100x 敞口低报与 OpenAPI→TS 契约 |
| **8** | `ANT-2-2` | 2 | `data_pit_contracts → ml_tech_debt_drift → backtest_live_parity → devex_architecture_gates` | **0.89** | -0.06 | 28 项 ML Test Score 先行者；因 2–10 行轻微偏移及提议放宽分支覆盖率至 95% 被扣分 |
| **9** | `ANT-4-1` | 4 | `pretrade_risk_killswitch → sre_resilience_config → determinism_replay_oms → backtest_live_parity` | **0.88** | -0.07 | **正交支柱（L4 `signal/` 10 文件全审计）**：25+ 锚点 ~99% 精确，贡献 `common/numeric.py` 与 `PendingReservationLedger`；缺 `branch=true` 与 `TradingSession` 迁移清单 |
| **9 (tie)** | `ANT-5-3` | 5 | `backtest_live_parity → anti_overfit_stat_gates → determinism_replay_oms → pretrade_risk_killswitch` | **0.88** | -0.07 | 贡献 `PR-Q1..Q8` 量化/撮合执行包（18/22 零漂移，精确定位 `paper_gateway.py:165-214`）；因 `reconciliation/engine.py`（+52/+39）漂移扣分 |
| **12** | `ANT-5-5` | 5 | `ml_tech_debt_drift → station_ux_calibrated_trust → pretrade_risk_killswitch → alarm_observability_ops` | **0.86** | -0.09 | 贡献 Wave 3 `PR-W3-1..6` 人机校准信任与抗崩溃 KillSwitch 执行包（10/11 前端/web 零漂移）；因次要后端行号漂移扣分 |
| **15** | `ANT-5-1` | 5 | `determinism_replay_oms → sre_resilience_config → pretrade_risk_killswitch → devex_architecture_gates` | **0.83** | -0.12 | 独家精准发现 `exchange_health.py:178-232` 缺失 `min_samples` 与完整 `PR-0.1..1.5` 架构包，但因 9/22 处 L5 文件行号漂移被严厉扣分 |

> 注：其余同分或次席高价值补充包括 `ANT-1-5`（0.88，首轮发现 `session_manager.py:345` 与 `alerts[:6]` 截断）与 `ANT-4-4`（0.81，精准发现 `trend_following.py:147-168,442` 实盘 100% 不可达退出、`tpsl.py:163-205` 及 `alerts.py` 未转义 HTML）。

---

## Convergence Story

**Iterations**: `5 of 5 max`
**Trigger**: `max_iterations`（同时在 Iter 3 产出全局最优 `0.95` 后，Iter 4–5 最优分保持 `0.95` 平台期，跨支柱均分稳定在 `0.840–0.856` 高位区间）

### 熵值、信息素与得分演化曲线（精确对应 `swarm-report.json#convergence_curve` 与 `scores/iter-1..5-scores.json`）

| Iteration | Entropy | `tau_max` | `tau_mean` | Iter Best (Ant) | Global Best | Mean Score | Std | Min Score | 阶段特征 |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **1** | `5.2974` | `3.3600` | `1.1393` | `0.91` (`ANT-1-1`) | `0.91` | `0.836` | `0.0602` | `0.74` | 广域探索：覆盖全部 10 节点，初现量化/数据主链优势 |
| **2** | `5.1444` | `4.5680` | `1.2555` | `0.94` (`ANT-2-5`) | `0.94` | `0.844` | `0.0695` | `0.74` | 收敛加速：量化防过拟合与 OMS 接缝结合突破 `0.94` |
| **3** | `5.0384` | `5.5544` | `1.3530` | **`0.95`** (`ANT-3-2`) | **`0.95`** | **`0.856`** | `0.0774` | `0.75` | **全局最优涌现**：`ANT-3-2`（0.95）与 `ANT-3-1`（0.93）分占量化与安全两大主峰 |
| **4** | `4.9370` | `6.2035` | `1.4258` | `0.94` (`ANT-4-2`) | `0.95` | `0.840` | `0.0998` | `0.66` | 支柱深化与幻觉排雷：`ANT-4-2`（0.94）与 `ANT-4-3`（0.91）补齐架构/UX 拼图；盲审捕获 `ANT-4-5`（0.66）ECharts 幻觉拉大方差 |
| **5** | `4.8114` | `7.5528` | `1.4879` | `0.93` (`ANT-5-4`) | `0.95` | `0.852` | `0.0564` | `0.76` | PR 化收敛与运维清仓：`ANT-5-4`（0.93）补齐 20 CLI/69 Scripts/40 Pragma/34 Metrics 精确盘点，方差降至全程最低 `0.0564` |

**10 节点覆盖均衡度（25 只蚂蚁累计 100 次节点访问）**：`pretrade_risk_killswitch` (17)、`determinism_replay_oms` (12)、`devex_architecture_gates` (12)、`sre_resilience_config` (12)、`alarm_observability_ops` (11)、`backtest_live_parity` (10)、`anti_overfit_stat_gates` (7)、`ml_tech_debt_drift` (7)、`data_pit_contracts` (6)、`station_ux_calibrated_trust` (6)。最终活跃边 45/45 条，香农熵单调下降 `5.2974 → 4.8114`。

**收敛解读**：群智能并非陷入局部次优停滞，而是在多支柱全维度审计问题上呈现出健康的「多峰并行收敛」——Iter 3 的 `ANT-3-2`（0.95）在量化/ML/数据主廊上逼近天花板，而 Iter 4–5 的高分蚂蚁持续在正交支柱（`ANT-4-2` 零 shim 架构、`ANT-4-3` Station 真实栈 CSP、`ANT-5-4` DevEx/Docker/L6 全仓盘点）上消除盲区、压缩方差，使最终跨支柱总蓝图在全部 10 个节点上均具备直接可执行的 PR 级精度。

---

## Caveats

1. **已拦截并隔离的幻觉产物（`ANT-4-5`）**：尽管结构化轨迹中 `hallucinations = 0`（无 schema 级硬剔除），但第 4 轮盲审在 `scores/iter-4-scores.json` 中捕获 `ANT-4-5`（`verified_score: 0.66`，`Grounding: 0.42`）编造了「6 个 ECharts 实例」与 `FRONTEND_INLINE_STYLE_COUNT=0`。经 `ANT-4-3`、`ANT-5-5` 与 `frontend/package.json` 实证，Station 实际使用 `Recharts` + `lightweight-charts` + `@radix-ui/react-dialog`；本总蓝图已彻底隔离 `ANT-4-5` 的前端结论。
2. **跨轮次次要行号漂移与单项漏检已校准**：盲审日志显示部分高分/中高分蚂蚁在次要跨层文件上存在行号偏移或单项误判（例如 `ANT-5-1` 在 9/22 处 L5 引用漂移、`ANT-5-2` 误标 `paper_gateway.py` 为 `[VERIFIED-OK]` 且在 `dq_monitor.py` 漂移 -46..-49 行、`ANT-5-3` 在 `reconciliation/engine.py:345/421` 漂移 +52/+39 行、`ANT-5-4` 在 `alerts.py:340` 漂移 +3 行、`ANT-5-5` 在 `ml_ensemble.py` 漂移 +22 行且错计 14 个特征而非 13 个）。**本总蓝图已对照源码逐一核验修正**（如 `okx_gateway.py:217-218,308-323,398-411,520-528`、`execution/engine.py:122-140,469-498`、`exchange_health.py:178-186,188-232`、`kill_switch.py:57-61,114-127,153-157`、`reconciliation/engine.py:293-336,345-415 [L392]`、`common/config.py:424-477`、`alerts.py:337`、`dq_monitor.py:182-205,210`、`ml_ensemble.py:310,315-357`、`web/app.py:371-385`），严禁将已知漂移行号带入实施。
3. **单一最佳路径的 4-Node 视野边界**：受 `max_path_length = 4` 约束，`ANT-3-2` 仅覆盖 10 节点中的 4 个；其余 6 个节点依赖跨支柱精英蚂蚁拼合。尽管本文已对 4 项跨蚁冲突完成显式仲裁，各 PR 合并前仍须以所在 Wave 的退出门禁（`ruff` / `mypy --strict` / `pytest --cov-branch --cov-fail-under=100` / `npm test`）为准。
4. **纯静态只读审计边界**：本次 5 轮 Swarm 严守只读约束，未运行全量测试套件、OKX 沙箱/实盘联调、高并发压测或无头浏览器 CSP 实测。`W1-PR3` 的 OKX V5 断线重连对账、`W2-PR1` 的 `Implementation Shortfall` 真实滑点参数、`W3-PR3` 的零 `unsafe-inline` 严格 CSP 在 Chrome/Edge 控制台 0 违规，以及 `STAGE_2_SHADOW` 4–8 周浸泡表现，均需在对应 Wave 落地时通过实测确认。
5. **高残余熵（`4.8114` vs `entropy_floor = 0.5`）的真实含义**：在 10 节点完全图（45 条无向边）上进行全维度审计，信息素分布在 4 条正交高分支柱上而非塌缩至单一 4-node 路径，故未触发 `entropy_floor`；这反映了多目标架构审计的固有结构，并非算法失效。

---

## Reproducibility

- **Pinned Swarm Config**: `.evolve/runs/20261225-ew-swarm-its-full-audit/run-001/work/team/swarm-config.json`（`n_ants=5`, `max_iterations=5`, `max_path_length=4`, `alpha=1.0`, `beta=2.0`, `rho=0.2`, `q=1.0`, `tau_init=1.0`, `scoring.mode=llm`）
- **Goal Baseline & Learnings**: `work/team/wisdom/goal-baseline.md`、`work/team/wisdom/learnings.md`、`work/team/wisdom/issues.md`
- **Canonical Best**: `work/team/best.json`（`ANT-3-2`, `score=0.95`, `self_score=0.89`, `iteration=3`）与完整证据包 `outputs/ant-3-2.json`
- **Swarm Report & Session Ledger**: `outputs/swarm-report.json`、`work/team/team-session.json`
- **Full Trails & Blind Scores**: `work/team/trails/1.jsonl` .. `5.jsonl`、`work/team/scores/iter-1-scores.json` .. `iter-5-scores.json`
- **Pheromone Trajectory**: `work/team/pheromone/init.json`、`history/1.json` .. `5.json`、`current.json`（`entropy=4.8114`, `tau_max=7.5528`, `tau_mean=1.4879`, `n_edges_active=45`）
- **Cross-Pillar Elite Sources Synthesized**: `outputs/ant-3-2.json` (0.95)、`outputs/ant-2-5.json` (0.94)、`outputs/ant-4-2.json` (0.94)、`outputs/ant-3-1.json` (0.93)、`outputs/ant-5-4.json` (0.93)、`outputs/ant-4-3.json` (0.91)、`outputs/ant-4-1.json` (0.88)、`outputs/ant-5-3.json` (0.88)、`outputs/ant-5-5.json` (0.86)、`outputs/ant-5-1.json` (0.83)、`outputs/ant-4-4.json` (0.81)
- **Zero-Mutation Guarantee**: 全程严格只读，未改动任何仓库源码、测试、配置、文档、8 处用户未提交文件及 Swarm 内部状态文件（`best.json`、`trails/`、`pheromone/`、`scores/`、`swarm-report.json`、`ant-*.json`、`team-session.json`）。
