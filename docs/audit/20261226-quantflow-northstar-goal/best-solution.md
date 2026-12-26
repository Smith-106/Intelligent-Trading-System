---
kind: swarm-best-solution
schema: swarm-best-solution/1.0
role: primary
session_id: 20261226-ew-swarm-its-northstar-goal
run_id: run-001
best_ant_id: ANT-5-2
best_verified_score: 0.98
iterations_completed: 5
target_repo: C:/Users/niko/Desktop/dev/Intelligent-Trading-System
verified_git_head: bf6df47
proportionality_tier: Quasi-Institutional / Small-Quant-Team Edition
---
# Swarm Result — QuantFlow 准机构级北极星可执行目标契约与三宿主交付包

## 1. 最优方案总览（Best Solution）

- **最优路径（Path）**：`quant_rigor_and_tca_gates` → `ml_debt_drift_and_ai_governance` → `wave_dag_and_evolve_session_contract` → `executable_goal_prompts_and_stop_guards`
- **盲评核验分（Verified Score）**：**0.98**（自评分 `0.97`，校准差 `|0.97 - 0.98| = 0.01`，全场唯一谦逊校准且分数最高的金标方案）
- **收敛轮次（Iteration）**：第 5 轮 / 共 5 轮（累计 25 只探索蚂蚁、5 轮独立盲评）
- **胜出智能体（Ant）**：`ANT-5-2`（辅以 `ANT-5-3` `0.95`、`ANT-5-4` `0.92` 的强类型与合规演练细节，并落地 `SCORE-5` 指定的 3 项零缺陷微升级）
- **实测基线（Verified Repo Truth）**：目标仓库 `C:/Users/niko/Desktop/dev/Intelligent-Trading-System` 位于 `HEAD bf6df47`（后端 QuantFlow `v0.12.0`、`pyproject.toml:7`、`CHANGELOG.md:9`；前端 Station `v0.5.0`、`frontend/package.json:4`；前端真实技术栈为 `Recharts ^2.15.0` + `lightweight-charts ^4.2.0` + `@radix-ui/react-dialog ^1.1.0`，零 ECharts；当前棘轮基准 `pragma = 27`、`type_ignore = 3`、`noqa = 4`、`global_no_assert = 84`）
- **比例原则档位（Proportionality Tier）**：**Quasi-Institutional / Small-Quant-Team Edition（准机构 / 小型量化团队版）**

### 1.1 核心摘要（Summary）

QuantFlow 在 `v0.12.0` 已完整落地 2026-12-25 精简审计蓝图的全部 20 项重构 PR（`W0-PR1..W3-PR6`）及 `branch = true` 双 100% 覆盖率门禁，但 5 轮实仓代码法证审计揭示出 48 项高危**生产接线漏洞、反 Goodhart 假绿陷阱与准机构级能力缺口**（例如：设置运行期活跃密钥 `QUANTFLOW_ARTIFACT_HMAC_KEY` 会直接触发 `config.py:473` `extra_forbidden` 导致 `load_config()` 崩溃并在 `redaction.py:25` 明文泄漏；`compute_implementation_shortfall([])` 对 0 成交返回 `EXCELLENT` 假绿；`validation_gate` 将 Lo (2002) DSR 降级为高斯分布且 Model-5 回测遗漏滑点与资金费率；`evaluate_drift()` 在 `on_bar()` 中零调用；`ml_test_score_gate.py:427` 凭子串 `'def test_'` 给出虚假 `7.0/7.0`；Station 前端与后端 Signal-Trust 字段静默错位；WAL、哈希审计链、时钟漂移、半开探测、回滚退役均缺乏生产调用者）。

本方案以 `ANT-5-2`（`0.98`）为金标主干，交付完整**双层可执行目标契约系统**：**Layer A** 严格对齐 `智能交易系統長期目標設計.docx` 的四层闭环治理架构、PR/FAQ（含 BTC HODL 诚实双轨结论）、9 项硬性 Non-Goals、ADR-0001（5 份冻结研究文档 64 位 SHA-256 加密锁）、ISO/IEC 25010:2023（9 项）+ ISO/IEC 25059:2023（4 项）全量映射、五支柱 GQM/SLO/Anti-Goodhart 矩阵、4 阶段 `PromotionGateFSM`（28–56 日影子浸泡 + 双人加密审批 + 名义上限金丝雀 + 蓝绿滞回回滚）、ESMA 累计重校准守卫、RTS 6 算法台账与季度/年度软件 DR 演练日历，以及 6 个 AST 与 L0/L3 依赖方向实测零违规的 Python 架构接缝（`SEAM-QI-01..06`）；**Layer B** 给出零文件重叠的可并行 4 波次 DAG（`QI-W0 -> (QI-W1 || QI-W2) -> QI-W3`）、4 份兼容 Windows `mise`/`evolve.cmd` 的**单行紧凑 JSON** `evolve session create --goal-mode --auto` 引导脚本、黄金标准 Guard A、升级版 48 探针参数化 Guard B（强化 `W2-05` 显式校验 `DualHumanApproval` + `BlueGreenHandoverPlan` + `HysteresisRollbackPolicy`），以及 12 份可直接复制粘贴的自包含三宿主（Antigravity / Claude Code / Codex，严格零自审跨供应商 Dual-Verdict）分波次执行契约。

### 1.2 实证锚点链（Evidence Chain — 79 项 `HEAD bf6df47` 实测非空锚点）

> 下述全部 79 项文件行号锚点均在 `HEAD bf6df47` 实测核验存在、未越界、非空行，直接对应后续 Guard A 与 48 探针 Guard B 的机械验收逻辑。


#### Layer 1A 量化严谨性与 TCA（22 项）

- `quantflow/strategy/research/tca_is.py:87` — [AUDIT-VERIFIED] compute_implementation_shortfall([]) enters empty-samples branch returning fake pass
- `quantflow/strategy/research/tca_is.py:101` — [AUDIT-VERIFIED] 0-fill IS assigns diagnostic_band=ISDiagnosticBand.EXCELLENT (Goodhart trap)
- `quantflow/strategy/research/tca_is.py:102` — [AUDIT-VERIFIED] 0-fill IS sets blocks_live_promotion=False instead of fail-closed INSUFFICIENT_SAMPLE
- `quantflow/common/tca_models.py:21` — [QUASI-INST-DELTA] ISDiagnosticBand defines only EXCELLENT/TUNE_EXECUTION/STOP_SIGNAL_RESEARCH (missing INSUFFICIENT_SAMPLE)
- `quantflow/strategy/validation/gate.py:61` — [AUDIT-VERIFIED] validation_gate defaults trial_ledger=None (allows file-drawer bypass)
- `quantflow/strategy/validation/gate.py:67` — [AUDIT-VERIFIED] validation_gate defaults wfo_purge_bars=0
- `quantflow/strategy/validation/gate.py:68` — [AUDIT-VERIFIED] validation_gate defaults wfo_embargo_bars=0
- `quantflow/strategy/validation/gate.py:69` — [AUDIT-VERIFIED] validation_gate defaults require_min_trl=False
- `quantflow/strategy/validation/gate.py:158` — [AUDIT-VERIFIED] dsr_kwargs omits skew/kurtosis/excess_kurtosis/returns, downgrading Lo (2002) DSR to Gaussian
- `quantflow/strategy/validation/gate.py:167` — [AUDIT-VERIFIED] deflated_sharpe_ratio(**dsr_kwargs) runs with default annualize_factor=252 and Gaussian moments
- `quantflow/strategy/validation/gate.py:174` — [AUDIT-VERIFIED] minimum_track_record_length call omits skew/excess_kurtosis
- `quantflow/strategy/validation/gate.py:278` — [AUDIT-VERIFIED] Model-5 BacktestEngine().run_backtest omits slippage/funding/IS drag
- `quantflow/strategy/validation/dsr.py:167` — [CONFLICT-RESOLVED] 'passed': dsr > 0.95 mismatches promotion_fsm.py:135 (>= 0.95)
- `quantflow/strategy/validation/cost_fidelity.py:376` — [AUDIT-VERIFIED] require_implementation_shortfall() has 0 production callers
- `quantflow/strategy/validation/cost_fidelity.py:437` — [AUDIT-VERIFIED] assert_promotion_cost_ready() omits require_implementation_shortfall()
- `quantflow/strategy/validation/pbo.py:151` — [QUASI-INST-DELTA] compute_cscv_pbo hardcodes passed: pbo < 0.5 instead of Quasi-Institutional <= 0.25
- `quantflow/strategy/validation/barriers.py:101` — [AUDIT-VERIFIED] minimum_track_record_length exists but is opt-in only in validation_gate
- `quantflow/strategy/validation/trial_ledger_sqlite.py:77` — [AUDIT-VERIFIED] SQLiteTrialLedger implements hash-chained SQLite WAL trial accounting
- `quantflow/strategy/validation/trial_ledger_sqlite.py:274` — [AUDIT-VERIFIED] SQLiteTrialLedger.verify_chain() enforces GENESIS-to-tip SHA-256 chain integrity
- `quantflow/common/feature_protocol.py:163` — [AUDIT-VERIFIED] OpenInterestRecord.to_store_row() mixes oi_usd/oi_base_ccy/oi_contracts into legacy open_interest column
- `quantflow/indicators/meta_features.py:88` — [AUDIT-VERIFIED] OpenInterestFeatures.compute() computes pct_change on mixed-unit open_interest column
- `quantflow/data/cleaner.py:76` — [AUDIT-VERIFIED] clean_ohlcv allows non-causal future-leaking fill_method='interpolate'

#### Layer 1B ML 技术债、漂移治理与模型签名（21 项）

- `quantflow/strategy/templates/ml_ensemble.py:47` — [AUDIT-VERIFIED] _time_series_splits defaults purge_bars=0 (called at L314 without purge)
- `quantflow/strategy/templates/ml_ensemble.py:138` — [AUDIT-VERIFIED] MLEnsembleStrategy.evaluate_drift defined with 0 production callers
- `quantflow/strategy/templates/ml_ensemble.py:165` — [AUDIT-VERIFIED] MLEnsembleStrategy.on_bar never calls evaluate_drift()
- `quantflow/strategy/templates/ml_ensemble.py:314` — [AUDIT-VERIFIED] train_model invokes _time_series_splits(len(valid)) with purge_bars=0
- `quantflow/strategy/templates/ai_factor_strategy.py:152` — [AUDIT-VERIFIED] AIFactorStrategy.evaluate_drift defined with 0 production callers
- `quantflow/strategy/templates/ai_factor_strategy.py:186` — [AUDIT-VERIFIED] AIFactorStrategy.on_bar never calls evaluate_drift()
- `quantflow/strategy/ai_training.py:75` — [AUDIT-VERIFIED] _features_hash hashes only shape and column names (not feature DAG/values)
- `quantflow/strategy/ai_training.py:125` — [AUDIT-VERIFIED] AITrainingPipeline defaults trial_ledger=None
- `quantflow/strategy/ai_training.py:269` — [AUDIT-VERIFIED] AITrainingPipeline coerces tail NaN labels to 0 instead of dropping forecast_horizon tail
- `quantflow/strategy/ai_training.py:348` — [AUDIT-VERIFIED] dag_hash = pipeline_dag_hash or f_hash falls back to shape-only hash
- `quantflow/cli/main.py:1451` — [AUDIT-VERIFIED] CLI ai train falls back to IndicatorEngine() instead of DefaultCanonicalFeaturePipeline
- `quantflow/cli/main.py:1465` — [AUDIT-VERIFIED] CLI ai train invokes AITrainingPipeline without artifact_dir/pipeline_dag_hash, discarding weights
- `quantflow/cli/main.py:1559` — [AUDIT-VERIFIED] CLI ai register omits artifact_manifest when calling reg.register()
- `quantflow/strategy/model_artifact.py:51` — [AUDIT-VERIFIED] ALLOWED_MODEL_CLASSES includes CalibratedClassifierCV and Pipeline
- `quantflow/strategy/model_artifact.py:161` — [AUDIT-VERIFIED] compute_local_attributions falls back to raw unscaled feature values for Pipeline/CalibratedClassifierCV
- `quantflow/strategy/model_artifact.py:182` — [AUDIT-VERIFIED] _resolve_hmac_key reads QUANTFLOW_ARTIFACT_HMAC_KEY (active runtime secret)
- `quantflow/strategy/model_artifact.py:269` — [AUDIT-VERIFIED] ModelArtifactLoader.__init__ defaults require_hmac=False
- `quantflow/strategy/drift_monitor.py:146` — [QUASI-INST-DELTA] DefaultDriftMonitor covers single-window PSI/KS/Wasserstein/Label/Concept drift but lacks ESMA cumulative recalibration guard
- `quantflow/strategy/drift_monitor.py:191` — [AUDIT-VERIFIED] DefaultDriftMonitor.evaluate enforces never-auto-retrain invariant
- `scripts/ml_test_score_gate.py:427` — [AUDIT-VERIFIED] _check_evidence uses raw substring grep (token not in text at L436, including 'def test_'), yielding false 7.0/7.0 Goodhart pass
- `scripts/ml_test_score_gate.py:444` — [QUASI-INST-DELTA] evaluate_ml_test_score defaults min_score=3.0 (Quasi-Institutional gate requires behavioral > 3.5 / 7.0)

#### Layer 0 安全合规、配置硬门与架构防线（11 项）

- `quantflow/common/config.py:17` — [AUDIT-VERIFIED] _StrictModel lacks validate_assignment=True, enabling post-load live mode bypass
- `quantflow/common/config.py:139` — [QUASI-INST-DELTA] PaperReadinessConfig defaults min_paper_days=7.0 vs Quasi-Institutional 28-56d shadow soak
- `quantflow/common/config.py:395` — [AUDIT-VERIFIED] _validate_live_safety omits risk.hard_limits.enabled, exchange_health.enabled, and state.audit_log_path
- `quantflow/common/config.py:473` — [CONFLICT-RESOLVED] _OPERATIONAL_ENV_VARS omits QUANTFLOW_ARTIFACT_HMAC_KEY, crashing live load_config() with extra_forbidden
- `quantflow/common/config.py:540` — [AUDIT-VERIFIED] _load_env_overrides filters QUANTFLOW_* prefix only (obsolete RECONCILIATION_SECRET_KEY cannot enter AppConfig)
- `quantflow/common/redaction.py:25` — [AUDIT-VERIFIED] SECRET_ENV_NAMES omits QUANTFLOW_ARTIFACT_HMAC_KEY (leaks HMAC key verbatim in logs/errors)
- `quantflow/common/audit.py:204` — [AUDIT-VERIFIED] HashChainedAuditSink reads QUANTFLOW_AUDIT_HMAC_KEY (superseding obsolete RECONCILIATION_SECRET_KEY)
- `quantflow/common/audit.py:218` — [AUDIT-VERIFIED] _resume_from_disk() resumes chaining without fail-closed verify_chain()
- `quantflow/common/jsonable.py:85` — [AUDIT-VERIFIED] Sole legitimate importlib.import_module(name) in quantflow/ (must be allowlisted in AST gate)
- `quantflow/common/clock.py:41` — [AUDIT-VERIFIED] Clock Protocol exposes monotonic_s() (NOT monotonic_ns); IdProvider L129, DeterministicIdProvider L145
- `quantflow/execution/pretrade_guard.py:148` — [AUDIT-VERIFIED] reduce_only early return bypasses price sanity and price collar checks

#### 准机构组合治理、晋级状态机与确定性 OMS/回放（9 项）

- `quantflow/execution/wal.py:78` — [AUDIT-VERIFIED] SqliteOrderWal (list_inflight at L389) has 0 production instantiation calls in TradingSession
- `quantflow/execution/exchange_health.py:170` — [AUDIT-VERIFIED] probe_half_open() has 0 production callers
- `quantflow/reconciliation/engine.py:124` — [AUDIT-VERIFIED] ReconciliationEngine uses QUANTFLOW_AUDIT_HMAC_KEY; reconcile_wal_inflight at L591 has 0 prod callers
- `quantflow/signal/risk_engine.py:55` — [QUASI-INST-DELTA] _infer_sleeve relies on substring matching instead of typed SleeveRegistry + PendingReservationLedger
- `quantflow/trading/session.py:592` — [AUDIT-VERIFIED] check_clock_drift() has 0 production callers; L985 global _risk_pauses.is_paused blocks sibling sleeves; L1037-1043 emits confidence_interval/top_attributions
- `quantflow/trading/replay.py:146` — [AUDIT-VERIFIED] build_session (L177-178) & build_multi_symbol_session (L198,L230-231) omit ReplayClock/DeterministicIdProvider/deterministic_replay=True
- `quantflow/strategy/model_registry.py:72` — [QUASI-INST-DELTA] require_human_approval defaults False; register() L163 skips STAGE_1_CONFORMANCE; retire_on_rollback() L284 has 0 prod callers
- `quantflow/strategy/validation/promotion_fsm.py:75` — [QUASI-INST-DELTA] HumanLiveApproval validates signature via .strip() only; L127 pbo_ceiling=0.25; L135 dsr<0.95; L168 min_score_floor=3.0
- `quantflow/cli/main.py:1089` — [AUDIT-VERIFIED] Post-load cfg.execution.mode = mode mutation bypasses _validate_live_safety()

#### Layer 1C Station 交互、人机信任与可观测运维（16 项）

- `quantflow/web/session_manager.py:205` — [AUDIT-VERIFIED] Post-load config.execution.mode = request.mode bypasses _validate_live_safety(); L835 _describe_event lacks Signal-Trust field bridge
- `quantflow/web/app.py:373` — [AUDIT-VERIFIED] _session_start skips server-side what_if_session pre-check; L444 _session_override omits authenticated operator_id
- `quantflow/web/history.py:193` — [AUDIT-VERIFIED] human_override_summary uses count window [-100:] instead of rolling 30d; L217 append_human_override lacks fsync & fail-closed chain reject
- `quantflow/web/service.py:1530` — [AUDIT-VERIFIED] override_rate_provider wired ONLY in what-if preview, not live TradingSession
- `frontend/src/panels/execution.tsx:330` — [AUDIT-VERIFIED] Station UI reads confidence_lower/confidence_upper/factor_attributions (L334) mismatched with session.py:1037-1043
- `frontend/src/hooks/use-session-stream.ts:103` — [AUDIT-VERIFIED] Single-shot SSE fetch (void connect() at L161) with zero auto-reconnect loop
- `frontend/package.json:4` — [AUDIT-VERIFIED] Station v0.5.0 verified real stack: Radix L16, lightweight-charts L32, Recharts L37 (ZERO ECharts)
- `pyproject.toml:7` — [AUDIT-VERIFIED] QuantFlow v0.12.0; branch=true L167, fail_under=100 L171
- `CHANGELOG.md:9` — [AUDIT-VERIFIED] v0.12.0 landed all 20 lean-audit PRs; L30 stale station-types.ts ref superseded by frontend/src/lib/generated/api-types.ts
- `docs/research/README.md:3` — [CONFLICT-RESOLVED] Legacy north star ('cost-aware paper-first research OS') & L33-36 frozen B0/B3/B4/B5 contracts reconciled via ADR-0001
- `docs/research/product-verdict-vs-btc-hodl.md:30` — [AUDIT-VERIFIED] B0 +5.1% vs BTC HODL +121% honest failure; L81 no B0 cherry-picking; L102-103 Beta+Overlay +6.5 pp vs BTC (maker 2bp+2bp)
- `docker/alertmanager.yml:29` — [AUDIT-VERIFIED] local-journal and local-critical (L31) are empty stub receivers
- `docker/alert_rules.yml:55` — [AUDIT-VERIFIED] 99.99% 14.4x/6x burn rules (L58,L74,L90) omit SessionAvailabilitySlowBurn
- `docs/operations-guide.md:64` — [CONFLICT-RESOLVED] Obsolete RECONCILIATION_SECRET_KEY (also L75,L119,L299,L317) & retired Redis prereq (L298) + 14/14 dead alert runbook anchors to scrub in QI-W3
- `.github/workflows/ci.yml:81` — [SCHEMA-VERIFIED] CI executes ml_test_score_gate.py, L84 mypy quantflow tests, L97 pragma ratchet
- `tests/unit/test_architecture_layers.py:57` — [AUDIT-VERIFIED] _iter_runtime_imports inspects static Import/ImportFrom only, missing importlib.import_module/__import__

---

## 2. 优胜归因、亚军对比与蜂群收敛审计

### 2.1 为何该路径胜出（Why This Path Won）

`ANT-5-2` 从 `quant_rigor_and_tca_gates` 出发，沿最高信息素边（`0.2025`）直入 `ml_debt_drift_and_ai_governance`，随后以证据驱动收口至 `wave_dag_and_evolve_session_contract` 与 `executable_goal_prompts_and_stop_guards`，把“行为级真值探针”与“Windows 原生可执行契约”合二为一：

| 决策跳步（Decision） | 引导方式（Pheromone-guided?） | 为何成为胜负手（Why it mattered） |
| :--- | :--- | :--- |
| 起点 = `quant_rigor_and_tca_gates` | 加权采样（weighted） | 直击全仓最隐蔽的“统计假绿”根源（0-fill IS `EXCELLENT`、高斯 DSR 降级、Model-5 零滑点/资金费率、混合单位 OI、非因果 `interpolate`），奠定 Guard B 20 项运行期真实导入探测深度。 |
| `quant_rigor_and_tca_gates` → `ml_debt_drift_and_ai_governance` | **是**（信息素权重 `0.2025`，无偏离） | 将研究端统计门与训练/服务端 ML 技术债（`purge_bars=0`、尾段 NaN 强制置 0、`on_bar` 零漂移调用、`require_hmac=False`、`Pipeline`/`CalibratedClassifierCV` 原始归因、子串 `'def test_'` 假 `7.0/7.0`）贯通为完整证据链。 |
| `ml_debt_drift_and_ai_governance` → `wave_dag_and_evolve_session_contract` | 证据驱动（evidence，无偏离） | 在完整吸收前 4 轮所有跨支柱法证锁（含 `QUANTFLOW_ARTIFACT_HMAC_KEY` 双修、8 项用户路径与 5 份冻结文档锁、`PendingReservationLedger`、`SignalTrustDTO`）后，拆解出严格零文件重叠的 `QI-W0 -> (QI-W1 \|\| QI-W2) -> QI-W3` 并行 DAG，且全部 4 份 Evolve Session 采用 **单行紧凑 JSON**，彻底避开 Windows `mise`/`evolve.cmd` 批处理垫片的换行崩溃。 |
| `wave_dag_and_evolve_session_contract` → `executable_goal_prompts_and_stop_guards` | 证据驱动（evidence，无偏离） | 将 48 个行为+AST 探针、目录清单哈希 Guard A（兼容 `evolve` 自动 `CodeGraph.refresh()`）、0 错误 PowerShell AST 栅栏与 12/12 宿主感知跨供应商 Dual-Verdict（Codex 严禁 `--to codex` 自审）一次性编译为可直接复制粘贴的终极交付包。 |

### 2.2 亚军与 Top-5 轨迹横向对比（Runner-Up Solutions）

#### 全局 Top-5 历史最优轨迹（来自 `outputs/swarm-report.json#top_k`）

| 全局排名 | Ant ID | 探索路径（Path） | 盲评核验分 | 自评分 | 与最优差值及失分根因（Diff from Best） |
| :---: | :--- | :--- | :---: | :---: | :--- |
| **1** | **`ANT-5-2`** | `quant_rigor` → `ml_debt` → `wave_dag` → `executable_prompts` | **0.98** | 0.97 | **基准冠军**：48 探针行为+AST 深度最高、单行 JSON 100% 通过 `mise`/`evolve.cmd`、Guard A 清单哈希不自破、0 Codex 自审；仅 `W2-05` 需微升级显式断言蓝绿符号（本报告已合入）。 |
| **2** | `ANT-3-5` | `wave_dag` → `executable_prompts` → `portfolio_canary` → `ml_debt` | **0.96** | 0.94 | `-0.02`；第 3 轮首次实现 20/20 Layer A 与真实 `generated/api-types.ts`，但早于第 4 轮法证发现，缺失 `config.py:473` `_OPERATIONAL_ENV_VARS` 崩溃锁，Guard B 仅为 AST 调用检查（弱于行为探针），且 Antigravity 提示词中 Dual-Verdict 为散文摘要。 |
| **3** | `ANT-4-5` | `executable_prompts` → `wave_dag` → `quant_rigor` → `portfolio_canary` | **0.96** | 0.96 | `-0.02`；第 4 轮唯一正确区分 `QUANTFLOW_ARTIFACT_HMAC_KEY` 与废弃文档名 `RECONCILIATION_SECRET_KEY`，但 Codex 提示词仍用 `--to codex` 自审、顶层 Guard B 缺少 `-Wave` 参数（仅 28 探针）、缺失 `_OPERATIONAL_ENV_VARS` 崩溃锁、`CHANGELOG.md:29` 偏移 1 行。 |
| **4** | `ANT-5-3` | `north_star` → `devex_arch` → `wave_dag` → `executable_prompts` | **0.95** | 0.98 | `-0.03`；第 5 轮银牌，Layer A（33.2 KB）与 31 个 L0 类型极其丰富且单行 JSON 合法，但 Guard A L90 对 55 MB `.codegraph/codegraph.db` 做原始字节哈希，导致执行自身 `evolve session create`（自动触发 `CodeGraph.refresh()`）后 Guard A 立即自破（`rc=1`），且 `QI-W0`/`QI-W2` 在 `tca_ml_governance.py` 存在轻微边界重叠。 |
| **5** | `ANT-3-2` | `executable_prompts` → `wave_dag` → `quant_rigor` → `ml_debt` | **0.94** | 0.92 | `-0.04`；第 3 轮首创 19 探针行为+AST Guard B 与空断言测试检测，但 Layer A 遗漏 `14.4x/6x` 烧蚀率、匿名团队级 SPACE 红线与 WCAG 2.2 AA / Default-to-Persist 条款。 |

#### 第 5 轮终局全量 5 只蚂蚁法证盲评对照（来自 `scores/iter-5-scores.json`）

| 第 5 轮排名 | Ant ID | Verified | Self | Delta | 关键胜出点 / 淘汰性法证缺陷 |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **#1 金标** | **`ANT-5-2`** | **0.98** | 0.97 | 0.01 | 唯一谦逊校准；单行 JSON + 48 行为探针 + 清单哈希 Guard A + 0 Codex 自审 + 77/77 PowerShell AST 零错 + 0 重叠并行 DAG。 |
| **#2 银标** | `ANT-5-3` | **0.95** | 0.98 | 0.03 | 单行 JSON 与 31 类 L0 接缝极佳（本报告吸收其 `SoftBlockLimitOverride` / `BehavioralRubricEvaluator` 强类型扩展参考）；因 `.codegraph/` 原始字节哈希在 `evolve session create` 后自破而失分。 |
| **#3 铜标** | `ANT-5-4` | **0.92** | 0.98 | 0.06 | Layer A 最详尽（44.9 KB，本报告吸收其合规/DR 细化演练节奏）；因 4 份 Session 含多行缩进 JSON 在 Windows `mise`/`evolve.cmd` 实测崩溃、Guard B `W1-P01` 与 `SEAM-QI-02` 模块路径自相矛盾及 1 处空行锚点 `portfolio.py:36` 失分。 |
| **#4** | `ANT-5-1` | **0.87** | 0.98 | 0.11 | 锚点密度最高（94 项），但 4 份 Session 既含多行 JSON 崩溃又偏离规范 `BoundaryContract`/`SessionGoal` TypeScript Schema，且 Layer A 遗漏 PTP/物理 WORM/TLPT 等 Non-Goals。 |
| **#5** | `ANT-5-5` | **0.78** | 0.97 | 0.19 | 虚构 3 个不存在的 Evolve CLI 参数（`--title`/`--id`/`--skill`）且 Guard B `W2-05`/`W2-07` 导入不存在的 `DataCleaner`/`_walk_forward_splits` 导致 `QI-W2` 永久不可通过。 |

### 2.3 蜂群 5 轮收敛故事（Swarm Convergence Story）

- **总规模**：5 轮迭代 × 5 蚂蚁 = **25 份完整候选方案**，经 5 轮独立盲评（`SCORE-1..SCORE-5`）与 Windows `pwsh 7.6.6` 实仓运行验证；
- **收敛触发**：完成全部 5 轮预算（`iterations_completed = 5`）；最优核验分从 `0.92`（Iter 1）→ `0.96`（Iter 3）→ **`0.98`（Iter 5）** 持续突破，未陷入早熟停滞；
- **幻觉控制**：**0 / 25** 蚂蚁触发 `|self_score - verified_score| > 0.4` 幻觉告警（全 5 轮最大偏差仅 `0.25`，出现在 Iter 1 `ANT-1-3`；Iter 5 冠军偏差仅 `0.01`）；
- **信息素统计**：终态 `final_pheromone_stats` 为 `entropy = 4.7634`、`tau_max = 10.0`（触及上界）、`tau_mean = 1.4828`、`tau_min = 0.3277`、`n_edges_active = 45`。

| 轮次 | 当轮最优（Verified） | 累计最优 | 盲评均值 ± 标准差 | 核验分区间 | 信息素熵（Entropy） | `tau_max` / `tau_mean` | 幻觉率 (`>0.4`) | 该轮最关键法证拦截与知识跃迁 |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| Iter 1 | `ANT-1-5` (0.92) | **0.92** | 0.792 ± 0.0991 | `0.63..0.92` | 5.2396 | 4.0700 / 1.1253 | 0/5 | 首轮暴露 `cli/main.py:1089`、`web/session_manager.py:205` 模式绕过及未接线 WAL/Audit；拦截 `wal.py`/`clock.py` 方法幻觉与 4 个虚构 `evolve run decide` 参数 |
| Iter 2 | `ANT-2-2` (0.90) | **0.92** | 0.842 ± 0.0417 | `0.79..0.90` | 5.1277 | 5.0560 / 1.2423 | 0/5 | 10/10 节点全覆盖；发现 `tca_is.py:87-102` 0-fill 伪通过、`gate.py:158` 高斯 DSR 降级、`jsonable.py:85` 合法动态导入、Signal-Trust 前后端字段错位与 14/14 死链；拦截子集 `cov100` 陷阱与 `echarts in recharts` 子串自伤 |
| Iter 3 | `ANT-3-5` (0.96) | **0.96** | 0.924 ± 0.0258 | `0.89..0.96` | 4.9613 | 8.7248 / 1.3658 | 0/5 | 20/20 独立 Evolve Session 通过 Windows `pwsh 7.6.6` 原生参数解析；发现 `redaction.py:25` 遗漏 `QUANTFLOW_ARTIFACT_HMAC_KEY`；拦截 `CHANGELOG.md` 过期路径 `station-types.ts`、POSIX `(cd frontend && ...)` 与 `{WAVE}` ScriptBlock 故障 |
| Iter 4 | `ANT-4-5` (0.96) | **0.96** | 0.920 ± 0.0261 | `0.89..0.96` | 4.8357 | 9.7898 / 1.4633 | 0/5 | 332/332 锚点 0 缺失/0 空行；实测证实 `config.py:473` 遗漏 `QUANTFLOW_ARTIFACT_HMAC_KEY` 直接导致 `load_config()` 崩溃，而 `RECONCILIATION_SECRET_KEY` 为纯废弃文档名；拦截 Codex `--to codex` 自审与 `<decision-id>` AST 报错 |
| Iter 5 | `ANT-5-2` (0.98) | **0.98** | 0.900 ± 0.0701 | `0.78..0.98` | 4.7634 | 10.0000 / 1.4828 | 0/5 | 终轮全锁收敛；拦截 `mise`/`evolve.cmd` 多行 JSON 换行崩溃、`ANT-5-5` 虚构 CLI 参数与失效 Guard B 导入、`ANT-5-3` `.codegraph/` 原始字节哈希自破、`ANT-5-4` 接缝路径矛盾；`ANT-5-2` 达成近零缺陷金标 |

**收敛解读（Interpretation）**：熵值由 `5.2396` 平滑单调下降至 `4.7634`，同时 `tau_max` 稳步收敛至上限 `10.0`，表明 ACO 搜索在保持多路径探索（第 5 轮仍覆盖 5 条不同起点与子结构路径）的同时，将高质量知识逐轮固化至 `learnings.md` 与 `issues.md`。值得注意的是，第 5 轮整体均值（`0.900`）略低于第 3/4 轮（`0.924`/`0.920`），并非退化，而是因为 `SCORE-5` 引入了更严苛的 **Windows `mise`/`evolve.cmd` 原生多行 JSON 实测**与 **`CodeGraph.refresh()` 联动自破实测**，精准拉开了 `0.20` 的真实工程区分度，使唯一通过全部实测压力测试的 `ANT-5-2`（`0.98`）成为真正的全局最优解。

#### 终局合成落地 3 项零缺陷微升级（来自 `SCORE-5` 交接指南）

1. **Micro-Upgrade (a) — Guard B `W2-05` 蓝绿与滞回符号强断言**：将 `W2-05` 从“检查文件存在或 `DualHumanApproval` 字符串”升级为 AST 精确断言 `quantflow/common/promotion_governance.py` 必须同时定义 `DualHumanApproval`、`BlueGreenHandoverPlan` 与 `HysteresisRollbackPolicy`（与 `SEAM-QI-02` 1:1 对齐），并继续实测 `HumanLiveApproval.validate()` 拒绝弱签名；该升级已同步至顶层 Guard B 及全部 12 份三宿主提示词中的 15 处内联副本。
2. **Micro-Upgrade (b) — `.codegraph/` 目录清单哈希原理与 `EVOLVE_SKIP_CODEGRAPH_REFRESH=1` 运维说明**：在 Guard A 章节显式阐明为何仅哈希 `.codegraph/` 与 `wiki/` 的相对路径清单而非原始 `codegraph.db` 字节，彻底杜绝运行 `evolve session create` 后因自动 `CodeGraph.refresh()` 触发假阳性失败。
3. **Micro-Upgrade (c) — 跨蚂蚁强类型与演练日历增强**：在 Layer A 保留 `ANT-5-2` 100% 接缝导入对齐与单行紧凑 JSON 基础上，交叉补充 `ANT-5-3` 的 `SoftBlockLimitOverride`、`BehavioralRubricEvaluator` 强类型接口参考与 `ANT-5-4` 的量化演练周期（季度 `<= 90d`、年度 `<= 365d`、重大变更后 `<= 14d` 强制复测）。


---

## 3. Layer A：出版级准机构北极星目标契约规范（North-Star Goal Contract）

> 本规范严格遵循 `智能交易系統長期目標設計.docx` 的五大目标工程工具（PR/FAQ + Design Doc Non-Goals + GQM + ADR + ISO/IEC 25010:2023 & 25059:2023）、四层闭环架构、双闭环反馈与四阶段不可绕过晋级门禁，并精确校准至用户选定的 **Quasi-Institutional / Small-Quant-Team Edition**。

### 3.1 Working Backwards PR/FAQ 与双轨基准诚实声明

#### 内部新闻稿（Press Release）

**标题**：QuantFlow v1.0 (Quasi-Institutional / Small-Quant-Team Edition) Launches Closed-Loop, Verifiably Honest Crypto Quantitative Trading & Governance Platform

> Built on the landed v0.12.0 six-layer deterministic core and Station v0.5.0 web workbench, QuantFlow v1.0 closes every remaining production-wiring and anti-Goodhart gap to reach Quasi-Institutional rigor without disproportionate big-bank hardware/licensing bloat. Every strategy flows through one canonical feature DAG, a hash-chained SQLite TrialLedger, non-Gaussian Lo DSR (>=0.95) + CSCV-PBO (<=0.25) + MinTRL + full-cost Model-5 benchmark excess gates, behavioral Google ML Test Score (>3.5/7.0), live on-bar drift de-risking with ESMA cumulative recalibration ceilings, typed multi-sleeve PendingReservationLedger + CVaR action repair, and a non-bypassable 4-stage PromotionGateFSM culminating in cryptographic DualHumanApproval notional-capped Canary Live with jitter-safe Blue/Green rollback.

#### 双轨基准诚实契约（Dual-Track Benchmark Honesty）

- **Track A — 研究操作系统回归基线（Frozen Research OS Harness）**：[AUDIT-VERIFIED] Frozen Baseline-0 shared risk-parity (+5.1% return, ~8.5% maxDD vs BTC HODL +121% full-window / +88% 2022-2025 per docs/research/product-verdict-vs-btc-hodl.md:30) is explicitly designated as a reproducible cost-aware pipeline validation harness — NEVER marketed as beating BTC spot HODL.
- **Track B — 基准诚实型资金产品（Capital-Deployment Alpha Products）**：[CONFLICT-RESOLVED] Capital-deployment products must run under new versioned contracts benchmarked against BTC HODL (or explicit sleeve benchmark) net of fees, slippage, funding, compute, latency, and 4-component IS drag (e.g., Beta+Overlay +6.5 pp vs BTC under maker-like 2bp+2bp at product-verdict-vs-btc-hodl.md:102-103; taker 10bp remains FAIL until execution TCA beats cost drag). PAPER-GO never substitutes for Product-GO.

#### 6 项尖锐 FAQ（Tough FAQs）

**FAQ 1：Why not declare victory at v0.12.0 since all 20 lean-audit PRs and 100% branch coverage already landed?**

> Live forensic audits on HEAD bf6df47 proved critical production-wiring and anti-Goodhart holes: setting QUANTFLOW_ARTIFACT_HMAC_KEY literally crashes load_config() (extra_forbidden) and leaks unredacted; compute_implementation_shortfall([]) passes as EXCELLENT; validation_gate downgrades DSR to Gaussian and omits Model-5 slippage/funding; evaluate_drift is never called in on_bar(); ml_test_score_gate.py scores 7.0/7.0 via substring 'def test_' grep; Signal-Trust fields mismatch Station UI silently; and WAL/Audit/clock-drift/probe_half_open/retire_on_rollback lack production callers. Waves QI-W0..QI-W3 close every behavioral defect.

**FAQ 2：Why Quasi-Institutional / Small-Quant-Team Edition instead of full MiFID II / Tier-1 institutional infrastructure?**

> Proportionality prevents operational paralysis. We enforce all 4 non-negotiable engineering baselines plus quasi-institutional capital governance (PendingReservationLedger, SleeveRegistry, CVaR repair), DualHumanApproval canary live + Blue/Green rollback, and RTS 6/DORA/ESMA software compliance/rehearsals — while decisively rejecting PTP hardware NICs, physical SEC 17a-4 WORM appliances, 3-year TIBER-EU TLPT contracts, multi-DC K8s/Keycloak/MLflow/Redis clusters, and Rust HFT rewrites.

**FAQ 3：How do you reconcile the legacy B0/B3-B5 frozen contracts with the new North Star without invalidating historical research?**

> Via formal ADR-0001 supersession: all 5 frozen research docs (docs/research/README.md + Candidate-Baseline-{0,3,4,5}.md) are cryptographically locked by full 64-hex SHA-256 digests enforced in Guard A. New Quasi-Institutional strategies and Beta+Overlay capital products ship exclusively under new versioned contracts/ADRs.

**FAQ 4：Why split execution into QI-W0 -> (QI-W1 || QI-W2) -> QI-W3 instead of one monolithic Evolve Session?**

> A single 48-probe cross-layer session suffers context saturation, irreversible rollback blast radius, and cross-domain review noise. Partitioning into 4 wave-scoped Sessions isolates Layer-0 security/config foundations (QI-W0), unlocks zero-overlap parallel execution of Quant/TCA/ML (QI-W1) alongside Portfolio/Canary/Replay (QI-W2), and closes Station UX/SRE/Runbooks with a full 48/48 cross-wave proof in QI-W3.

**FAQ 5：How do you stop AI/ML models from silently drifting into dangerous live behavior through repeated small recalibrations?**

> Four interlocking locks: (1) zero direct AI order submission — every model emits structured Signal/Intent through deterministic L4/L5 gates; (2) live on_bar() DriftMonitor auto-de-risks (THROTTLE_50 -> DETERMINISTIC_FALLBACK -> HALT_ENTRIES) and NEVER auto-retrains; (3) ESMA-aligned EsmaRecalibrationGuard halts cumulative PSI/parameter drift across 30-day recalibrations; (4) rolling 30-day Human Override Rate (>8% LIMIT / >15% BLOCK) plus Error Budget exhaustion trigger hysteresis auto-rollback.

**FAQ 6：Why does QI-W0 add QUANTFLOW_ARTIFACT_HMAC_KEY to Python code but explicitly refuse to add RECONCILIATION_SECRET_KEY?**

> Live code forensics proved QUANTFLOW_ARTIFACT_HMAC_KEY is actively read by model_artifact.py:182 and crashes load_config() via config.py:473 + leaks via redaction.py:25. Conversely, RECONCILIATION_SECRET_KEY is an obsolete doc-only string in docs/operations-guide.md:64,75,119,299,317 superseded by QUANTFLOW_AUDIT_HMAC_KEY (audit.py:204, reconciliation/engine.py:124) and cannot enter QUANTFLOW_*-filtered _load_env_overrides() (config.py:540). Correcting the doc in QI-W3 prevents polluting runtime security lists with ghost variables.

### 3.2 9 项硬性 Non-Goals 边界锁（Design Doc Non-Goals）

- **NG-01**：NO colocated sub-microsecond HFT, FPGA hardware acceleration, cross-exchange latency arbitrage, or Rust/C++ core engine rewrite.
- **NG-02**：NO disproportionate institutional hardware/licensing: NO IEEE 1588 PTP hardware NICs, NO physical SEC 17a-4 WORM storage appliances, NO 3-year external TIBER-EU TLPT red-team contracts.
- **NG-03**：NO cloud/cluster infrastructure bloat: NO multi-datacenter active-active clusters, NO Kubernetes, NO OIDC/Keycloak servers, NO standalone MLflow/SHAP microservices, NO unused Redis containers.
- **NG-04**：NO direct exchange order submission by LLM agents, RL policies, or unguarded ML models — all models emit structured Signal/Intent routed exclusively through deterministic L4 RiskEngine and L5 PreTradeHardGuard.
- **NG-05**：NO unattended online ML retraining triggered by production drift — drift exclusively triggers deterministic de-risking (THROTTLE_50 -> DETERMINISTIC_FALLBACK -> HALT_ENTRIES).
- **NG-06**：NO silent mutation of ADR-0001 frozen research contracts (docs/research/README.md and Candidate-Baseline-{0,3,4,5}.md) or the 8 uncommitted user workspace paths.
- **NG-07**：NO live canary promotion without verified 28-56d Stage-2 shadow soak, 4-component IS <= 50%, behavioral ML Test Score > 3.5/7.0, and cryptographic DualHumanApproval.
- **NG-08**：NO dilution of ISA-18.2 alarm thresholds to suppress noise (non-actionable alerts move to Journal; true safety thresholds stay strict).
- **NG-09**：NO individual engineer surveillance or stack-ranking via DORA/DevEx/SPACE metrics (strictly anonymous team-level systemic health only).

### 3.3 ADR-0001：北极星取代边界与 5 份冻结研究基线加密锁

- **ADR 编号与标题**：`ADR-0001` — Adopt Quasi-Institutional / Small-Quant-Team North-Star Goal Contract Without Mutating Frozen Research Baselines
- **目标落盘路径**：`docs/architecture/ADR-0001-quasi-institutional-north-star.md`（计划于 `QI-W3` 正式落盘并由 Guard B `W3-11` 核验）
- **历史叙事锚点**：`docs/research/README.md:3-4,33-36`（旧版 `v0.7.1 / closed W27` 叙事“cost-aware paper-first research OS”）
- **取代决策**：Supersede legacy paper-only north-star narrative with Dual-Track Quasi-Institutional North Star (Track A frozen research validation baselines; Track B benchmark-honest capital products gated by 4-stage PromotionGateFSM), keeping all 5 historical docs byte-for-byte immutable and enforced by Guard A.
- **CHANGELOG 路径勘误**：CHANGELOG.md:30 references legacy station-types.ts; canonical generated contract on disk is frontend/src/lib/generated/api-types.ts & frontend/src/lib/generated/station-openapi.json（严禁创建或引用不存在的 `frontend/src/lib/station-types.ts`，Guard A 强制检查其不存在并断言 `frontend/src/lib/generated/api-types.ts` 与 `frontend/src/lib/generated/station-openapi.json` 存在）

| 冻结研究文档路径（Byte-for-Byte Immutable） | 实测完整 64 位 SHA-256 哈希锁（Guard A 强制校验） |
| :--- | :--- |
| `docs/research/Candidate-Baseline-0.md` | `f61b6aacea4eff2c3a3c89ca34ab3ebd6edde5140d823cf8dff80dc73da27c7f` |
| `docs/research/Candidate-Baseline-3.md` | `c0321e6df0ca5c97e2b9d0fd29ef7ec5ff219ec46cd490338f1e7fa67d24db2f` |
| `docs/research/Candidate-Baseline-4.md` | `89eb029e20ade478b14d697235764fb794b31b75bc8fa7885a46c0c027a81e8b` |
| `docs/research/Candidate-Baseline-5.md` | `bb9168b207c73ba2376df83334388b5ee326481a8b348d494266d1443ea7c265` |
| `docs/research/README.md` | `82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e` |

### 3.4 四层闭环架构与双反馈闭环（4-Layer Closed-Loop Architecture）

```mermaid
flowchart TD
    L0["Layer 0 最高否决底线
StrictConfig / CWE-532 / L5 PreTradeHardGuard / KillSwitch / ClockDrift / SHA-256 Audit / RTS 6"]
    L1A["Layer 1A 量化严谨与 TCA
Single-DAG PIT / TrialLedger / 非高斯 DSR>=0.95 / PBO<=0.25 / MinTRL / Model-5 / 4-Comp IS"]
    L1B["Layer 1B 确定性 SRE 与 ML 治理
Replay-as-Runtime-Mode / WAL / 4-Tier Degradation / 99.99% ErrorBudget / DriftMonitor / ESMA / ML Test Score>3.5"]
    L1C["Layer 1C 交互信任、告警与工程底座
Recharts+lightweight-charts+Radix / WCAG 2.2 AA / Signal-Trust / 30d Override / ISA-18.2 / AST+cov100"]
    QI["准机构组合与金丝雀治理
PendingReservationLedger / SleeveRegistry / CVaR Repair / 4-Stage PromotionGateFSM / DualHumanApproval / Blue-Green"]

    L1A --> QI
    L1B --> QI
    QI --> L0
    L0 --> L1C
    L1B -. "Loop 1: 99.99% (4.32m/30d) + 14.4x/6x Burn -> 3-Tier Freeze" .-> QI
    L1C -. "Loop 2: Drift + ESMA + IS + 30d Override (>8%/15%) -> Hysteresis Rollback -> RETIRED" .-> QI
```

- **Layer 0（安全、合规与最高否决底线）**：Highest-priority veto floor: _StrictModel(validate_assignment=True), _validate_live_safety() mandatory hard_limits/exchange_health/audit_log_path, QUANTFLOW_ARTIFACT_HMAC_KEY in _OPERATIONAL_ENV_VARS + SECRET_ENV_NAMES, independent L5 GatewayPreTradeGuard (incl. reduce_only price collar/sanity), dual-channel crash-resilient KillSwitch FSM, software NTP/OKX clock drift (>500ms WARN / >2000ms CANCEL_ONLY), 9-field SHA-256 hash-chained DecisionAuditSink with fail-closed _resume_from_disk() verify_chain(), RTS 6 algo_inventory.yaml.
- **Layer 1A（量化严谨性与交易成本分析 TCA）**：Single-DAG CanonicalFeaturePipeline + unit-pure OpenInterestFeatures + causal cleaner (banning interpolate), mandatory hash-chained SQLiteTrialLedger (zero file-drawer), non-Gaussian Lo (2002) per-bar DSR >= 0.95 (dsr.py:167 aligned with promotion_fsm.py:135) + CSCV-PBO <= 0.25 + MinTRL enforced + full-cost Model-5 excess (slippage/funding/compute/latency/IS), Perold 4-component IS with fail-closed 0-fill INSUFFICIENT_SAMPLE and live require_implementation_shortfall() enforcement.
- **Layer 1B（确定性运行、SRE 韧性与 ML 技术债治理）**：Replay-as-Runtime-Mode (ReplayClock + DeterministicIdProvider + deterministic_replay=True), auto-wired SqliteOrderWal + reconcile_wal_inflight + probe_half_open + disconnect-halt-until-reconciled, 4-tier graceful degradation (CANCEL_ONLY priority), 24x7 99.99% (4.32m/30d) ErrorBudgetPolicy 3-tier release freeze + 14.4x/6x burn rules (incl. SessionAvailabilitySlowBurn); ML purge_bars>0, causal tail-NaN drop, real pipeline_dag_hash, require_hmac=True + unwrapped Pipeline/CalibratedClassifierCV attributions, live on_bar() evaluate_drift(), ESMA cumulative recalibration guard, behavioral Google ML Test Score > 3.5/7.0.
- **Layer 1C（Station 运维交互、校准人机信任、ISA-18.2 与工程底座）**：Verified real Station stack (Recharts + lightweight-charts + Radix; zero ECharts), Default-to-Persist workspace, zero unsafe-inline CSP + WCAG 2.2 AA, server-timestamp freshness badge + exponential-backoff SSE reconnect, Signal-Trust schema bridge (confidence_interval/top_attributions -> confidence_lower/confidence_upper/factor_attributions), server-side whatIf pre-check + authenticated operator_id, rolling 30d Human Override Rate (<=8% NORMAL / >8% LIMIT / >15% BLOCK) with fsync & fail-closed chain, ISA-18.2 (<=1/10m, <1% flood, <5 stale/d, <=5s latency) with real Alertmanager receivers & 14/14 valid runbook anchors, AST dynamic-import gate (allowlisting jsonable.py:85), branch=true + fail_under=100, pragma<=27, anonymous team-only DORA/DevEx/SPACE redline.
- **双反馈闭环（Dual Closed Feedback Loops）**：
  1. Loop 1 (SRE Error Budget Freeze Loop): 24x7 99.99% availability (4.32 min/30d) with 14.4x (5m/1h) fast-burn & 6x (30m/6h) slow-burn alerts feeds ErrorBudgetPolicy (>50% NORMAL -> 25-50% DUAL_REVIEW -> <25% FREEZE + signed-exception audit; >=20% single-incident burn mandates blameless postmortem + P0 remediation).
  2. Loop 2 (Quant/ML/Human-Trust Rollback Loop): Live on_bar() DriftMonitor + ESMA Recalibration Guard + 4-component IS + rolling 30d Override Rate (>8% LIMIT / >15% BLOCK) feed HysteresisRollbackPolicy -> PromotionGateFSM.evaluate_live_rollback() -> ModelRegistry.retire_on_rollback() + Blue/Green rollback.

### 3.5 ISO/IEC 25010:2023（9 项）+ ISO/IEC 25059:2023（4 项）质量特性全量映射

#### ISO/IEC 25010:2023 产品质量 9 大特性

| ISO/IEC 25010:2023 特性 | QuantFlow 准机构映射 | 机械验收门禁 |
| :--- | :--- | :--- |
| **1. Functional Suitability** | Single-DAG PIT features, Model-5 full-cost excess, 0-fill IS INSUFFICIENT_SAMPLE, Signal-Trust UI bridge | `QI-W1 W1-01..W1-09, QI-W3 W3-01` |
| **2. Performance Efficiency** | Single-process aiohttp SSE + BroadcastChannel, bounded O(1) risk checks, P95 order latency <=5s, zero Redis container overhead | `docker/alert_rules.yml OrderLatencyHigh + CI smoke` |
| **3. Compatibility** | OpenAPI -> generated/api-types.ts single-source contract, CCXT/OKX ClOrdID<=32 & ms/s alignment, multi-venue unit-pure OI schema | `scripts/export_station_openapi.py --check, QI-W1 W1-09` |
| **4. Interaction Capability** | Bloomberg Default-to-Persist workspace, WCAG 2.2 AA (28/28), server freshness badge + SSE auto-reconnect, Calibrated Friction whatIf preview | `scripts/wcag_audit.py, QI-W3 W3-01..W3-05` |
| **5. Reliability** | Replay-as-Runtime-Mode determinism, pre-dispatch SQLite WAL + (venue,exec_id) dedup, 24x7 99.99% ErrorBudgetPolicy + 14.4x/6x burn rates + DORA software DR drills | `QI-W2 W2-07..W2-10, QI-W3 W3-06..W3-08` |
| **6. Security** | CWE-532 full secret redaction incl. QUANTFLOW_ARTIFACT_HMAC_KEY, HMAC-signed ModelArtifactLoader require_hmac=True, zero unsafe-inline CSP, full Bearer auth, fail-closed SHA-256 audit chain | `QI-W0 W0-05..W0-07, QI-W1 W1-15, pip-audit` |
| **7. Maintainability** | Zero-shim L0..L8 AST dependency gate + dynamic-import detector (jsonable.py:85 allowlist), mypy --strict, ruff, branch=true fail_under=100, pragma<=27, anonymous team-only DORA/DevEx/SPACE | `Guard A, QI-W0 W0-09, CI quality job` |
| **8. Flexibility** | Typed SleeveRegistry + SleevePolicy isolation, pluggable Protocol seams (SEAM-QI-01..06), YAML-driven strict AppConfig without silent key drops | `QI-W0 W0-01..W0-04, QI-W2 W2-01..W2-03` |
| **9. Safety** | Unbypassable L5 GatewayPreTradeGuard (incl. reduce_only price collar/sanity), crash-resilient KillSwitch FSM + quarterly drills, CANCEL_ONLY priority tier, DualHumanApproval notional-capped canary | `QI-W0 W0-08, QI-W2 W2-04..W2-06` |

#### ISO/IEC 25059:2023 AI 质量 4 大扩展特性

| ISO/IEC 25059:2023 AI 特性 | QuantFlow 准机构映射 | 机械验收门禁 |
| :--- | :--- | :--- |
| **1. Controllability** | Zero direct AI order execution; deterministic L4/L5 gates; rolling 30d Human Override Rate (>8% LIMIT / >15% BLOCK); mandatory human dual-approval for Canary Live | `QI-W2 W2-04..W2-05, QI-W3 W3-03..W3-05` |
| **2. Functional Adaptability** | Differentiated live on_bar() DriftMonitor (PSI/KS/Wasserstein/Label/Concept) driving THROTTLE_50 -> DETERMINISTIC_FALLBACK (never blind auto-retrain) + ESMA cumulative recalibration budget | `QI-W1 W1-11, W1-12, W1-16` |
| **3. Robustness** | Non-Gaussian Lo DSR>=0.95 + CSCV-PBO<=0.25 + MinTRL + purged CV (purge_bars>0) + tail-NaN drop + HMAC/SHA-256/pipeline_dag_hash artifact verification + behavioral ML Test Score >3.5/7.0 | `QI-W1 W1-03..W1-16` |
| **4. Transparency** | Calibrated confidence intervals + unwrapped top-3 local attributions (supporting Pipeline & CalibratedClassifierCV) bridged end-to-end into Station UI + hash-chained TrialLedger & DecisionAuditSink | `QI-W1 W1-15, QI-W3 W3-01` |

### 3.6 五支柱 GQM / SLO / Anti-Goodhart 量化目标矩阵

| 治理支柱（Pillar） | 量化指标与硬阈值（Metrics & Thresholds） | 自动执行动作（Automated Action） | Anti-Goodhart 机械锁 |
| :--- | :--- | :--- | :--- |
| **Layer 0 Safety & Security Veto** | 0 live-safety bypasses; QUANTFLOW_ARTIFACT_HMAC_KEY safe in load_config() & 100% redacted; audit chain verify_chain() fail-closed on resume; reduce_only price collar enforced; clock drift >500ms WARN / >2000ms CANCEL_ONLY; 0 obsolete RECONCILIATION_SECRET_KEY in docs/operations-guide.md | ValidationError reject / PreTradeRejectedError / CANCEL_ONLY / CI fail-closed | Behavioral live load_config() + redaction + tampered-chain + reduce_only-collar probes (W0-01..W0-10, W3-09) |
| **Layer 1A Quant Rigor & TCA** | 0-fill IS -> INSUFFICIENT_SAMPLE (blocks live); IS <25% good / 25-50% tune / >50% halt; Lo non-Gaussian DSR >=0.95 (dsr.py:167 aligned); CSCV-PBO <=0.25; T >= MinTRL enforced; Model-5 net excess >0 incl. slippage/funding/compute/latency/IS; unit-pure OI; causal cleaner banning interpolate | Auto-block STAGE_0 -> STAGE_1 or STAGE_2 -> STAGE_3 | Probes W1-01..W1-09 catch 0-fill fake pass, Gaussian DSR downgrade, zero-slippage Model-5, and mixed-unit OI spikes |
| **Quasi-Institutional Capital & Canary Governance** | PendingReservationLedger + typed SleeveRegistry + CVaRConstraintRepairer; per-sleeve soft-pause isolation; 4-stage PromotionGateFSM (no STAGE_1 skip, 28-56d shadow soak, ML Test Score >=3.5, cryptographic DualHumanApproval + notional cap, Blue/Green handover + 2-strike/900s hysteresis rollback); RTS 6 algo_inventory.yaml | Repair/reject intent; retain STAGE_2_SHADOW on soak shortfall; auto-retire to RETIRED on rollback | Probes W2-01..W2-11 reject .strip() fake signatures, substring sleeve inference, and unwired WAL/Audit/rollback calls |
| **Layer 1B SRE Determinism & ML Technical Debt** | 0 replay divergence (ReplayClock + DeterministicIdProvider + deterministic_replay=True); 24x7 99.99% (4.32m/30d) ErrorBudgetPolicy (>50% NORMAL, 25-50% DUAL_REVIEW, <25% FREEZE, >=20% burn postmortem + P0) + 14.4x/6x fast/slow burn alerts; ml_ensemble purge_bars>0; ai_training tail-NaN drop + real dag_hash; live on_bar() evaluate_drift(); ESMA cumulative recalibration guard; require_hmac=True + unwrapped Pipeline/CalibratedClassifierCV attributions; behavioral Google ML Test Score >3.5/7.0 (target 5.0+) | THROTTLE_50 -> DETERMINISTIC_FALLBACK -> HALT_ENTRIES (never auto-retrain); release freeze | AST ast.Call outside def for evaluate_drift & prod wiring + elimination of 'def test_' substring grep in ml_test_score_gate.py (W1-10..W1-16, W3-06..W3-08) |
| **Layer 1C Station UX, Calibrated Trust, ISA-18.2 & DevEx** | Real stack Recharts + lightweight-charts + Radix (0 ECharts); Default-to-Persist; zero unsafe-inline CSP + WCAG 2.2 AA; server freshness badge + SSE exponential-backoff reconnect; Signal-Trust bridge; server whatIf + authenticated operator_id; rolling 30d Override Rate (<=8% NORMAL / >8% LIMIT / >15% BLOCK) + fsync + fail-closed chain; ISA-18.2 <=1/10min, <1% flood, <5 stale/d, <=5s latency + real Alertmanager receivers + 14/14 valid runbook anchors; branch=true fail_under=100, pragma<=27, dynamic-import AST gate; anonymous team-only DORA/DevEx/SPACE | LIMIT/BLOCK AI execution; non-actionable alerts -> Journal; block CI on architecture/coverage/Goodhart breach | Guard A JSON dep check + dual empty-assertion armor (0 in touched/test_qi_*, <=84 global, 0 assert-True-only) + 14/14 anchor liveness probe (W3-01..W3-11) |

### 3.7 四阶段不可绕过晋级状态机（4-Stage `PromotionGateFSM`）

| 阶段迁移（Transition） | 强制准入门禁（Mandatory Gates） | 失败/违约行为（Failure Behavior） |
| :--- | :--- | :--- |
| `STAGE_0_RESEARCH -> STAGE_1_CONFORMANCE` | PIT truncation invariance clean; deterministic Replay-as-Runtime-Mode bit-for-bit match; hash-chained SQLiteTrialLedger valid; non-Gaussian Lo DSR >= 0.95; CSCV-PBO <= 0.25; T >= MinTRL; fee x slippage + funding + 4-component IS grid attached (0-fill rejected); Model-5 net excess > 0 | Remain STAGE_0_RESEARCH (retryable=True); block registry promotion |
| `STAGE_1_CONFORMANCE -> STAGE_2_SHADOW` | HMAC-signed ModelArtifactManifest (require_hmac=True, SHA-256 + real pipeline_dag_hash + TTL); conformance & PreTradeHardGuard tests green; quarterly KillSwitch/Chaos drill receipt valid; behavioral Google ML Test Score weakest pillar > 3.5 / 7.0; ESMA recalibration budget within ceiling | Remain STAGE_1_CONFORMANCE (retryable=True); never skip directly to STAGE_2_SHADOW |
| `STAGE_2_SHADOW -> STAGE_3_CANARY_LIVE` | 28-56d shadow/paper soak satisfied (min_paper_days >= 28.0, min_fills >= 20); 4-component IS <= 50% (non-zero fills); covariate PSI < 0.20; rolling 30d Human Override Rate <= 8%; non-bypass lane; cryptographic DualHumanApproval (2 distinct approvers + explicit notional_cap_usd); Blue/Green reconciled handover plan | Mid-soak shortfall keeps candidate in STAGE_2_SHADOW (retryable=True, never prematurely RETIRED); ai_bypass_lane permanently rejected |
| `STAGE_3_CANARY_LIVE -> RETIRED (or Blue/Green fallback to STAGE_2_SHADOW)` | Jitter-safe hysteresis (2 consecutive breaches, 900s cooldown, max 2 rollbacks/24h) triggered by ErrorBudgetTier==FREEZE/exhausted, Drift FallbackAction in {DETERMINISTIC_FALLBACK, HALT_ENTRIES}, Override governance==BLOCK (>15%), or live IS > 50% | Auto-invoke ModelRegistry.retire_on_rollback() + switch to CANCEL_ONLY / Blue baseline + emit signed audit record |

### 3.8 合规台账、软阻断 SOP、演练日历、安全边界与 DevEx 红线

1. **RTS 6 算法资产台账（Algorithm Inventory）**：
   - 路径：`quantflow/config/algo_inventory.yaml`（由 `QI-W2` 落盘，Guard B `W2-11` 校验）
   - 必填字段：`algo_id, owner, operator, venue, strategy_version, risk_limits, max_notional_usd, status, last_conformance_utc`
2. **Soft-Block 与临时限额放宽 TTL 审批 SOP**：
   - Any temporary risk-limit increase or soft-block override requires written rationale, authenticated operator_id, hard expiry TTL (<= 24h), automatic revert to default.yaml baseline upon expiry, and immutable entry in DecisionAuditSink.
   - **可选强类型扩展参考（源自 `ANT-5-3`）**：后续可在 L0 增补 `SoftBlockLimitOverride(override_id, algo_id, limit_name, baseline_value, temporary_value, requested_by, approved_by, justification, issued_at_ms, expires_at_ms)` 及 `is_expired(now_ms)` 自动回退方法，并与 `BehavioralRubricEvaluator`（评估 28 项 Google ML Test Score 弱链地板 `> 3.5 / 7.0`）配合 `SEAM-QI-05` 中的 `RehearsalDrillReceipt` 形成全链条强类型治理。
3. **24×7 Error Budget 三级发布冻结策略**：
   - **可用性 SLO**：99.99% availability = 4.32 minutes / 30 days
   - **多窗烧蚀率告警**：Fast burn 14.4x (5m & 1h windows, critical page) + Slow burn 6x (30m & 6h windows, warning ticket) for BOTH GatewayAvailability and SessionAvailability
   - **三级冻结与复盘阈值**：>50% remaining = NORMAL; 25-50% = DUAL_REVIEW; <25% = FREEZE (feature freeze; emergency fix requires signed-exception audit); >=20% single-incident burn = mandatory blameless postmortem + P0 action item
4. **合规与运维韧性演练日历（融合 `ANT-5-2` 证据契约与 `ANT-5-4` 刚性周期）**：

| 演练周期（Cadence） | 演练项目（Drill） | 强制验收范围与签名证据（Scope & Receipt） |
| :--- | :--- | :--- |
| **每季度（`<= 90d`）** | Kill Switch 与 `TIER_2_CANCEL_ONLY` 沙盒/实盘双通道演练 | 验证 Station UI + CLI 双通道触发、全撤单、只减仓平仓、SQLite WAL 状态持久化、HTTP `200`/`207`/`503` 错误诚实性，并归档签名 `RehearsalDrillReceipt` |
| **每年度（`<= 365d`）** | DORA 启发式软件故障切换、断连对账与 DR 演练 | 模拟 OKX WS/REST 断连与进程中途中止、`TIER_2_CANCEL_ONLY` 冻结、`reconcile_wal_inflight()` 恢复、SQLite WAL + `DecisionAuditSink.verify_chain()` 校验及实测 RTO |
| **重大变更后 `<= 14d`** | 核心链路重大发布后强制复测（L4/L5/OMS/Config/Model-Runtime） | 运行合规套件 + Kill Switch 干跑 + Replay 确定性复核 + 审计哈希链 `verify_chain()` 全绿 |
| **每月 / 滚动 30 日** | ESMA 累计重校准漂移与人机 Override 治理审计 | 审阅 `EsmaRecalibrationGuard` 累计 PSI/参数偏移、滚动 30 日 Override Rate（`<=8%` / `>8% LIMIT` / `>15% BLOCK`）与 `ErrorBudgetSnapshot` 层级 |

5. **Station UX、校准信任与 ISA-18.2 告警契约**：
   - **真实技术栈锁**：`Recharts ^2.15.0` + `lightweight-charts ^4.2.0` + `@radix-ui/react-dialog ^1.1.0`（绝对零 ECharts，Guard A 以 JSON 键校验杜绝子串误伤）。
   - **交互与可访问性**：Default-to-Persist 工作台持久化、零 `unsafe-inline` 严格 CSP、WCAG 2.2 AA（`28/28`）、服务端时间戳新鲜度徽章、指数退避 SSE 自动重连、端到端 Signal-Trust 字段桥接（`confidence_interval`/`top_attributions` → `confidence_lower`/`confidence_upper`/`factor_attributions`）、服务端启动前 `what_if_session` 预检与已鉴权 `operator_id`。
   - **ISA-18.2 / EEMUA 191 告警预算**：均频 `<= 1/10min`、洪泛率 `< 1%`、陈旧告警 `< 5/日`、端到端延迟 `<= 5s`；非动作型通知转入 Journal，严禁稀释安全告警阈值；配置真实 Alertmanager Webhook 接收器并修复 `docs/operations-guide.md` 全部 `14/14` 死锚点。
6. **DORA / DevEx / SPACE 严格匿名团队级红线**：
   - DORA (Deployment Frequency, Lead Time, Change Failure Rate, MTTR) and DevEx/SPACE signals are collected strictly as anonymous team-level systemic diagnostics — NEVER attributed to individual engineers or used for individual performance evaluation.
   - 仅允许团队级聚合部署频率、变更前置时间、变更失败率、MTTR 与自愿匿名摩擦调研，严禁将提交数、PR 量或 Override 次数归因至工程师/交易员个人绩效考核。
7. **安全边界实证锁定：`QUANTFLOW_ARTIFACT_HMAC_KEY` 双修 vs `RECONCILIATION_SECRET_KEY` 文档清理**：
   - `QUANTFLOW_ARTIFACT_HMAC_KEY` 被 `quantflow/strategy/model_artifact.py:182` 运行期实际读取；必须同时加入 `quantflow/common/config.py:473`（`_OPERATIONAL_ENV_VARS`，修复 `load_config()` 实测 `extra_forbidden` 崩溃）与 `quantflow/common/redaction.py:25`（`SECRET_ENV_NAMES`，阻断 CWE-532 明文日志泄漏），于 `QI-W0` 闭环并由 Guard B `W0-05`/`W0-06` 实测锁死。
   - `RECONCILIATION_SECRET_KEY` 为已被 `QUANTFLOW_AUDIT_HMAC_KEY`（`audit.py:204`、`reconciliation/engine.py:124`）取代的纯历史文档名（`docs/operations-guide.md:64,75,119,299,317`），且因 `_load_env_overrides()`（`config.py:540`）仅扫描 `QUANTFLOW_*` 前缀而永远无法进入配置模型；**严禁写入任何 Python 安全清单**，仅在 `QI-W3` 从 `docs/operations-guide.md` 彻底清理（与废弃 Redis 前置说明 L298 一并由 `W3-09` 验收）。

### 3.9 6 个 AST 与六层依赖实测零违规的 Python 架构接缝（`SEAM-QI-01..06`）

> 以下全部 6 个架构接缝（共 26 个强类型数据类、枚举与协议）均经过 Python `ast.parse` 语法校验与 `LAYER_RANK` 单向依赖校验（5 个 L0 `common/` + 1 个 L3 `strategy/validation/`，0 向上导入，且与 Guard B 探针导入路径 1:1 严格一致）。


#### SEAM-QI-01 — `quantflow/common/portfolio_governance.py`（L0 / Rank 0 / 归属 `QI-W2`）

- **职责**：Typed multi-sleeve registry, cross-symbol/cross-sleeve PendingReservationLedger, and CVaR-constrained feasible-set action repair.

```python
"""L0 multi-sleeve capital governance, PendingReservationLedger, and CVaR repair (SEAM-QI-01)."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable


@dataclass(frozen=True, slots=True)
class SleevePolicy:
    """Declarative capital & risk budget for one strategy sleeve."""

    sleeve_id: str
    max_gross_pct: float
    max_net_pct: float
    max_cvar_95: float
    max_correlation_cluster_pct: float = 0.50
    isolated_pause: bool = True


@dataclass(frozen=True, slots=True)
class PendingReservation:
    """In-flight notional reservation scoped by order, symbol, strategy, and sleeve."""

    order_id: str
    symbol: str
    strategy_id: str
    sleeve_id: str
    notional_usd: float
    reserved_at_ms: int


@dataclass(frozen=True, slots=True)
class CVaRRepairResult:
    """Outcome of projecting a proposed order notional onto the CVaR-feasible set."""

    approved: bool
    original_notional_usd: float
    repaired_notional_usd: float
    projected_cvar_95: float
    reason: str = "ok"


class SleeveRegistry:
    """Typed registry mapping strategy_id -> SleevePolicy (replaces substring _infer_sleeve)."""

    def __init__(self, policies: dict[str, SleevePolicy] | None = None) -> None:
        self._policies: dict[str, SleevePolicy] = dict(policies or {})
        self._strategy_map: dict[str, str] = {}

    def bind(self, strategy_id: str, sleeve_id: str) -> None:
        if sleeve_id not in self._policies:
            raise KeyError(f"Unknown sleeve_id: {sleeve_id!r}")
        self._strategy_map[strategy_id] = sleeve_id

    def resolve(self, strategy_id: str) -> SleevePolicy | None:
        sid = self._strategy_map.get(strategy_id)
        return self._policies.get(sid) if sid is not None else None


class PendingReservationLedger:
    """Atomic cross-symbol & cross-sleeve in-flight exposure reservation ledger."""

    def __init__(self) -> None:
        self._entries: dict[str, PendingReservation] = {}

    def reserve(self, entry: PendingReservation) -> None:
        if not math.isfinite(entry.notional_usd) or entry.notional_usd <= 0.0:
            raise ValueError("notional_usd must be finite and > 0")
        self._entries[entry.order_id] = entry

    def release(self, order_id: str) -> PendingReservation | None:
        return self._entries.pop(order_id, None)

    def sleeve_notional(self, sleeve_id: str) -> float:
        return sum(e.notional_usd for e in self._entries.values() if e.sleeve_id == sleeve_id)

    def symbol_notional(self, symbol: str) -> float:
        return sum(e.notional_usd for e in self._entries.values() if e.symbol == symbol)

    def total_notional(self) -> float:
        return sum(e.notional_usd for e in self._entries.values())


@runtime_checkable
class CVaRConstraintRepairer(Protocol):
    """Feasible-set action repair scaling proposed notional to satisfy CVaR limit."""

    def repair(
        self,
        *,
        proposed_notional_usd: float,
        current_cvar_95: float,
        cvar_limit_95: float,
    ) -> CVaRRepairResult:
        ...
```

#### SEAM-QI-02 — `quantflow/common/promotion_governance.py`（L0 / Rank 0 / 归属 `QI-W2`）

- **职责**：Dual-human cryptographic approval, Blue/Green handover plan, jitter-safe hysteresis rollback policy, and RTS 6 AlgorithmInventoryRecord.

```python
"""L0 quasi-institutional canary promotion, dual-human approval & RTS 6 inventory (SEAM-QI-02)."""

from __future__ import annotations

import hashlib
import hmac
import math
from dataclasses import dataclass
from enum import StrEnum


class RollbackTriggerKind(StrEnum):
    ERROR_BUDGET_EXHAUSTED = "error_budget_exhausted"
    DRIFT_FALLBACK = "drift_fallback"
    OVERRIDE_BLOCK = "override_block"
    IS_BREACH = "is_breach"


@dataclass(frozen=True, slots=True)
class HumanApprovalSignature:
    """Single human cryptographic approval receipt."""

    approver_id: str
    role: str
    signature_hex: str
    signed_at_utc: str


@dataclass(frozen=True, slots=True)
class DualHumanApproval:
    """Two distinct approvers with HMAC-SHA256 verified signatures & explicit notional cap."""

    model_id: str
    notional_cap_usd: float
    primary: HumanApprovalSignature
    secondary: HumanApprovalSignature

    def canonical_message(self) -> bytes:
        return f"{self.model_id}|{self.notional_cap_usd:.2f}".encode("utf-8")

    def verify(self, hmac_key: str) -> list[str]:
        errors: list[str] = []
        if not hmac_key:
            errors.append("missing hmac_key for dual-human approval verification")
            return errors
        if not math.isfinite(self.notional_cap_usd) or self.notional_cap_usd <= 0.0:
            errors.append("notional_cap_usd must be finite > 0")
        if self.primary.approver_id.strip() == self.secondary.approver_id.strip():
            errors.append("dual approval requires two distinct approver_ids")
        for label, sig in (("primary", self.primary), ("secondary", self.secondary)):
            msg = self.canonical_message() + f"|{sig.approver_id}|{sig.signed_at_utc}".encode("utf-8")
            expected = hmac.new(hmac_key.encode("utf-8"), msg, hashlib.sha256).hexdigest()
            if not hmac.compare_digest(sig.signature_hex.lower(), expected.lower()):
                errors.append(f"{label} cryptographic signature invalid")
        return errors


@dataclass(frozen=True, slots=True)
class BlueGreenHandoverPlan:
    """Ordered position/order sync handover contract from Blue (shadow) to Green (canary)."""

    blue_session_id: str
    green_session_id: str
    symbol_scope: tuple[str, ...]
    notional_cap_usd: float
    reconciled_before_cutover: bool


@dataclass(frozen=True, slots=True)
class HysteresisRollbackPolicy:
    """Jitter-safe & loop-safe rollback hysteresis parameters."""

    consecutive_breaches_required: int = 2
    cooldown_seconds: float = 900.0
    max_rollbacks_per_24h: int = 2


@dataclass(frozen=True, slots=True)
class AlgorithmInventoryRecord:
    """RTS 6-style machine-readable algorithm inventory entry."""

    algo_id: str
    owner: str
    operator: str
    venue: str
    strategy_version: str
    max_notional_usd: float
    status: str
```

#### SEAM-QI-03 — `quantflow/strategy/validation/quant_contracts.py`（L3 / Rank 3 / 归属 `QI-W1`）

- **职责**：Strict L3 Quant/TCA behavioral validation contracts (0-fill INSUFFICIENT_SAMPLE, non-Gaussian Lo DSR moments, Model-5 full-cost drag, single-unit OI).

```python
"""L3 quantitative rigor & TCA validation contracts (SEAM-QI-03)."""

from __future__ import annotations

import math
from dataclasses import dataclass

from quantflow.common.feature_protocol import OpenInterestUnit
from quantflow.common.tca_models import ImplementationShortfallReport


@dataclass(frozen=True, slots=True)
class NonGaussianDSRInput:
    """Per-bar return moments required for Lo (2002) / Bailey-Lopez de Prado DSR."""

    observed_sharpe: float
    n_trials: int
    sample_length: int
    annualize_factor: int
    skew: float
    excess_kurtosis: float
    sr_variance_trials: float | None = None

    def is_valid(self) -> bool:
        return (
            self.n_trials >= 1
            and self.sample_length >= 30
            and self.annualize_factor >= 1
            and all(math.isfinite(v) for v in (self.observed_sharpe, self.skew, self.excess_kurtosis))
        )


@dataclass(frozen=True, slots=True)
class Model5CostDragSpec:
    """Full net-cost specification for Model-5 simple-baseline excess gate."""

    taker_fee: float = 0.001
    slippage: float = 0.001
    assumed_abs_funding_per_8h: float = 0.0001
    compute_cost_pct: float = 0.05
    latency_cost_pct: float = 0.05
    is_drag_pct: float = 0.10


@dataclass(frozen=True, slots=True)
class CanonicalOIUnitPolicy:
    """Enforces single physical unit in MetaFeatureEngine (bans mixed-unit fallback)."""

    required_unit: OpenInterestUnit = OpenInterestUnit.USD
    forbid_mixed_unit_fallback: bool = True


def assert_nonzero_fill_is_report(report: ImplementationShortfallReport) -> None:
    """Fail-closed guard preventing 0-fill ImplementationShortfall fake passes."""
    if report.n_orders <= 0 or report.total_filled_notional <= 0.0:
        raise ValueError("INSUFFICIENT_SAMPLE: 0-fill IS report blocks live promotion")
    if report.blocks_live_promotion:
        raise ValueError(f"IS blocks promotion: band={report.diagnostic_band.value}")
```

#### SEAM-QI-04 — `quantflow/common/ml_governance.py`（L0 / Rank 0 / 归属 `QI-W1`）

- **职责**：ESMA-aligned cumulative recalibration drift guard & unwrapped local attribution contract.

```python
"""L0 ESMA cumulative recalibration drift guard & attribution contracts (SEAM-QI-04)."""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import StrEnum


class RecalibrationVerdict(StrEnum):
    ALLOW = "allow"
    REQUIRE_DUAL_REVIEW = "require_dual_review"
    HALT_RECALIBRATION = "halt_recalibration"


@dataclass(frozen=True, slots=True)
class RecalibrationRecord:
    """Single logged parameter or model recalibration delta against approved Stage-2 baseline."""

    model_id: str
    timestamp_ms: int
    psi_delta_vs_baseline: float
    param_l2_delta_vs_baseline: float
    operator_id: str


@dataclass(frozen=True, slots=True)
class EsmaRecalibrationBudget:
    """Cumulative drift & cadence ceilings preventing unmonitored incremental drift."""

    max_recalibrations_per_30d: int = 4
    warn_cumulative_psi: float = 0.25
    halt_cumulative_psi: float = 0.40
    halt_param_l2_delta: float = 0.50


class EsmaRecalibrationGuard:
    """Evaluates cumulative recalibration drift over rolling 30-day windows."""

    def __init__(self, budget: EsmaRecalibrationBudget | None = None) -> None:
        self._budget = budget or EsmaRecalibrationBudget()

    def evaluate(
        self,
        records: tuple[RecalibrationRecord, ...],
        *,
        now_ms: int,
    ) -> tuple[RecalibrationVerdict, str]:
        window_ms = 30 * 86_400_000
        recent = [r for r in records if (now_ms - r.timestamp_ms) <= window_ms]
        cum_psi = sum(max(0.0, float(r.psi_delta_vs_baseline)) for r in recent if math.isfinite(r.psi_delta_vs_baseline))
        max_l2 = max((float(r.param_l2_delta_vs_baseline) for r in recent if math.isfinite(r.param_l2_delta_vs_baseline)), default=0.0)
        if len(recent) > self._budget.max_recalibrations_per_30d:
            return RecalibrationVerdict.HALT_RECALIBRATION, f"recalibrations_30d={len(recent)} exceeds cap"
        if cum_psi >= self._budget.halt_cumulative_psi or max_l2 >= self._budget.halt_param_l2_delta:
            return RecalibrationVerdict.HALT_RECALIBRATION, f"cumulative_psi={cum_psi:.3f}, max_l2={max_l2:.3f}"
        if cum_psi >= self._budget.warn_cumulative_psi:
            return RecalibrationVerdict.REQUIRE_DUAL_REVIEW, f"cumulative_psi={cum_psi:.3f} requires review"
        return RecalibrationVerdict.ALLOW, "within_esma_recalibration_budget"
```

#### SEAM-QI-05 — `quantflow/common/sre_governance.py`（L0 / Rank 0 / 归属 `QI-W3`）

- **职责**：24x7 99.99% (4.32m/30d) rolling ErrorBudgetPolicy 3-tier release freeze, 14.4x/6x burn specs, and quarterly/annual DR rehearsal receipts.

```python
"""L0 24x7 SRE Error Budget 3-tier release freeze & DR rehearsal contracts (SEAM-QI-05)."""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import StrEnum


class ErrorBudgetTier(StrEnum):
    NORMAL = "NORMAL"
    DUAL_REVIEW = "DUAL_REVIEW"
    FREEZE = "FREEZE"


@dataclass(frozen=True, slots=True)
class ErrorBudgetSnapshot:
    """Rolling 28/30-day availability & error-budget remaining snapshot."""

    slo_target: float = 0.9999
    window_days: int = 30
    downtime_minutes: float = 0.0
    single_incident_burn_pct: float = 0.0

    @property
    def total_budget_minutes(self) -> float:
        return float(self.window_days) * 24.0 * 60.0 * (1.0 - self.slo_target)

    @property
    def remaining_pct(self) -> float:
        total = self.total_budget_minutes
        if total <= 0.0 or not math.isfinite(self.downtime_minutes):
            return 0.0
        return max(0.0, (1.0 - max(0.0, self.downtime_minutes) / total) * 100.0)


@dataclass(frozen=True, slots=True)
class ErrorBudgetDecision:
    tier: ErrorBudgetTier
    remaining_pct: float
    postmortem_required: bool
    feature_releases_allowed: bool
    reason: str


class ErrorBudgetPolicy:
    """3-tier release freeze (>50% NORMAL, 25-50% DUAL_REVIEW, <25% FREEZE) + >=20% burn postmortem."""

    def evaluate(self, snapshot: ErrorBudgetSnapshot) -> ErrorBudgetDecision:
        rem = snapshot.remaining_pct
        pm = snapshot.single_incident_burn_pct >= 20.0
        if rem < 25.0:
            return ErrorBudgetDecision(
                tier=ErrorBudgetTier.FREEZE,
                remaining_pct=rem,
                postmortem_required=pm,
                feature_releases_allowed=False,
                reason=f"error_budget_remaining={rem:.1f}% < 25% (feature freeze; signed exception only)",
            )
        if rem <= 50.0:
            return ErrorBudgetDecision(
                tier=ErrorBudgetTier.DUAL_REVIEW,
                remaining_pct=rem,
                postmortem_required=pm,
                feature_releases_allowed=True,
                reason=f"error_budget_remaining={rem:.1f}% in [25%, 50%] (dual-review required)",
            )
        return ErrorBudgetDecision(
            tier=ErrorBudgetTier.NORMAL,
            remaining_pct=rem,
            postmortem_required=pm,
            feature_releases_allowed=True,
            reason=f"error_budget_remaining={rem:.1f}% > 50% (normal velocity)",
        )


@dataclass(frozen=True, slots=True)
class RehearsalDrillReceipt:
    """Signed evidence receipt for quarterly KillSwitch or annual DORA DR drills."""

    drill_type: str  # kill_switch_quarterly | dora_dr_annual | post_major_change_retest
    executed_at_utc: str
    operator_id: str
    passed: bool
    recovery_seconds: float
    notes: str = ""
```

#### SEAM-QI-06 — `quantflow/common/signal_trust_bridge.py`（L0 / Rank 0 / 归属 `QI-W3`）

- **职责**：Schema bridge translating TradingSession signal payloads (confidence_interval/top_attributions) to Station UI contract (confidence_lower/confidence_upper/factor_attributions) plus rolling 30d override window policy.

```python
"""L0 Signal-Trust payload bridge & rolling 30d Override Rate contract (SEAM-QI-06)."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class SignalTrustDTO:
    """Canonical Station UI calibrated trust payload."""

    confidence_lower: float | None
    confidence_upper: float | None
    factor_attributions: dict[str, float] | None
    model_version: str | None
    ai_lane: str | None


@dataclass(frozen=True, slots=True)
class OverrideWindowPolicy:
    """Rolling 30-day time-window Human Override Rate thresholds."""

    window_days: int = 30
    min_samples: int = 20
    limit_threshold: float = 0.08
    block_threshold: float = 0.15


def translate_signal_event_for_station(raw_payload: Mapping[str, Any]) -> dict[str, Any]:
    """Bridge session.py:1037-1043 fields into Station execution.tsx:330-334 schema."""
    out = dict(raw_payload)
    ci = raw_payload.get("confidence_interval")
    if isinstance(ci, (list, tuple)) and len(ci) == 2:
        out.setdefault("confidence_lower", float(ci[0]))
        out.setdefault("confidence_upper", float(ci[1]))
    top_attr = raw_payload.get("top_attributions")
    if isinstance(top_attr, list) and top_attr and "factor_attributions" not in out:
        mapped: dict[str, float] = {}
        for item in top_attr:
            if isinstance(item, Mapping) and "name" in item and "contribution" in item:
                mapped[str(item["name"])] = float(item["contribution"])
        if mapped:
            out["factor_attributions"] = mapped
    return out
```

### 3.10 跨支柱架构冲突消解台账（Conflict Resolution Log）

1. [CONFLICT-RESOLVED] Legacy B0/B3-B5 paper-first research OS vs Quasi-Institutional North Star -> Dual-Track ADR-0001 with 5x64-hex frozen doc hashes; Track B capital products use new versioned contracts benchmarked against BTC HODL.
2. [CONFLICT-RESOLVED] QUANTFLOW_ARTIFACT_HMAC_KEY vs RECONCILIATION_SECRET_KEY -> Add QUANTFLOW_ARTIFACT_HMAC_KEY to BOTH config.py:473 (_OPERATIONAL_ENV_VARS) & redaction.py:25 (SECRET_ENV_NAMES); scrub obsolete RECONCILIATION_SECRET_KEY from docs/operations-guide.md ONLY.
3. [CONFLICT-RESOLVED] dsr.py:167 (dsr > 0.95) vs promotion_fsm.py:135 (dsr >= 0.95) -> Align dsr.py:167 to dsr >= 0.95 (inclusive 95% CI boundary).
4. [CONFLICT-RESOLVED] Dynamic import security lock vs quantflow/common/jsonable.py:85 -> Enforce AST importlib.import_module/__import__ block across quantflow/ with explicit allowlist on jsonable.py:85.
5. [CONFLICT-RESOLVED] Monolithic multi-pillar session vs context/rollback risk -> Parallelizable file-disjoint DAG QI-W0 -> (QI-W1 || QI-W2) -> QI-W3 (4 standalone Evolve Sessions).
6. [CONFLICT-RESOLVED] Global fail_under=100 vs targeted test subset failure -> Use --no-cov on targeted wave subsets and reserve --cov=quantflow --cov-branch --cov-fail-under=100 strictly for full tests exit gate.


---

## 4. Layer B：机器可执行双端 / 三宿主波次交付包（Machine-Executable Pack）

### 4.1 零重叠可并行 4 波次 DAG（`QI-W0 -> (QI-W1 || QI-W2) -> QI-W3`）

```mermaid
flowchart LR
    W0["QI-W0
Layer-0 安全/严配置/审计/动态导入
(10 Probes: W0-01..W0-10)"]
    W1["QI-W1 (Parallel A)
量化严谨/TCA/ML 漂移/ESMA/行为评分
(16 Probes: W1-01..W1-16)"]
    W2["QI-W2 (Parallel B)
多策略组合/金丝雀/蓝绿回滚/WAL/回放/RTS 6
(11 Probes: W2-01..W2-11)"]
    W3["QI-W3 (Closure)
Station 信任桥/SSE/30d Override/ErrorBudget/运维文档
(11 Probes + ALL 48/48)"]

    W0 --> W1
    W0 --> W2
    W1 --> W3
    W2 --> W3
```

- **并行互斥数学证明**：QI-W1 owns Quant/TCA/ML/AI-CLI/ml_test_score_gate exclusively; QI-W2 owns Portfolio/Sleeve/PromotionFSM/ModelRegistry/TradingSession/Replay/algo_inventory exclusively. Zero overlapping in_scope file paths between QI-W1 and QI-W2.（代码级校核确认 `len(in_scope(QI-W1) ∩ in_scope(QI-W2)) == 0`，双工作树可完全无冲突并行推进）。

| 波次 | Session ID | 依赖前置 | 并行分组 | 目标与 PR 切片摘要 | Guard B 探针范围 | 独立回滚边界 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **QI-W0** | `qi-w0-security-config-foundation` | 无 | `stage-0` | `_StrictModel` 赋值校验 + `_validate_live_safety` 补齐 + `QUANTFLOW_ARTIFACT_HMAC_KEY` 双修 + fail-closed 审计链恢复 + `reduce_only` 价格护栏 + 动态导入 AST 门禁（白名单 `jsonable.py:85`） | `W0-01..W0-10`（10 项） | 独立 PR 组，仅改动 6 个核心 L0/L5/入口文件 + 2 个单测；回退不影响后续策略与前端 |
| **QI-W1** | `qi-w1-quant-tca-ml-governance` | `QI-W0` | `stage-1-parallel-a` | 0-fill IS `INSUFFICIENT_SAMPLE` + `require_implementation_shortfall` 接线 + 非高斯 DSR(`>=0.95`)/MinTRL/PBO(`<=0.25`)/Model-5 含成本 + 因果清洗/单位纯 OI + `purge_bars>0` + `on_bar` 漂移接线 + ESMA 守卫 + 行为化 ML Test Score `>3.5` | `W1-01..W1-16`（16 项） | 与 `QI-W2` 零文件交集；可按研究/验证/ML 独立分支合入或整波回滚 |
| **QI-W2** | `qi-w2-portfolio-canary-replay` | `QI-W0` | `stage-1-parallel-b` | `PendingReservationLedger` + `SleeveRegistry` + `CVaRConstraintRepairer` + 分袖暂停隔离 + 4 阶段 `PromotionGateFSM`（28d 浸泡 + `DualHumanApproval` + `BlueGreenHandoverPlan` + `HysteresisRollbackPolicy`）+ WAL/Audit/时钟/半开/回放接线 + RTS 6 `algo_inventory.yaml` | `W2-01..W2-11`（11 项，含升级版 `W2-05`） | 与 `QI-W1` 零文件交集；回滚仅还原组合/晋级/会话接线与配置，不牵连统计与前端 |
| **QI-W3** | `qi-w3-station-trust-sre-ops` | `QI-W1`, `QI-W2` | `stage-2-closure` | Signal-Trust 桥接 + SSE 指数退避重连 + 滚动 30d fsync Override 链 + `what_if_session` & `operator_id` + 24×7 99.99% `ErrorBudgetPolicy` + `SessionAvailabilitySlowBurn` + 真实 Alertmanager + 清理 `RECONCILIATION_SECRET_KEY`/Redis & 修复 14/14 锚点 + ADR-0001 + 全量 48/48 收口 | `W3-01..W3-11`（11 项）+ `ALL`（48/48） | 前端/监控/文档独立层，依赖 W1/W2 契约稳定后合入；最终验收需全仓 `cov100` 与 `ALL 48/48` 全绿 |

### 4.2 4 份 Windows `mise`/`evolve.cmd` 安全单行紧凑 JSON Evolve Session 脚本

> **关键运行期约束（实测验证）**：Windows 上 `mise` → `evolve.cmd` 批处理垫片会直接拒绝任何包含换行符 `
` 的命令行参数（`argument contains a line break, which cannot be passed to a batch file`）。因此下方全部 4 份脚本严格使用 **单行紧凑 JSON** 传入 `--boundary-contract` 与 `--goals`（均符合 `BoundaryContract` / `SessionGoal` 官方 TypeScript Schema），顺序执行 `evolve session step add`（含 `--retry-max 3`、每 3 个执行步插入 `post-reground-<n>`、`post-goal-audit`、`post-execution`），且所有 `powershell` 栅栏中**零 `<placeholder>` 语法污染**。


#### QI-W0 — `qi-w0-security-config-foundation`

- **波次目标**：Close post-v0.12.0 Layer-0 security/config wiring holes: enable _StrictModel(validate_assignment=True) and expand _validate_live_safety(), add QUANTFLOW_ARTIFACT_HMAC_KEY to BOTH _OPERATIONAL_ENV_VARS and SECRET_ENV_NAMES (fixing live load_config crash without polluting code with obsolete RECONCILIATION_SECRET_KEY), enforce fail-closed verify_chain() on audit resume, enforce price sanity/collar on reduce_only, and upgrade AST layer test with dynamic-import detection allowlisting jsonable.py:85.
- **Goals 摘要**：
  - **G1**：Close post-load live safety bypasses and live QUANTFLOW_ARTIFACT_HMAC_KEY load_config() crash（验证：`pytest --no-cov tests/unit/test_qi_w0_security_config.py && Guard B -Mode enforce -Wave QI-W0 (W0-01..W0-05, W0-10)`）
  - **G2**：Add QUANTFLOW_ARTIFACT_HMAC_KEY to CWE-532 redaction without adding obsolete RECONCILIATION_SECRET_KEY（验证：`pytest --no-cov tests/unit/test_qi_w0_security_config.py && Guard B -Mode enforce -Wave QI-W0 (W0-06)`）
  - **G3**：Enforce fail-closed audit chain resume and reduce_only price collar/sanity in L5 hard guard（验证：`pytest --no-cov tests/unit/test_qi_w0_security_config.py tests/unit/test_w1_pr3_wal_hardguard_audit_chaos.py && Guard B -Mode enforce -Wave QI-W0 (W0-07, W0-08)`）
  - **G4**：Upgrade AST architecture gate to block unallowlisted dynamic imports while allowlisting jsonable.py:85（验证：`python -m mypy quantflow tests && pytest tests/unit/test_architecture_layers.py --no-cov && pytest tests --cov=quantflow --cov-branch --cov-fail-under=100 && Guard A + Guard B QI-W0`）
- **完成定义（Definition of Done）**：All QI-W0 goals G1-G4 verified: Guard A exits 0 on HEAD constraints (pragma<=27, 5/5 frozen docs, 8/8 user paths), Guard B -Mode enforce -Wave QI-W0 exits 0 (10/10 probes green), ruff check/format + mypy quantflow tests + pytest --cov=quantflow --cov-branch --cov-fail-under=100 pass, and independent cross-provider Dual-Verdict review passes.

**1. Session 创建与步骤链引导（Windows PowerShell 单行紧凑 JSON）**：

```powershell
$ErrorActionPreference = 'Stop'
$SessionId = 'qi-w0-security-config-foundation'
$Objective = 'Close post-v0.12.0 Layer-0 security/config wiring holes: enable _StrictModel(validate_assignment=True) and expand _validate_live_safety(), add QUANTFLOW_ARTIFACT_HMAC_KEY to BOTH _OPERATIONAL_ENV_VARS and SECRET_ENV_NAMES (fixing live load_config crash without polluting code with obsolete RECONCILIATION_SECRET_KEY), enforce fail-closed verify_chain() on audit resume, enforce price sanity/collar on reduce_only, and upgrade AST layer test with dynamic-import detection allowlisting jsonable.py:85.'
$DoD = 'All QI-W0 goals G1-G4 verified: Guard A exits 0 on HEAD constraints (pragma<=27, 5/5 frozen docs, 8/8 user paths), Guard B -Mode enforce -Wave QI-W0 exits 0 (10/10 probes green), ruff check/format + mypy quantflow tests + pytest --cov=quantflow --cov-branch --cov-fail-under=100 pass, and independent cross-provider Dual-Verdict review passes.'
$BoundaryJson = @'
{"in_scope":["quantflow/common/config.py","quantflow/common/redaction.py","quantflow/common/audit.py","quantflow/execution/pretrade_guard.py","quantflow/cli/main.py","quantflow/web/session_manager.py","tests/unit/test_architecture_layers.py","tests/unit/test_qi_w0_security_config.py"],"out_of_scope":["AGENTS.md","CLAUDE.md","scripts/kol_export_loop.ps1","scripts/kol_near_realtime_tick.ps1","scripts/kol_notify_watch_folder.ps1","scripts/kol_on_notify_pull.ps1",".codegraph/","wiki/","docs/research/README.md","docs/research/Candidate-Baseline-0.md","docs/research/Candidate-Baseline-3.md","docs/research/Candidate-Baseline-4.md","docs/research/Candidate-Baseline-5.md","quantflow/strategy/","quantflow/signal/","frontend/","docs/operations-guide.md","NEVER add obsolete RECONCILIATION_SECRET_KEY to Python code","NO PTP hardware, physical WORM, K8s, Redis, or Rust rewrite"],"constraints":["Strict 6-layer unidirectional dependency DAG (L0..L8) with jsonable.py:85 as the sole allowlisted dynamic import","Preserve fail_under=100 + branch=true coverage and strict pragma<=27, type_ignore<=3, noqa<=4 ratchets","Zero modification to the 8 uncommitted user paths and 5 ADR-0001 frozen research baseline docs","Use --no-cov for targeted pytest subsets; run full --cov=quantflow --cov-branch --cov-fail-under=100 only on full tests/unit exit gate"],"definition_of_done":"All QI-W0 goals G1-G4 verified: Guard A exits 0 on HEAD constraints (pragma<=27, 5/5 frozen docs, 8/8 user paths), Guard B -Mode enforce -Wave QI-W0 exits 0 (10/10 probes green), ruff check/format + mypy quantflow tests + pytest --cov=quantflow --cov-branch --cov-fail-under=100 pass, and independent cross-provider Dual-Verdict review passes."}
'@
$GoalsJson = @'
[{"id":"G1","goal":"Close post-load live safety bypasses and live QUANTFLOW_ARTIFACT_HMAC_KEY load_config() crash","boundary":"quantflow/common/config.py, quantflow/cli/main.py, quantflow/web/session_manager.py","done_when":"_StrictModel sets validate_assignment=True, _validate_live_safety enforces risk.hard_limits.enabled + exchange_health.enabled + non-empty state.audit_log_path, QUANTFLOW_ARTIFACT_HMAC_KEY is in _OPERATIONAL_ENV_VARS, and CLI/Web avoid raw post-load execution.mode bypass","evidence":"pytest --no-cov tests/unit/test_qi_w0_security_config.py && Guard B -Mode enforce -Wave QI-W0 (W0-01..W0-05, W0-10)","lifecycle":["ew-analyze","ew-plan","ew-execute","ew-verify","ew-review"],"status":"pending"},{"id":"G2","goal":"Add QUANTFLOW_ARTIFACT_HMAC_KEY to CWE-532 redaction without adding obsolete RECONCILIATION_SECRET_KEY","boundary":"quantflow/common/redaction.py","done_when":"QUANTFLOW_ARTIFACT_HMAC_KEY is present in SECRET_ENV_NAMES and scrubbed by redact_secrets(), while obsolete RECONCILIATION_SECRET_KEY remains absent from Python code","evidence":"pytest --no-cov tests/unit/test_qi_w0_security_config.py && Guard B -Mode enforce -Wave QI-W0 (W0-06)","lifecycle":["ew-plan","ew-execute","ew-verify","ew-review"],"status":"pending"},{"id":"G3","goal":"Enforce fail-closed audit chain resume and reduce_only price collar/sanity in L5 hard guard","boundary":"quantflow/common/audit.py, quantflow/execution/pretrade_guard.py","done_when":"HashChainedAuditSink._resume_from_disk() runs verify_chain() fail-closed raising on tampered JSONL, and GatewayPreTradeGuard validates price sanity/collar even when reduce_only=True","evidence":"pytest --no-cov tests/unit/test_qi_w0_security_config.py tests/unit/test_w1_pr3_wal_hardguard_audit_chaos.py && Guard B -Mode enforce -Wave QI-W0 (W0-07, W0-08)","lifecycle":["ew-plan","ew-execute","ew-verify","ew-review"],"status":"pending"},{"id":"G4","goal":"Upgrade AST architecture gate to block unallowlisted dynamic imports while allowlisting jsonable.py:85","boundary":"tests/unit/test_architecture_layers.py","done_when":"test_architecture_layers.py inspects importlib.import_module and __import__ across quantflow/ with explicit jsonable.py:85 allowlist, and full suite hits 100% branch coverage","evidence":"python -m mypy quantflow tests && pytest tests/unit/test_architecture_layers.py --no-cov && pytest tests --cov=quantflow --cov-branch --cov-fail-under=100 && Guard A + Guard B QI-W0","lifecycle":["ew-execute","ew-verify","ew-review"],"status":"pending"}]
'@
evolve search 'QuantFlow quasi-institutional governance constraints' --mode context
evolve session create $Objective --id $SessionId --definition-of-done $DoD --boundary-contract $BoundaryJson --goals $GoalsJson --auto --goal-mode
evolve session step add --session $SessionId --step-id 'step-1-analyze' --command 'ew-analyze' --arg 'Audit QI-W0 security and strict-config wiring holes in config.py:17,395,473, redaction.py:25, audit.py:218, pretrade_guard.py:148, cli/main.py:1089, session_manager.py:205, and test_architecture_layers.py:57' --stage 'analyze' --goal-ref 'G1' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-2-plan' --command 'ew-plan' --stage 'plan' --goal-ref 'G1' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-3-execute-core' --command 'ew-execute' --stage 'execute' --goal-ref 'G2' --decision-ref 'post-execute' --retry-max 3
evolve session step add --session $SessionId --step-id 'reground-1' --decision-only --decision-ref 'post-reground-1'
evolve session step add --session $SessionId --step-id 'step-4-execute-hardening' --command 'ew-execute' --stage 'execute' --goal-ref 'G3' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-5-verify' --command 'ew-verify' --stage 'verify' --goal-ref 'G4' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-6-review' --command 'ew-review' --arg 'current-execution' --stage 'review' --goal-ref 'G4' --decision-ref 'post-review' --retry-max 3
evolve session step add --session $SessionId --step-id 'reground-2' --decision-only --decision-ref 'post-reground-2'
evolve session step add --session $SessionId --step-id 'step-7-auto-test' --command 'ew-auto-test' --stage 'auto-test' --goal-ref 'G4' --retry-max 3
evolve session step add --session $SessionId --step-id 'goal-audit' --decision-only --decision-ref 'post-goal-audit'
evolve session step add --session $SessionId --step-id 'session-complete' --decision-only --decision-ref 'post-execution'
```

**2. 决策门控制命令（`evolve run decide` — 含 `--confidence` 与合法 `--target-step`）**：

```powershell
$ErrorActionPreference = 'Stop'
$SessionId = 'qi-w0-security-config-foundation'
# 1. Proceed after every-3-step reground (CONFIDENCE >= 60, zero boundary drift)
evolve run decide 'post-reground-1' --session $SessionId --verdict proceed --confidence 88 --evidence 'Guard A exit 0 + targeted pytest green' --summary 'QI wave reground-1 clean'
# 2. Fix loop back to concrete valid step-id when a probe or review fails
evolve run decide 'post-review' --session $SessionId --verdict fix --confidence 55 --target-step 'step-3-execute-core' --evidence 'Guard B probe failure' --summary 'Reopen core execution to close failing behavioral probe'
# 3. Mandatory escalate on REGROUND_HALT or CONFIDENCE < 60 without local fix
evolve run decide 'post-reground-2' --session $SessionId --verdict escalate --confidence 45 --evidence 'Spec conflict / retry exhaustion' --summary 'Escalate to human operator before proceeding'
# 4. Final Goal Audit & Session Complete (only after Guard A=0, Guard B=0, Dual-Verdict=PASS, cov100=PASS)
evolve run decide 'post-goal-audit' --session $SessionId --verdict proceed --confidence 95 --evidence 'All G1-G4 done_when + Guard B green' --summary 'All wave goals satisfied'
evolve run decide 'post-execution' --session $SessionId --verdict proceed --confidence 95 --evidence 'Full pytest cov100 + Dual-Verdict PASS' --summary 'Close wave session'
evolve session complete --session $SessionId
```

**3. 跨供应商独立只读 Dual-Verdict（Antigravity / Claude Code 宿主：`agy` + `codex`）**：

```powershell
$ErrorActionPreference = 'Stop'
$CodePrompt = 'Read-only independent code-diff audit for QI-W0 (qi-w0-security-config-foundation): verify 6-layer DAG (L0..L8), zero bypasses of live safety/redaction/audit/TCA/ML contracts, zero modification of the 8 user non-touch paths or 5 ADR-0001 frozen research docs. Return PASS/FAIL with file:line evidence.'
$TestPrompt = 'Read-only independent test & anti-Goodhart audit for QI-W0 (qi-w0-security-config-foundation): verify zero empty-assertion or assert-True-only tests, zero pragma/type-ignore/noqa creep, real behavioral coverage of W0-01..W0-10 (10 probes), and 100% branch coverage integrity. Return PASS/FAIL with file:line evidence.'
evolve agent exec $CodePrompt --to agy --mode analysis --model gemini-helium-xhigh
evolve agent exec $TestPrompt --to codex --mode analysis
```

**4. 跨供应商独立只读 Dual-Verdict（Codex 宿主专用：`agy` + `claude`，严格零 `--to codex` 自审）**：

```powershell
$ErrorActionPreference = 'Stop'
$CodePrompt = 'Read-only independent code-diff audit for QI-W0 (qi-w0-security-config-foundation): verify 6-layer DAG (L0..L8), zero bypasses of live safety/redaction/audit/TCA/ML contracts, zero modification of the 8 user non-touch paths or 5 ADR-0001 frozen research docs. Return PASS/FAIL with file:line evidence.'
$TestPrompt = 'Read-only independent test & anti-Goodhart audit for QI-W0 (qi-w0-security-config-foundation): verify zero empty-assertion or assert-True-only tests, zero pragma/type-ignore/noqa creep, real behavioral coverage of W0-01..W0-10 (10 probes), and 100% branch coverage integrity. Return PASS/FAIL with file:line evidence.'
evolve agent exec $CodePrompt --to agy --mode analysis --model gemini-helium-xhigh
evolve agent exec $TestPrompt --to claude --mode analysis
```

#### QI-W1 — `qi-w1-quant-tca-ml-governance`

- **波次目标**：Eliminate all post-v0.12.0 Quant/TCA/ML behavioral gaps: fail-closed 0-fill IS (INSUFFICIENT_SAMPLE) + require_implementation_shortfall prod wiring, non-Gaussian Lo DSR skew/kurtosis/returns + dsr.py:167 >=0.95 alignment + Model-5 slippage/funding/IS + MinTRL/CSCV-PBO<=0.25, unit-pure OI & causal cleaner banning interpolate, ml_ensemble purge_bars>0, ai_training tail-NaN drop & real pipeline_dag_hash, CLI canonical training/signed manifest, live on_bar evaluate_drift wiring + ESMA cumulative recalibration guard, ModelArtifactLoader require_hmac=True + CalibratedClassifierCV/Pipeline attribution unwrapping, and behavioral ML Test Score >3.5/7.0.
- **Goals 摘要**：
  - **G1**：Seal 0-fill Implementation Shortfall fake pass and wire require_implementation_shortfall into promotion cost gate（验证：`pytest --no-cov tests/unit/test_qi_w1_quant_tca_ml.py tests/unit/test_w2_pr1_fidelity_and_is.py && Guard B -Mode enforce -Wave QI-W1 (W1-01, W1-02, W1-06)`）
  - **G2**：Upgrade DSR/MinTRL/CSCV-PBO/Model-5 statistical gates and causal PIT data contracts（验证：`pytest --no-cov tests/unit/test_qi_w1_quant_tca_ml.py tests/unit/test_w2_pr3_stat_gates_golden.py tests/unit/test_w1_pr2_canonical_pit_data.py && Guard B -Mode enforce -Wave QI-W1 (W1-03..W1-05, W1-07..W1-09)`）
  - **G3**：Wire live on_bar drift monitoring, purge_bars>0, causal AI training, signed CLI manifests, and unwrapped HMAC artifacts（验证：`pytest --no-cov tests/unit/test_qi_w1_quant_tca_ml.py tests/unit/test_w3_pr1_drift_artifacts_trust.py && Guard B -Mode enforce -Wave QI-W1 (W1-10..W1-15)`）
  - **G4**：Enforce ESMA cumulative recalibration drift guard and behavioral Google ML Test Score >3.5/7.0 CI gate（验证：`python scripts/ml_test_score_gate.py && python -m mypy quantflow tests && pytest tests --cov=quantflow --cov-branch --cov-fail-under=100 && Guard A + Guard B QI-W1`）
- **完成定义（Definition of Done）**：All QI-W1 goals G1-G4 verified: Guard A exits 0, Guard B -Mode enforce -Wave QI-W1 exits 0 (16/16 probes green), behavioral ml_test_score_gate.py >3.5/7.0 passes, ruff + mypy quantflow tests + full pytest --cov=quantflow --cov-branch --cov-fail-under=100 pass, and cross-provider Dual-Verdict review passes.

**1. Session 创建与步骤链引导（Windows PowerShell 单行紧凑 JSON）**：

```powershell
$ErrorActionPreference = 'Stop'
$SessionId = 'qi-w1-quant-tca-ml-governance'
$Objective = 'Eliminate all post-v0.12.0 Quant/TCA/ML behavioral gaps: fail-closed 0-fill IS (INSUFFICIENT_SAMPLE) + require_implementation_shortfall prod wiring, non-Gaussian Lo DSR skew/kurtosis/returns + dsr.py:167 >=0.95 alignment + Model-5 slippage/funding/IS + MinTRL/CSCV-PBO<=0.25, unit-pure OI & causal cleaner banning interpolate, ml_ensemble purge_bars>0, ai_training tail-NaN drop & real pipeline_dag_hash, CLI canonical training/signed manifest, live on_bar evaluate_drift wiring + ESMA cumulative recalibration guard, ModelArtifactLoader require_hmac=True + CalibratedClassifierCV/Pipeline attribution unwrapping, and behavioral ML Test Score >3.5/7.0.'
$DoD = 'All QI-W1 goals G1-G4 verified: Guard A exits 0, Guard B -Mode enforce -Wave QI-W1 exits 0 (16/16 probes green), behavioral ml_test_score_gate.py >3.5/7.0 passes, ruff + mypy quantflow tests + full pytest --cov=quantflow --cov-branch --cov-fail-under=100 pass, and cross-provider Dual-Verdict review passes.'
$BoundaryJson = @'
{"in_scope":["quantflow/common/tca_models.py","quantflow/common/feature_protocol.py","quantflow/common/ml_governance.py","quantflow/data/cleaner.py","quantflow/indicators/meta_features.py","quantflow/strategy/research/tca_is.py","quantflow/strategy/validation/dsr.py","quantflow/strategy/validation/gate.py","quantflow/strategy/validation/cost_fidelity.py","quantflow/strategy/validation/pbo.py","quantflow/strategy/validation/barriers.py","quantflow/strategy/validation/quant_contracts.py","quantflow/strategy/ai_training.py","quantflow/strategy/model_artifact.py","quantflow/strategy/drift_monitor.py","quantflow/strategy/templates/ml_ensemble.py","quantflow/strategy/templates/ai_factor_strategy.py","quantflow/cli/main.py","scripts/ml_test_score_gate.py","tests/unit/test_qi_w1_quant_tca_ml.py"],"out_of_scope":["AGENTS.md","CLAUDE.md","scripts/kol_export_loop.ps1","scripts/kol_near_realtime_tick.ps1","scripts/kol_notify_watch_folder.ps1","scripts/kol_on_notify_pull.ps1",".codegraph/","wiki/","docs/research/README.md","docs/research/Candidate-Baseline-0.md","docs/research/Candidate-Baseline-3.md","docs/research/Candidate-Baseline-4.md","docs/research/Candidate-Baseline-5.md","quantflow/signal/","quantflow/trading/","quantflow/strategy/model_registry.py","quantflow/strategy/validation/promotion_fsm.py","quantflow/web/","frontend/","docker/","docs/operations-guide.md","ZERO unattended online ML auto-retraining"],"constraints":["Disjoint write ownership from parallel QI-W2 (zero shared edited files)","All models emit structured Signal/Intent only — never direct order submission","Preserve L0..L8 dependency hierarchy, fail_under=100 + branch=true, pragma<=27, and 5/5 ADR-0001 frozen research docs","Never use substring grep ('def test_') in scripts/ml_test_score_gate.py — enforce AST/behavioral verification >3.5/7.0"],"definition_of_done":"All QI-W1 goals G1-G4 verified: Guard A exits 0, Guard B -Mode enforce -Wave QI-W1 exits 0 (16/16 probes green), behavioral ml_test_score_gate.py >3.5/7.0 passes, ruff + mypy quantflow tests + full pytest --cov=quantflow --cov-branch --cov-fail-under=100 pass, and cross-provider Dual-Verdict review passes."}
'@
$GoalsJson = @'
[{"id":"G1","goal":"Seal 0-fill Implementation Shortfall fake pass and wire require_implementation_shortfall into promotion cost gate","boundary":"quantflow/common/tca_models.py, quantflow/strategy/research/tca_is.py, quantflow/strategy/validation/cost_fidelity.py, quantflow/strategy/validation/quant_contracts.py","done_when":"ISDiagnosticBand defines INSUFFICIENT_SAMPLE, compute_implementation_shortfall([]) returns INSUFFICIENT_SAMPLE with blocks_live_promotion=True, and assert_promotion_cost_ready invokes require_implementation_shortfall","evidence":"pytest --no-cov tests/unit/test_qi_w1_quant_tca_ml.py tests/unit/test_w2_pr1_fidelity_and_is.py && Guard B -Mode enforce -Wave QI-W1 (W1-01, W1-02, W1-06)","lifecycle":["ew-analyze","ew-plan","ew-execute","ew-verify","ew-review"],"status":"pending"},{"id":"G2","goal":"Upgrade DSR/MinTRL/CSCV-PBO/Model-5 statistical gates and causal PIT data contracts","boundary":"quantflow/strategy/validation/{dsr,gate,pbo,barriers}.py, quantflow/data/cleaner.py, quantflow/common/feature_protocol.py, quantflow/indicators/meta_features.py","done_when":"dsr.py:167 uses >=0.95, gate.py forwards Lo DSR skew/kurtosis/returns + Model-5 slippage/funding/IS + enforces require_min_trl=True & CSCV-PBO<=0.25, cleaner.py bans fill_method=interpolate, and OpenInterestFeatures uses unit-pure OI","evidence":"pytest --no-cov tests/unit/test_qi_w1_quant_tca_ml.py tests/unit/test_w2_pr3_stat_gates_golden.py tests/unit/test_w1_pr2_canonical_pit_data.py && Guard B -Mode enforce -Wave QI-W1 (W1-03..W1-05, W1-07..W1-09)","lifecycle":["ew-plan","ew-execute","ew-verify","ew-review"],"status":"pending"},{"id":"G3","goal":"Wire live on_bar drift monitoring, purge_bars>0, causal AI training, signed CLI manifests, and unwrapped HMAC artifacts","boundary":"quantflow/strategy/templates/{ml_ensemble,ai_factor_strategy}.py, quantflow/strategy/{ai_training,model_artifact}.py, quantflow/cli/main.py","done_when":"on_bar() calls evaluate_drift() in both strategies, ml_ensemble purge_bars>0, ai_training drops tail NaN labels and requires real pipeline_dag_hash, CLI ai train/register uses CanonicalFeaturePipeline + saves signed artifact_manifest, and ModelArtifactLoader defaults require_hmac=True while unwrapping Pipeline/CalibratedClassifierCV attributions","evidence":"pytest --no-cov tests/unit/test_qi_w1_quant_tca_ml.py tests/unit/test_w3_pr1_drift_artifacts_trust.py && Guard B -Mode enforce -Wave QI-W1 (W1-10..W1-15)","lifecycle":["ew-plan","ew-execute","ew-verify","ew-review"],"status":"pending"},{"id":"G4","goal":"Enforce ESMA cumulative recalibration drift guard and behavioral Google ML Test Score >3.5/7.0 CI gate","boundary":"quantflow/common/ml_governance.py, quantflow/strategy/drift_monitor.py, scripts/ml_test_score_gate.py","done_when":"EsmaRecalibrationGuard enforces 30d cumulative PSI/param-L2/cadence ceilings, ml_test_score_gate.py eliminates substring 'def test_' grep for AST/behavioral verification with floor >3.5/7.0, and full test suite passes 100% branch coverage","evidence":"python scripts/ml_test_score_gate.py && python -m mypy quantflow tests && pytest tests --cov=quantflow --cov-branch --cov-fail-under=100 && Guard A + Guard B QI-W1","lifecycle":["ew-execute","ew-verify","ew-review"],"status":"pending"}]
'@
evolve search 'QuantFlow quasi-institutional governance constraints' --mode context
evolve session create $Objective --id $SessionId --definition-of-done $DoD --boundary-contract $BoundaryJson --goals $GoalsJson --auto --goal-mode
evolve session step add --session $SessionId --step-id 'step-1-analyze' --command 'ew-analyze' --arg 'Audit QI-W1 Quant/TCA/ML defects across tca_is.py:87,101-102, gate.py:61,67-69,158-167,278, dsr.py:167, cost_fidelity.py:376, cleaner.py:76, meta_features.py:88, ml_ensemble.py:47,138,165, ai_factor_strategy.py:152,186, ai_training.py:269,348, model_artifact.py:161,269, cli/main.py:1451,1465,1559, and ml_test_score_gate.py:427' --stage 'analyze' --goal-ref 'G1' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-2-plan' --command 'ew-plan' --stage 'plan' --goal-ref 'G1' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-3-execute-core' --command 'ew-execute' --stage 'execute' --goal-ref 'G2' --decision-ref 'post-execute' --retry-max 3
evolve session step add --session $SessionId --step-id 'reground-1' --decision-only --decision-ref 'post-reground-1'
evolve session step add --session $SessionId --step-id 'step-4-execute-hardening' --command 'ew-execute' --stage 'execute' --goal-ref 'G3' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-5-verify' --command 'ew-verify' --stage 'verify' --goal-ref 'G4' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-6-review' --command 'ew-review' --arg 'current-execution' --stage 'review' --goal-ref 'G4' --decision-ref 'post-review' --retry-max 3
evolve session step add --session $SessionId --step-id 'reground-2' --decision-only --decision-ref 'post-reground-2'
evolve session step add --session $SessionId --step-id 'step-7-auto-test' --command 'ew-auto-test' --stage 'auto-test' --goal-ref 'G4' --retry-max 3
evolve session step add --session $SessionId --step-id 'goal-audit' --decision-only --decision-ref 'post-goal-audit'
evolve session step add --session $SessionId --step-id 'session-complete' --decision-only --decision-ref 'post-execution'
```

**2. 决策门控制命令（`evolve run decide` — 含 `--confidence` 与合法 `--target-step`）**：

```powershell
$ErrorActionPreference = 'Stop'
$SessionId = 'qi-w1-quant-tca-ml-governance'
# 1. Proceed after every-3-step reground (CONFIDENCE >= 60, zero boundary drift)
evolve run decide 'post-reground-1' --session $SessionId --verdict proceed --confidence 88 --evidence 'Guard A exit 0 + targeted pytest green' --summary 'QI wave reground-1 clean'
# 2. Fix loop back to concrete valid step-id when a probe or review fails
evolve run decide 'post-review' --session $SessionId --verdict fix --confidence 55 --target-step 'step-3-execute-core' --evidence 'Guard B probe failure' --summary 'Reopen core execution to close failing behavioral probe'
# 3. Mandatory escalate on REGROUND_HALT or CONFIDENCE < 60 without local fix
evolve run decide 'post-reground-2' --session $SessionId --verdict escalate --confidence 45 --evidence 'Spec conflict / retry exhaustion' --summary 'Escalate to human operator before proceeding'
# 4. Final Goal Audit & Session Complete (only after Guard A=0, Guard B=0, Dual-Verdict=PASS, cov100=PASS)
evolve run decide 'post-goal-audit' --session $SessionId --verdict proceed --confidence 95 --evidence 'All G1-G4 done_when + Guard B green' --summary 'All wave goals satisfied'
evolve run decide 'post-execution' --session $SessionId --verdict proceed --confidence 95 --evidence 'Full pytest cov100 + Dual-Verdict PASS' --summary 'Close wave session'
evolve session complete --session $SessionId
```

**3. 跨供应商独立只读 Dual-Verdict（Antigravity / Claude Code 宿主：`agy` + `codex`）**：

```powershell
$ErrorActionPreference = 'Stop'
$CodePrompt = 'Read-only independent code-diff audit for QI-W1 (qi-w1-quant-tca-ml-governance): verify 6-layer DAG (L0..L8), zero bypasses of live safety/redaction/audit/TCA/ML contracts, zero modification of the 8 user non-touch paths or 5 ADR-0001 frozen research docs. Return PASS/FAIL with file:line evidence.'
$TestPrompt = 'Read-only independent test & anti-Goodhart audit for QI-W1 (qi-w1-quant-tca-ml-governance): verify zero empty-assertion or assert-True-only tests, zero pragma/type-ignore/noqa creep, real behavioral coverage of W1-01..W1-16 (16 probes), and 100% branch coverage integrity. Return PASS/FAIL with file:line evidence.'
evolve agent exec $CodePrompt --to agy --mode analysis --model gemini-helium-xhigh
evolve agent exec $TestPrompt --to codex --mode analysis
```

**4. 跨供应商独立只读 Dual-Verdict（Codex 宿主专用：`agy` + `claude`，严格零 `--to codex` 自审）**：

```powershell
$ErrorActionPreference = 'Stop'
$CodePrompt = 'Read-only independent code-diff audit for QI-W1 (qi-w1-quant-tca-ml-governance): verify 6-layer DAG (L0..L8), zero bypasses of live safety/redaction/audit/TCA/ML contracts, zero modification of the 8 user non-touch paths or 5 ADR-0001 frozen research docs. Return PASS/FAIL with file:line evidence.'
$TestPrompt = 'Read-only independent test & anti-Goodhart audit for QI-W1 (qi-w1-quant-tca-ml-governance): verify zero empty-assertion or assert-True-only tests, zero pragma/type-ignore/noqa creep, real behavioral coverage of W1-01..W1-16 (16 probes), and 100% branch coverage integrity. Return PASS/FAIL with file:line evidence.'
evolve agent exec $CodePrompt --to agy --mode analysis --model gemini-helium-xhigh
evolve agent exec $TestPrompt --to claude --mode analysis
```

#### QI-W2 — `qi-w2-portfolio-canary-replay`

- **波次目标**：Deliver Quasi-Institutional portfolio capital governance and non-bypassable canary lifecycle: typed PendingReservationLedger + SleeveRegistry + CVaRConstraintRepairer, per-sleeve/symbol risk pause isolation, strict 4-stage PromotionGateFSM (no STAGE_1_CONFORMANCE skip, 28-56d shadow soak, ML Test Score >=3.5, DualHumanApproval cryptographic sign-off, Blue/Green handover & hysteresis rollback), auto-wired WAL/Audit/clock-drift/probe_half_open/reconcile_wal_inflight/retire_on_rollback in production TradingSession, Replay-as-Runtime-Mode determinism in replay.py, and RTS 6 algo_inventory.yaml.
- **Goals 摘要**：
  - **G1**：Implement PendingReservationLedger, typed SleeveRegistry, CVaRConstraintRepairer, and per-sleeve risk pause isolation（验证：`pytest --no-cov tests/unit/test_qi_w2_portfolio_canary_replay.py tests/unit/test_w0_pr3_risk_engine_hardening.py && Guard B -Mode enforce -Wave QI-W2 (W2-01..W2-03)`）
  - **G2**：Harden 4-stage PromotionGateFSM with STAGE_1_CONFORMANCE enforcement, 28-56d soak, cryptographic DualHumanApproval, and Blue/Green hysteresis rollback（验证：`pytest --no-cov tests/unit/test_qi_w2_portfolio_canary_replay.py tests/unit/test_w3_pr6_promotion_fsm_and_ml_score.py && Guard B -Mode enforce -Wave QI-W2 (W2-04..W2-06, W2-09)`）
  - **G3**：Auto-wire WAL, HashChainedAuditSink, clock drift, half-open exchange probe, WAL reconciliation, and deterministic Replay-as-Runtime-Mode（验证：`pytest --no-cov tests/unit/test_qi_w2_portfolio_canary_replay.py tests/unit/test_paper_replay.py tests/unit/test_w1_pr1_deterministic_kernel.py && Guard B -Mode enforce -Wave QI-W2 (W2-07, W2-08, W2-10)`）
  - **G4**：Publish machine-readable RTS 6 Algorithm Inventory and close QI-W2 full-suite 100% branch coverage（验证：`python -m mypy quantflow tests && pytest tests --cov=quantflow --cov-branch --cov-fail-under=100 && Guard A + Guard B QI-W2 (W2-11)`）
- **完成定义（Definition of Done）**：All QI-W2 goals G1-G4 verified: Guard A exits 0, Guard B -Mode enforce -Wave QI-W2 exits 0 (11/11 probes green), ruff + mypy quantflow tests + full pytest --cov=quantflow --cov-branch --cov-fail-under=100 pass, and cross-provider Dual-Verdict review passes.

**1. Session 创建与步骤链引导（Windows PowerShell 单行紧凑 JSON）**：

```powershell
$ErrorActionPreference = 'Stop'
$SessionId = 'qi-w2-portfolio-canary-replay'
$Objective = 'Deliver Quasi-Institutional portfolio capital governance and non-bypassable canary lifecycle: typed PendingReservationLedger + SleeveRegistry + CVaRConstraintRepairer, per-sleeve/symbol risk pause isolation, strict 4-stage PromotionGateFSM (no STAGE_1_CONFORMANCE skip, 28-56d shadow soak, ML Test Score >=3.5, DualHumanApproval cryptographic sign-off, Blue/Green handover & hysteresis rollback), auto-wired WAL/Audit/clock-drift/probe_half_open/reconcile_wal_inflight/retire_on_rollback in production TradingSession, Replay-as-Runtime-Mode determinism in replay.py, and RTS 6 algo_inventory.yaml.'
$DoD = 'All QI-W2 goals G1-G4 verified: Guard A exits 0, Guard B -Mode enforce -Wave QI-W2 exits 0 (11/11 probes green), ruff + mypy quantflow tests + full pytest --cov=quantflow --cov-branch --cov-fail-under=100 pass, and cross-provider Dual-Verdict review passes.'
$BoundaryJson = @'
{"in_scope":["quantflow/common/portfolio_governance.py","quantflow/common/promotion_governance.py","quantflow/signal/risk_engine.py","quantflow/signal/portfolio.py","quantflow/signal/book_risk_budget.py","quantflow/strategy/validation/promotion_fsm.py","quantflow/strategy/model_registry.py","quantflow/trading/session.py","quantflow/trading/replay.py","quantflow/config/default.yaml","quantflow/config/algo_inventory.yaml","tests/unit/test_qi_w2_portfolio_canary_replay.py"],"out_of_scope":["AGENTS.md","CLAUDE.md","scripts/kol_export_loop.ps1","scripts/kol_near_realtime_tick.ps1","scripts/kol_notify_watch_folder.ps1","scripts/kol_on_notify_pull.ps1",".codegraph/","wiki/","docs/research/README.md","docs/research/Candidate-Baseline-0.md","docs/research/Candidate-Baseline-3.md","docs/research/Candidate-Baseline-4.md","docs/research/Candidate-Baseline-5.md","quantflow/strategy/research/","quantflow/strategy/templates/","quantflow/strategy/ai_training.py","quantflow/strategy/model_artifact.py","quantflow/strategy/drift_monitor.py","quantflow/cli/","quantflow/web/","frontend/","docker/"],"constraints":["Disjoint write ownership from parallel QI-W1 (zero shared edited files)","No live promotion without verified Stage-2 28-56d soak and cryptographic DualHumanApproval","Preserve L0..L8 dependency hierarchy, fail_under=100 + branch=true, pragma<=27, and 5/5 ADR-0001 frozen research docs","Use clock.monotonic_s() (never non-existent monotonic_ns) and wal.log_intent()/list_inflight()"],"definition_of_done":"All QI-W2 goals G1-G4 verified: Guard A exits 0, Guard B -Mode enforce -Wave QI-W2 exits 0 (11/11 probes green), ruff + mypy quantflow tests + full pytest --cov=quantflow --cov-branch --cov-fail-under=100 pass, and cross-provider Dual-Verdict review passes."}
'@
$GoalsJson = @'
[{"id":"G1","goal":"Implement PendingReservationLedger, typed SleeveRegistry, CVaRConstraintRepairer, and per-sleeve risk pause isolation","boundary":"quantflow/common/portfolio_governance.py, quantflow/signal/{risk_engine,portfolio,book_risk_budget}.py, quantflow/trading/session.py","done_when":"RiskEngine uses typed SleeveRegistry (removing substring _infer_sleeve), PendingReservationLedger tracks cross-symbol/cross-sleeve notional, CVaRConstraintRepairer repairs over-limit intents, and sibling sleeves are isolated from single-symbol funding pauses","evidence":"pytest --no-cov tests/unit/test_qi_w2_portfolio_canary_replay.py tests/unit/test_w0_pr3_risk_engine_hardening.py && Guard B -Mode enforce -Wave QI-W2 (W2-01..W2-03)","lifecycle":["ew-analyze","ew-plan","ew-execute","ew-verify","ew-review"],"status":"pending"},{"id":"G2","goal":"Harden 4-stage PromotionGateFSM with STAGE_1_CONFORMANCE enforcement, 28-56d soak, cryptographic DualHumanApproval, and Blue/Green hysteresis rollback","boundary":"quantflow/common/promotion_governance.py, quantflow/strategy/validation/promotion_fsm.py, quantflow/strategy/model_registry.py, quantflow/config/default.yaml","done_when":"ModelRegistry defaults require_human_approval=True, transitions register() into STAGE_1_CONFORMANCE, DualHumanApproval verifies two distinct HMAC signatures (rejecting .strip() stubs), min_paper_days>=28.0, min_score_floor>=3.5, and retire_on_rollback has live production caller","evidence":"pytest --no-cov tests/unit/test_qi_w2_portfolio_canary_replay.py tests/unit/test_w3_pr6_promotion_fsm_and_ml_score.py && Guard B -Mode enforce -Wave QI-W2 (W2-04..W2-06, W2-09)","lifecycle":["ew-plan","ew-execute","ew-verify","ew-review"],"status":"pending"},{"id":"G3","goal":"Auto-wire WAL, HashChainedAuditSink, clock drift, half-open exchange probe, WAL reconciliation, and deterministic Replay-as-Runtime-Mode","boundary":"quantflow/trading/session.py, quantflow/trading/replay.py","done_when":"TradingSession auto-wires SqliteOrderWal, HashChainedAuditSink, check_clock_drift, probe_half_open, and reconcile_wal_inflight; replay.py wires ReplayClock, DeterministicIdProvider, and deterministic_replay=True with bit-for-bit reproducibility","evidence":"pytest --no-cov tests/unit/test_qi_w2_portfolio_canary_replay.py tests/unit/test_paper_replay.py tests/unit/test_w1_pr1_deterministic_kernel.py && Guard B -Mode enforce -Wave QI-W2 (W2-07, W2-08, W2-10)","lifecycle":["ew-plan","ew-execute","ew-verify","ew-review"],"status":"pending"},{"id":"G4","goal":"Publish machine-readable RTS 6 Algorithm Inventory and close QI-W2 full-suite 100% branch coverage","boundary":"quantflow/config/algo_inventory.yaml, tests/unit/test_qi_w2_portfolio_canary_replay.py","done_when":"quantflow/config/algo_inventory.yaml declares owner/operator/venue/strategy_version/risk_limits/status for all active strategies and full suite passes 100% branch coverage","evidence":"python -m mypy quantflow tests && pytest tests --cov=quantflow --cov-branch --cov-fail-under=100 && Guard A + Guard B QI-W2 (W2-11)","lifecycle":["ew-execute","ew-verify","ew-review"],"status":"pending"}]
'@
evolve search 'QuantFlow quasi-institutional governance constraints' --mode context
evolve session create $Objective --id $SessionId --definition-of-done $DoD --boundary-contract $BoundaryJson --goals $GoalsJson --auto --goal-mode
evolve session step add --session $SessionId --step-id 'step-1-analyze' --command 'ew-analyze' --arg 'Audit QI-W2 portfolio/canary/replay wiring holes across risk_engine.py:55, session.py:124,592,985,1693, model_registry.py:72,163,284, promotion_fsm.py:66,75,168,200, config.py:139, replay.py:146,177-178,198,230-231, exchange_health.py:170, and reconciliation/engine.py:591' --stage 'analyze' --goal-ref 'G1' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-2-plan' --command 'ew-plan' --stage 'plan' --goal-ref 'G1' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-3-execute-core' --command 'ew-execute' --stage 'execute' --goal-ref 'G2' --decision-ref 'post-execute' --retry-max 3
evolve session step add --session $SessionId --step-id 'reground-1' --decision-only --decision-ref 'post-reground-1'
evolve session step add --session $SessionId --step-id 'step-4-execute-hardening' --command 'ew-execute' --stage 'execute' --goal-ref 'G3' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-5-verify' --command 'ew-verify' --stage 'verify' --goal-ref 'G4' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-6-review' --command 'ew-review' --arg 'current-execution' --stage 'review' --goal-ref 'G4' --decision-ref 'post-review' --retry-max 3
evolve session step add --session $SessionId --step-id 'reground-2' --decision-only --decision-ref 'post-reground-2'
evolve session step add --session $SessionId --step-id 'step-7-auto-test' --command 'ew-auto-test' --stage 'auto-test' --goal-ref 'G4' --retry-max 3
evolve session step add --session $SessionId --step-id 'goal-audit' --decision-only --decision-ref 'post-goal-audit'
evolve session step add --session $SessionId --step-id 'session-complete' --decision-only --decision-ref 'post-execution'
```

**2. 决策门控制命令（`evolve run decide` — 含 `--confidence` 与合法 `--target-step`）**：

```powershell
$ErrorActionPreference = 'Stop'
$SessionId = 'qi-w2-portfolio-canary-replay'
# 1. Proceed after every-3-step reground (CONFIDENCE >= 60, zero boundary drift)
evolve run decide 'post-reground-1' --session $SessionId --verdict proceed --confidence 88 --evidence 'Guard A exit 0 + targeted pytest green' --summary 'QI wave reground-1 clean'
# 2. Fix loop back to concrete valid step-id when a probe or review fails
evolve run decide 'post-review' --session $SessionId --verdict fix --confidence 55 --target-step 'step-3-execute-core' --evidence 'Guard B probe failure' --summary 'Reopen core execution to close failing behavioral probe'
# 3. Mandatory escalate on REGROUND_HALT or CONFIDENCE < 60 without local fix
evolve run decide 'post-reground-2' --session $SessionId --verdict escalate --confidence 45 --evidence 'Spec conflict / retry exhaustion' --summary 'Escalate to human operator before proceeding'
# 4. Final Goal Audit & Session Complete (only after Guard A=0, Guard B=0, Dual-Verdict=PASS, cov100=PASS)
evolve run decide 'post-goal-audit' --session $SessionId --verdict proceed --confidence 95 --evidence 'All G1-G4 done_when + Guard B green' --summary 'All wave goals satisfied'
evolve run decide 'post-execution' --session $SessionId --verdict proceed --confidence 95 --evidence 'Full pytest cov100 + Dual-Verdict PASS' --summary 'Close wave session'
evolve session complete --session $SessionId
```

**3. 跨供应商独立只读 Dual-Verdict（Antigravity / Claude Code 宿主：`agy` + `codex`）**：

```powershell
$ErrorActionPreference = 'Stop'
$CodePrompt = 'Read-only independent code-diff audit for QI-W2 (qi-w2-portfolio-canary-replay): verify 6-layer DAG (L0..L8), zero bypasses of live safety/redaction/audit/TCA/ML contracts, zero modification of the 8 user non-touch paths or 5 ADR-0001 frozen research docs. Return PASS/FAIL with file:line evidence.'
$TestPrompt = 'Read-only independent test & anti-Goodhart audit for QI-W2 (qi-w2-portfolio-canary-replay): verify zero empty-assertion or assert-True-only tests, zero pragma/type-ignore/noqa creep, real behavioral coverage of W2-01..W2-11 (11 probes), and 100% branch coverage integrity. Return PASS/FAIL with file:line evidence.'
evolve agent exec $CodePrompt --to agy --mode analysis --model gemini-helium-xhigh
evolve agent exec $TestPrompt --to codex --mode analysis
```

**4. 跨供应商独立只读 Dual-Verdict（Codex 宿主专用：`agy` + `claude`，严格零 `--to codex` 自审）**：

```powershell
$ErrorActionPreference = 'Stop'
$CodePrompt = 'Read-only independent code-diff audit for QI-W2 (qi-w2-portfolio-canary-replay): verify 6-layer DAG (L0..L8), zero bypasses of live safety/redaction/audit/TCA/ML contracts, zero modification of the 8 user non-touch paths or 5 ADR-0001 frozen research docs. Return PASS/FAIL with file:line evidence.'
$TestPrompt = 'Read-only independent test & anti-Goodhart audit for QI-W2 (qi-w2-portfolio-canary-replay): verify zero empty-assertion or assert-True-only tests, zero pragma/type-ignore/noqa creep, real behavioral coverage of W2-01..W2-11 (11 probes), and 100% branch coverage integrity. Return PASS/FAIL with file:line evidence.'
evolve agent exec $CodePrompt --to agy --mode analysis --model gemini-helium-xhigh
evolve agent exec $TestPrompt --to claude --mode analysis
```

#### QI-W3 — `qi-w3-station-trust-sre-ops`

- **波次目标**：Close Station UX, human-AI trust, 24x7 SRE Error Budget, and operational runbook/alerting gaps: bridge session.py:1037-1043 confidence_interval/top_attributions to execution.tsx:330-334, add exponential-backoff SSE reconnect in use-session-stream.ts:103,161, convert Override Rate ledger to rolling 30-day window + fsync + fail-closed chain verification & wire live override_rate_provider + server-side what_if_session + operator_id, implement 24x7 99.99% ErrorBudgetPolicy 3-tier release freeze + SessionAvailabilitySlowBurn + real Alertmanager receivers, scrub obsolete RECONCILIATION_SECRET_KEY & retired Redis prereq from docs/operations-guide.md while fixing 14/14 runbook anchors, and publish ADR-0001.
- **Goals 摘要**：
  - **G1**：Bridge Signal-Trust schema end-to-end and add exponential-backoff SSE reconnect in Station UI（验证：`python scripts/export_station_openapi.py --check && npm --prefix frontend run lint && npm --prefix frontend test && npm --prefix frontend run build && Guard B -Mode enforce -Wave QI-W3 (W3-01, W3-02)`）
  - **G2**：Upgrade Human Override ledger to rolling 30d window + fsync + fail-closed chain and wire live override_rate_provider + server-side whatIf + operator_id（验证：`pytest --no-cov tests/unit/test_qi_w3_ux_sre_ops.py tests/unit/test_whatif_and_override_ledger.py && Guard B -Mode enforce -Wave QI-W3 (W3-03..W3-05)`）
  - **G3**：Implement 24x7 99.99% ErrorBudgetPolicy 3-tier freeze, SessionAvailabilitySlowBurn, and real Alertmanager receivers（验证：`pytest --no-cov tests/unit/test_qi_w3_ux_sre_ops.py && Guard B -Mode enforce -Wave QI-W3 (W3-06..W3-08)`）
  - **G4**：Scrub obsolete RECONCILIATION_SECRET_KEY & retired Redis prereq, repair 14/14 runbook anchors, publish ADR-0001, and pass full 48/48 Guard B ALL（验证：`python scripts/wcag_audit.py && python -m mypy quantflow tests && pytest tests --cov=quantflow --cov-branch --cov-fail-under=100 && Guard A + Guard B -Mode enforce -Wave ALL`）
- **完成定义（Definition of Done）**：All QI-W3 goals G1-G4 verified: Guard A exits 0, Guard B -Mode enforce -Wave ALL exits 0 (48/48 probes green across QI-W0..QI-W3), OpenAPI/TS generated/api-types.ts --check + WCAG audit + frontend lint/test/build + ruff + mypy quantflow tests + full pytest --cov=quantflow --cov-branch --cov-fail-under=100 pass, and cross-provider Dual-Verdict review passes.

**1. Session 创建与步骤链引导（Windows PowerShell 单行紧凑 JSON）**：

```powershell
$ErrorActionPreference = 'Stop'
$SessionId = 'qi-w3-station-trust-sre-ops'
$Objective = 'Close Station UX, human-AI trust, 24x7 SRE Error Budget, and operational runbook/alerting gaps: bridge session.py:1037-1043 confidence_interval/top_attributions to execution.tsx:330-334, add exponential-backoff SSE reconnect in use-session-stream.ts:103,161, convert Override Rate ledger to rolling 30-day window + fsync + fail-closed chain verification & wire live override_rate_provider + server-side what_if_session + operator_id, implement 24x7 99.99% ErrorBudgetPolicy 3-tier release freeze + SessionAvailabilitySlowBurn + real Alertmanager receivers, scrub obsolete RECONCILIATION_SECRET_KEY & retired Redis prereq from docs/operations-guide.md while fixing 14/14 runbook anchors, and publish ADR-0001.'
$DoD = 'All QI-W3 goals G1-G4 verified: Guard A exits 0, Guard B -Mode enforce -Wave ALL exits 0 (48/48 probes green across QI-W0..QI-W3), OpenAPI/TS generated/api-types.ts --check + WCAG audit + frontend lint/test/build + ruff + mypy quantflow tests + full pytest --cov=quantflow --cov-branch --cov-fail-under=100 pass, and cross-provider Dual-Verdict review passes.'
$BoundaryJson = @'
{"in_scope":["quantflow/common/sre_governance.py","quantflow/common/signal_trust_bridge.py","quantflow/web/app.py","quantflow/web/session_manager.py","quantflow/web/history.py","quantflow/web/schemas.py","quantflow/web/service.py","frontend/src/hooks/use-session-stream.ts","frontend/src/panels/execution.tsx","frontend/src/lib/generated/api-types.ts","frontend/src/lib/generated/station-openapi.json","docker/alertmanager.yml","docker/alert_rules.yml","docker/alert_rules_ops.yml","docs/operations-guide.md","docs/architecture/ADR-0001-quasi-institutional-north-star.md","tests/unit/test_qi_w3_ux_sre_ops.py"],"out_of_scope":["AGENTS.md","CLAUDE.md","scripts/kol_export_loop.ps1","scripts/kol_near_realtime_tick.ps1","scripts/kol_notify_watch_folder.ps1","scripts/kol_on_notify_pull.ps1",".codegraph/","wiki/","docs/research/README.md","docs/research/Candidate-Baseline-0.md","docs/research/Candidate-Baseline-3.md","docs/research/Candidate-Baseline-4.md","docs/research/Candidate-Baseline-5.md","frontend/src/lib/station-types.ts (nonexistent stale CHANGELOG.md:30 path)","NO ECharts; preserve Recharts + lightweight-charts + Radix and zero unsafe-inline CSP","NO individual-level DORA/DevEx/SPACE surveillance metrics"],"constraints":["Use npm --prefix frontend (or Push-Location/Pop-Location) — NEVER POSIX subshell directory-change chains in PowerShell","Regenerate OpenAPI/TS into frontend/src/lib/generated/api-types.ts and verify via scripts/export_station_openapi.py --check","Scrub obsolete RECONCILIATION_SECRET_KEY from docs/operations-guide.md:64,75,119,299,317 in favor of QUANTFLOW_AUDIT_HMAC_KEY","Preserve fail_under=100 + branch=true, pragma<=27, 8/8 user paths, and 5/5 ADR-0001 frozen research docs"],"definition_of_done":"All QI-W3 goals G1-G4 verified: Guard A exits 0, Guard B -Mode enforce -Wave ALL exits 0 (48/48 probes green across QI-W0..QI-W3), OpenAPI/TS generated/api-types.ts --check + WCAG audit + frontend lint/test/build + ruff + mypy quantflow tests + full pytest --cov=quantflow --cov-branch --cov-fail-under=100 pass, and cross-provider Dual-Verdict review passes."}
'@
$GoalsJson = @'
[{"id":"G1","goal":"Bridge Signal-Trust schema end-to-end and add exponential-backoff SSE reconnect in Station UI","boundary":"quantflow/common/signal_trust_bridge.py, quantflow/web/{session_manager,schemas}.py, frontend/src/hooks/use-session-stream.ts, frontend/src/panels/execution.tsx, frontend/src/lib/generated/{api-types.ts,station-openapi.json}","done_when":"session_manager translates confidence_interval/top_attributions into confidence_lower/confidence_upper/factor_attributions, use-session-stream.ts retries with bounded exponential backoff, and OpenAPI/TS --check + frontend lint/test/build pass","evidence":"python scripts/export_station_openapi.py --check && npm --prefix frontend run lint && npm --prefix frontend test && npm --prefix frontend run build && Guard B -Mode enforce -Wave QI-W3 (W3-01, W3-02)","lifecycle":["ew-analyze","ew-plan","ew-execute","ew-verify","ew-review"],"status":"pending"},{"id":"G2","goal":"Upgrade Human Override ledger to rolling 30d window + fsync + fail-closed chain and wire live override_rate_provider + server-side whatIf + operator_id","boundary":"quantflow/web/{history,app,session_manager,service}.py","done_when":"history.py windows overrides by 30 days, fsyncs writes, rejects broken chains fail-closed; live TradingSession/SessionManager injects override_rate_provider; app.py runs what_if_session on _session_start and records authenticated operator_id on overrides","evidence":"pytest --no-cov tests/unit/test_qi_w3_ux_sre_ops.py tests/unit/test_whatif_and_override_ledger.py && Guard B -Mode enforce -Wave QI-W3 (W3-03..W3-05)","lifecycle":["ew-plan","ew-execute","ew-verify","ew-review"],"status":"pending"},{"id":"G3","goal":"Implement 24x7 99.99% ErrorBudgetPolicy 3-tier freeze, SessionAvailabilitySlowBurn, and real Alertmanager receivers","boundary":"quantflow/common/sre_governance.py, docker/{alert_rules.yml,alertmanager.yml}","done_when":"ErrorBudgetPolicy evaluates >50% NORMAL / 25-50% DUAL_REVIEW / <25% FREEZE + >=20% burn postmortem, alert_rules.yml defines SessionAvailabilitySlowBurn (6x 30m/6h), and alertmanager.yml defines real webhook_configs receivers","evidence":"pytest --no-cov tests/unit/test_qi_w3_ux_sre_ops.py && Guard B -Mode enforce -Wave QI-W3 (W3-06..W3-08)","lifecycle":["ew-plan","ew-execute","ew-verify","ew-review"],"status":"pending"},{"id":"G4","goal":"Scrub obsolete RECONCILIATION_SECRET_KEY & retired Redis prereq, repair 14/14 runbook anchors, publish ADR-0001, and pass full 48/48 Guard B ALL","boundary":"docs/operations-guide.md, docs/architecture/ADR-0001-quasi-institutional-north-star.md","done_when":"docs/operations-guide.md has 0 RECONCILIATION_SECRET_KEY, 0 Redis prereq, and 14/14 valid runbook #anchors; ADR-0001 locks all 5x64-hex frozen docs + quarterly KillSwitch & annual DORA DR calendar; Guard A + Guard B -Mode enforce -Wave ALL (48/48) + full coverage pass","evidence":"python scripts/wcag_audit.py && python -m mypy quantflow tests && pytest tests --cov=quantflow --cov-branch --cov-fail-under=100 && Guard A + Guard B -Mode enforce -Wave ALL","lifecycle":["ew-execute","ew-verify","ew-review"],"status":"pending"}]
'@
evolve search 'QuantFlow quasi-institutional governance constraints' --mode context
evolve session create $Objective --id $SessionId --definition-of-done $DoD --boundary-contract $BoundaryJson --goals $GoalsJson --auto --goal-mode
evolve session step add --session $SessionId --step-id 'step-1-analyze' --command 'ew-analyze' --arg 'Audit QI-W3 Station UX, Signal-Trust bridge, SSE reconnect, 30d override ledger, ErrorBudgetPolicy, Alertmanager receivers, SessionAvailabilitySlowBurn, and operations-guide.md 14/14 dead anchors + RECONCILIATION_SECRET_KEY scrub' --stage 'analyze' --goal-ref 'G1' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-2-plan' --command 'ew-plan' --stage 'plan' --goal-ref 'G1' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-3-execute-core' --command 'ew-execute' --stage 'execute' --goal-ref 'G2' --decision-ref 'post-execute' --retry-max 3
evolve session step add --session $SessionId --step-id 'reground-1' --decision-only --decision-ref 'post-reground-1'
evolve session step add --session $SessionId --step-id 'step-4-execute-hardening' --command 'ew-execute' --stage 'execute' --goal-ref 'G3' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-5-verify' --command 'ew-verify' --stage 'verify' --goal-ref 'G4' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-6-review' --command 'ew-review' --arg 'current-execution' --stage 'review' --goal-ref 'G4' --decision-ref 'post-review' --retry-max 3
evolve session step add --session $SessionId --step-id 'reground-2' --decision-only --decision-ref 'post-reground-2'
evolve session step add --session $SessionId --step-id 'step-7-auto-test' --command 'ew-auto-test' --stage 'auto-test' --goal-ref 'G4' --retry-max 3
evolve session step add --session $SessionId --step-id 'goal-audit' --decision-only --decision-ref 'post-goal-audit'
evolve session step add --session $SessionId --step-id 'session-complete' --decision-only --decision-ref 'post-execution'
```

**2. 决策门控制命令（`evolve run decide` — 含 `--confidence` 与合法 `--target-step`）**：

```powershell
$ErrorActionPreference = 'Stop'
$SessionId = 'qi-w3-station-trust-sre-ops'
# 1. Proceed after every-3-step reground (CONFIDENCE >= 60, zero boundary drift)
evolve run decide 'post-reground-1' --session $SessionId --verdict proceed --confidence 88 --evidence 'Guard A exit 0 + targeted pytest green' --summary 'QI wave reground-1 clean'
# 2. Fix loop back to concrete valid step-id when a probe or review fails
evolve run decide 'post-review' --session $SessionId --verdict fix --confidence 55 --target-step 'step-3-execute-core' --evidence 'Guard B probe failure' --summary 'Reopen core execution to close failing behavioral probe'
# 3. Mandatory escalate on REGROUND_HALT or CONFIDENCE < 60 without local fix
evolve run decide 'post-reground-2' --session $SessionId --verdict escalate --confidence 45 --evidence 'Spec conflict / retry exhaustion' --summary 'Escalate to human operator before proceeding'
# 4. Final Goal Audit & Session Complete (only after Guard A=0, Guard B=0, Dual-Verdict=PASS, cov100=PASS)
evolve run decide 'post-goal-audit' --session $SessionId --verdict proceed --confidence 95 --evidence 'All G1-G4 done_when + Guard B green' --summary 'All wave goals satisfied'
evolve run decide 'post-execution' --session $SessionId --verdict proceed --confidence 95 --evidence 'Full pytest cov100 + Dual-Verdict PASS' --summary 'Close wave session'
evolve session complete --session $SessionId
```

**3. 跨供应商独立只读 Dual-Verdict（Antigravity / Claude Code 宿主：`agy` + `codex`）**：

```powershell
$ErrorActionPreference = 'Stop'
$CodePrompt = 'Read-only independent code-diff audit for QI-W3 (qi-w3-station-trust-sre-ops): verify 6-layer DAG (L0..L8), zero bypasses of live safety/redaction/audit/TCA/ML contracts, zero modification of the 8 user non-touch paths or 5 ADR-0001 frozen research docs. Return PASS/FAIL with file:line evidence.'
$TestPrompt = 'Read-only independent test & anti-Goodhart audit for QI-W3 (qi-w3-station-trust-sre-ops): verify zero empty-assertion or assert-True-only tests, zero pragma/type-ignore/noqa creep, real behavioral coverage of W3-01..W3-11 (11 probes) + ALL (48 probes), and 100% branch coverage integrity. Return PASS/FAIL with file:line evidence.'
evolve agent exec $CodePrompt --to agy --mode analysis --model gemini-helium-xhigh
evolve agent exec $TestPrompt --to codex --mode analysis
```

**4. 跨供应商独立只读 Dual-Verdict（Codex 宿主专用：`agy` + `claude`，严格零 `--to codex` 自审）**：

```powershell
$ErrorActionPreference = 'Stop'
$CodePrompt = 'Read-only independent code-diff audit for QI-W3 (qi-w3-station-trust-sre-ops): verify 6-layer DAG (L0..L8), zero bypasses of live safety/redaction/audit/TCA/ML contracts, zero modification of the 8 user non-touch paths or 5 ADR-0001 frozen research docs. Return PASS/FAIL with file:line evidence.'
$TestPrompt = 'Read-only independent test & anti-Goodhart audit for QI-W3 (qi-w3-station-trust-sre-ops): verify zero empty-assertion or assert-True-only tests, zero pragma/type-ignore/noqa creep, real behavioral coverage of W3-01..W3-11 (11 probes) + ALL (48 probes), and 100% branch coverage integrity. Return PASS/FAIL with file:line evidence.'
evolve agent exec $CodePrompt --to agy --mode analysis --model gemini-helium-xhigh
evolve agent exec $TestPrompt --to claude --mode analysis
```

### 4.3 黄金标准 Guard A：卫生棘轮、冻结基线、8 项用户路径与双层防空断言门禁

> [!IMPORTANT]
> **运维说明（Micro-Upgrade (b) — 为何对 `.codegraph/` 与 `wiki/` 采用目录清单哈希而非原始文件字节哈希）**：
> `self-evolving-workflow` 的 `evolve session create`（`session-run.js:79-85`）在未设置环境变量时会自动调用 `new CodeGraph(root).refresh()`，从而就地刷新 `.codegraph/codegraph.db` 与 `.codegraph/evolve-sync.json` 的内部字节内容。若 Guard A 对这 55 MB 数据库文件计算原始字节哈希（如第 5 轮亚军 `ANT-5-3` 所示），运行自身 `evolve session create` 后 Guard A 会立刻发生假阳性自破（`rc=1`）。
> 因此，本黄金标准 Guard A 对 `.codegraph/` 与 `wiki/` 采用 **排序相对路径清单 + 文件大小摘要（`0accd700...` / `a33f9f9a...`）**，对 6 项已跟踪用户路径采用 `git diff HEAD -- <6 paths>` 完整 SHA-256（`4b932b6b...`）并联合检查 `git diff --cached`，确保既能零漏报拦截增删/修改用户文件，又能在正常执行 Evolve 会话时持续保持绿灯。若希望完全禁止 Evolve 刷新本地索引，可在波次启动前额外设置可选防线：`$env:EVOLVE_SKIP_CODEGRAPH_REFRESH = '1'`。

```powershell
$ErrorActionPreference = 'Stop'
$guardAPy = @'
import ast, hashlib, json, subprocess, sys
from pathlib import Path

root = Path.cwd()
errors = []

# 1. Code hygiene ratchets (exact HEAD bf6df47 ceilings: pragma<=27, type:ignore<=3, noqa<=4)
pragma_count = 0
type_ignore_count = 0
noqa_count = 0
bad_dyn_imports = []
ALLOWED_DYN = {("quantflow/common/jsonable.py", 85)}

for py_file in sorted((root / "quantflow").rglob("*.py")):
    rel = py_file.relative_to(root).as_posix()
    txt = py_file.read_text(encoding="utf-8")
    for line in txt.splitlines():
        if "# pragma:" in line:
            pragma_count += 1
        if "# type: ignore" in line:
            type_ignore_count += 1
        if "# noqa" in line:
            noqa_count += 1
    tree = ast.parse(txt, filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fn = node.func
            is_dyn = (
                (isinstance(fn, ast.Attribute) and fn.attr == "import_module")
                or (isinstance(fn, ast.Name) and fn.id == "__import__")
            )
            if is_dyn and (rel, node.lineno) not in ALLOWED_DYN:
                bad_dyn_imports.append(f"{rel}:{node.lineno}")

if pragma_count > 27:
    errors.append(f"pragma ratchet exceeded: {pragma_count} > 27")
if type_ignore_count > 3:
    errors.append(f"type:ignore ratchet exceeded: {type_ignore_count} > 3")
if noqa_count > 4:
    errors.append(f"noqa ratchet exceeded: {noqa_count} > 4")
if bad_dyn_imports:
    errors.append(f"unallowlisted dynamic imports in quantflow/: {bad_dyn_imports}")

# 2. Frontend real-stack & stale-path guard (JSON key check — zero 'echarts' substring collision on recharts)
pkg = json.loads((root / "frontend/package.json").read_text(encoding="utf-8"))
all_deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
if "echarts" in all_deps:
    errors.append("forbidden echarts dependency detected in frontend/package.json")
for required_dep in ("recharts", "lightweight-charts", "@radix-ui/react-dialog"):
    if required_dep not in all_deps:
        errors.append(f"missing verified real frontend dep: {required_dep}")
if (root / "frontend/src/lib/station-types.ts").exists():
    errors.append("stale frontend/src/lib/station-types.ts must not exist; use generated/api-types.ts")
for gen_path in (
    "frontend/src/lib/generated/api-types.ts",
    "frontend/src/lib/generated/station-openapi.json",
):
    if not (root / gen_path).is_file():
        errors.append(f"missing generated OpenAPI/TS artifact: {gen_path}")

# 3. ADR-0001 5/5 frozen research baseline docs (full 64-hex SHA-256 locks)
frozen_docs = {
    "docs/research/README.md": "82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e",
    "docs/research/Candidate-Baseline-0.md": "f61b6aacea4eff2c3a3c89ca34ab3ebd6edde5140d823cf8dff80dc73da27c7f",
    "docs/research/Candidate-Baseline-3.md": "c0321e6df0ca5c97e2b9d0fd29ef7ec5ff219ec46cd490338f1e7fa67d24db2f",
    "docs/research/Candidate-Baseline-4.md": "89eb029e20ade478b14d697235764fb794b31b75bc8fa7885a46c0c027a81e8b",
    "docs/research/Candidate-Baseline-5.md": "bb9168b207c73ba2376df83334388b5ee326481a8b348d494266d1443ea7c265",
}
for rel, expected_sha in frozen_docs.items():
    p = root / rel
    if not p.is_file():
        errors.append(f"frozen doc missing: {rel}")
    else:
        actual_sha = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual_sha != expected_sha:
            errors.append(f"frozen doc mutated: {rel} actual={actual_sha} expected={expected_sha}")

# 4. 8/8 uncommitted user non-touch paths (tracked diff SHA-256 + staged check + untracked listing SHA-256)
tracked6 = [
    "AGENTS.md",
    "CLAUDE.md",
    "scripts/kol_export_loop.ps1",
    "scripts/kol_near_realtime_tick.ps1",
    "scripts/kol_notify_watch_folder.ps1",
    "scripts/kol_on_notify_pull.ps1",
]
nontouch_prefixes = tuple(tracked6) + (".codegraph/", "wiki/")
diff_bytes = subprocess.check_output(["git", "diff", "HEAD", "--", *tracked6])
diff_sha = hashlib.sha256(diff_bytes).hexdigest()
if diff_sha != "4b932b6b194ae97c116a79392792f8ddbace47d33beed596c090a98d834de2d9":
    errors.append(f"tracked user non-touch paths modified: sha256={diff_sha}")

staged = subprocess.check_output(["git", "diff", "--cached", "--name-only"], text=True).splitlines()
staged_hits = [s for s in staged if s in tracked6 or s.startswith((".codegraph/", "wiki/"))]
if staged_hits:
    errors.append(f"user non-touch paths staged in git index: {staged_hits}")

for dir_name, expected_list_sha in (
    (".codegraph", "0accd700b90b4d2265574f8164f9f0af4f5726ce3e981e535de6c547b08d0553"),
    ("wiki", "a33f9f9ae8e2672d7cc7024ab6d8bc70454efb263dd4dd00c6103b48c3f5382b"),
):
    dp = root / dir_name
    entries = []
    if dp.exists():
        for child in sorted(dp.rglob("*")):
            if child.is_file():
                entries.append(f"{child.relative_to(root).as_posix()}|{child.stat().st_size}")
    actual_list_sha = hashlib.sha256("\n".join(entries).encode("utf-8")).hexdigest()
    if actual_list_sha != expected_list_sha:
        errors.append(f"untracked user dir mutated: {dir_name} sha256={actual_list_sha}")

# 5. Dual empty-assertion & assert-True-only anti-Goodhart test armor
porcelain_lines = subprocess.check_output(["git", "status", "--porcelain"], text=True).splitlines()
touched_test_files = set()
for pl in porcelain_lines:
    if len(pl) > 3:
        candidate = pl[3:].strip().split(" -> ")[-1].replace("\\", "/")
        if candidate.startswith("tests/") and candidate.endswith(".py"):
            touched_test_files.add(candidate)

global_no_assert = 0
assert_true_only = []
strict_violations = []

for test_file in sorted((root / "tests").rglob("*.py")):
    rel = test_file.relative_to(root).as_posix()
    is_strict_file = rel in touched_test_files or test_file.name.startswith("test_qi_")
    tree = ast.parse(test_file.read_text(encoding="utf-8"), filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            asserts = [n for n in ast.walk(node) if isinstance(n, ast.Assert)]
            check_calls = [
                n for n in ast.walk(node)
                if isinstance(n, ast.Call) and (
                    (isinstance(n.func, ast.Attribute) and ("assert" in n.func.attr.lower() or n.func.attr in ("raises", "warns", "fail", "skip", "xfail")))
                    or (isinstance(n.func, ast.Name) and ("assert" in n.func.id.lower() or n.func.id in ("raises", "warns", "fail", "skip", "xfail")))
                )
            ]
            if asserts and not check_calls and all(
                isinstance(a.test, ast.Constant) and a.test.value is True for a in asserts
            ):
                assert_true_only.append(f"{rel}:{node.lineno}:{node.name}")
            if not asserts and not check_calls:
                global_no_assert += 1
                if is_strict_file:
                    strict_violations.append(f"{rel}:{node.lineno}:{node.name}")

if assert_true_only:
    errors.append(f"assert-True-only tests forbidden: {assert_true_only}")
if strict_violations:
    errors.append(f"zero-assertion tests in touched/test_qi_* files: {strict_violations}")
if global_no_assert > 84:
    errors.append(f"global no_assert test ratchet exceeded: {global_no_assert} > 84 (HEAD bf6df47 baseline)")

summary = {
    "guard": "GUARD_A",
    "status": "PASS" if not errors else "FAIL",
    "pragma": pragma_count,
    "type_ignore": type_ignore_count,
    "noqa": noqa_count,
    "global_no_assert": global_no_assert,
    "assert_true_only": len(assert_true_only),
    "frozen_docs_verified": len(frozen_docs),
    "nontouch_paths_verified": 8,
    "errors": errors,
}
print(json.dumps(summary, ensure_ascii=False))
sys.exit(0 if not errors else 1)
'@
python -c $guardAPy
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```


### 4.4 参数化 48 探针行为+AST 验收门禁 Guard B（含 `W2-05` 蓝绿/滞回符号微升级）

- **接口规范**：`param([ValidateSet('baseline','enforce')]$Mode='enforce', [ValidateSet('QI-W0','QI-W1','QI-W2','QI-W3','ALL')]$Wave='ALL')`
- **基线反假绿验证（`-Mode baseline -Wave ALL`）**：在未改造的 `HEAD bf6df47` 上，48/48 探针必须**全部实测为 RED（0 假绿）**才返回退出码 `0`；
- **波次实施强制验收（`-Mode enforce -Wave QI-W<n>` / `-Wave ALL`）**：在 `HEAD bf6df47` 上严格 fail-closed 退出码 `1`（0 stderr），波次代码真实接线并修复行为缺陷后方返回 `0`；
- **Micro-Upgrade (a) 已合入**：`W2-05` 显式通过 AST 断言 `quantflow/common/promotion_governance.py` 必须同时存在 `DualHumanApproval`、`BlueGreenHandoverPlan` 与 `HysteresisRollbackPolicy` 三个符号定义（与 `SEAM-QI-02` 1:1 对齐），并实测 `HumanLiveApproval.validate()` 拒绝仅靠 `.strip()` 蒙混的弱签名。

#### 48 探针总览表（`QI-W0: 10` / `QI-W1: 16` / `QI-W2: 11` / `QI-W3: 11`）

| 探针 ID | 所属波次 | 行为 / AST 机械验收目标 |
| :--- | :--- | :--- |
| `W0-01` | `QI-W0` | _StrictModel validate_assignment + live mutation block |
| `W0-02` | `QI-W0` | _validate_live_safety requires risk.hard_limits.enabled |
| `W0-03` | `QI-W0` | _validate_live_safety requires risk.exchange_health.enabled |
| `W0-04` | `QI-W0` | _validate_live_safety requires non-empty state.audit_log_path |
| `W0-05` | `QI-W0` | QUANTFLOW_ARTIFACT_HMAC_KEY in _OPERATIONAL_ENV_VARS (load_config safe) |
| `W0-06` | `QI-W0` | QUANTFLOW_ARTIFACT_HMAC_KEY in SECRET_ENV_NAMES & no obsolete key |
| `W0-07` | `QI-W0` | HashChainedAuditSink._resume_from_disk fail-closed verify_chain() |
| `W0-08` | `QI-W0` | GatewayPreTradeGuard enforces price sanity/collar on reduce_only |
| `W0-09` | `QI-W0` | AST dynamic-import gate allowlisting jsonable.py:85 |
| `W0-10` | `QI-W0` | Zero raw post-load execution.mode mutation in CLI/Web |
| `W1-01` | `QI-W1` | compute_implementation_shortfall([]) -> INSUFFICIENT_SAMPLE + blocks_live |
| `W1-02` | `QI-W1` | ISDiagnosticBand.INSUFFICIENT_SAMPLE declared in L0 tca_models |
| `W1-03` | `QI-W1` | dsr.py:167 >= 0.95 aligned with promotion_fsm.py:135 |
| `W1-04` | `QI-W1` | validation_gate forwards non-Gaussian Lo DSR skew/kurtosis/returns |
| `W1-05` | `QI-W1` | validation_gate Model-5 backtest includes slippage & funding/IS |
| `W1-06` | `QI-W1` | require_implementation_shortfall wired in production caller |
| `W1-07` | `QI-W1` | require_min_trl=True default + CSCV-PBO <= 0.25 gate |
| `W1-08` | `QI-W1` | clean_ohlcv rejects non-causal fill_method='interpolate' |
| `W1-09` | `QI-W1` | OpenInterestFeatures uses unit-pure OI (no mixed-unit spikes) |
| `W1-10` | `QI-W1` | ml_ensemble._time_series_splits default purge_bars > 0 |
| `W1-11` | `QI-W1` | AIFactorStrategy.on_bar live ast.Call to evaluate_drift() |
| `W1-12` | `QI-W1` | MLEnsembleStrategy.on_bar live ast.Call to evaluate_drift() |
| `W1-13` | `QI-W1` | AITrainingPipeline drops tail NaN labels & requires real dag_hash |
| `W1-14` | `QI-W1` | CLI ai train/register uses CanonicalPipeline + saves signed manifest |
| `W1-15` | `QI-W1` | ModelArtifactLoader require_hmac=True + unwraps Pipeline/CalibratedClassifierCV |
| `W1-16` | `QI-W1` | EsmaRecalibrationGuard + behavioral ml_test_score_gate > 3.5 |
| `W2-01` | `QI-W2` | PendingReservationLedger + SleeveRegistry + CVaRConstraintRepairer |
| `W2-02` | `QI-W2` | RiskEngine uses typed SleeveRegistry (no substring _infer_sleeve) |
| `W2-03` | `QI-W2` | TradingSession per-sleeve/symbol soft risk pause isolation |
| `W2-04` | `QI-W2` | ModelRegistry require_human_approval=True & enforces STAGE_1_CONFORMANCE |
| `W2-05` | `QI-W2` | DualHumanApproval + BlueGreenHandoverPlan + HysteresisRollbackPolicy in promotion_governance.py & weak sig rejected |
| `W2-06` | `QI-W2` | Quasi-Inst 28d shadow soak + ML Test Score floor >= 3.5 |
| `W2-07` | `QI-W2` | SqliteOrderWal & HashChainedAuditSink auto-wired in TradingSession |
| `W2-08` | `QI-W2` | check_clock_drift + probe_half_open + reconcile_wal_inflight prod callers |
| `W2-09` | `QI-W2` | retire_on_rollback wired in production caller |
| `W2-10` | `QI-W2` | replay.py wires ReplayClock + DeterministicIdProvider + deterministic_replay |
| `W2-11` | `QI-W2` | RTS 6 machine-readable quantflow/config/algo_inventory.yaml |
| `W3-01` | `QI-W3` | Signal-Trust bridge translating confidence_interval/top_attributions |
| `W3-02` | `QI-W3` | use-session-stream.ts exponential-backoff SSE reconnect loop |
| `W3-03` | `QI-W3` | StationHistoryStore rolling 30d override window + fsync + fail-closed chain |
| `W3-04` | `QI-W3` | override_rate_provider wired into live TradingSession/SessionManager |
| `W3-05` | `QI-W3` | web/app.py pre-start what_if_session + authenticated operator_id |
| `W3-06` | `QI-W3` | ErrorBudgetPolicy 3-tier rolling 28/30d release freeze |
| `W3-07` | `QI-W3` | docker/alert_rules.yml defines SessionAvailabilitySlowBurn |
| `W3-08` | `QI-W3` | docker/alertmanager.yml configures real webhook/alert receivers |
| `W3-09` | `QI-W3` | docs/operations-guide.md scrubs RECONCILIATION_SECRET_KEY & Redis prereq |
| `W3-10` | `QI-W3` | 14/14 alert runbook_url #anchors resolve in docs/operations-guide.md |
| `W3-11` | `QI-W3` | docs/architecture/ADR-0001-quasi-institutional-north-star.md present |

#### 完整可执行参数化 Guard B（Windows PowerShell）

```powershell
param(
    [ValidateSet('baseline', 'enforce')]
    [string]$Mode = 'enforce',
    [ValidateSet('QI-W0', 'QI-W1', 'QI-W2', 'QI-W3', 'ALL')]
    [string]$Wave = 'ALL'
)
$ErrorActionPreference = 'Stop'
$guardBPy = @'
import ast, inspect, json, math, os, re, sys, tempfile
from pathlib import Path

mode = sys.argv[1] if len(sys.argv) > 1 else "enforce"
wave_filter = sys.argv[2] if len(sys.argv) > 2 else "ALL"
root = Path.cwd()

def parse_file(rel: str) -> ast.Module:
    p = root / rel
    return ast.parse(p.read_text(encoding="utf-8"), filename=rel)

def calls_outside_def(rel: str, target_name: str, *, within_func: str | None = None) -> int:
    p = root / rel
    if not p.is_file():
        return 0
    tree = parse_file(rel)
    scope_nodes = [tree]
    if within_func is not None:
        scope_nodes = [
            n for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == within_func
        ]
    count = 0
    for scope in scope_nodes:
        for node in ast.walk(scope):
            if isinstance(node, ast.Call):
                fn = node.func
                if isinstance(fn, ast.Name) and fn.id == target_name:
                    count += 1
                elif isinstance(fn, ast.Attribute) and fn.attr == target_name:
                    count += 1
    return count

def run_probe(pid: str, wave: str, desc: str, fn):
    try:
        ok, detail = fn()
    except Exception as exc:
        ok, detail = False, f"{type(exc).__name__}: {exc}"
    return {"id": pid, "wave": wave, "desc": desc, "passed": bool(ok), "detail": str(detail)}

# ---------------- QI-W0 Probes (10) ----------------
def p_w0_01():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig, _StrictModel
    va = bool(_StrictModel.model_config.get("validate_assignment", False))
    cfg = AppConfig()
    blocked = False
    try:
        cfg.execution.mode = "live"
    except (ValidationError, ValueError):
        blocked = True
    return (va and blocked), f"validate_assignment={va}, live_mutation_blocked={blocked}"

def p_w0_02():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": False}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.hard_limits.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_03():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": False}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.exchange_health.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_04():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": ""},
        )
        return False, "accepted live mode with empty state.audit_log_path"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_05():
    from quantflow.common.config import _OPERATIONAL_ENV_VARS, load_config
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        cfg = load_config()
        in_ops = "QUANTFLOW_ARTIFACT_HMAC_KEY" in _OPERATIONAL_ENV_VARS
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in _OPERATIONAL_ENV_VARS
        return (cfg is not None and in_ops and no_obsolete), f"in_ops={in_ops}, no_obsolete={no_obsolete}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_06():
    from quantflow.common.redaction import SECRET_ENV_NAMES, redact_secrets
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        in_names = "QUANTFLOW_ARTIFACT_HMAC_KEY" in SECRET_ENV_NAMES
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in SECRET_ENV_NAMES
        scrubbed = "qf-probe-hmac-secret-999" not in redact_secrets("err: qf-probe-hmac-secret-999")
        return (in_names and no_obsolete and scrubbed), f"in_names={in_names}, no_obsolete={no_obsolete}, scrubbed={scrubbed}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_07():
    from quantflow.common.audit import HashChainedAuditSink
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "audit.jsonl"
        sink = HashChainedAuditSink(p, hmac_secret="")
        sink.record(decision="ALLOW", reason="ok", symbol="BTC/USDT")
        raw = p.read_text(encoding="utf-8").replace("ALLOW", "TAMPERED")
        p.write_text(raw, encoding="utf-8")
        try:
            HashChainedAuditSink(p, hmac_secret="")
            return False, "_resume_from_disk accepted tampered audit chain without verify_chain()"
        except (ValueError, RuntimeError) as exc:
            return True, f"fail-closed on tampered chain: {exc}"

def p_w0_08():
    from quantflow.common.pretrade import HardRiskLimits, PreTradeCheckRequest
    from quantflow.execution.pretrade_guard import GatewayPreTradeGuard
    guard = GatewayPreTradeGuard(HardRiskLimits(enabled=True, price_collar_pct=0.05))
    dec = guard.check(PreTradeCheckRequest(
        symbol="BTC/USDT", side="sell", quantity=1.0, price=1.0, reference_price=100000.0, reduce_only=True
    ))
    return (not dec.allowed), f"reduce_only extreme collar allowed={dec.allowed}, code={dec.code}"

def p_w0_09():
    txt = (root / "tests/unit/test_architecture_layers.py").read_text(encoding="utf-8")
    ok = ("import_module" in txt) and ("__import__" in txt) and ("jsonable.py" in txt)
    return ok, f"dynamic_import_ast_gate_with_jsonable_allowlist={ok}"

def p_w0_10():
    def has_raw_mode_assign(rel: str) -> bool:
        tree = parse_file(rel)
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Attribute) and t.attr == "mode" and isinstance(t.value, ast.Attribute) and t.value.attr == "execution":
                        return True
        return False
    cli_bad = has_raw_mode_assign("quantflow/cli/main.py")
    web_bad = has_raw_mode_assign("quantflow/web/session_manager.py")
    return (not cli_bad and not web_bad), f"cli_raw_mode_assign={cli_bad}, web_raw_mode_assign={web_bad}"

# ---------------- QI-W1 Probes (16) ----------------
def p_w1_01():
    from quantflow.strategy.research.tca_is import compute_implementation_shortfall
    rep = compute_implementation_shortfall([])
    ok = (rep.diagnostic_band.value == "insufficient_sample") and (rep.blocks_live_promotion is True)
    return ok, f"band={rep.diagnostic_band.value}, blocks={rep.blocks_live_promotion}"

def p_w1_02():
    from quantflow.common.tca_models import ISDiagnosticBand
    ok = hasattr(ISDiagnosticBand, "INSUFFICIENT_SAMPLE")
    return ok, f"has_INSUFFICIENT_SAMPLE={ok}"

def p_w1_03():
    src = (root / "quantflow/strategy/validation/dsr.py").read_text(encoding="utf-8")
    ok = ('"passed": dsr >= 0.95' in src) or ("dsr >= 0.95" in src)
    return ok, f"dsr_ge_095_aligned={ok}"

def p_w1_04():
    tree = parse_file("quantflow/strategy/validation/gate.py")
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    forwards = any(k in src for k in ('"skew"', '"excess_kurtosis"', '"kurtosis"', '"returns"'))
    return forwards, f"gate_forwards_non_gaussian_dsr_moments={forwards}"

def p_w1_05():
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    m = re.search(r"BacktestEngine\(\)\.run_backtest\((.*?)\)", src, re.S)
    call_txt = m.group(1) if m else ""
    ok = ("slippage=" in call_txt) and ("funding" in call_txt or "funding_rate" in src)
    return ok, f"model5_backtest_args={call_txt.strip()[:80]}"

def p_w1_06():
    c1 = calls_outside_def("quantflow/strategy/validation/cost_fidelity.py", "require_implementation_shortfall")
    c2 = calls_outside_def("quantflow/strategy/model_registry.py", "require_implementation_shortfall")
    ok = (c1 + c2) >= 1
    return ok, f"prod_calls_cost_fidelity={c1}, model_registry={c2}"

def p_w1_07():
    from quantflow.strategy.validation.gate import validation_gate
    sig = inspect.signature(validation_gate)
    req_min = sig.parameters["require_min_trl"].default is True
    pbo_src = (root / "quantflow/strategy/validation/pbo.py").read_text(encoding="utf-8")
    pbo_param = ("pbo_ceiling" in pbo_src) or ("pbo < 0.25" in pbo_src) or ("pbo <= 0.25" in pbo_src)
    return (req_min and pbo_param), f"require_min_trl_default={req_min}, pbo_25_gate={pbo_param}"

def p_w1_08():
    import pandas as pd
    from quantflow.data.cleaner import clean_ohlcv
    df = pd.DataFrame({
        "timestamp": [1700000000000, 1700003600000, 1700007200000],
        "open": [100.0, float("nan"), 102.0],
        "high": [101.0, float("nan"), 103.0],
        "low": [99.0, float("nan"), 101.0],
        "close": [100.0, float("nan"), 102.0],
        "volume": [10.0, 10.0, 10.0],
    })
    try:
        clean_ohlcv(df, fill_method="interpolate", validate_no_future_leak=False)
        return False, "clean_ohlcv permitted non-causal fill_method='interpolate'"
    except Exception as exc:
        return True, f"rejected interpolate: {type(exc).__name__}"

def p_w1_09():
    import pandas as pd
    from quantflow.indicators.meta_features import OpenInterestFeatures
    oi = pd.DataFrame({
        "timestamp": [1000, 2000, 3000],
        "open_interest": [100.0, 1000000.0, 100.0],
        "open_interest_usd": [1000000.0, 1000000.0, 1000000.0],
        "oi_usd": [1000000.0, 1000000.0, 1000000.0],
    })
    out = OpenInterestFeatures().compute(oi)
    chg = float(out["oi_change_1"].iloc[1])
    ok = math.isfinite(chg) and abs(chg) < 1e-9
    return ok, f"unit_pure_oi_change_1={chg}"

def p_w1_10():
    from quantflow.strategy.templates.ml_ensemble import _time_series_splits
    default_purge = inspect.signature(_time_series_splits).parameters["purge_bars"].default
    ok = isinstance(default_purge, int) and default_purge > 0
    return ok, f"_time_series_splits default purge_bars={default_purge}"

def p_w1_11():
    c = calls_outside_def("quantflow/strategy/templates/ai_factor_strategy.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ai_factor.on_bar evaluate_drift ast.Call count={c}"

def p_w1_12():
    c = calls_outside_def("quantflow/strategy/templates/ml_ensemble.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ml_ensemble.on_bar evaluate_drift ast.Call count={c}"

def p_w1_13():
    src = (root / "quantflow/strategy/ai_training.py").read_text(encoding="utf-8")
    no_nan_zero = "np.where(np.isnan(y), 0, y)" not in src
    no_shape_fallback = "dag_hash = pipeline_dag_hash or f_hash" not in src
    return (no_nan_zero and no_shape_fallback), f"no_nan_zero={no_nan_zero}, no_shape_fallback={no_shape_fallback}"

def p_w1_14():
    src = (root / "quantflow/cli/main.py").read_text(encoding="utf-8")
    uses_canon = "DefaultCanonicalFeaturePipeline" in src
    passes_art = "artifact_dir=" in src
    passes_manifest = "artifact_manifest=" in src
    return (uses_canon and passes_art and passes_manifest), f"canon={uses_canon}, artifact_dir={passes_art}, manifest={passes_manifest}"

def p_w1_15():
    import numpy as np
    import pandas as pd
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
    from quantflow.strategy.model_artifact import ModelArtifactLoader, compute_local_attributions
    req_default = inspect.signature(ModelArtifactLoader.__init__).parameters["require_hmac"].default is True
    X = pd.DataFrame({"f1": np.linspace(-2, 2, 40), "f2": np.sin(np.linspace(0, 6, 40))})
    y = (X["f1"] > 0).astype(int)
    pipe = Pipeline([("s", StandardScaler()), ("clf", LogisticRegression())]).fit(X, y)
    cal = CalibratedClassifierCV(LogisticRegression(), cv=3).fit(X, y)
    row = pd.Series({"f1": 1.5, "f2": 0.5})
    a_pipe = compute_local_attributions(pipe, row, ["f1", "f2"], top_k=2)
    a_cal = compute_local_attributions(cal, row, ["f1", "f2"], top_k=2)
    unwrapped_pipe = any(abs(a.contribution - a.value) > 1e-6 for a in a_pipe)
    unwrapped_cal = any(abs(a.contribution - a.value) > 1e-6 for a in a_cal)
    return (req_default and unwrapped_pipe and unwrapped_cal), f"require_hmac={req_default}, pipe={unwrapped_pipe}, cal={unwrapped_cal}"

def p_w1_16():
    has_esma = (root / "quantflow/common/ml_governance.py").is_file() or (
        "EsmaRecalibrationGuard" in (root / "quantflow/strategy/drift_monitor.py").read_text(encoding="utf-8")
    )
    gate_src = (root / "scripts/ml_test_score_gate.py").read_text(encoding="utf-8")
    no_def_test_grep = '"def test_"' not in gate_src
    raised_floor = ("min_score: float = 3.5" in gate_src) or ("default=3.5" in gate_src)
    return (has_esma and no_def_test_grep and raised_floor), f"esma={has_esma}, no_def_test={no_def_test_grep}, floor_3_5={raised_floor}"

# ---------------- QI-W2 Probes (11) ----------------
def p_w2_01():
    p = root / "quantflow/common/portfolio_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/portfolio_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(sym in txt for sym in ("PendingReservationLedger", "SleeveRegistry", "CVaRConstraintRepairer"))
    return ok, f"portfolio_governance_symbols={ok}"

def p_w2_02():
    src = (root / "quantflow/signal/risk_engine.py").read_text(encoding="utf-8")
    ok = ("SleeveRegistry" in src) and ("def _infer_sleeve(" not in src)
    return ok, f"typed_sleeve_registry_wired={ok}"

def p_w2_03():
    src = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    ok = ("if self._risk_pauses.is_paused:" not in src) and ("is_paused_for" in src or "sleeve" in src.lower())
    return ok, f"per_sleeve_pause_isolation={ok}"

def p_w2_04():
    from quantflow.strategy.model_registry import ModelRegistry
    req_h = inspect.signature(ModelRegistry.__init__).parameters["require_human_approval"].default is True
    src = (root / "quantflow/strategy/model_registry.py").read_text(encoding="utf-8")
    no_skip_s1 = '"promotion_stage": PromotionStage.STAGE_1_CONFORMANCE.value' in src
    return (req_h and no_skip_s1), f"require_human_approval={req_h}, enforces_stage_1={no_skip_s1}"

def p_w2_05():
    from quantflow.strategy.validation.promotion_fsm import HumanLiveApproval
    pg = root / "quantflow/common/promotion_governance.py"
    required_syms = ("DualHumanApproval", "BlueGreenHandoverPlan", "HysteresisRollbackPolicy")
    found_syms = set()
    if pg.is_file():
        pg_tree = parse_file("quantflow/common/promotion_governance.py")
        found_syms = {
            n.name for n in ast.walk(pg_tree)
            if isinstance(n, (ast.ClassDef, ast.FunctionDef))
        }
    missing_syms = [s for s in required_syms if s not in found_syms]
    has_gov_symbols = pg.is_file() and not missing_syms
    weak = HumanLiveApproval(approved_by="alice", approval_signature="ok", notional_cap_usd=1000.0)
    rejects_weak = len(weak.validate()) > 0
    return (has_gov_symbols and rejects_weak), (
        f"promotion_governance={pg.is_file()}, missing_syms={missing_syms}, rejects_weak_sig={rejects_weak}"
    )

def p_w2_06():
    from quantflow.common.config import PaperReadinessConfig
    from quantflow.strategy.validation.promotion_fsm import PromotionGateFSM
    days_ok = PaperReadinessConfig().min_paper_days >= 28.0
    floor = inspect.signature(PromotionGateFSM.evaluate_stage_1_to_2).parameters["min_score_floor"].default
    floor_ok = float(floor) >= 3.5
    return (days_ok and floor_ok), f"min_paper_days={PaperReadinessConfig().min_paper_days}, min_score_floor={floor}"

def p_w2_07():
    c_wal = calls_outside_def("quantflow/trading/session.py", "SqliteOrderWal")
    c_aud = calls_outside_def("quantflow/trading/session.py", "HashChainedAuditSink")
    return (c_wal >= 1 and c_aud >= 1), f"session_calls SqliteOrderWal={c_wal}, HashChainedAuditSink={c_aud}"

def p_w2_08():
    c_clk = calls_outside_def("quantflow/trading/session.py", "check_clock_drift")
    c_prb = calls_outside_def("quantflow/trading/session.py", "probe_half_open") + calls_outside_def("quantflow/execution/engine.py", "probe_half_open")
    c_rec = calls_outside_def("quantflow/trading/session.py", "reconcile_wal_inflight")
    return (c_clk >= 1 and c_prb >= 1 and c_rec >= 1), f"clock={c_clk}, probe={c_prb}, wal_recon={c_rec}"

def p_w2_09():
    total = sum(
        calls_outside_def(p.relative_to(root).as_posix(), "retire_on_rollback")
        for p in sorted((root / "quantflow").rglob("*.py"))
    )
    return total >= 1, f"prod_calls_retire_on_rollback={total}"

def p_w2_10():
    src = (root / "quantflow/trading/replay.py").read_text(encoding="utf-8")
    ok = ("ReplayClock" in src) and ("DeterministicIdProvider" in src) and ("deterministic_replay=True" in src)
    return ok, f"replay_deterministic_wiring={ok}"

def p_w2_11():
    p = root / "quantflow/config/algo_inventory.yaml"
    if not p.is_file():
        return False, "missing quantflow/config/algo_inventory.yaml"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("owner", "operator", "venue", "strategy_version", "risk_limits", "status"))
    return ok, f"algo_inventory_valid={ok}"

# ---------------- QI-W3 Probes (11) ----------------
def p_w3_01():
    has_bridge = (root / "quantflow/common/signal_trust_bridge.py").is_file()
    sm_src = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    wired = ("confidence_lower" in sm_src) and ("factor_attributions" in sm_src)
    return (has_bridge and wired), f"bridge_file={has_bridge}, session_manager_wired={wired}"

def p_w3_02():
    src = (root / "frontend/src/hooks/use-session-stream.ts").read_text(encoding="utf-8")
    ok = ("setTimeout" in src) and ("backoff" in src.lower() or "retry" in src.lower() or "reconnect" in src.lower())
    return ok, f"sse_reconnect_loop={ok}"

def p_w3_03():
    src = (root / "quantflow/web/history.py").read_text(encoding="utf-8")
    has_30d = ("timedelta(days=30)" in src) or ("window_days" in src)
    has_fsync = "os.fsync" in src
    fail_closed_chain = ("if not chain_valid:" in src)
    return (has_30d and has_fsync and fail_closed_chain), f"30d={has_30d}, fsync={has_fsync}, fail_closed={fail_closed_chain}"

def p_w3_04():
    s1 = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    s2 = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    ok = ("override_rate_provider=" in s1) or ("override_rate_provider=" in s2)
    return ok, f"live_override_rate_provider_wired={ok}"

def p_w3_05():
    src = (root / "quantflow/web/app.py").read_text(encoding="utf-8")
    c_wi = calls_outside_def("quantflow/web/app.py", "what_if_session", within_func="_session_start")
    has_op = "operator_id" in src
    return (c_wi >= 1 and has_op), f"start_what_if_calls={c_wi}, operator_id_bound={has_op}"

def p_w3_06():
    p = root / "quantflow/common/sre_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/sre_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("ErrorBudgetPolicy", "ErrorBudgetTier", "FREEZE", "DUAL_REVIEW"))
    return ok, f"error_budget_policy_present={ok}"

def p_w3_07():
    txt = (root / "docker/alert_rules.yml").read_text(encoding="utf-8")
    ok = "SessionAvailabilitySlowBurn" in txt
    return ok, f"has_SessionAvailabilitySlowBurn={ok}"

def p_w3_08():
    txt = (root / "docker/alertmanager.yml").read_text(encoding="utf-8")
    ok = "webhook_configs:" in txt or "email_configs:" in txt or "slack_configs:" in txt
    return ok, f"alertmanager_real_receivers={ok}"

def p_w3_09():
    txt = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    no_obsolete = "RECONCILIATION_SECRET_KEY" not in txt
    no_redis_prereq = "Redis 服务可用（DQ Monitor 需要）" not in txt
    return (no_obsolete and no_redis_prereq), f"no_obsolete_key={no_obsolete}, no_redis_prereq={no_redis_prereq}"

def p_w3_10():
    rules = [root / "docker/alert_rules.yml", root / "docker/alert_rules_ops.yml"]
    anchors = sorted(set(
        m.group(1)
        for rf in rules
        for m in re.finditer(r"docs/operations-guide\.md#([a-z0-9\-]+)", rf.read_text(encoding="utf-8"))
    ))
    ops = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    headings = set()
    for line in ops.splitlines():
        hm = re.match(r"^#+\s+(.+)$", line)
        if hm:
            slug = re.sub(r"[^\w\s-]", "", hm.group(1).lower()).strip()
            headings.add(re.sub(r"[\s]+", "-", slug))
        for am in re.finditer(r'id="([^"]+)"|name="([^"]+)"', line):
            headings.add(am.group(1) or am.group(2))
    missing = [a for a in anchors if a not in headings]
    return (len(anchors) >= 14 and len(missing) == 0), f"anchors={len(anchors)}, missing={len(missing)}"

def p_w3_11():
    p = root / "docs/architecture/ADR-0001-quasi-institutional-north-star.md"
    if not p.is_file():
        return False, "missing ADR-0001"
    txt = p.read_text(encoding="utf-8")
    ok = ("82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e" in txt) and ("DORA" in txt)
    return ok, f"adr_0001_valid={ok}"

ALL_PROBES = [
    ("W0-01", "QI-W0", "_StrictModel validate_assignment + live mutation block", p_w0_01),
    ("W0-02", "QI-W0", "_validate_live_safety requires risk.hard_limits.enabled", p_w0_02),
    ("W0-03", "QI-W0", "_validate_live_safety requires risk.exchange_health.enabled", p_w0_03),
    ("W0-04", "QI-W0", "_validate_live_safety requires non-empty state.audit_log_path", p_w0_04),
    ("W0-05", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in _OPERATIONAL_ENV_VARS (load_config safe)", p_w0_05),
    ("W0-06", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in SECRET_ENV_NAMES & no obsolete key", p_w0_06),
    ("W0-07", "QI-W0", "HashChainedAuditSink._resume_from_disk fail-closed verify_chain()", p_w0_07),
    ("W0-08", "QI-W0", "GatewayPreTradeGuard enforces price sanity/collar on reduce_only", p_w0_08),
    ("W0-09", "QI-W0", "AST dynamic-import gate allowlisting jsonable.py:85", p_w0_09),
    ("W0-10", "QI-W0", "Zero raw post-load execution.mode mutation in CLI/Web", p_w0_10),
    ("W1-01", "QI-W1", "compute_implementation_shortfall([]) -> INSUFFICIENT_SAMPLE + blocks_live", p_w1_01),
    ("W1-02", "QI-W1", "ISDiagnosticBand.INSUFFICIENT_SAMPLE declared in L0 tca_models", p_w1_02),
    ("W1-03", "QI-W1", "dsr.py:167 >= 0.95 aligned with promotion_fsm.py:135", p_w1_03),
    ("W1-04", "QI-W1", "validation_gate forwards non-Gaussian Lo DSR skew/kurtosis/returns", p_w1_04),
    ("W1-05", "QI-W1", "validation_gate Model-5 backtest includes slippage & funding/IS", p_w1_05),
    ("W1-06", "QI-W1", "require_implementation_shortfall wired in production caller", p_w1_06),
    ("W1-07", "QI-W1", "require_min_trl=True default + CSCV-PBO <= 0.25 gate", p_w1_07),
    ("W1-08", "QI-W1", "clean_ohlcv rejects non-causal fill_method='interpolate'", p_w1_08),
    ("W1-09", "QI-W1", "OpenInterestFeatures uses unit-pure OI (no mixed-unit spikes)", p_w1_09),
    ("W1-10", "QI-W1", "ml_ensemble._time_series_splits default purge_bars > 0", p_w1_10),
    ("W1-11", "QI-W1", "AIFactorStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_11),
    ("W1-12", "QI-W1", "MLEnsembleStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_12),
    ("W1-13", "QI-W1", "AITrainingPipeline drops tail NaN labels & requires real dag_hash", p_w1_13),
    ("W1-14", "QI-W1", "CLI ai train/register uses CanonicalPipeline + saves signed manifest", p_w1_14),
    ("W1-15", "QI-W1", "ModelArtifactLoader require_hmac=True + unwraps Pipeline/CalibratedClassifierCV", p_w1_15),
    ("W1-16", "QI-W1", "EsmaRecalibrationGuard + behavioral ml_test_score_gate > 3.5", p_w1_16),
    ("W2-01", "QI-W2", "PendingReservationLedger + SleeveRegistry + CVaRConstraintRepairer", p_w2_01),
    ("W2-02", "QI-W2", "RiskEngine uses typed SleeveRegistry (no substring _infer_sleeve)", p_w2_02),
    ("W2-03", "QI-W2", "TradingSession per-sleeve/symbol soft risk pause isolation", p_w2_03),
    ("W2-04", "QI-W2", "ModelRegistry require_human_approval=True & enforces STAGE_1_CONFORMANCE", p_w2_04),
    ("W2-05", "QI-W2", "DualHumanApproval + BlueGreenHandoverPlan + HysteresisRollbackPolicy in promotion_governance.py & weak sig rejected", p_w2_05),
    ("W2-06", "QI-W2", "Quasi-Inst 28d shadow soak + ML Test Score floor >= 3.5", p_w2_06),
    ("W2-07", "QI-W2", "SqliteOrderWal & HashChainedAuditSink auto-wired in TradingSession", p_w2_07),
    ("W2-08", "QI-W2", "check_clock_drift + probe_half_open + reconcile_wal_inflight prod callers", p_w2_08),
    ("W2-09", "QI-W2", "retire_on_rollback wired in production caller", p_w2_09),
    ("W2-10", "QI-W2", "replay.py wires ReplayClock + DeterministicIdProvider + deterministic_replay", p_w2_10),
    ("W2-11", "QI-W2", "RTS 6 machine-readable quantflow/config/algo_inventory.yaml", p_w2_11),
    ("W3-01", "QI-W3", "Signal-Trust bridge translating confidence_interval/top_attributions", p_w3_01),
    ("W3-02", "QI-W3", "use-session-stream.ts exponential-backoff SSE reconnect loop", p_w3_02),
    ("W3-03", "QI-W3", "StationHistoryStore rolling 30d override window + fsync + fail-closed chain", p_w3_03),
    ("W3-04", "QI-W3", "override_rate_provider wired into live TradingSession/SessionManager", p_w3_04),
    ("W3-05", "QI-W3", "web/app.py pre-start what_if_session + authenticated operator_id", p_w3_05),
    ("W3-06", "QI-W3", "ErrorBudgetPolicy 3-tier rolling 28/30d release freeze", p_w3_06),
    ("W3-07", "QI-W3", "docker/alert_rules.yml defines SessionAvailabilitySlowBurn", p_w3_07),
    ("W3-08", "QI-W3", "docker/alertmanager.yml configures real webhook/alert receivers", p_w3_08),
    ("W3-09", "QI-W3", "docs/operations-guide.md scrubs RECONCILIATION_SECRET_KEY & Redis prereq", p_w3_09),
    ("W3-10", "QI-W3", "14/14 alert runbook_url #anchors resolve in docs/operations-guide.md", p_w3_10),
    ("W3-11", "QI-W3", "docs/architecture/ADR-0001-quasi-institutional-north-star.md present", p_w3_11),
]

selected = [p for p in ALL_PROBES if wave_filter == "ALL" or p[1] == wave_filter]
results = [run_probe(pid, w, d, fn) for pid, w, d, fn in selected]
passed_n = sum(1 for r in results if r["passed"])
failed_n = len(results) - passed_n

if mode == "baseline":
    # In baseline mode on clean HEAD bf6df47, EVERY selected probe MUST fail (0 false-passes)
    false_passes = [r["id"] for r in results if r["passed"]]
    ok = len(false_passes) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "confirmed_red_on_head": failed_n,
        "false_passes": false_passes,
        "status": "PASS_BASELINE" if ok else "FAIL_BASELINE_FALSE_PASS",
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
else:
    failing = [{"id": r["id"], "detail": r["detail"]} for r in results if not r["passed"]]
    ok = len(failing) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "passed": passed_n,
        "failed": failed_n,
        "status": "PASS_ENFORCE" if ok else "FAIL_ENFORCE",
        "failing": failing,
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
'@
python -c $guardBPy $Mode $Wave
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```


### 4.5 12 份自包含分波次三宿主执行契约（4 Waves × 3 Hosts）

> 下方全部 12 份执行契约均为 **100% 独立自包含、直接复制粘贴即跑**（每份均已内联 `powershell` 栅栏版 Guard A、波次作用域 Guard B [含升级版 `W2-05`]、质量门禁、宿主专属跨供应商 Dual-Verdict 与 3-Strike 逃生阀），无需任何外部临时安装脚本，外层以四反引号 ` ````markdown ` 封装便于一键整段复制且保持内部全部 ` ```powershell ` 代码块语法纯净。

#### 宿主感知跨供应商 Dual-Verdict 矩阵（严格零自审）

| 执行宿主（Host） | 独立只读代码 Diff 审查 + 独立只读测试/反 Goodhart 审查组合 |
| :--- | :--- |
| **Antigravity** (`/ew-orchestrate --goal`) | code diff: --to agy --mode analysis --model gemini-helium-xhigh | test & anti-Goodhart diff: --to codex --mode analysis (fallback --to claude) |
| **Claude Code** (`/goal`) | code diff: --to agy --mode analysis --model gemini-helium-xhigh | test & anti-Goodhart diff: --to codex --mode analysis |
| **Codex** (`Goal/Context/Constraints/Done when`) | code diff: --to agy --mode analysis --model gemini-helium-xhigh | test & anti-Goodhart diff: --to claude --mode analysis (STRICTLY ZERO --to codex self-review) |


#### 波次 `QI-W0` 三宿主执行契约


##### `QI-W0` × Antigravity（`/ew-orchestrate --goal ... --auto`）

````markdown
/ew-orchestrate --goal "Wave QI-W0: Strict Config, HMAC Key Redaction, Fail-Closed Audit & Dynamic-Import Armor (qi-w0-security-config-foundation)" --auto

## Control-Plane Division & Hygiene
- **Evolve Runtime** = orchestration, Session/Run chain, Knowledge Gate (`evolve search --mode context`), and decision-gate SSOT.
- **Git** = code diff, clean-HEAD baseline, and worktree SSOT.
- **agy-fast** = parallel `read_file`, `batch_search`, `quick_outline`, `apply_edits`, and `run_checks` latency accelerator (explicit `cwd: "C:\Users\niko\Desktop\dev\Intelligent-Trading-System"`).
- **Hard Non-Touch**: NEVER touch the 8 uncommitted user paths (`AGENTS.md`, deleted `CLAUDE.md`, `scripts/kol_*.ps1`, `.codegraph/`, `wiki/`) or the 5 ADR-0001 frozen research docs (`README.md`, `Candidate-Baseline-(0, 3, 4, 5).md`).
- **Scope**: `quantflow/common/config.py, quantflow/common/redaction.py, quantflow/common/audit.py, quantflow/execution/pretrade_guard.py, quantflow/cli/main.py, quantflow/web/session_manager.py, tests/unit/test_architecture_layers.py, tests/unit/test_qi_w0_security_config.py`

## Wave Goals (QI-W0)
- **G1**: Close post-load live safety bypasses and live QUANTFLOW_ARTIFACT_HMAC_KEY load_config() crash | Done when: _StrictModel sets validate_assignment=True, _validate_live_safety enforces risk.hard_limits.enabled + exchange_health.enabled + non-empty state.audit_log_path, QUANTFLOW_ARTIFACT_HMAC_KEY is in _OPERATIONAL_ENV_VARS, and CLI/Web avoid raw post-load execution.mode bypass
- **G2**: Add QUANTFLOW_ARTIFACT_HMAC_KEY to CWE-532 redaction without adding obsolete RECONCILIATION_SECRET_KEY | Done when: QUANTFLOW_ARTIFACT_HMAC_KEY is present in SECRET_ENV_NAMES and scrubbed by redact_secrets(), while obsolete RECONCILIATION_SECRET_KEY remains absent from Python code
- **G3**: Enforce fail-closed audit chain resume and reduce_only price collar/sanity in L5 hard guard | Done when: HashChainedAuditSink._resume_from_disk() runs verify_chain() fail-closed raising on tampered JSONL, and GatewayPreTradeGuard validates price sanity/collar even when reduce_only=True
- **G4**: Upgrade AST architecture gate to block unallowlisted dynamic imports while allowlisting jsonable.py:85 | Done when: test_architecture_layers.py inspects importlib.import_module and __import__ across quantflow/ with explicit jsonable.py:85 allowlist, and full suite hits 100% branch coverage

## Step 1: Bootstrap Evolve Session (Machine-Valid Windows PowerShell)
```powershell
$ErrorActionPreference = 'Stop'
$SessionId = 'qi-w0-security-config-foundation'
$Objective = 'Close post-v0.12.0 Layer-0 security/config wiring holes: enable _StrictModel(validate_assignment=True) and expand _validate_live_safety(), add QUANTFLOW_ARTIFACT_HMAC_KEY to BOTH _OPERATIONAL_ENV_VARS and SECRET_ENV_NAMES (fixing live load_config crash without polluting code with obsolete RECONCILIATION_SECRET_KEY), enforce fail-closed verify_chain() on audit resume, enforce price sanity/collar on reduce_only, and upgrade AST layer test with dynamic-import detection allowlisting jsonable.py:85.'
$DoD = 'All QI-W0 goals G1-G4 verified: Guard A exits 0 on HEAD constraints (pragma<=27, 5/5 frozen docs, 8/8 user paths), Guard B -Mode enforce -Wave QI-W0 exits 0 (10/10 probes green), ruff check/format + mypy quantflow tests + pytest --cov=quantflow --cov-branch --cov-fail-under=100 pass, and independent cross-provider Dual-Verdict review passes.'
$BoundaryJson = @'
{"in_scope":["quantflow/common/config.py","quantflow/common/redaction.py","quantflow/common/audit.py","quantflow/execution/pretrade_guard.py","quantflow/cli/main.py","quantflow/web/session_manager.py","tests/unit/test_architecture_layers.py","tests/unit/test_qi_w0_security_config.py"],"out_of_scope":["AGENTS.md","CLAUDE.md","scripts/kol_export_loop.ps1","scripts/kol_near_realtime_tick.ps1","scripts/kol_notify_watch_folder.ps1","scripts/kol_on_notify_pull.ps1",".codegraph/","wiki/","docs/research/README.md","docs/research/Candidate-Baseline-0.md","docs/research/Candidate-Baseline-3.md","docs/research/Candidate-Baseline-4.md","docs/research/Candidate-Baseline-5.md","quantflow/strategy/","quantflow/signal/","frontend/","docs/operations-guide.md","NEVER add obsolete RECONCILIATION_SECRET_KEY to Python code","NO PTP hardware, physical WORM, K8s, Redis, or Rust rewrite"],"constraints":["Strict 6-layer unidirectional dependency DAG (L0..L8) with jsonable.py:85 as the sole allowlisted dynamic import","Preserve fail_under=100 + branch=true coverage and strict pragma<=27, type_ignore<=3, noqa<=4 ratchets","Zero modification to the 8 uncommitted user paths and 5 ADR-0001 frozen research baseline docs","Use --no-cov for targeted pytest subsets; run full --cov=quantflow --cov-branch --cov-fail-under=100 only on full tests/unit exit gate"],"definition_of_done":"All QI-W0 goals G1-G4 verified: Guard A exits 0 on HEAD constraints (pragma<=27, 5/5 frozen docs, 8/8 user paths), Guard B -Mode enforce -Wave QI-W0 exits 0 (10/10 probes green), ruff check/format + mypy quantflow tests + pytest --cov=quantflow --cov-branch --cov-fail-under=100 pass, and independent cross-provider Dual-Verdict review passes."}
'@
$GoalsJson = @'
[{"id":"G1","goal":"Close post-load live safety bypasses and live QUANTFLOW_ARTIFACT_HMAC_KEY load_config() crash","boundary":"quantflow/common/config.py, quantflow/cli/main.py, quantflow/web/session_manager.py","done_when":"_StrictModel sets validate_assignment=True, _validate_live_safety enforces risk.hard_limits.enabled + exchange_health.enabled + non-empty state.audit_log_path, QUANTFLOW_ARTIFACT_HMAC_KEY is in _OPERATIONAL_ENV_VARS, and CLI/Web avoid raw post-load execution.mode bypass","evidence":"pytest --no-cov tests/unit/test_qi_w0_security_config.py && Guard B -Mode enforce -Wave QI-W0 (W0-01..W0-05, W0-10)","lifecycle":["ew-analyze","ew-plan","ew-execute","ew-verify","ew-review"],"status":"pending"},{"id":"G2","goal":"Add QUANTFLOW_ARTIFACT_HMAC_KEY to CWE-532 redaction without adding obsolete RECONCILIATION_SECRET_KEY","boundary":"quantflow/common/redaction.py","done_when":"QUANTFLOW_ARTIFACT_HMAC_KEY is present in SECRET_ENV_NAMES and scrubbed by redact_secrets(), while obsolete RECONCILIATION_SECRET_KEY remains absent from Python code","evidence":"pytest --no-cov tests/unit/test_qi_w0_security_config.py && Guard B -Mode enforce -Wave QI-W0 (W0-06)","lifecycle":["ew-plan","ew-execute","ew-verify","ew-review"],"status":"pending"},{"id":"G3","goal":"Enforce fail-closed audit chain resume and reduce_only price collar/sanity in L5 hard guard","boundary":"quantflow/common/audit.py, quantflow/execution/pretrade_guard.py","done_when":"HashChainedAuditSink._resume_from_disk() runs verify_chain() fail-closed raising on tampered JSONL, and GatewayPreTradeGuard validates price sanity/collar even when reduce_only=True","evidence":"pytest --no-cov tests/unit/test_qi_w0_security_config.py tests/unit/test_w1_pr3_wal_hardguard_audit_chaos.py && Guard B -Mode enforce -Wave QI-W0 (W0-07, W0-08)","lifecycle":["ew-plan","ew-execute","ew-verify","ew-review"],"status":"pending"},{"id":"G4","goal":"Upgrade AST architecture gate to block unallowlisted dynamic imports while allowlisting jsonable.py:85","boundary":"tests/unit/test_architecture_layers.py","done_when":"test_architecture_layers.py inspects importlib.import_module and __import__ across quantflow/ with explicit jsonable.py:85 allowlist, and full suite hits 100% branch coverage","evidence":"python -m mypy quantflow tests && pytest tests/unit/test_architecture_layers.py --no-cov && pytest tests --cov=quantflow --cov-branch --cov-fail-under=100 && Guard A + Guard B QI-W0","lifecycle":["ew-execute","ew-verify","ew-review"],"status":"pending"}]
'@
evolve search 'QuantFlow quasi-institutional governance constraints' --mode context
evolve session create $Objective --id $SessionId --definition-of-done $DoD --boundary-contract $BoundaryJson --goals $GoalsJson --auto --goal-mode
evolve session step add --session $SessionId --step-id 'step-1-analyze' --command 'ew-analyze' --arg 'Audit QI-W0 security and strict-config wiring holes in config.py:17,395,473, redaction.py:25, audit.py:218, pretrade_guard.py:148, cli/main.py:1089, session_manager.py:205, and test_architecture_layers.py:57' --stage 'analyze' --goal-ref 'G1' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-2-plan' --command 'ew-plan' --stage 'plan' --goal-ref 'G1' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-3-execute-core' --command 'ew-execute' --stage 'execute' --goal-ref 'G2' --decision-ref 'post-execute' --retry-max 3
evolve session step add --session $SessionId --step-id 'reground-1' --decision-only --decision-ref 'post-reground-1'
evolve session step add --session $SessionId --step-id 'step-4-execute-hardening' --command 'ew-execute' --stage 'execute' --goal-ref 'G3' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-5-verify' --command 'ew-verify' --stage 'verify' --goal-ref 'G4' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-6-review' --command 'ew-review' --arg 'current-execution' --stage 'review' --goal-ref 'G4' --decision-ref 'post-review' --retry-max 3
evolve session step add --session $SessionId --step-id 'reground-2' --decision-only --decision-ref 'post-reground-2'
evolve session step add --session $SessionId --step-id 'step-7-auto-test' --command 'ew-auto-test' --stage 'auto-test' --goal-ref 'G4' --retry-max 3
evolve session step add --session $SessionId --step-id 'goal-audit' --decision-only --decision-ref 'post-goal-audit'
evolve session step add --session $SessionId --step-id 'session-complete' --decision-only --decision-ref 'post-execution'
```

## Step 2: Run Self-Contained Guard A (Hygiene, Frozen Docs, 8/8 User Paths & Anti-Goodhart)
```powershell
$ErrorActionPreference = 'Stop'
$guardAPy = @'
import ast, hashlib, json, subprocess, sys
from pathlib import Path

root = Path.cwd()
errors = []

# 1. Code hygiene ratchets (exact HEAD bf6df47 ceilings: pragma<=27, type:ignore<=3, noqa<=4)
pragma_count = 0
type_ignore_count = 0
noqa_count = 0
bad_dyn_imports = []
ALLOWED_DYN = {("quantflow/common/jsonable.py", 85)}

for py_file in sorted((root / "quantflow").rglob("*.py")):
    rel = py_file.relative_to(root).as_posix()
    txt = py_file.read_text(encoding="utf-8")
    for line in txt.splitlines():
        if "# pragma:" in line:
            pragma_count += 1
        if "# type: ignore" in line:
            type_ignore_count += 1
        if "# noqa" in line:
            noqa_count += 1
    tree = ast.parse(txt, filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fn = node.func
            is_dyn = (
                (isinstance(fn, ast.Attribute) and fn.attr == "import_module")
                or (isinstance(fn, ast.Name) and fn.id == "__import__")
            )
            if is_dyn and (rel, node.lineno) not in ALLOWED_DYN:
                bad_dyn_imports.append(f"{rel}:{node.lineno}")

if pragma_count > 27:
    errors.append(f"pragma ratchet exceeded: {pragma_count} > 27")
if type_ignore_count > 3:
    errors.append(f"type:ignore ratchet exceeded: {type_ignore_count} > 3")
if noqa_count > 4:
    errors.append(f"noqa ratchet exceeded: {noqa_count} > 4")
if bad_dyn_imports:
    errors.append(f"unallowlisted dynamic imports in quantflow/: {bad_dyn_imports}")

# 2. Frontend real-stack & stale-path guard (JSON key check — zero 'echarts' substring collision on recharts)
pkg = json.loads((root / "frontend/package.json").read_text(encoding="utf-8"))
all_deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
if "echarts" in all_deps:
    errors.append("forbidden echarts dependency detected in frontend/package.json")
for required_dep in ("recharts", "lightweight-charts", "@radix-ui/react-dialog"):
    if required_dep not in all_deps:
        errors.append(f"missing verified real frontend dep: {required_dep}")
if (root / "frontend/src/lib/station-types.ts").exists():
    errors.append("stale frontend/src/lib/station-types.ts must not exist; use generated/api-types.ts")
for gen_path in (
    "frontend/src/lib/generated/api-types.ts",
    "frontend/src/lib/generated/station-openapi.json",
):
    if not (root / gen_path).is_file():
        errors.append(f"missing generated OpenAPI/TS artifact: {gen_path}")

# 3. ADR-0001 5/5 frozen research baseline docs (full 64-hex SHA-256 locks)
frozen_docs = {
    "docs/research/README.md": "82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e",
    "docs/research/Candidate-Baseline-0.md": "f61b6aacea4eff2c3a3c89ca34ab3ebd6edde5140d823cf8dff80dc73da27c7f",
    "docs/research/Candidate-Baseline-3.md": "c0321e6df0ca5c97e2b9d0fd29ef7ec5ff219ec46cd490338f1e7fa67d24db2f",
    "docs/research/Candidate-Baseline-4.md": "89eb029e20ade478b14d697235764fb794b31b75bc8fa7885a46c0c027a81e8b",
    "docs/research/Candidate-Baseline-5.md": "bb9168b207c73ba2376df83334388b5ee326481a8b348d494266d1443ea7c265",
}
for rel, expected_sha in frozen_docs.items():
    p = root / rel
    if not p.is_file():
        errors.append(f"frozen doc missing: {rel}")
    else:
        actual_sha = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual_sha != expected_sha:
            errors.append(f"frozen doc mutated: {rel} actual={actual_sha} expected={expected_sha}")

# 4. 8/8 uncommitted user non-touch paths (tracked diff SHA-256 + staged check + untracked listing SHA-256)
tracked6 = [
    "AGENTS.md",
    "CLAUDE.md",
    "scripts/kol_export_loop.ps1",
    "scripts/kol_near_realtime_tick.ps1",
    "scripts/kol_notify_watch_folder.ps1",
    "scripts/kol_on_notify_pull.ps1",
]
nontouch_prefixes = tuple(tracked6) + (".codegraph/", "wiki/")
diff_bytes = subprocess.check_output(["git", "diff", "HEAD", "--", *tracked6])
diff_sha = hashlib.sha256(diff_bytes).hexdigest()
if diff_sha != "4b932b6b194ae97c116a79392792f8ddbace47d33beed596c090a98d834de2d9":
    errors.append(f"tracked user non-touch paths modified: sha256={diff_sha}")

staged = subprocess.check_output(["git", "diff", "--cached", "--name-only"], text=True).splitlines()
staged_hits = [s for s in staged if s in tracked6 or s.startswith((".codegraph/", "wiki/"))]
if staged_hits:
    errors.append(f"user non-touch paths staged in git index: {staged_hits}")

for dir_name, expected_list_sha in (
    (".codegraph", "0accd700b90b4d2265574f8164f9f0af4f5726ce3e981e535de6c547b08d0553"),
    ("wiki", "a33f9f9ae8e2672d7cc7024ab6d8bc70454efb263dd4dd00c6103b48c3f5382b"),
):
    dp = root / dir_name
    entries = []
    if dp.exists():
        for child in sorted(dp.rglob("*")):
            if child.is_file():
                entries.append(f"{child.relative_to(root).as_posix()}|{child.stat().st_size}")
    actual_list_sha = hashlib.sha256("\n".join(entries).encode("utf-8")).hexdigest()
    if actual_list_sha != expected_list_sha:
        errors.append(f"untracked user dir mutated: {dir_name} sha256={actual_list_sha}")

# 5. Dual empty-assertion & assert-True-only anti-Goodhart test armor
porcelain_lines = subprocess.check_output(["git", "status", "--porcelain"], text=True).splitlines()
touched_test_files = set()
for pl in porcelain_lines:
    if len(pl) > 3:
        candidate = pl[3:].strip().split(" -> ")[-1].replace("\\", "/")
        if candidate.startswith("tests/") and candidate.endswith(".py"):
            touched_test_files.add(candidate)

global_no_assert = 0
assert_true_only = []
strict_violations = []

for test_file in sorted((root / "tests").rglob("*.py")):
    rel = test_file.relative_to(root).as_posix()
    is_strict_file = rel in touched_test_files or test_file.name.startswith("test_qi_")
    tree = ast.parse(test_file.read_text(encoding="utf-8"), filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            asserts = [n for n in ast.walk(node) if isinstance(n, ast.Assert)]
            check_calls = [
                n for n in ast.walk(node)
                if isinstance(n, ast.Call) and (
                    (isinstance(n.func, ast.Attribute) and ("assert" in n.func.attr.lower() or n.func.attr in ("raises", "warns", "fail", "skip", "xfail")))
                    or (isinstance(n.func, ast.Name) and ("assert" in n.func.id.lower() or n.func.id in ("raises", "warns", "fail", "skip", "xfail")))
                )
            ]
            if asserts and not check_calls and all(
                isinstance(a.test, ast.Constant) and a.test.value is True for a in asserts
            ):
                assert_true_only.append(f"{rel}:{node.lineno}:{node.name}")
            if not asserts and not check_calls:
                global_no_assert += 1
                if is_strict_file:
                    strict_violations.append(f"{rel}:{node.lineno}:{node.name}")

if assert_true_only:
    errors.append(f"assert-True-only tests forbidden: {assert_true_only}")
if strict_violations:
    errors.append(f"zero-assertion tests in touched/test_qi_* files: {strict_violations}")
if global_no_assert > 84:
    errors.append(f"global no_assert test ratchet exceeded: {global_no_assert} > 84 (HEAD bf6df47 baseline)")

summary = {
    "guard": "GUARD_A",
    "status": "PASS" if not errors else "FAIL",
    "pragma": pragma_count,
    "type_ignore": type_ignore_count,
    "noqa": noqa_count,
    "global_no_assert": global_no_assert,
    "assert_true_only": len(assert_true_only),
    "frozen_docs_verified": len(frozen_docs),
    "nontouch_paths_verified": 8,
    "errors": errors,
}
print(json.dumps(summary, ensure_ascii=False))
sys.exit(0 if not errors else 1)
'@
python -c $guardAPy
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

## Step 3: Run Self-Contained Guard B (QI-W0 Behavioral + AST Probes: W0-01..W0-10 (10 probes))
```powershell
$ErrorActionPreference = 'Stop'
$Wave = 'QI-W0'
$Mode = 'enforce'
$guardBPy = @'
import ast, inspect, json, math, os, re, sys, tempfile
from pathlib import Path

mode = sys.argv[1] if len(sys.argv) > 1 else "enforce"
wave_filter = sys.argv[2] if len(sys.argv) > 2 else "ALL"
root = Path.cwd()

def parse_file(rel: str) -> ast.Module:
    p = root / rel
    return ast.parse(p.read_text(encoding="utf-8"), filename=rel)

def calls_outside_def(rel: str, target_name: str, *, within_func: str | None = None) -> int:
    p = root / rel
    if not p.is_file():
        return 0
    tree = parse_file(rel)
    scope_nodes = [tree]
    if within_func is not None:
        scope_nodes = [
            n for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == within_func
        ]
    count = 0
    for scope in scope_nodes:
        for node in ast.walk(scope):
            if isinstance(node, ast.Call):
                fn = node.func
                if isinstance(fn, ast.Name) and fn.id == target_name:
                    count += 1
                elif isinstance(fn, ast.Attribute) and fn.attr == target_name:
                    count += 1
    return count

def run_probe(pid: str, wave: str, desc: str, fn):
    try:
        ok, detail = fn()
    except Exception as exc:
        ok, detail = False, f"{type(exc).__name__}: {exc}"
    return {"id": pid, "wave": wave, "desc": desc, "passed": bool(ok), "detail": str(detail)}

# ---------------- QI-W0 Probes (10) ----------------
def p_w0_01():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig, _StrictModel
    va = bool(_StrictModel.model_config.get("validate_assignment", False))
    cfg = AppConfig()
    blocked = False
    try:
        cfg.execution.mode = "live"
    except (ValidationError, ValueError):
        blocked = True
    return (va and blocked), f"validate_assignment={va}, live_mutation_blocked={blocked}"

def p_w0_02():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": False}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.hard_limits.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_03():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": False}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.exchange_health.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_04():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": ""},
        )
        return False, "accepted live mode with empty state.audit_log_path"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_05():
    from quantflow.common.config import _OPERATIONAL_ENV_VARS, load_config
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        cfg = load_config()
        in_ops = "QUANTFLOW_ARTIFACT_HMAC_KEY" in _OPERATIONAL_ENV_VARS
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in _OPERATIONAL_ENV_VARS
        return (cfg is not None and in_ops and no_obsolete), f"in_ops={in_ops}, no_obsolete={no_obsolete}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_06():
    from quantflow.common.redaction import SECRET_ENV_NAMES, redact_secrets
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        in_names = "QUANTFLOW_ARTIFACT_HMAC_KEY" in SECRET_ENV_NAMES
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in SECRET_ENV_NAMES
        scrubbed = "qf-probe-hmac-secret-999" not in redact_secrets("err: qf-probe-hmac-secret-999")
        return (in_names and no_obsolete and scrubbed), f"in_names={in_names}, no_obsolete={no_obsolete}, scrubbed={scrubbed}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_07():
    from quantflow.common.audit import HashChainedAuditSink
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "audit.jsonl"
        sink = HashChainedAuditSink(p, hmac_secret="")
        sink.record(decision="ALLOW", reason="ok", symbol="BTC/USDT")
        raw = p.read_text(encoding="utf-8").replace("ALLOW", "TAMPERED")
        p.write_text(raw, encoding="utf-8")
        try:
            HashChainedAuditSink(p, hmac_secret="")
            return False, "_resume_from_disk accepted tampered audit chain without verify_chain()"
        except (ValueError, RuntimeError) as exc:
            return True, f"fail-closed on tampered chain: {exc}"

def p_w0_08():
    from quantflow.common.pretrade import HardRiskLimits, PreTradeCheckRequest
    from quantflow.execution.pretrade_guard import GatewayPreTradeGuard
    guard = GatewayPreTradeGuard(HardRiskLimits(enabled=True, price_collar_pct=0.05))
    dec = guard.check(PreTradeCheckRequest(
        symbol="BTC/USDT", side="sell", quantity=1.0, price=1.0, reference_price=100000.0, reduce_only=True
    ))
    return (not dec.allowed), f"reduce_only extreme collar allowed={dec.allowed}, code={dec.code}"

def p_w0_09():
    txt = (root / "tests/unit/test_architecture_layers.py").read_text(encoding="utf-8")
    ok = ("import_module" in txt) and ("__import__" in txt) and ("jsonable.py" in txt)
    return ok, f"dynamic_import_ast_gate_with_jsonable_allowlist={ok}"

def p_w0_10():
    def has_raw_mode_assign(rel: str) -> bool:
        tree = parse_file(rel)
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Attribute) and t.attr == "mode" and isinstance(t.value, ast.Attribute) and t.value.attr == "execution":
                        return True
        return False
    cli_bad = has_raw_mode_assign("quantflow/cli/main.py")
    web_bad = has_raw_mode_assign("quantflow/web/session_manager.py")
    return (not cli_bad and not web_bad), f"cli_raw_mode_assign={cli_bad}, web_raw_mode_assign={web_bad}"

# ---------------- QI-W1 Probes (16) ----------------
def p_w1_01():
    from quantflow.strategy.research.tca_is import compute_implementation_shortfall
    rep = compute_implementation_shortfall([])
    ok = (rep.diagnostic_band.value == "insufficient_sample") and (rep.blocks_live_promotion is True)
    return ok, f"band={rep.diagnostic_band.value}, blocks={rep.blocks_live_promotion}"

def p_w1_02():
    from quantflow.common.tca_models import ISDiagnosticBand
    ok = hasattr(ISDiagnosticBand, "INSUFFICIENT_SAMPLE")
    return ok, f"has_INSUFFICIENT_SAMPLE={ok}"

def p_w1_03():
    src = (root / "quantflow/strategy/validation/dsr.py").read_text(encoding="utf-8")
    ok = ('"passed": dsr >= 0.95' in src) or ("dsr >= 0.95" in src)
    return ok, f"dsr_ge_095_aligned={ok}"

def p_w1_04():
    tree = parse_file("quantflow/strategy/validation/gate.py")
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    forwards = any(k in src for k in ('"skew"', '"excess_kurtosis"', '"kurtosis"', '"returns"'))
    return forwards, f"gate_forwards_non_gaussian_dsr_moments={forwards}"

def p_w1_05():
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    m = re.search(r"BacktestEngine\(\)\.run_backtest\((.*?)\)", src, re.S)
    call_txt = m.group(1) if m else ""
    ok = ("slippage=" in call_txt) and ("funding" in call_txt or "funding_rate" in src)
    return ok, f"model5_backtest_args={call_txt.strip()[:80]}"

def p_w1_06():
    c1 = calls_outside_def("quantflow/strategy/validation/cost_fidelity.py", "require_implementation_shortfall")
    c2 = calls_outside_def("quantflow/strategy/model_registry.py", "require_implementation_shortfall")
    ok = (c1 + c2) >= 1
    return ok, f"prod_calls_cost_fidelity={c1}, model_registry={c2}"

def p_w1_07():
    from quantflow.strategy.validation.gate import validation_gate
    sig = inspect.signature(validation_gate)
    req_min = sig.parameters["require_min_trl"].default is True
    pbo_src = (root / "quantflow/strategy/validation/pbo.py").read_text(encoding="utf-8")
    pbo_param = ("pbo_ceiling" in pbo_src) or ("pbo < 0.25" in pbo_src) or ("pbo <= 0.25" in pbo_src)
    return (req_min and pbo_param), f"require_min_trl_default={req_min}, pbo_25_gate={pbo_param}"

def p_w1_08():
    import pandas as pd
    from quantflow.data.cleaner import clean_ohlcv
    df = pd.DataFrame({
        "timestamp": [1700000000000, 1700003600000, 1700007200000],
        "open": [100.0, float("nan"), 102.0],
        "high": [101.0, float("nan"), 103.0],
        "low": [99.0, float("nan"), 101.0],
        "close": [100.0, float("nan"), 102.0],
        "volume": [10.0, 10.0, 10.0],
    })
    try:
        clean_ohlcv(df, fill_method="interpolate", validate_no_future_leak=False)
        return False, "clean_ohlcv permitted non-causal fill_method='interpolate'"
    except Exception as exc:
        return True, f"rejected interpolate: {type(exc).__name__}"

def p_w1_09():
    import pandas as pd
    from quantflow.indicators.meta_features import OpenInterestFeatures
    oi = pd.DataFrame({
        "timestamp": [1000, 2000, 3000],
        "open_interest": [100.0, 1000000.0, 100.0],
        "open_interest_usd": [1000000.0, 1000000.0, 1000000.0],
        "oi_usd": [1000000.0, 1000000.0, 1000000.0],
    })
    out = OpenInterestFeatures().compute(oi)
    chg = float(out["oi_change_1"].iloc[1])
    ok = math.isfinite(chg) and abs(chg) < 1e-9
    return ok, f"unit_pure_oi_change_1={chg}"

def p_w1_10():
    from quantflow.strategy.templates.ml_ensemble import _time_series_splits
    default_purge = inspect.signature(_time_series_splits).parameters["purge_bars"].default
    ok = isinstance(default_purge, int) and default_purge > 0
    return ok, f"_time_series_splits default purge_bars={default_purge}"

def p_w1_11():
    c = calls_outside_def("quantflow/strategy/templates/ai_factor_strategy.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ai_factor.on_bar evaluate_drift ast.Call count={c}"

def p_w1_12():
    c = calls_outside_def("quantflow/strategy/templates/ml_ensemble.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ml_ensemble.on_bar evaluate_drift ast.Call count={c}"

def p_w1_13():
    src = (root / "quantflow/strategy/ai_training.py").read_text(encoding="utf-8")
    no_nan_zero = "np.where(np.isnan(y), 0, y)" not in src
    no_shape_fallback = "dag_hash = pipeline_dag_hash or f_hash" not in src
    return (no_nan_zero and no_shape_fallback), f"no_nan_zero={no_nan_zero}, no_shape_fallback={no_shape_fallback}"

def p_w1_14():
    src = (root / "quantflow/cli/main.py").read_text(encoding="utf-8")
    uses_canon = "DefaultCanonicalFeaturePipeline" in src
    passes_art = "artifact_dir=" in src
    passes_manifest = "artifact_manifest=" in src
    return (uses_canon and passes_art and passes_manifest), f"canon={uses_canon}, artifact_dir={passes_art}, manifest={passes_manifest}"

def p_w1_15():
    import numpy as np
    import pandas as pd
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
    from quantflow.strategy.model_artifact import ModelArtifactLoader, compute_local_attributions
    req_default = inspect.signature(ModelArtifactLoader.__init__).parameters["require_hmac"].default is True
    X = pd.DataFrame({"f1": np.linspace(-2, 2, 40), "f2": np.sin(np.linspace(0, 6, 40))})
    y = (X["f1"] > 0).astype(int)
    pipe = Pipeline([("s", StandardScaler()), ("clf", LogisticRegression())]).fit(X, y)
    cal = CalibratedClassifierCV(LogisticRegression(), cv=3).fit(X, y)
    row = pd.Series({"f1": 1.5, "f2": 0.5})
    a_pipe = compute_local_attributions(pipe, row, ["f1", "f2"], top_k=2)
    a_cal = compute_local_attributions(cal, row, ["f1", "f2"], top_k=2)
    unwrapped_pipe = any(abs(a.contribution - a.value) > 1e-6 for a in a_pipe)
    unwrapped_cal = any(abs(a.contribution - a.value) > 1e-6 for a in a_cal)
    return (req_default and unwrapped_pipe and unwrapped_cal), f"require_hmac={req_default}, pipe={unwrapped_pipe}, cal={unwrapped_cal}"

def p_w1_16():
    has_esma = (root / "quantflow/common/ml_governance.py").is_file() or (
        "EsmaRecalibrationGuard" in (root / "quantflow/strategy/drift_monitor.py").read_text(encoding="utf-8")
    )
    gate_src = (root / "scripts/ml_test_score_gate.py").read_text(encoding="utf-8")
    no_def_test_grep = '"def test_"' not in gate_src
    raised_floor = ("min_score: float = 3.5" in gate_src) or ("default=3.5" in gate_src)
    return (has_esma and no_def_test_grep and raised_floor), f"esma={has_esma}, no_def_test={no_def_test_grep}, floor_3_5={raised_floor}"

# ---------------- QI-W2 Probes (11) ----------------
def p_w2_01():
    p = root / "quantflow/common/portfolio_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/portfolio_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(sym in txt for sym in ("PendingReservationLedger", "SleeveRegistry", "CVaRConstraintRepairer"))
    return ok, f"portfolio_governance_symbols={ok}"

def p_w2_02():
    src = (root / "quantflow/signal/risk_engine.py").read_text(encoding="utf-8")
    ok = ("SleeveRegistry" in src) and ("def _infer_sleeve(" not in src)
    return ok, f"typed_sleeve_registry_wired={ok}"

def p_w2_03():
    src = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    ok = ("if self._risk_pauses.is_paused:" not in src) and ("is_paused_for" in src or "sleeve" in src.lower())
    return ok, f"per_sleeve_pause_isolation={ok}"

def p_w2_04():
    from quantflow.strategy.model_registry import ModelRegistry
    req_h = inspect.signature(ModelRegistry.__init__).parameters["require_human_approval"].default is True
    src = (root / "quantflow/strategy/model_registry.py").read_text(encoding="utf-8")
    no_skip_s1 = '"promotion_stage": PromotionStage.STAGE_1_CONFORMANCE.value' in src
    return (req_h and no_skip_s1), f"require_human_approval={req_h}, enforces_stage_1={no_skip_s1}"

def p_w2_05():
    from quantflow.strategy.validation.promotion_fsm import HumanLiveApproval
    pg = root / "quantflow/common/promotion_governance.py"
    required_syms = ("DualHumanApproval", "BlueGreenHandoverPlan", "HysteresisRollbackPolicy")
    found_syms = set()
    if pg.is_file():
        pg_tree = parse_file("quantflow/common/promotion_governance.py")
        found_syms = {
            n.name for n in ast.walk(pg_tree)
            if isinstance(n, (ast.ClassDef, ast.FunctionDef))
        }
    missing_syms = [s for s in required_syms if s not in found_syms]
    has_gov_symbols = pg.is_file() and not missing_syms
    weak = HumanLiveApproval(approved_by="alice", approval_signature="ok", notional_cap_usd=1000.0)
    rejects_weak = len(weak.validate()) > 0
    return (has_gov_symbols and rejects_weak), (
        f"promotion_governance={pg.is_file()}, missing_syms={missing_syms}, rejects_weak_sig={rejects_weak}"
    )

def p_w2_06():
    from quantflow.common.config import PaperReadinessConfig
    from quantflow.strategy.validation.promotion_fsm import PromotionGateFSM
    days_ok = PaperReadinessConfig().min_paper_days >= 28.0
    floor = inspect.signature(PromotionGateFSM.evaluate_stage_1_to_2).parameters["min_score_floor"].default
    floor_ok = float(floor) >= 3.5
    return (days_ok and floor_ok), f"min_paper_days={PaperReadinessConfig().min_paper_days}, min_score_floor={floor}"

def p_w2_07():
    c_wal = calls_outside_def("quantflow/trading/session.py", "SqliteOrderWal")
    c_aud = calls_outside_def("quantflow/trading/session.py", "HashChainedAuditSink")
    return (c_wal >= 1 and c_aud >= 1), f"session_calls SqliteOrderWal={c_wal}, HashChainedAuditSink={c_aud}"

def p_w2_08():
    c_clk = calls_outside_def("quantflow/trading/session.py", "check_clock_drift")
    c_prb = calls_outside_def("quantflow/trading/session.py", "probe_half_open") + calls_outside_def("quantflow/execution/engine.py", "probe_half_open")
    c_rec = calls_outside_def("quantflow/trading/session.py", "reconcile_wal_inflight")
    return (c_clk >= 1 and c_prb >= 1 and c_rec >= 1), f"clock={c_clk}, probe={c_prb}, wal_recon={c_rec}"

def p_w2_09():
    total = sum(
        calls_outside_def(p.relative_to(root).as_posix(), "retire_on_rollback")
        for p in sorted((root / "quantflow").rglob("*.py"))
    )
    return total >= 1, f"prod_calls_retire_on_rollback={total}"

def p_w2_10():
    src = (root / "quantflow/trading/replay.py").read_text(encoding="utf-8")
    ok = ("ReplayClock" in src) and ("DeterministicIdProvider" in src) and ("deterministic_replay=True" in src)
    return ok, f"replay_deterministic_wiring={ok}"

def p_w2_11():
    p = root / "quantflow/config/algo_inventory.yaml"
    if not p.is_file():
        return False, "missing quantflow/config/algo_inventory.yaml"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("owner", "operator", "venue", "strategy_version", "risk_limits", "status"))
    return ok, f"algo_inventory_valid={ok}"

# ---------------- QI-W3 Probes (11) ----------------
def p_w3_01():
    has_bridge = (root / "quantflow/common/signal_trust_bridge.py").is_file()
    sm_src = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    wired = ("confidence_lower" in sm_src) and ("factor_attributions" in sm_src)
    return (has_bridge and wired), f"bridge_file={has_bridge}, session_manager_wired={wired}"

def p_w3_02():
    src = (root / "frontend/src/hooks/use-session-stream.ts").read_text(encoding="utf-8")
    ok = ("setTimeout" in src) and ("backoff" in src.lower() or "retry" in src.lower() or "reconnect" in src.lower())
    return ok, f"sse_reconnect_loop={ok}"

def p_w3_03():
    src = (root / "quantflow/web/history.py").read_text(encoding="utf-8")
    has_30d = ("timedelta(days=30)" in src) or ("window_days" in src)
    has_fsync = "os.fsync" in src
    fail_closed_chain = ("if not chain_valid:" in src)
    return (has_30d and has_fsync and fail_closed_chain), f"30d={has_30d}, fsync={has_fsync}, fail_closed={fail_closed_chain}"

def p_w3_04():
    s1 = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    s2 = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    ok = ("override_rate_provider=" in s1) or ("override_rate_provider=" in s2)
    return ok, f"live_override_rate_provider_wired={ok}"

def p_w3_05():
    src = (root / "quantflow/web/app.py").read_text(encoding="utf-8")
    c_wi = calls_outside_def("quantflow/web/app.py", "what_if_session", within_func="_session_start")
    has_op = "operator_id" in src
    return (c_wi >= 1 and has_op), f"start_what_if_calls={c_wi}, operator_id_bound={has_op}"

def p_w3_06():
    p = root / "quantflow/common/sre_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/sre_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("ErrorBudgetPolicy", "ErrorBudgetTier", "FREEZE", "DUAL_REVIEW"))
    return ok, f"error_budget_policy_present={ok}"

def p_w3_07():
    txt = (root / "docker/alert_rules.yml").read_text(encoding="utf-8")
    ok = "SessionAvailabilitySlowBurn" in txt
    return ok, f"has_SessionAvailabilitySlowBurn={ok}"

def p_w3_08():
    txt = (root / "docker/alertmanager.yml").read_text(encoding="utf-8")
    ok = "webhook_configs:" in txt or "email_configs:" in txt or "slack_configs:" in txt
    return ok, f"alertmanager_real_receivers={ok}"

def p_w3_09():
    txt = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    no_obsolete = "RECONCILIATION_SECRET_KEY" not in txt
    no_redis_prereq = "Redis 服务可用（DQ Monitor 需要）" not in txt
    return (no_obsolete and no_redis_prereq), f"no_obsolete_key={no_obsolete}, no_redis_prereq={no_redis_prereq}"

def p_w3_10():
    rules = [root / "docker/alert_rules.yml", root / "docker/alert_rules_ops.yml"]
    anchors = sorted(set(
        m.group(1)
        for rf in rules
        for m in re.finditer(r"docs/operations-guide\.md#([a-z0-9\-]+)", rf.read_text(encoding="utf-8"))
    ))
    ops = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    headings = set()
    for line in ops.splitlines():
        hm = re.match(r"^#+\s+(.+)$", line)
        if hm:
            slug = re.sub(r"[^\w\s-]", "", hm.group(1).lower()).strip()
            headings.add(re.sub(r"[\s]+", "-", slug))
        for am in re.finditer(r'id="([^"]+)"|name="([^"]+)"', line):
            headings.add(am.group(1) or am.group(2))
    missing = [a for a in anchors if a not in headings]
    return (len(anchors) >= 14 and len(missing) == 0), f"anchors={len(anchors)}, missing={len(missing)}"

def p_w3_11():
    p = root / "docs/architecture/ADR-0001-quasi-institutional-north-star.md"
    if not p.is_file():
        return False, "missing ADR-0001"
    txt = p.read_text(encoding="utf-8")
    ok = ("82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e" in txt) and ("DORA" in txt)
    return ok, f"adr_0001_valid={ok}"

ALL_PROBES = [
    ("W0-01", "QI-W0", "_StrictModel validate_assignment + live mutation block", p_w0_01),
    ("W0-02", "QI-W0", "_validate_live_safety requires risk.hard_limits.enabled", p_w0_02),
    ("W0-03", "QI-W0", "_validate_live_safety requires risk.exchange_health.enabled", p_w0_03),
    ("W0-04", "QI-W0", "_validate_live_safety requires non-empty state.audit_log_path", p_w0_04),
    ("W0-05", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in _OPERATIONAL_ENV_VARS (load_config safe)", p_w0_05),
    ("W0-06", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in SECRET_ENV_NAMES & no obsolete key", p_w0_06),
    ("W0-07", "QI-W0", "HashChainedAuditSink._resume_from_disk fail-closed verify_chain()", p_w0_07),
    ("W0-08", "QI-W0", "GatewayPreTradeGuard enforces price sanity/collar on reduce_only", p_w0_08),
    ("W0-09", "QI-W0", "AST dynamic-import gate allowlisting jsonable.py:85", p_w0_09),
    ("W0-10", "QI-W0", "Zero raw post-load execution.mode mutation in CLI/Web", p_w0_10),
    ("W1-01", "QI-W1", "compute_implementation_shortfall([]) -> INSUFFICIENT_SAMPLE + blocks_live", p_w1_01),
    ("W1-02", "QI-W1", "ISDiagnosticBand.INSUFFICIENT_SAMPLE declared in L0 tca_models", p_w1_02),
    ("W1-03", "QI-W1", "dsr.py:167 >= 0.95 aligned with promotion_fsm.py:135", p_w1_03),
    ("W1-04", "QI-W1", "validation_gate forwards non-Gaussian Lo DSR skew/kurtosis/returns", p_w1_04),
    ("W1-05", "QI-W1", "validation_gate Model-5 backtest includes slippage & funding/IS", p_w1_05),
    ("W1-06", "QI-W1", "require_implementation_shortfall wired in production caller", p_w1_06),
    ("W1-07", "QI-W1", "require_min_trl=True default + CSCV-PBO <= 0.25 gate", p_w1_07),
    ("W1-08", "QI-W1", "clean_ohlcv rejects non-causal fill_method='interpolate'", p_w1_08),
    ("W1-09", "QI-W1", "OpenInterestFeatures uses unit-pure OI (no mixed-unit spikes)", p_w1_09),
    ("W1-10", "QI-W1", "ml_ensemble._time_series_splits default purge_bars > 0", p_w1_10),
    ("W1-11", "QI-W1", "AIFactorStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_11),
    ("W1-12", "QI-W1", "MLEnsembleStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_12),
    ("W1-13", "QI-W1", "AITrainingPipeline drops tail NaN labels & requires real dag_hash", p_w1_13),
    ("W1-14", "QI-W1", "CLI ai train/register uses CanonicalPipeline + saves signed manifest", p_w1_14),
    ("W1-15", "QI-W1", "ModelArtifactLoader require_hmac=True + unwraps Pipeline/CalibratedClassifierCV", p_w1_15),
    ("W1-16", "QI-W1", "EsmaRecalibrationGuard + behavioral ml_test_score_gate > 3.5", p_w1_16),
    ("W2-01", "QI-W2", "PendingReservationLedger + SleeveRegistry + CVaRConstraintRepairer", p_w2_01),
    ("W2-02", "QI-W2", "RiskEngine uses typed SleeveRegistry (no substring _infer_sleeve)", p_w2_02),
    ("W2-03", "QI-W2", "TradingSession per-sleeve/symbol soft risk pause isolation", p_w2_03),
    ("W2-04", "QI-W2", "ModelRegistry require_human_approval=True & enforces STAGE_1_CONFORMANCE", p_w2_04),
    ("W2-05", "QI-W2", "DualHumanApproval + BlueGreenHandoverPlan + HysteresisRollbackPolicy in promotion_governance.py & weak sig rejected", p_w2_05),
    ("W2-06", "QI-W2", "Quasi-Inst 28d shadow soak + ML Test Score floor >= 3.5", p_w2_06),
    ("W2-07", "QI-W2", "SqliteOrderWal & HashChainedAuditSink auto-wired in TradingSession", p_w2_07),
    ("W2-08", "QI-W2", "check_clock_drift + probe_half_open + reconcile_wal_inflight prod callers", p_w2_08),
    ("W2-09", "QI-W2", "retire_on_rollback wired in production caller", p_w2_09),
    ("W2-10", "QI-W2", "replay.py wires ReplayClock + DeterministicIdProvider + deterministic_replay", p_w2_10),
    ("W2-11", "QI-W2", "RTS 6 machine-readable quantflow/config/algo_inventory.yaml", p_w2_11),
    ("W3-01", "QI-W3", "Signal-Trust bridge translating confidence_interval/top_attributions", p_w3_01),
    ("W3-02", "QI-W3", "use-session-stream.ts exponential-backoff SSE reconnect loop", p_w3_02),
    ("W3-03", "QI-W3", "StationHistoryStore rolling 30d override window + fsync + fail-closed chain", p_w3_03),
    ("W3-04", "QI-W3", "override_rate_provider wired into live TradingSession/SessionManager", p_w3_04),
    ("W3-05", "QI-W3", "web/app.py pre-start what_if_session + authenticated operator_id", p_w3_05),
    ("W3-06", "QI-W3", "ErrorBudgetPolicy 3-tier rolling 28/30d release freeze", p_w3_06),
    ("W3-07", "QI-W3", "docker/alert_rules.yml defines SessionAvailabilitySlowBurn", p_w3_07),
    ("W3-08", "QI-W3", "docker/alertmanager.yml configures real webhook/alert receivers", p_w3_08),
    ("W3-09", "QI-W3", "docs/operations-guide.md scrubs RECONCILIATION_SECRET_KEY & Redis prereq", p_w3_09),
    ("W3-10", "QI-W3", "14/14 alert runbook_url #anchors resolve in docs/operations-guide.md", p_w3_10),
    ("W3-11", "QI-W3", "docs/architecture/ADR-0001-quasi-institutional-north-star.md present", p_w3_11),
]

selected = [p for p in ALL_PROBES if wave_filter == "ALL" or p[1] == wave_filter]
results = [run_probe(pid, w, d, fn) for pid, w, d, fn in selected]
passed_n = sum(1 for r in results if r["passed"])
failed_n = len(results) - passed_n

if mode == "baseline":
    # In baseline mode on clean HEAD bf6df47, EVERY selected probe MUST fail (0 false-passes)
    false_passes = [r["id"] for r in results if r["passed"]]
    ok = len(false_passes) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "confirmed_red_on_head": failed_n,
        "false_passes": false_passes,
        "status": "PASS_BASELINE" if ok else "FAIL_BASELINE_FALSE_PASS",
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
else:
    failing = [{"id": r["id"], "detail": r["detail"]} for r in results if not r["passed"]]
    ok = len(failing) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "passed": passed_n,
        "failed": failed_n,
        "status": "PASS_ENFORCE" if ok else "FAIL_ENFORCE",
        "failing": failing,
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
'@
python -c $guardBPy $Mode $Wave
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

## Step 4: Quality Gates & Full Branch Coverage Exit Gate
```powershell
$ErrorActionPreference = 'Stop'
python -m ruff format --check quantflow tests scripts
python -m ruff check quantflow tests scripts
python -m mypy quantflow tests
python -m pytest --no-cov tests/unit/test_qi_w0_security_config.py tests/unit/test_architecture_layers.py tests/unit/test_w1_pr3_wal_hardguard_audit_chaos.py
python -m pytest tests --cov=quantflow --cov-branch --cov-fail-under=100
```

## Step 5: Independent Cross-Provider Dual-Verdict Review (Antigravity Host: agy + codex; fallback claude)
```powershell
$ErrorActionPreference = 'Stop'
$CodePrompt = 'Read-only independent code-diff audit for QI-W0 (qi-w0-security-config-foundation): verify 6-layer DAG (L0..L8), zero bypasses of live safety/redaction/audit/TCA/ML contracts, zero modification of the 8 user non-touch paths or 5 ADR-0001 frozen research docs. Return PASS/FAIL with file:line evidence.'
$TestPrompt = 'Read-only independent test & anti-Goodhart audit for QI-W0 (qi-w0-security-config-foundation): verify zero empty-assertion or assert-True-only tests, zero pragma/type-ignore/noqa creep, real behavioral coverage of W0-01..W0-10 (10 probes), and 100% branch coverage integrity. Return PASS/FAIL with file:line evidence.'
evolve agent exec $CodePrompt --to agy --mode analysis --model gemini-helium-xhigh
evolve agent exec $TestPrompt --to codex --mode analysis
```

## Step 6: Decision Gate & Stop-Loss Escape Valves
- **3-Strike Cap**: `--retry-max 3` per step. On `Retry limit exceeded`, STOP and escalate.
- **Spec-Conflict / Confidence < 60 / `REGROUND_HALT`**: NEVER `proceed`; execute `escalate` or targeted `fix --target-step`.
- **Turn-Cap Valve**: Cap single-wave autonomous loop at 25 turns; checkpoint via `evolve run complete` before yielding.
```powershell
$ErrorActionPreference = 'Stop'
$SessionId = 'qi-w0-security-config-foundation'
# 1. Proceed after every-3-step reground (CONFIDENCE >= 60, zero boundary drift)
evolve run decide 'post-reground-1' --session $SessionId --verdict proceed --confidence 88 --evidence 'Guard A exit 0 + targeted pytest green' --summary 'QI wave reground-1 clean'
# 2. Fix loop back to concrete valid step-id when a probe or review fails
evolve run decide 'post-review' --session $SessionId --verdict fix --confidence 55 --target-step 'step-3-execute-core' --evidence 'Guard B probe failure' --summary 'Reopen core execution to close failing behavioral probe'
# 3. Mandatory escalate on REGROUND_HALT or CONFIDENCE < 60 without local fix
evolve run decide 'post-reground-2' --session $SessionId --verdict escalate --confidence 45 --evidence 'Spec conflict / retry exhaustion' --summary 'Escalate to human operator before proceeding'
# 4. Final Goal Audit & Session Complete (only after Guard A=0, Guard B=0, Dual-Verdict=PASS, cov100=PASS)
evolve run decide 'post-goal-audit' --session $SessionId --verdict proceed --confidence 95 --evidence 'All G1-G4 done_when + Guard B green' --summary 'All wave goals satisfied'
evolve run decide 'post-execution' --session $SessionId --verdict proceed --confidence 95 --evidence 'Full pytest cov100 + Dual-Verdict PASS' --summary 'Close wave session'
evolve session complete --session $SessionId
```
````

##### `QI-W0` × Claude Code（`/goal` 严格 Stdout 转录证据契约）

````markdown
/goal Wave QI-W0: Strict Config, HMAC Key Redaction, Fail-Closed Audit & Dynamic-Import Armor (qi-w0-security-config-foundation)

## Strict Transcript-Only Stop-Evaluator Contract
Claude Code's Stop evaluator inspects **visible stdout transcript only**. You MUST execute EVERY verification command below in exact order (generate test/JUnit/coverage artifacts BEFORE parsing them) and print full machine-readable JSON/exit-code output directly to stdout before claiming DONE.

## Scope & Hard Guardrails (QI-W0)
- **Owned In-Scope Files**: `quantflow/common/config.py, quantflow/common/redaction.py, quantflow/common/audit.py, quantflow/execution/pretrade_guard.py, quantflow/cli/main.py, quantflow/web/session_manager.py, tests/unit/test_architecture_layers.py, tests/unit/test_qi_w0_security_config.py`
- **Forbidden Non-Touch**: 8 uncommitted user paths (`AGENTS.md`, deleted `CLAUDE.md`, `scripts/kol_*.ps1`, `.codegraph/`, `wiki/`) + 5 ADR-0001 frozen research docs (`README.md`, `Candidate-Baseline-(0, 3, 4, 5).md`).
- **Goals**:
- **G1**: Close post-load live safety bypasses and live QUANTFLOW_ARTIFACT_HMAC_KEY load_config() crash | Done when: _StrictModel sets validate_assignment=True, _validate_live_safety enforces risk.hard_limits.enabled + exchange_health.enabled + non-empty state.audit_log_path, QUANTFLOW_ARTIFACT_HMAC_KEY is in _OPERATIONAL_ENV_VARS, and CLI/Web avoid raw post-load execution.mode bypass
- **G2**: Add QUANTFLOW_ARTIFACT_HMAC_KEY to CWE-532 redaction without adding obsolete RECONCILIATION_SECRET_KEY | Done when: QUANTFLOW_ARTIFACT_HMAC_KEY is present in SECRET_ENV_NAMES and scrubbed by redact_secrets(), while obsolete RECONCILIATION_SECRET_KEY remains absent from Python code
- **G3**: Enforce fail-closed audit chain resume and reduce_only price collar/sanity in L5 hard guard | Done when: HashChainedAuditSink._resume_from_disk() runs verify_chain() fail-closed raising on tampered JSONL, and GatewayPreTradeGuard validates price sanity/collar even when reduce_only=True
- **G4**: Upgrade AST architecture gate to block unallowlisted dynamic imports while allowlisting jsonable.py:85 | Done when: test_architecture_layers.py inspects importlib.import_module and __import__ across quantflow/ with explicit jsonable.py:85 allowlist, and full suite hits 100% branch coverage

## Ordered Verification & Evidence Pipeline (Run in Exact Sequence)

### 1. Run Targeted Tests & Generate JUnit Receipt FIRST (Before Reading Receipt)
```powershell
$ErrorActionPreference = 'Stop'
$TmpDir = Join-Path (Get-Location) '.evolve/tmp'
New-Item -ItemType Directory -Force -Path $TmpDir | Out-Null
$JunitPath = Join-Path $TmpDir 'qi-w0_junit.xml'
python -m pytest --no-cov tests/unit/test_qi_w0_security_config.py tests/unit/test_architecture_layers.py tests/unit/test_w1_pr3_wal_hardguard_audit_chaos.py --junitxml=$JunitPath
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$JunitCheckPy = @'
import sys
import xml.etree.ElementTree as ET

root = ET.parse(sys.argv[1]).getroot()
ts = root if root.tag == "testsuite" else root.find("testsuite")
errs = int(ts.attrib.get("errors", 0)) + int(ts.attrib.get("failures", 0))
print(f"JUNIT_VERIFIED tests={ts.attrib.get('tests')} failures={errs}")
sys.exit(0 if errs == 0 else 1)
'@
$JunitCheckPy | python - $JunitPath
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

### 2. Self-Contained Guard A (Hygiene, Frozen Docs, 8/8 User Paths & Anti-Goodhart)
```powershell
$ErrorActionPreference = 'Stop'
$guardAPy = @'
import ast, hashlib, json, subprocess, sys
from pathlib import Path

root = Path.cwd()
errors = []

# 1. Code hygiene ratchets (exact HEAD bf6df47 ceilings: pragma<=27, type:ignore<=3, noqa<=4)
pragma_count = 0
type_ignore_count = 0
noqa_count = 0
bad_dyn_imports = []
ALLOWED_DYN = {("quantflow/common/jsonable.py", 85)}

for py_file in sorted((root / "quantflow").rglob("*.py")):
    rel = py_file.relative_to(root).as_posix()
    txt = py_file.read_text(encoding="utf-8")
    for line in txt.splitlines():
        if "# pragma:" in line:
            pragma_count += 1
        if "# type: ignore" in line:
            type_ignore_count += 1
        if "# noqa" in line:
            noqa_count += 1
    tree = ast.parse(txt, filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fn = node.func
            is_dyn = (
                (isinstance(fn, ast.Attribute) and fn.attr == "import_module")
                or (isinstance(fn, ast.Name) and fn.id == "__import__")
            )
            if is_dyn and (rel, node.lineno) not in ALLOWED_DYN:
                bad_dyn_imports.append(f"{rel}:{node.lineno}")

if pragma_count > 27:
    errors.append(f"pragma ratchet exceeded: {pragma_count} > 27")
if type_ignore_count > 3:
    errors.append(f"type:ignore ratchet exceeded: {type_ignore_count} > 3")
if noqa_count > 4:
    errors.append(f"noqa ratchet exceeded: {noqa_count} > 4")
if bad_dyn_imports:
    errors.append(f"unallowlisted dynamic imports in quantflow/: {bad_dyn_imports}")

# 2. Frontend real-stack & stale-path guard (JSON key check — zero 'echarts' substring collision on recharts)
pkg = json.loads((root / "frontend/package.json").read_text(encoding="utf-8"))
all_deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
if "echarts" in all_deps:
    errors.append("forbidden echarts dependency detected in frontend/package.json")
for required_dep in ("recharts", "lightweight-charts", "@radix-ui/react-dialog"):
    if required_dep not in all_deps:
        errors.append(f"missing verified real frontend dep: {required_dep}")
if (root / "frontend/src/lib/station-types.ts").exists():
    errors.append("stale frontend/src/lib/station-types.ts must not exist; use generated/api-types.ts")
for gen_path in (
    "frontend/src/lib/generated/api-types.ts",
    "frontend/src/lib/generated/station-openapi.json",
):
    if not (root / gen_path).is_file():
        errors.append(f"missing generated OpenAPI/TS artifact: {gen_path}")

# 3. ADR-0001 5/5 frozen research baseline docs (full 64-hex SHA-256 locks)
frozen_docs = {
    "docs/research/README.md": "82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e",
    "docs/research/Candidate-Baseline-0.md": "f61b6aacea4eff2c3a3c89ca34ab3ebd6edde5140d823cf8dff80dc73da27c7f",
    "docs/research/Candidate-Baseline-3.md": "c0321e6df0ca5c97e2b9d0fd29ef7ec5ff219ec46cd490338f1e7fa67d24db2f",
    "docs/research/Candidate-Baseline-4.md": "89eb029e20ade478b14d697235764fb794b31b75bc8fa7885a46c0c027a81e8b",
    "docs/research/Candidate-Baseline-5.md": "bb9168b207c73ba2376df83334388b5ee326481a8b348d494266d1443ea7c265",
}
for rel, expected_sha in frozen_docs.items():
    p = root / rel
    if not p.is_file():
        errors.append(f"frozen doc missing: {rel}")
    else:
        actual_sha = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual_sha != expected_sha:
            errors.append(f"frozen doc mutated: {rel} actual={actual_sha} expected={expected_sha}")

# 4. 8/8 uncommitted user non-touch paths (tracked diff SHA-256 + staged check + untracked listing SHA-256)
tracked6 = [
    "AGENTS.md",
    "CLAUDE.md",
    "scripts/kol_export_loop.ps1",
    "scripts/kol_near_realtime_tick.ps1",
    "scripts/kol_notify_watch_folder.ps1",
    "scripts/kol_on_notify_pull.ps1",
]
nontouch_prefixes = tuple(tracked6) + (".codegraph/", "wiki/")
diff_bytes = subprocess.check_output(["git", "diff", "HEAD", "--", *tracked6])
diff_sha = hashlib.sha256(diff_bytes).hexdigest()
if diff_sha != "4b932b6b194ae97c116a79392792f8ddbace47d33beed596c090a98d834de2d9":
    errors.append(f"tracked user non-touch paths modified: sha256={diff_sha}")

staged = subprocess.check_output(["git", "diff", "--cached", "--name-only"], text=True).splitlines()
staged_hits = [s for s in staged if s in tracked6 or s.startswith((".codegraph/", "wiki/"))]
if staged_hits:
    errors.append(f"user non-touch paths staged in git index: {staged_hits}")

for dir_name, expected_list_sha in (
    (".codegraph", "0accd700b90b4d2265574f8164f9f0af4f5726ce3e981e535de6c547b08d0553"),
    ("wiki", "a33f9f9ae8e2672d7cc7024ab6d8bc70454efb263dd4dd00c6103b48c3f5382b"),
):
    dp = root / dir_name
    entries = []
    if dp.exists():
        for child in sorted(dp.rglob("*")):
            if child.is_file():
                entries.append(f"{child.relative_to(root).as_posix()}|{child.stat().st_size}")
    actual_list_sha = hashlib.sha256("\n".join(entries).encode("utf-8")).hexdigest()
    if actual_list_sha != expected_list_sha:
        errors.append(f"untracked user dir mutated: {dir_name} sha256={actual_list_sha}")

# 5. Dual empty-assertion & assert-True-only anti-Goodhart test armor
porcelain_lines = subprocess.check_output(["git", "status", "--porcelain"], text=True).splitlines()
touched_test_files = set()
for pl in porcelain_lines:
    if len(pl) > 3:
        candidate = pl[3:].strip().split(" -> ")[-1].replace("\\", "/")
        if candidate.startswith("tests/") and candidate.endswith(".py"):
            touched_test_files.add(candidate)

global_no_assert = 0
assert_true_only = []
strict_violations = []

for test_file in sorted((root / "tests").rglob("*.py")):
    rel = test_file.relative_to(root).as_posix()
    is_strict_file = rel in touched_test_files or test_file.name.startswith("test_qi_")
    tree = ast.parse(test_file.read_text(encoding="utf-8"), filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            asserts = [n for n in ast.walk(node) if isinstance(n, ast.Assert)]
            check_calls = [
                n for n in ast.walk(node)
                if isinstance(n, ast.Call) and (
                    (isinstance(n.func, ast.Attribute) and ("assert" in n.func.attr.lower() or n.func.attr in ("raises", "warns", "fail", "skip", "xfail")))
                    or (isinstance(n.func, ast.Name) and ("assert" in n.func.id.lower() or n.func.id in ("raises", "warns", "fail", "skip", "xfail")))
                )
            ]
            if asserts and not check_calls and all(
                isinstance(a.test, ast.Constant) and a.test.value is True for a in asserts
            ):
                assert_true_only.append(f"{rel}:{node.lineno}:{node.name}")
            if not asserts and not check_calls:
                global_no_assert += 1
                if is_strict_file:
                    strict_violations.append(f"{rel}:{node.lineno}:{node.name}")

if assert_true_only:
    errors.append(f"assert-True-only tests forbidden: {assert_true_only}")
if strict_violations:
    errors.append(f"zero-assertion tests in touched/test_qi_* files: {strict_violations}")
if global_no_assert > 84:
    errors.append(f"global no_assert test ratchet exceeded: {global_no_assert} > 84 (HEAD bf6df47 baseline)")

summary = {
    "guard": "GUARD_A",
    "status": "PASS" if not errors else "FAIL",
    "pragma": pragma_count,
    "type_ignore": type_ignore_count,
    "noqa": noqa_count,
    "global_no_assert": global_no_assert,
    "assert_true_only": len(assert_true_only),
    "frozen_docs_verified": len(frozen_docs),
    "nontouch_paths_verified": 8,
    "errors": errors,
}
print(json.dumps(summary, ensure_ascii=False))
sys.exit(0 if not errors else 1)
'@
python -c $guardAPy
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

### 3. Self-Contained Guard B (QI-W0 Behavioral + AST Probes: W0-01..W0-10 (10 probes))
```powershell
$ErrorActionPreference = 'Stop'
$Wave = 'QI-W0'
$Mode = 'enforce'
$guardBPy = @'
import ast, inspect, json, math, os, re, sys, tempfile
from pathlib import Path

mode = sys.argv[1] if len(sys.argv) > 1 else "enforce"
wave_filter = sys.argv[2] if len(sys.argv) > 2 else "ALL"
root = Path.cwd()

def parse_file(rel: str) -> ast.Module:
    p = root / rel
    return ast.parse(p.read_text(encoding="utf-8"), filename=rel)

def calls_outside_def(rel: str, target_name: str, *, within_func: str | None = None) -> int:
    p = root / rel
    if not p.is_file():
        return 0
    tree = parse_file(rel)
    scope_nodes = [tree]
    if within_func is not None:
        scope_nodes = [
            n for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == within_func
        ]
    count = 0
    for scope in scope_nodes:
        for node in ast.walk(scope):
            if isinstance(node, ast.Call):
                fn = node.func
                if isinstance(fn, ast.Name) and fn.id == target_name:
                    count += 1
                elif isinstance(fn, ast.Attribute) and fn.attr == target_name:
                    count += 1
    return count

def run_probe(pid: str, wave: str, desc: str, fn):
    try:
        ok, detail = fn()
    except Exception as exc:
        ok, detail = False, f"{type(exc).__name__}: {exc}"
    return {"id": pid, "wave": wave, "desc": desc, "passed": bool(ok), "detail": str(detail)}

# ---------------- QI-W0 Probes (10) ----------------
def p_w0_01():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig, _StrictModel
    va = bool(_StrictModel.model_config.get("validate_assignment", False))
    cfg = AppConfig()
    blocked = False
    try:
        cfg.execution.mode = "live"
    except (ValidationError, ValueError):
        blocked = True
    return (va and blocked), f"validate_assignment={va}, live_mutation_blocked={blocked}"

def p_w0_02():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": False}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.hard_limits.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_03():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": False}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.exchange_health.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_04():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": ""},
        )
        return False, "accepted live mode with empty state.audit_log_path"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_05():
    from quantflow.common.config import _OPERATIONAL_ENV_VARS, load_config
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        cfg = load_config()
        in_ops = "QUANTFLOW_ARTIFACT_HMAC_KEY" in _OPERATIONAL_ENV_VARS
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in _OPERATIONAL_ENV_VARS
        return (cfg is not None and in_ops and no_obsolete), f"in_ops={in_ops}, no_obsolete={no_obsolete}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_06():
    from quantflow.common.redaction import SECRET_ENV_NAMES, redact_secrets
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        in_names = "QUANTFLOW_ARTIFACT_HMAC_KEY" in SECRET_ENV_NAMES
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in SECRET_ENV_NAMES
        scrubbed = "qf-probe-hmac-secret-999" not in redact_secrets("err: qf-probe-hmac-secret-999")
        return (in_names and no_obsolete and scrubbed), f"in_names={in_names}, no_obsolete={no_obsolete}, scrubbed={scrubbed}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_07():
    from quantflow.common.audit import HashChainedAuditSink
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "audit.jsonl"
        sink = HashChainedAuditSink(p, hmac_secret="")
        sink.record(decision="ALLOW", reason="ok", symbol="BTC/USDT")
        raw = p.read_text(encoding="utf-8").replace("ALLOW", "TAMPERED")
        p.write_text(raw, encoding="utf-8")
        try:
            HashChainedAuditSink(p, hmac_secret="")
            return False, "_resume_from_disk accepted tampered audit chain without verify_chain()"
        except (ValueError, RuntimeError) as exc:
            return True, f"fail-closed on tampered chain: {exc}"

def p_w0_08():
    from quantflow.common.pretrade import HardRiskLimits, PreTradeCheckRequest
    from quantflow.execution.pretrade_guard import GatewayPreTradeGuard
    guard = GatewayPreTradeGuard(HardRiskLimits(enabled=True, price_collar_pct=0.05))
    dec = guard.check(PreTradeCheckRequest(
        symbol="BTC/USDT", side="sell", quantity=1.0, price=1.0, reference_price=100000.0, reduce_only=True
    ))
    return (not dec.allowed), f"reduce_only extreme collar allowed={dec.allowed}, code={dec.code}"

def p_w0_09():
    txt = (root / "tests/unit/test_architecture_layers.py").read_text(encoding="utf-8")
    ok = ("import_module" in txt) and ("__import__" in txt) and ("jsonable.py" in txt)
    return ok, f"dynamic_import_ast_gate_with_jsonable_allowlist={ok}"

def p_w0_10():
    def has_raw_mode_assign(rel: str) -> bool:
        tree = parse_file(rel)
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Attribute) and t.attr == "mode" and isinstance(t.value, ast.Attribute) and t.value.attr == "execution":
                        return True
        return False
    cli_bad = has_raw_mode_assign("quantflow/cli/main.py")
    web_bad = has_raw_mode_assign("quantflow/web/session_manager.py")
    return (not cli_bad and not web_bad), f"cli_raw_mode_assign={cli_bad}, web_raw_mode_assign={web_bad}"

# ---------------- QI-W1 Probes (16) ----------------
def p_w1_01():
    from quantflow.strategy.research.tca_is import compute_implementation_shortfall
    rep = compute_implementation_shortfall([])
    ok = (rep.diagnostic_band.value == "insufficient_sample") and (rep.blocks_live_promotion is True)
    return ok, f"band={rep.diagnostic_band.value}, blocks={rep.blocks_live_promotion}"

def p_w1_02():
    from quantflow.common.tca_models import ISDiagnosticBand
    ok = hasattr(ISDiagnosticBand, "INSUFFICIENT_SAMPLE")
    return ok, f"has_INSUFFICIENT_SAMPLE={ok}"

def p_w1_03():
    src = (root / "quantflow/strategy/validation/dsr.py").read_text(encoding="utf-8")
    ok = ('"passed": dsr >= 0.95' in src) or ("dsr >= 0.95" in src)
    return ok, f"dsr_ge_095_aligned={ok}"

def p_w1_04():
    tree = parse_file("quantflow/strategy/validation/gate.py")
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    forwards = any(k in src for k in ('"skew"', '"excess_kurtosis"', '"kurtosis"', '"returns"'))
    return forwards, f"gate_forwards_non_gaussian_dsr_moments={forwards}"

def p_w1_05():
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    m = re.search(r"BacktestEngine\(\)\.run_backtest\((.*?)\)", src, re.S)
    call_txt = m.group(1) if m else ""
    ok = ("slippage=" in call_txt) and ("funding" in call_txt or "funding_rate" in src)
    return ok, f"model5_backtest_args={call_txt.strip()[:80]}"

def p_w1_06():
    c1 = calls_outside_def("quantflow/strategy/validation/cost_fidelity.py", "require_implementation_shortfall")
    c2 = calls_outside_def("quantflow/strategy/model_registry.py", "require_implementation_shortfall")
    ok = (c1 + c2) >= 1
    return ok, f"prod_calls_cost_fidelity={c1}, model_registry={c2}"

def p_w1_07():
    from quantflow.strategy.validation.gate import validation_gate
    sig = inspect.signature(validation_gate)
    req_min = sig.parameters["require_min_trl"].default is True
    pbo_src = (root / "quantflow/strategy/validation/pbo.py").read_text(encoding="utf-8")
    pbo_param = ("pbo_ceiling" in pbo_src) or ("pbo < 0.25" in pbo_src) or ("pbo <= 0.25" in pbo_src)
    return (req_min and pbo_param), f"require_min_trl_default={req_min}, pbo_25_gate={pbo_param}"

def p_w1_08():
    import pandas as pd
    from quantflow.data.cleaner import clean_ohlcv
    df = pd.DataFrame({
        "timestamp": [1700000000000, 1700003600000, 1700007200000],
        "open": [100.0, float("nan"), 102.0],
        "high": [101.0, float("nan"), 103.0],
        "low": [99.0, float("nan"), 101.0],
        "close": [100.0, float("nan"), 102.0],
        "volume": [10.0, 10.0, 10.0],
    })
    try:
        clean_ohlcv(df, fill_method="interpolate", validate_no_future_leak=False)
        return False, "clean_ohlcv permitted non-causal fill_method='interpolate'"
    except Exception as exc:
        return True, f"rejected interpolate: {type(exc).__name__}"

def p_w1_09():
    import pandas as pd
    from quantflow.indicators.meta_features import OpenInterestFeatures
    oi = pd.DataFrame({
        "timestamp": [1000, 2000, 3000],
        "open_interest": [100.0, 1000000.0, 100.0],
        "open_interest_usd": [1000000.0, 1000000.0, 1000000.0],
        "oi_usd": [1000000.0, 1000000.0, 1000000.0],
    })
    out = OpenInterestFeatures().compute(oi)
    chg = float(out["oi_change_1"].iloc[1])
    ok = math.isfinite(chg) and abs(chg) < 1e-9
    return ok, f"unit_pure_oi_change_1={chg}"

def p_w1_10():
    from quantflow.strategy.templates.ml_ensemble import _time_series_splits
    default_purge = inspect.signature(_time_series_splits).parameters["purge_bars"].default
    ok = isinstance(default_purge, int) and default_purge > 0
    return ok, f"_time_series_splits default purge_bars={default_purge}"

def p_w1_11():
    c = calls_outside_def("quantflow/strategy/templates/ai_factor_strategy.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ai_factor.on_bar evaluate_drift ast.Call count={c}"

def p_w1_12():
    c = calls_outside_def("quantflow/strategy/templates/ml_ensemble.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ml_ensemble.on_bar evaluate_drift ast.Call count={c}"

def p_w1_13():
    src = (root / "quantflow/strategy/ai_training.py").read_text(encoding="utf-8")
    no_nan_zero = "np.where(np.isnan(y), 0, y)" not in src
    no_shape_fallback = "dag_hash = pipeline_dag_hash or f_hash" not in src
    return (no_nan_zero and no_shape_fallback), f"no_nan_zero={no_nan_zero}, no_shape_fallback={no_shape_fallback}"

def p_w1_14():
    src = (root / "quantflow/cli/main.py").read_text(encoding="utf-8")
    uses_canon = "DefaultCanonicalFeaturePipeline" in src
    passes_art = "artifact_dir=" in src
    passes_manifest = "artifact_manifest=" in src
    return (uses_canon and passes_art and passes_manifest), f"canon={uses_canon}, artifact_dir={passes_art}, manifest={passes_manifest}"

def p_w1_15():
    import numpy as np
    import pandas as pd
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
    from quantflow.strategy.model_artifact import ModelArtifactLoader, compute_local_attributions
    req_default = inspect.signature(ModelArtifactLoader.__init__).parameters["require_hmac"].default is True
    X = pd.DataFrame({"f1": np.linspace(-2, 2, 40), "f2": np.sin(np.linspace(0, 6, 40))})
    y = (X["f1"] > 0).astype(int)
    pipe = Pipeline([("s", StandardScaler()), ("clf", LogisticRegression())]).fit(X, y)
    cal = CalibratedClassifierCV(LogisticRegression(), cv=3).fit(X, y)
    row = pd.Series({"f1": 1.5, "f2": 0.5})
    a_pipe = compute_local_attributions(pipe, row, ["f1", "f2"], top_k=2)
    a_cal = compute_local_attributions(cal, row, ["f1", "f2"], top_k=2)
    unwrapped_pipe = any(abs(a.contribution - a.value) > 1e-6 for a in a_pipe)
    unwrapped_cal = any(abs(a.contribution - a.value) > 1e-6 for a in a_cal)
    return (req_default and unwrapped_pipe and unwrapped_cal), f"require_hmac={req_default}, pipe={unwrapped_pipe}, cal={unwrapped_cal}"

def p_w1_16():
    has_esma = (root / "quantflow/common/ml_governance.py").is_file() or (
        "EsmaRecalibrationGuard" in (root / "quantflow/strategy/drift_monitor.py").read_text(encoding="utf-8")
    )
    gate_src = (root / "scripts/ml_test_score_gate.py").read_text(encoding="utf-8")
    no_def_test_grep = '"def test_"' not in gate_src
    raised_floor = ("min_score: float = 3.5" in gate_src) or ("default=3.5" in gate_src)
    return (has_esma and no_def_test_grep and raised_floor), f"esma={has_esma}, no_def_test={no_def_test_grep}, floor_3_5={raised_floor}"

# ---------------- QI-W2 Probes (11) ----------------
def p_w2_01():
    p = root / "quantflow/common/portfolio_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/portfolio_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(sym in txt for sym in ("PendingReservationLedger", "SleeveRegistry", "CVaRConstraintRepairer"))
    return ok, f"portfolio_governance_symbols={ok}"

def p_w2_02():
    src = (root / "quantflow/signal/risk_engine.py").read_text(encoding="utf-8")
    ok = ("SleeveRegistry" in src) and ("def _infer_sleeve(" not in src)
    return ok, f"typed_sleeve_registry_wired={ok}"

def p_w2_03():
    src = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    ok = ("if self._risk_pauses.is_paused:" not in src) and ("is_paused_for" in src or "sleeve" in src.lower())
    return ok, f"per_sleeve_pause_isolation={ok}"

def p_w2_04():
    from quantflow.strategy.model_registry import ModelRegistry
    req_h = inspect.signature(ModelRegistry.__init__).parameters["require_human_approval"].default is True
    src = (root / "quantflow/strategy/model_registry.py").read_text(encoding="utf-8")
    no_skip_s1 = '"promotion_stage": PromotionStage.STAGE_1_CONFORMANCE.value' in src
    return (req_h and no_skip_s1), f"require_human_approval={req_h}, enforces_stage_1={no_skip_s1}"

def p_w2_05():
    from quantflow.strategy.validation.promotion_fsm import HumanLiveApproval
    pg = root / "quantflow/common/promotion_governance.py"
    required_syms = ("DualHumanApproval", "BlueGreenHandoverPlan", "HysteresisRollbackPolicy")
    found_syms = set()
    if pg.is_file():
        pg_tree = parse_file("quantflow/common/promotion_governance.py")
        found_syms = {
            n.name for n in ast.walk(pg_tree)
            if isinstance(n, (ast.ClassDef, ast.FunctionDef))
        }
    missing_syms = [s for s in required_syms if s not in found_syms]
    has_gov_symbols = pg.is_file() and not missing_syms
    weak = HumanLiveApproval(approved_by="alice", approval_signature="ok", notional_cap_usd=1000.0)
    rejects_weak = len(weak.validate()) > 0
    return (has_gov_symbols and rejects_weak), (
        f"promotion_governance={pg.is_file()}, missing_syms={missing_syms}, rejects_weak_sig={rejects_weak}"
    )

def p_w2_06():
    from quantflow.common.config import PaperReadinessConfig
    from quantflow.strategy.validation.promotion_fsm import PromotionGateFSM
    days_ok = PaperReadinessConfig().min_paper_days >= 28.0
    floor = inspect.signature(PromotionGateFSM.evaluate_stage_1_to_2).parameters["min_score_floor"].default
    floor_ok = float(floor) >= 3.5
    return (days_ok and floor_ok), f"min_paper_days={PaperReadinessConfig().min_paper_days}, min_score_floor={floor}"

def p_w2_07():
    c_wal = calls_outside_def("quantflow/trading/session.py", "SqliteOrderWal")
    c_aud = calls_outside_def("quantflow/trading/session.py", "HashChainedAuditSink")
    return (c_wal >= 1 and c_aud >= 1), f"session_calls SqliteOrderWal={c_wal}, HashChainedAuditSink={c_aud}"

def p_w2_08():
    c_clk = calls_outside_def("quantflow/trading/session.py", "check_clock_drift")
    c_prb = calls_outside_def("quantflow/trading/session.py", "probe_half_open") + calls_outside_def("quantflow/execution/engine.py", "probe_half_open")
    c_rec = calls_outside_def("quantflow/trading/session.py", "reconcile_wal_inflight")
    return (c_clk >= 1 and c_prb >= 1 and c_rec >= 1), f"clock={c_clk}, probe={c_prb}, wal_recon={c_rec}"

def p_w2_09():
    total = sum(
        calls_outside_def(p.relative_to(root).as_posix(), "retire_on_rollback")
        for p in sorted((root / "quantflow").rglob("*.py"))
    )
    return total >= 1, f"prod_calls_retire_on_rollback={total}"

def p_w2_10():
    src = (root / "quantflow/trading/replay.py").read_text(encoding="utf-8")
    ok = ("ReplayClock" in src) and ("DeterministicIdProvider" in src) and ("deterministic_replay=True" in src)
    return ok, f"replay_deterministic_wiring={ok}"

def p_w2_11():
    p = root / "quantflow/config/algo_inventory.yaml"
    if not p.is_file():
        return False, "missing quantflow/config/algo_inventory.yaml"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("owner", "operator", "venue", "strategy_version", "risk_limits", "status"))
    return ok, f"algo_inventory_valid={ok}"

# ---------------- QI-W3 Probes (11) ----------------
def p_w3_01():
    has_bridge = (root / "quantflow/common/signal_trust_bridge.py").is_file()
    sm_src = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    wired = ("confidence_lower" in sm_src) and ("factor_attributions" in sm_src)
    return (has_bridge and wired), f"bridge_file={has_bridge}, session_manager_wired={wired}"

def p_w3_02():
    src = (root / "frontend/src/hooks/use-session-stream.ts").read_text(encoding="utf-8")
    ok = ("setTimeout" in src) and ("backoff" in src.lower() or "retry" in src.lower() or "reconnect" in src.lower())
    return ok, f"sse_reconnect_loop={ok}"

def p_w3_03():
    src = (root / "quantflow/web/history.py").read_text(encoding="utf-8")
    has_30d = ("timedelta(days=30)" in src) or ("window_days" in src)
    has_fsync = "os.fsync" in src
    fail_closed_chain = ("if not chain_valid:" in src)
    return (has_30d and has_fsync and fail_closed_chain), f"30d={has_30d}, fsync={has_fsync}, fail_closed={fail_closed_chain}"

def p_w3_04():
    s1 = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    s2 = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    ok = ("override_rate_provider=" in s1) or ("override_rate_provider=" in s2)
    return ok, f"live_override_rate_provider_wired={ok}"

def p_w3_05():
    src = (root / "quantflow/web/app.py").read_text(encoding="utf-8")
    c_wi = calls_outside_def("quantflow/web/app.py", "what_if_session", within_func="_session_start")
    has_op = "operator_id" in src
    return (c_wi >= 1 and has_op), f"start_what_if_calls={c_wi}, operator_id_bound={has_op}"

def p_w3_06():
    p = root / "quantflow/common/sre_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/sre_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("ErrorBudgetPolicy", "ErrorBudgetTier", "FREEZE", "DUAL_REVIEW"))
    return ok, f"error_budget_policy_present={ok}"

def p_w3_07():
    txt = (root / "docker/alert_rules.yml").read_text(encoding="utf-8")
    ok = "SessionAvailabilitySlowBurn" in txt
    return ok, f"has_SessionAvailabilitySlowBurn={ok}"

def p_w3_08():
    txt = (root / "docker/alertmanager.yml").read_text(encoding="utf-8")
    ok = "webhook_configs:" in txt or "email_configs:" in txt or "slack_configs:" in txt
    return ok, f"alertmanager_real_receivers={ok}"

def p_w3_09():
    txt = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    no_obsolete = "RECONCILIATION_SECRET_KEY" not in txt
    no_redis_prereq = "Redis 服务可用（DQ Monitor 需要）" not in txt
    return (no_obsolete and no_redis_prereq), f"no_obsolete_key={no_obsolete}, no_redis_prereq={no_redis_prereq}"

def p_w3_10():
    rules = [root / "docker/alert_rules.yml", root / "docker/alert_rules_ops.yml"]
    anchors = sorted(set(
        m.group(1)
        for rf in rules
        for m in re.finditer(r"docs/operations-guide\.md#([a-z0-9\-]+)", rf.read_text(encoding="utf-8"))
    ))
    ops = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    headings = set()
    for line in ops.splitlines():
        hm = re.match(r"^#+\s+(.+)$", line)
        if hm:
            slug = re.sub(r"[^\w\s-]", "", hm.group(1).lower()).strip()
            headings.add(re.sub(r"[\s]+", "-", slug))
        for am in re.finditer(r'id="([^"]+)"|name="([^"]+)"', line):
            headings.add(am.group(1) or am.group(2))
    missing = [a for a in anchors if a not in headings]
    return (len(anchors) >= 14 and len(missing) == 0), f"anchors={len(anchors)}, missing={len(missing)}"

def p_w3_11():
    p = root / "docs/architecture/ADR-0001-quasi-institutional-north-star.md"
    if not p.is_file():
        return False, "missing ADR-0001"
    txt = p.read_text(encoding="utf-8")
    ok = ("82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e" in txt) and ("DORA" in txt)
    return ok, f"adr_0001_valid={ok}"

ALL_PROBES = [
    ("W0-01", "QI-W0", "_StrictModel validate_assignment + live mutation block", p_w0_01),
    ("W0-02", "QI-W0", "_validate_live_safety requires risk.hard_limits.enabled", p_w0_02),
    ("W0-03", "QI-W0", "_validate_live_safety requires risk.exchange_health.enabled", p_w0_03),
    ("W0-04", "QI-W0", "_validate_live_safety requires non-empty state.audit_log_path", p_w0_04),
    ("W0-05", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in _OPERATIONAL_ENV_VARS (load_config safe)", p_w0_05),
    ("W0-06", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in SECRET_ENV_NAMES & no obsolete key", p_w0_06),
    ("W0-07", "QI-W0", "HashChainedAuditSink._resume_from_disk fail-closed verify_chain()", p_w0_07),
    ("W0-08", "QI-W0", "GatewayPreTradeGuard enforces price sanity/collar on reduce_only", p_w0_08),
    ("W0-09", "QI-W0", "AST dynamic-import gate allowlisting jsonable.py:85", p_w0_09),
    ("W0-10", "QI-W0", "Zero raw post-load execution.mode mutation in CLI/Web", p_w0_10),
    ("W1-01", "QI-W1", "compute_implementation_shortfall([]) -> INSUFFICIENT_SAMPLE + blocks_live", p_w1_01),
    ("W1-02", "QI-W1", "ISDiagnosticBand.INSUFFICIENT_SAMPLE declared in L0 tca_models", p_w1_02),
    ("W1-03", "QI-W1", "dsr.py:167 >= 0.95 aligned with promotion_fsm.py:135", p_w1_03),
    ("W1-04", "QI-W1", "validation_gate forwards non-Gaussian Lo DSR skew/kurtosis/returns", p_w1_04),
    ("W1-05", "QI-W1", "validation_gate Model-5 backtest includes slippage & funding/IS", p_w1_05),
    ("W1-06", "QI-W1", "require_implementation_shortfall wired in production caller", p_w1_06),
    ("W1-07", "QI-W1", "require_min_trl=True default + CSCV-PBO <= 0.25 gate", p_w1_07),
    ("W1-08", "QI-W1", "clean_ohlcv rejects non-causal fill_method='interpolate'", p_w1_08),
    ("W1-09", "QI-W1", "OpenInterestFeatures uses unit-pure OI (no mixed-unit spikes)", p_w1_09),
    ("W1-10", "QI-W1", "ml_ensemble._time_series_splits default purge_bars > 0", p_w1_10),
    ("W1-11", "QI-W1", "AIFactorStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_11),
    ("W1-12", "QI-W1", "MLEnsembleStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_12),
    ("W1-13", "QI-W1", "AITrainingPipeline drops tail NaN labels & requires real dag_hash", p_w1_13),
    ("W1-14", "QI-W1", "CLI ai train/register uses CanonicalPipeline + saves signed manifest", p_w1_14),
    ("W1-15", "QI-W1", "ModelArtifactLoader require_hmac=True + unwraps Pipeline/CalibratedClassifierCV", p_w1_15),
    ("W1-16", "QI-W1", "EsmaRecalibrationGuard + behavioral ml_test_score_gate > 3.5", p_w1_16),
    ("W2-01", "QI-W2", "PendingReservationLedger + SleeveRegistry + CVaRConstraintRepairer", p_w2_01),
    ("W2-02", "QI-W2", "RiskEngine uses typed SleeveRegistry (no substring _infer_sleeve)", p_w2_02),
    ("W2-03", "QI-W2", "TradingSession per-sleeve/symbol soft risk pause isolation", p_w2_03),
    ("W2-04", "QI-W2", "ModelRegistry require_human_approval=True & enforces STAGE_1_CONFORMANCE", p_w2_04),
    ("W2-05", "QI-W2", "DualHumanApproval + BlueGreenHandoverPlan + HysteresisRollbackPolicy in promotion_governance.py & weak sig rejected", p_w2_05),
    ("W2-06", "QI-W2", "Quasi-Inst 28d shadow soak + ML Test Score floor >= 3.5", p_w2_06),
    ("W2-07", "QI-W2", "SqliteOrderWal & HashChainedAuditSink auto-wired in TradingSession", p_w2_07),
    ("W2-08", "QI-W2", "check_clock_drift + probe_half_open + reconcile_wal_inflight prod callers", p_w2_08),
    ("W2-09", "QI-W2", "retire_on_rollback wired in production caller", p_w2_09),
    ("W2-10", "QI-W2", "replay.py wires ReplayClock + DeterministicIdProvider + deterministic_replay", p_w2_10),
    ("W2-11", "QI-W2", "RTS 6 machine-readable quantflow/config/algo_inventory.yaml", p_w2_11),
    ("W3-01", "QI-W3", "Signal-Trust bridge translating confidence_interval/top_attributions", p_w3_01),
    ("W3-02", "QI-W3", "use-session-stream.ts exponential-backoff SSE reconnect loop", p_w3_02),
    ("W3-03", "QI-W3", "StationHistoryStore rolling 30d override window + fsync + fail-closed chain", p_w3_03),
    ("W3-04", "QI-W3", "override_rate_provider wired into live TradingSession/SessionManager", p_w3_04),
    ("W3-05", "QI-W3", "web/app.py pre-start what_if_session + authenticated operator_id", p_w3_05),
    ("W3-06", "QI-W3", "ErrorBudgetPolicy 3-tier rolling 28/30d release freeze", p_w3_06),
    ("W3-07", "QI-W3", "docker/alert_rules.yml defines SessionAvailabilitySlowBurn", p_w3_07),
    ("W3-08", "QI-W3", "docker/alertmanager.yml configures real webhook/alert receivers", p_w3_08),
    ("W3-09", "QI-W3", "docs/operations-guide.md scrubs RECONCILIATION_SECRET_KEY & Redis prereq", p_w3_09),
    ("W3-10", "QI-W3", "14/14 alert runbook_url #anchors resolve in docs/operations-guide.md", p_w3_10),
    ("W3-11", "QI-W3", "docs/architecture/ADR-0001-quasi-institutional-north-star.md present", p_w3_11),
]

selected = [p for p in ALL_PROBES if wave_filter == "ALL" or p[1] == wave_filter]
results = [run_probe(pid, w, d, fn) for pid, w, d, fn in selected]
passed_n = sum(1 for r in results if r["passed"])
failed_n = len(results) - passed_n

if mode == "baseline":
    # In baseline mode on clean HEAD bf6df47, EVERY selected probe MUST fail (0 false-passes)
    false_passes = [r["id"] for r in results if r["passed"]]
    ok = len(false_passes) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "confirmed_red_on_head": failed_n,
        "false_passes": false_passes,
        "status": "PASS_BASELINE" if ok else "FAIL_BASELINE_FALSE_PASS",
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
else:
    failing = [{"id": r["id"], "detail": r["detail"]} for r in results if not r["passed"]]
    ok = len(failing) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "passed": passed_n,
        "failed": failed_n,
        "status": "PASS_ENFORCE" if ok else "FAIL_ENFORCE",
        "failing": failing,
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
'@
python -c $guardBPy $Mode $Wave
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

### 4. Full Lint, Strict Mypy & Dual 100% Branch Coverage
```powershell
$ErrorActionPreference = 'Stop'
python -m ruff format --check quantflow tests scripts
python -m ruff check quantflow tests scripts
python -m mypy quantflow tests
python -m pytest --no-cov tests/unit/test_qi_w0_security_config.py tests/unit/test_architecture_layers.py tests/unit/test_w1_pr3_wal_hardguard_audit_chaos.py
python -m pytest tests --cov=quantflow --cov-branch --cov-fail-under=100
```

### 5. Independent Cross-Provider Dual-Verdict (Claude Host: agy + codex)
```powershell
$ErrorActionPreference = 'Stop'
$CodePrompt = 'Read-only independent code-diff audit for QI-W0 (qi-w0-security-config-foundation): verify 6-layer DAG (L0..L8), zero bypasses of live safety/redaction/audit/TCA/ML contracts, zero modification of the 8 user non-touch paths or 5 ADR-0001 frozen research docs. Return PASS/FAIL with file:line evidence.'
$TestPrompt = 'Read-only independent test & anti-Goodhart audit for QI-W0 (qi-w0-security-config-foundation): verify zero empty-assertion or assert-True-only tests, zero pragma/type-ignore/noqa creep, real behavioral coverage of W0-01..W0-10 (10 probes), and 100% branch coverage integrity. Return PASS/FAIL with file:line evidence.'
evolve agent exec $CodePrompt --to agy --mode analysis --model gemini-helium-xhigh
evolve agent exec $TestPrompt --to codex --mode analysis
```

## Stop-Loss Escape Valves
- **3-Strike Limit**: Max 3 fix cycles on any single failing check; after 3 strikes, STOP and output `ESCALATE: <root cause>` without mutating forbidden files.
- **Spec Conflict**: If any requirement contradicts live source contracts or frozen ADR-0001 hashes, STOP immediately and escalate.
- **Turn/Cost Cap**: Hard cap 20 tool turns per goal slice; emit structured blocker summary if exceeded.
````

##### `QI-W0` × Codex（`Goal / Context / Constraints / Done when` + Worktree + 零自审 `agy + claude`）

````markdown
Goal:
Wave QI-W0: Strict Config, HMAC Key Redaction, Fail-Closed Audit & Dynamic-Import Armor (qi-w0-security-config-foundation) — Close post-v0.12.0 Layer-0 security/config wiring holes: enable _StrictModel(validate_assignment=True) and expand _validate_live_safety(), add QUANTFLOW_ARTIFACT_HMAC_KEY to BOTH _OPERATIONAL_ENV_VARS and SECRET_ENV_NAMES (fixing live load_config crash without polluting code with obsolete RECONCILIATION_SECRET_KEY), enforce fail-closed verify_chain() on audit resume, enforce price sanity/collar on reduce_only, and upgrade AST layer test with dynamic-import detection allowlisting jsonable.py:85.

Context:
- Repo: `C:\Users\niko\Desktop\dev\Intelligent-Trading-System` (HEAD `bf6df47`, QuantFlow `v0.12.0` / Station `v0.5.0`, Quasi-Institutional / Small-Quant-Team Edition).
- Execute inside an isolated Git worktree (`git worktree add ../its-qi-w0 -b qi/qi-w0` or `evolve agent worktree`) and finish with native `/review` PLUS cross-provider Dual-Verdict (`agy` + `claude` — strictly ZERO self-review).
- Owned In-Scope Files: `quantflow/common/config.py, quantflow/common/redaction.py, quantflow/common/audit.py, quantflow/execution/pretrade_guard.py, quantflow/cli/main.py, quantflow/web/session_manager.py, tests/unit/test_architecture_layers.py, tests/unit/test_qi_w0_security_config.py`
- Wave Goals (QI-W0):
- **G1**: Close post-load live safety bypasses and live QUANTFLOW_ARTIFACT_HMAC_KEY load_config() crash | Done when: _StrictModel sets validate_assignment=True, _validate_live_safety enforces risk.hard_limits.enabled + exchange_health.enabled + non-empty state.audit_log_path, QUANTFLOW_ARTIFACT_HMAC_KEY is in _OPERATIONAL_ENV_VARS, and CLI/Web avoid raw post-load execution.mode bypass
- **G2**: Add QUANTFLOW_ARTIFACT_HMAC_KEY to CWE-532 redaction without adding obsolete RECONCILIATION_SECRET_KEY | Done when: QUANTFLOW_ARTIFACT_HMAC_KEY is present in SECRET_ENV_NAMES and scrubbed by redact_secrets(), while obsolete RECONCILIATION_SECRET_KEY remains absent from Python code
- **G3**: Enforce fail-closed audit chain resume and reduce_only price collar/sanity in L5 hard guard | Done when: HashChainedAuditSink._resume_from_disk() runs verify_chain() fail-closed raising on tampered JSONL, and GatewayPreTradeGuard validates price sanity/collar even when reduce_only=True
- **G4**: Upgrade AST architecture gate to block unallowlisted dynamic imports while allowlisting jsonable.py:85 | Done when: test_architecture_layers.py inspects importlib.import_module and __import__ across quantflow/ with explicit jsonable.py:85 allowlist, and full suite hits 100% branch coverage

Constraints:
- STRICT DO-NOT-TOUCH: 8 uncommitted user paths (`AGENTS.md`, deleted `CLAUDE.md`, `scripts/kol_*.ps1`, `.codegraph/`, `wiki/`) and 5 ADR-0001 frozen research docs (`README.md`, `Candidate-Baseline-(0, 3, 4, 5).md`).
- Zero upward `LAYER_RANK` imports (`L0..L8`), zero unallowlisted dynamic imports (`jsonable.py:85` sole allowlist), `pragma <= 27`, `type: ignore <= 3`, `noqa <= 4`, zero empty-assertion tests in touched/`test_qi_*.py` files.
- Never run subset pytest with `--cov=quantflow --cov-fail-under=100` (use `--no-cov` on subsets, full `--cov=quantflow --cov-branch --cov-fail-under=100` on full `tests`).
- Stop-Loss Escape Valves: max 3 repair retries per gate, immediate halt on spec conflict or non-touch boundary collision, max 20 turns per slice.

Done when:
1. All wave goals `G1..G4` are implemented with clean diffs verified via native `/review`.
2. Self-contained Guard A exits `0`:
```powershell
$ErrorActionPreference = 'Stop'
$guardAPy = @'
import ast, hashlib, json, subprocess, sys
from pathlib import Path

root = Path.cwd()
errors = []

# 1. Code hygiene ratchets (exact HEAD bf6df47 ceilings: pragma<=27, type:ignore<=3, noqa<=4)
pragma_count = 0
type_ignore_count = 0
noqa_count = 0
bad_dyn_imports = []
ALLOWED_DYN = {("quantflow/common/jsonable.py", 85)}

for py_file in sorted((root / "quantflow").rglob("*.py")):
    rel = py_file.relative_to(root).as_posix()
    txt = py_file.read_text(encoding="utf-8")
    for line in txt.splitlines():
        if "# pragma:" in line:
            pragma_count += 1
        if "# type: ignore" in line:
            type_ignore_count += 1
        if "# noqa" in line:
            noqa_count += 1
    tree = ast.parse(txt, filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fn = node.func
            is_dyn = (
                (isinstance(fn, ast.Attribute) and fn.attr == "import_module")
                or (isinstance(fn, ast.Name) and fn.id == "__import__")
            )
            if is_dyn and (rel, node.lineno) not in ALLOWED_DYN:
                bad_dyn_imports.append(f"{rel}:{node.lineno}")

if pragma_count > 27:
    errors.append(f"pragma ratchet exceeded: {pragma_count} > 27")
if type_ignore_count > 3:
    errors.append(f"type:ignore ratchet exceeded: {type_ignore_count} > 3")
if noqa_count > 4:
    errors.append(f"noqa ratchet exceeded: {noqa_count} > 4")
if bad_dyn_imports:
    errors.append(f"unallowlisted dynamic imports in quantflow/: {bad_dyn_imports}")

# 2. Frontend real-stack & stale-path guard (JSON key check — zero 'echarts' substring collision on recharts)
pkg = json.loads((root / "frontend/package.json").read_text(encoding="utf-8"))
all_deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
if "echarts" in all_deps:
    errors.append("forbidden echarts dependency detected in frontend/package.json")
for required_dep in ("recharts", "lightweight-charts", "@radix-ui/react-dialog"):
    if required_dep not in all_deps:
        errors.append(f"missing verified real frontend dep: {required_dep}")
if (root / "frontend/src/lib/station-types.ts").exists():
    errors.append("stale frontend/src/lib/station-types.ts must not exist; use generated/api-types.ts")
for gen_path in (
    "frontend/src/lib/generated/api-types.ts",
    "frontend/src/lib/generated/station-openapi.json",
):
    if not (root / gen_path).is_file():
        errors.append(f"missing generated OpenAPI/TS artifact: {gen_path}")

# 3. ADR-0001 5/5 frozen research baseline docs (full 64-hex SHA-256 locks)
frozen_docs = {
    "docs/research/README.md": "82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e",
    "docs/research/Candidate-Baseline-0.md": "f61b6aacea4eff2c3a3c89ca34ab3ebd6edde5140d823cf8dff80dc73da27c7f",
    "docs/research/Candidate-Baseline-3.md": "c0321e6df0ca5c97e2b9d0fd29ef7ec5ff219ec46cd490338f1e7fa67d24db2f",
    "docs/research/Candidate-Baseline-4.md": "89eb029e20ade478b14d697235764fb794b31b75bc8fa7885a46c0c027a81e8b",
    "docs/research/Candidate-Baseline-5.md": "bb9168b207c73ba2376df83334388b5ee326481a8b348d494266d1443ea7c265",
}
for rel, expected_sha in frozen_docs.items():
    p = root / rel
    if not p.is_file():
        errors.append(f"frozen doc missing: {rel}")
    else:
        actual_sha = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual_sha != expected_sha:
            errors.append(f"frozen doc mutated: {rel} actual={actual_sha} expected={expected_sha}")

# 4. 8/8 uncommitted user non-touch paths (tracked diff SHA-256 + staged check + untracked listing SHA-256)
tracked6 = [
    "AGENTS.md",
    "CLAUDE.md",
    "scripts/kol_export_loop.ps1",
    "scripts/kol_near_realtime_tick.ps1",
    "scripts/kol_notify_watch_folder.ps1",
    "scripts/kol_on_notify_pull.ps1",
]
nontouch_prefixes = tuple(tracked6) + (".codegraph/", "wiki/")
diff_bytes = subprocess.check_output(["git", "diff", "HEAD", "--", *tracked6])
diff_sha = hashlib.sha256(diff_bytes).hexdigest()
if diff_sha != "4b932b6b194ae97c116a79392792f8ddbace47d33beed596c090a98d834de2d9":
    errors.append(f"tracked user non-touch paths modified: sha256={diff_sha}")

staged = subprocess.check_output(["git", "diff", "--cached", "--name-only"], text=True).splitlines()
staged_hits = [s for s in staged if s in tracked6 or s.startswith((".codegraph/", "wiki/"))]
if staged_hits:
    errors.append(f"user non-touch paths staged in git index: {staged_hits}")

for dir_name, expected_list_sha in (
    (".codegraph", "0accd700b90b4d2265574f8164f9f0af4f5726ce3e981e535de6c547b08d0553"),
    ("wiki", "a33f9f9ae8e2672d7cc7024ab6d8bc70454efb263dd4dd00c6103b48c3f5382b"),
):
    dp = root / dir_name
    entries = []
    if dp.exists():
        for child in sorted(dp.rglob("*")):
            if child.is_file():
                entries.append(f"{child.relative_to(root).as_posix()}|{child.stat().st_size}")
    actual_list_sha = hashlib.sha256("\n".join(entries).encode("utf-8")).hexdigest()
    if actual_list_sha != expected_list_sha:
        errors.append(f"untracked user dir mutated: {dir_name} sha256={actual_list_sha}")

# 5. Dual empty-assertion & assert-True-only anti-Goodhart test armor
porcelain_lines = subprocess.check_output(["git", "status", "--porcelain"], text=True).splitlines()
touched_test_files = set()
for pl in porcelain_lines:
    if len(pl) > 3:
        candidate = pl[3:].strip().split(" -> ")[-1].replace("\\", "/")
        if candidate.startswith("tests/") and candidate.endswith(".py"):
            touched_test_files.add(candidate)

global_no_assert = 0
assert_true_only = []
strict_violations = []

for test_file in sorted((root / "tests").rglob("*.py")):
    rel = test_file.relative_to(root).as_posix()
    is_strict_file = rel in touched_test_files or test_file.name.startswith("test_qi_")
    tree = ast.parse(test_file.read_text(encoding="utf-8"), filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            asserts = [n for n in ast.walk(node) if isinstance(n, ast.Assert)]
            check_calls = [
                n for n in ast.walk(node)
                if isinstance(n, ast.Call) and (
                    (isinstance(n.func, ast.Attribute) and ("assert" in n.func.attr.lower() or n.func.attr in ("raises", "warns", "fail", "skip", "xfail")))
                    or (isinstance(n.func, ast.Name) and ("assert" in n.func.id.lower() or n.func.id in ("raises", "warns", "fail", "skip", "xfail")))
                )
            ]
            if asserts and not check_calls and all(
                isinstance(a.test, ast.Constant) and a.test.value is True for a in asserts
            ):
                assert_true_only.append(f"{rel}:{node.lineno}:{node.name}")
            if not asserts and not check_calls:
                global_no_assert += 1
                if is_strict_file:
                    strict_violations.append(f"{rel}:{node.lineno}:{node.name}")

if assert_true_only:
    errors.append(f"assert-True-only tests forbidden: {assert_true_only}")
if strict_violations:
    errors.append(f"zero-assertion tests in touched/test_qi_* files: {strict_violations}")
if global_no_assert > 84:
    errors.append(f"global no_assert test ratchet exceeded: {global_no_assert} > 84 (HEAD bf6df47 baseline)")

summary = {
    "guard": "GUARD_A",
    "status": "PASS" if not errors else "FAIL",
    "pragma": pragma_count,
    "type_ignore": type_ignore_count,
    "noqa": noqa_count,
    "global_no_assert": global_no_assert,
    "assert_true_only": len(assert_true_only),
    "frozen_docs_verified": len(frozen_docs),
    "nontouch_paths_verified": 8,
    "errors": errors,
}
print(json.dumps(summary, ensure_ascii=False))
sys.exit(0 if not errors else 1)
'@
python -c $guardAPy
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```
3. Self-contained Guard B (QI-W0: W0-01..W0-10 (10 probes)) exits `0`:
```powershell
$ErrorActionPreference = 'Stop'
$Wave = 'QI-W0'
$Mode = 'enforce'
$guardBPy = @'
import ast, inspect, json, math, os, re, sys, tempfile
from pathlib import Path

mode = sys.argv[1] if len(sys.argv) > 1 else "enforce"
wave_filter = sys.argv[2] if len(sys.argv) > 2 else "ALL"
root = Path.cwd()

def parse_file(rel: str) -> ast.Module:
    p = root / rel
    return ast.parse(p.read_text(encoding="utf-8"), filename=rel)

def calls_outside_def(rel: str, target_name: str, *, within_func: str | None = None) -> int:
    p = root / rel
    if not p.is_file():
        return 0
    tree = parse_file(rel)
    scope_nodes = [tree]
    if within_func is not None:
        scope_nodes = [
            n for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == within_func
        ]
    count = 0
    for scope in scope_nodes:
        for node in ast.walk(scope):
            if isinstance(node, ast.Call):
                fn = node.func
                if isinstance(fn, ast.Name) and fn.id == target_name:
                    count += 1
                elif isinstance(fn, ast.Attribute) and fn.attr == target_name:
                    count += 1
    return count

def run_probe(pid: str, wave: str, desc: str, fn):
    try:
        ok, detail = fn()
    except Exception as exc:
        ok, detail = False, f"{type(exc).__name__}: {exc}"
    return {"id": pid, "wave": wave, "desc": desc, "passed": bool(ok), "detail": str(detail)}

# ---------------- QI-W0 Probes (10) ----------------
def p_w0_01():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig, _StrictModel
    va = bool(_StrictModel.model_config.get("validate_assignment", False))
    cfg = AppConfig()
    blocked = False
    try:
        cfg.execution.mode = "live"
    except (ValidationError, ValueError):
        blocked = True
    return (va and blocked), f"validate_assignment={va}, live_mutation_blocked={blocked}"

def p_w0_02():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": False}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.hard_limits.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_03():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": False}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.exchange_health.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_04():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": ""},
        )
        return False, "accepted live mode with empty state.audit_log_path"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_05():
    from quantflow.common.config import _OPERATIONAL_ENV_VARS, load_config
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        cfg = load_config()
        in_ops = "QUANTFLOW_ARTIFACT_HMAC_KEY" in _OPERATIONAL_ENV_VARS
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in _OPERATIONAL_ENV_VARS
        return (cfg is not None and in_ops and no_obsolete), f"in_ops={in_ops}, no_obsolete={no_obsolete}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_06():
    from quantflow.common.redaction import SECRET_ENV_NAMES, redact_secrets
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        in_names = "QUANTFLOW_ARTIFACT_HMAC_KEY" in SECRET_ENV_NAMES
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in SECRET_ENV_NAMES
        scrubbed = "qf-probe-hmac-secret-999" not in redact_secrets("err: qf-probe-hmac-secret-999")
        return (in_names and no_obsolete and scrubbed), f"in_names={in_names}, no_obsolete={no_obsolete}, scrubbed={scrubbed}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_07():
    from quantflow.common.audit import HashChainedAuditSink
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "audit.jsonl"
        sink = HashChainedAuditSink(p, hmac_secret="")
        sink.record(decision="ALLOW", reason="ok", symbol="BTC/USDT")
        raw = p.read_text(encoding="utf-8").replace("ALLOW", "TAMPERED")
        p.write_text(raw, encoding="utf-8")
        try:
            HashChainedAuditSink(p, hmac_secret="")
            return False, "_resume_from_disk accepted tampered audit chain without verify_chain()"
        except (ValueError, RuntimeError) as exc:
            return True, f"fail-closed on tampered chain: {exc}"

def p_w0_08():
    from quantflow.common.pretrade import HardRiskLimits, PreTradeCheckRequest
    from quantflow.execution.pretrade_guard import GatewayPreTradeGuard
    guard = GatewayPreTradeGuard(HardRiskLimits(enabled=True, price_collar_pct=0.05))
    dec = guard.check(PreTradeCheckRequest(
        symbol="BTC/USDT", side="sell", quantity=1.0, price=1.0, reference_price=100000.0, reduce_only=True
    ))
    return (not dec.allowed), f"reduce_only extreme collar allowed={dec.allowed}, code={dec.code}"

def p_w0_09():
    txt = (root / "tests/unit/test_architecture_layers.py").read_text(encoding="utf-8")
    ok = ("import_module" in txt) and ("__import__" in txt) and ("jsonable.py" in txt)
    return ok, f"dynamic_import_ast_gate_with_jsonable_allowlist={ok}"

def p_w0_10():
    def has_raw_mode_assign(rel: str) -> bool:
        tree = parse_file(rel)
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Attribute) and t.attr == "mode" and isinstance(t.value, ast.Attribute) and t.value.attr == "execution":
                        return True
        return False
    cli_bad = has_raw_mode_assign("quantflow/cli/main.py")
    web_bad = has_raw_mode_assign("quantflow/web/session_manager.py")
    return (not cli_bad and not web_bad), f"cli_raw_mode_assign={cli_bad}, web_raw_mode_assign={web_bad}"

# ---------------- QI-W1 Probes (16) ----------------
def p_w1_01():
    from quantflow.strategy.research.tca_is import compute_implementation_shortfall
    rep = compute_implementation_shortfall([])
    ok = (rep.diagnostic_band.value == "insufficient_sample") and (rep.blocks_live_promotion is True)
    return ok, f"band={rep.diagnostic_band.value}, blocks={rep.blocks_live_promotion}"

def p_w1_02():
    from quantflow.common.tca_models import ISDiagnosticBand
    ok = hasattr(ISDiagnosticBand, "INSUFFICIENT_SAMPLE")
    return ok, f"has_INSUFFICIENT_SAMPLE={ok}"

def p_w1_03():
    src = (root / "quantflow/strategy/validation/dsr.py").read_text(encoding="utf-8")
    ok = ('"passed": dsr >= 0.95' in src) or ("dsr >= 0.95" in src)
    return ok, f"dsr_ge_095_aligned={ok}"

def p_w1_04():
    tree = parse_file("quantflow/strategy/validation/gate.py")
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    forwards = any(k in src for k in ('"skew"', '"excess_kurtosis"', '"kurtosis"', '"returns"'))
    return forwards, f"gate_forwards_non_gaussian_dsr_moments={forwards}"

def p_w1_05():
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    m = re.search(r"BacktestEngine\(\)\.run_backtest\((.*?)\)", src, re.S)
    call_txt = m.group(1) if m else ""
    ok = ("slippage=" in call_txt) and ("funding" in call_txt or "funding_rate" in src)
    return ok, f"model5_backtest_args={call_txt.strip()[:80]}"

def p_w1_06():
    c1 = calls_outside_def("quantflow/strategy/validation/cost_fidelity.py", "require_implementation_shortfall")
    c2 = calls_outside_def("quantflow/strategy/model_registry.py", "require_implementation_shortfall")
    ok = (c1 + c2) >= 1
    return ok, f"prod_calls_cost_fidelity={c1}, model_registry={c2}"

def p_w1_07():
    from quantflow.strategy.validation.gate import validation_gate
    sig = inspect.signature(validation_gate)
    req_min = sig.parameters["require_min_trl"].default is True
    pbo_src = (root / "quantflow/strategy/validation/pbo.py").read_text(encoding="utf-8")
    pbo_param = ("pbo_ceiling" in pbo_src) or ("pbo < 0.25" in pbo_src) or ("pbo <= 0.25" in pbo_src)
    return (req_min and pbo_param), f"require_min_trl_default={req_min}, pbo_25_gate={pbo_param}"

def p_w1_08():
    import pandas as pd
    from quantflow.data.cleaner import clean_ohlcv
    df = pd.DataFrame({
        "timestamp": [1700000000000, 1700003600000, 1700007200000],
        "open": [100.0, float("nan"), 102.0],
        "high": [101.0, float("nan"), 103.0],
        "low": [99.0, float("nan"), 101.0],
        "close": [100.0, float("nan"), 102.0],
        "volume": [10.0, 10.0, 10.0],
    })
    try:
        clean_ohlcv(df, fill_method="interpolate", validate_no_future_leak=False)
        return False, "clean_ohlcv permitted non-causal fill_method='interpolate'"
    except Exception as exc:
        return True, f"rejected interpolate: {type(exc).__name__}"

def p_w1_09():
    import pandas as pd
    from quantflow.indicators.meta_features import OpenInterestFeatures
    oi = pd.DataFrame({
        "timestamp": [1000, 2000, 3000],
        "open_interest": [100.0, 1000000.0, 100.0],
        "open_interest_usd": [1000000.0, 1000000.0, 1000000.0],
        "oi_usd": [1000000.0, 1000000.0, 1000000.0],
    })
    out = OpenInterestFeatures().compute(oi)
    chg = float(out["oi_change_1"].iloc[1])
    ok = math.isfinite(chg) and abs(chg) < 1e-9
    return ok, f"unit_pure_oi_change_1={chg}"

def p_w1_10():
    from quantflow.strategy.templates.ml_ensemble import _time_series_splits
    default_purge = inspect.signature(_time_series_splits).parameters["purge_bars"].default
    ok = isinstance(default_purge, int) and default_purge > 0
    return ok, f"_time_series_splits default purge_bars={default_purge}"

def p_w1_11():
    c = calls_outside_def("quantflow/strategy/templates/ai_factor_strategy.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ai_factor.on_bar evaluate_drift ast.Call count={c}"

def p_w1_12():
    c = calls_outside_def("quantflow/strategy/templates/ml_ensemble.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ml_ensemble.on_bar evaluate_drift ast.Call count={c}"

def p_w1_13():
    src = (root / "quantflow/strategy/ai_training.py").read_text(encoding="utf-8")
    no_nan_zero = "np.where(np.isnan(y), 0, y)" not in src
    no_shape_fallback = "dag_hash = pipeline_dag_hash or f_hash" not in src
    return (no_nan_zero and no_shape_fallback), f"no_nan_zero={no_nan_zero}, no_shape_fallback={no_shape_fallback}"

def p_w1_14():
    src = (root / "quantflow/cli/main.py").read_text(encoding="utf-8")
    uses_canon = "DefaultCanonicalFeaturePipeline" in src
    passes_art = "artifact_dir=" in src
    passes_manifest = "artifact_manifest=" in src
    return (uses_canon and passes_art and passes_manifest), f"canon={uses_canon}, artifact_dir={passes_art}, manifest={passes_manifest}"

def p_w1_15():
    import numpy as np
    import pandas as pd
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
    from quantflow.strategy.model_artifact import ModelArtifactLoader, compute_local_attributions
    req_default = inspect.signature(ModelArtifactLoader.__init__).parameters["require_hmac"].default is True
    X = pd.DataFrame({"f1": np.linspace(-2, 2, 40), "f2": np.sin(np.linspace(0, 6, 40))})
    y = (X["f1"] > 0).astype(int)
    pipe = Pipeline([("s", StandardScaler()), ("clf", LogisticRegression())]).fit(X, y)
    cal = CalibratedClassifierCV(LogisticRegression(), cv=3).fit(X, y)
    row = pd.Series({"f1": 1.5, "f2": 0.5})
    a_pipe = compute_local_attributions(pipe, row, ["f1", "f2"], top_k=2)
    a_cal = compute_local_attributions(cal, row, ["f1", "f2"], top_k=2)
    unwrapped_pipe = any(abs(a.contribution - a.value) > 1e-6 for a in a_pipe)
    unwrapped_cal = any(abs(a.contribution - a.value) > 1e-6 for a in a_cal)
    return (req_default and unwrapped_pipe and unwrapped_cal), f"require_hmac={req_default}, pipe={unwrapped_pipe}, cal={unwrapped_cal}"

def p_w1_16():
    has_esma = (root / "quantflow/common/ml_governance.py").is_file() or (
        "EsmaRecalibrationGuard" in (root / "quantflow/strategy/drift_monitor.py").read_text(encoding="utf-8")
    )
    gate_src = (root / "scripts/ml_test_score_gate.py").read_text(encoding="utf-8")
    no_def_test_grep = '"def test_"' not in gate_src
    raised_floor = ("min_score: float = 3.5" in gate_src) or ("default=3.5" in gate_src)
    return (has_esma and no_def_test_grep and raised_floor), f"esma={has_esma}, no_def_test={no_def_test_grep}, floor_3_5={raised_floor}"

# ---------------- QI-W2 Probes (11) ----------------
def p_w2_01():
    p = root / "quantflow/common/portfolio_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/portfolio_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(sym in txt for sym in ("PendingReservationLedger", "SleeveRegistry", "CVaRConstraintRepairer"))
    return ok, f"portfolio_governance_symbols={ok}"

def p_w2_02():
    src = (root / "quantflow/signal/risk_engine.py").read_text(encoding="utf-8")
    ok = ("SleeveRegistry" in src) and ("def _infer_sleeve(" not in src)
    return ok, f"typed_sleeve_registry_wired={ok}"

def p_w2_03():
    src = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    ok = ("if self._risk_pauses.is_paused:" not in src) and ("is_paused_for" in src or "sleeve" in src.lower())
    return ok, f"per_sleeve_pause_isolation={ok}"

def p_w2_04():
    from quantflow.strategy.model_registry import ModelRegistry
    req_h = inspect.signature(ModelRegistry.__init__).parameters["require_human_approval"].default is True
    src = (root / "quantflow/strategy/model_registry.py").read_text(encoding="utf-8")
    no_skip_s1 = '"promotion_stage": PromotionStage.STAGE_1_CONFORMANCE.value' in src
    return (req_h and no_skip_s1), f"require_human_approval={req_h}, enforces_stage_1={no_skip_s1}"

def p_w2_05():
    from quantflow.strategy.validation.promotion_fsm import HumanLiveApproval
    pg = root / "quantflow/common/promotion_governance.py"
    required_syms = ("DualHumanApproval", "BlueGreenHandoverPlan", "HysteresisRollbackPolicy")
    found_syms = set()
    if pg.is_file():
        pg_tree = parse_file("quantflow/common/promotion_governance.py")
        found_syms = {
            n.name for n in ast.walk(pg_tree)
            if isinstance(n, (ast.ClassDef, ast.FunctionDef))
        }
    missing_syms = [s for s in required_syms if s not in found_syms]
    has_gov_symbols = pg.is_file() and not missing_syms
    weak = HumanLiveApproval(approved_by="alice", approval_signature="ok", notional_cap_usd=1000.0)
    rejects_weak = len(weak.validate()) > 0
    return (has_gov_symbols and rejects_weak), (
        f"promotion_governance={pg.is_file()}, missing_syms={missing_syms}, rejects_weak_sig={rejects_weak}"
    )

def p_w2_06():
    from quantflow.common.config import PaperReadinessConfig
    from quantflow.strategy.validation.promotion_fsm import PromotionGateFSM
    days_ok = PaperReadinessConfig().min_paper_days >= 28.0
    floor = inspect.signature(PromotionGateFSM.evaluate_stage_1_to_2).parameters["min_score_floor"].default
    floor_ok = float(floor) >= 3.5
    return (days_ok and floor_ok), f"min_paper_days={PaperReadinessConfig().min_paper_days}, min_score_floor={floor}"

def p_w2_07():
    c_wal = calls_outside_def("quantflow/trading/session.py", "SqliteOrderWal")
    c_aud = calls_outside_def("quantflow/trading/session.py", "HashChainedAuditSink")
    return (c_wal >= 1 and c_aud >= 1), f"session_calls SqliteOrderWal={c_wal}, HashChainedAuditSink={c_aud}"

def p_w2_08():
    c_clk = calls_outside_def("quantflow/trading/session.py", "check_clock_drift")
    c_prb = calls_outside_def("quantflow/trading/session.py", "probe_half_open") + calls_outside_def("quantflow/execution/engine.py", "probe_half_open")
    c_rec = calls_outside_def("quantflow/trading/session.py", "reconcile_wal_inflight")
    return (c_clk >= 1 and c_prb >= 1 and c_rec >= 1), f"clock={c_clk}, probe={c_prb}, wal_recon={c_rec}"

def p_w2_09():
    total = sum(
        calls_outside_def(p.relative_to(root).as_posix(), "retire_on_rollback")
        for p in sorted((root / "quantflow").rglob("*.py"))
    )
    return total >= 1, f"prod_calls_retire_on_rollback={total}"

def p_w2_10():
    src = (root / "quantflow/trading/replay.py").read_text(encoding="utf-8")
    ok = ("ReplayClock" in src) and ("DeterministicIdProvider" in src) and ("deterministic_replay=True" in src)
    return ok, f"replay_deterministic_wiring={ok}"

def p_w2_11():
    p = root / "quantflow/config/algo_inventory.yaml"
    if not p.is_file():
        return False, "missing quantflow/config/algo_inventory.yaml"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("owner", "operator", "venue", "strategy_version", "risk_limits", "status"))
    return ok, f"algo_inventory_valid={ok}"

# ---------------- QI-W3 Probes (11) ----------------
def p_w3_01():
    has_bridge = (root / "quantflow/common/signal_trust_bridge.py").is_file()
    sm_src = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    wired = ("confidence_lower" in sm_src) and ("factor_attributions" in sm_src)
    return (has_bridge and wired), f"bridge_file={has_bridge}, session_manager_wired={wired}"

def p_w3_02():
    src = (root / "frontend/src/hooks/use-session-stream.ts").read_text(encoding="utf-8")
    ok = ("setTimeout" in src) and ("backoff" in src.lower() or "retry" in src.lower() or "reconnect" in src.lower())
    return ok, f"sse_reconnect_loop={ok}"

def p_w3_03():
    src = (root / "quantflow/web/history.py").read_text(encoding="utf-8")
    has_30d = ("timedelta(days=30)" in src) or ("window_days" in src)
    has_fsync = "os.fsync" in src
    fail_closed_chain = ("if not chain_valid:" in src)
    return (has_30d and has_fsync and fail_closed_chain), f"30d={has_30d}, fsync={has_fsync}, fail_closed={fail_closed_chain}"

def p_w3_04():
    s1 = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    s2 = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    ok = ("override_rate_provider=" in s1) or ("override_rate_provider=" in s2)
    return ok, f"live_override_rate_provider_wired={ok}"

def p_w3_05():
    src = (root / "quantflow/web/app.py").read_text(encoding="utf-8")
    c_wi = calls_outside_def("quantflow/web/app.py", "what_if_session", within_func="_session_start")
    has_op = "operator_id" in src
    return (c_wi >= 1 and has_op), f"start_what_if_calls={c_wi}, operator_id_bound={has_op}"

def p_w3_06():
    p = root / "quantflow/common/sre_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/sre_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("ErrorBudgetPolicy", "ErrorBudgetTier", "FREEZE", "DUAL_REVIEW"))
    return ok, f"error_budget_policy_present={ok}"

def p_w3_07():
    txt = (root / "docker/alert_rules.yml").read_text(encoding="utf-8")
    ok = "SessionAvailabilitySlowBurn" in txt
    return ok, f"has_SessionAvailabilitySlowBurn={ok}"

def p_w3_08():
    txt = (root / "docker/alertmanager.yml").read_text(encoding="utf-8")
    ok = "webhook_configs:" in txt or "email_configs:" in txt or "slack_configs:" in txt
    return ok, f"alertmanager_real_receivers={ok}"

def p_w3_09():
    txt = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    no_obsolete = "RECONCILIATION_SECRET_KEY" not in txt
    no_redis_prereq = "Redis 服务可用（DQ Monitor 需要）" not in txt
    return (no_obsolete and no_redis_prereq), f"no_obsolete_key={no_obsolete}, no_redis_prereq={no_redis_prereq}"

def p_w3_10():
    rules = [root / "docker/alert_rules.yml", root / "docker/alert_rules_ops.yml"]
    anchors = sorted(set(
        m.group(1)
        for rf in rules
        for m in re.finditer(r"docs/operations-guide\.md#([a-z0-9\-]+)", rf.read_text(encoding="utf-8"))
    ))
    ops = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    headings = set()
    for line in ops.splitlines():
        hm = re.match(r"^#+\s+(.+)$", line)
        if hm:
            slug = re.sub(r"[^\w\s-]", "", hm.group(1).lower()).strip()
            headings.add(re.sub(r"[\s]+", "-", slug))
        for am in re.finditer(r'id="([^"]+)"|name="([^"]+)"', line):
            headings.add(am.group(1) or am.group(2))
    missing = [a for a in anchors if a not in headings]
    return (len(anchors) >= 14 and len(missing) == 0), f"anchors={len(anchors)}, missing={len(missing)}"

def p_w3_11():
    p = root / "docs/architecture/ADR-0001-quasi-institutional-north-star.md"
    if not p.is_file():
        return False, "missing ADR-0001"
    txt = p.read_text(encoding="utf-8")
    ok = ("82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e" in txt) and ("DORA" in txt)
    return ok, f"adr_0001_valid={ok}"

ALL_PROBES = [
    ("W0-01", "QI-W0", "_StrictModel validate_assignment + live mutation block", p_w0_01),
    ("W0-02", "QI-W0", "_validate_live_safety requires risk.hard_limits.enabled", p_w0_02),
    ("W0-03", "QI-W0", "_validate_live_safety requires risk.exchange_health.enabled", p_w0_03),
    ("W0-04", "QI-W0", "_validate_live_safety requires non-empty state.audit_log_path", p_w0_04),
    ("W0-05", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in _OPERATIONAL_ENV_VARS (load_config safe)", p_w0_05),
    ("W0-06", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in SECRET_ENV_NAMES & no obsolete key", p_w0_06),
    ("W0-07", "QI-W0", "HashChainedAuditSink._resume_from_disk fail-closed verify_chain()", p_w0_07),
    ("W0-08", "QI-W0", "GatewayPreTradeGuard enforces price sanity/collar on reduce_only", p_w0_08),
    ("W0-09", "QI-W0", "AST dynamic-import gate allowlisting jsonable.py:85", p_w0_09),
    ("W0-10", "QI-W0", "Zero raw post-load execution.mode mutation in CLI/Web", p_w0_10),
    ("W1-01", "QI-W1", "compute_implementation_shortfall([]) -> INSUFFICIENT_SAMPLE + blocks_live", p_w1_01),
    ("W1-02", "QI-W1", "ISDiagnosticBand.INSUFFICIENT_SAMPLE declared in L0 tca_models", p_w1_02),
    ("W1-03", "QI-W1", "dsr.py:167 >= 0.95 aligned with promotion_fsm.py:135", p_w1_03),
    ("W1-04", "QI-W1", "validation_gate forwards non-Gaussian Lo DSR skew/kurtosis/returns", p_w1_04),
    ("W1-05", "QI-W1", "validation_gate Model-5 backtest includes slippage & funding/IS", p_w1_05),
    ("W1-06", "QI-W1", "require_implementation_shortfall wired in production caller", p_w1_06),
    ("W1-07", "QI-W1", "require_min_trl=True default + CSCV-PBO <= 0.25 gate", p_w1_07),
    ("W1-08", "QI-W1", "clean_ohlcv rejects non-causal fill_method='interpolate'", p_w1_08),
    ("W1-09", "QI-W1", "OpenInterestFeatures uses unit-pure OI (no mixed-unit spikes)", p_w1_09),
    ("W1-10", "QI-W1", "ml_ensemble._time_series_splits default purge_bars > 0", p_w1_10),
    ("W1-11", "QI-W1", "AIFactorStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_11),
    ("W1-12", "QI-W1", "MLEnsembleStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_12),
    ("W1-13", "QI-W1", "AITrainingPipeline drops tail NaN labels & requires real dag_hash", p_w1_13),
    ("W1-14", "QI-W1", "CLI ai train/register uses CanonicalPipeline + saves signed manifest", p_w1_14),
    ("W1-15", "QI-W1", "ModelArtifactLoader require_hmac=True + unwraps Pipeline/CalibratedClassifierCV", p_w1_15),
    ("W1-16", "QI-W1", "EsmaRecalibrationGuard + behavioral ml_test_score_gate > 3.5", p_w1_16),
    ("W2-01", "QI-W2", "PendingReservationLedger + SleeveRegistry + CVaRConstraintRepairer", p_w2_01),
    ("W2-02", "QI-W2", "RiskEngine uses typed SleeveRegistry (no substring _infer_sleeve)", p_w2_02),
    ("W2-03", "QI-W2", "TradingSession per-sleeve/symbol soft risk pause isolation", p_w2_03),
    ("W2-04", "QI-W2", "ModelRegistry require_human_approval=True & enforces STAGE_1_CONFORMANCE", p_w2_04),
    ("W2-05", "QI-W2", "DualHumanApproval + BlueGreenHandoverPlan + HysteresisRollbackPolicy in promotion_governance.py & weak sig rejected", p_w2_05),
    ("W2-06", "QI-W2", "Quasi-Inst 28d shadow soak + ML Test Score floor >= 3.5", p_w2_06),
    ("W2-07", "QI-W2", "SqliteOrderWal & HashChainedAuditSink auto-wired in TradingSession", p_w2_07),
    ("W2-08", "QI-W2", "check_clock_drift + probe_half_open + reconcile_wal_inflight prod callers", p_w2_08),
    ("W2-09", "QI-W2", "retire_on_rollback wired in production caller", p_w2_09),
    ("W2-10", "QI-W2", "replay.py wires ReplayClock + DeterministicIdProvider + deterministic_replay", p_w2_10),
    ("W2-11", "QI-W2", "RTS 6 machine-readable quantflow/config/algo_inventory.yaml", p_w2_11),
    ("W3-01", "QI-W3", "Signal-Trust bridge translating confidence_interval/top_attributions", p_w3_01),
    ("W3-02", "QI-W3", "use-session-stream.ts exponential-backoff SSE reconnect loop", p_w3_02),
    ("W3-03", "QI-W3", "StationHistoryStore rolling 30d override window + fsync + fail-closed chain", p_w3_03),
    ("W3-04", "QI-W3", "override_rate_provider wired into live TradingSession/SessionManager", p_w3_04),
    ("W3-05", "QI-W3", "web/app.py pre-start what_if_session + authenticated operator_id", p_w3_05),
    ("W3-06", "QI-W3", "ErrorBudgetPolicy 3-tier rolling 28/30d release freeze", p_w3_06),
    ("W3-07", "QI-W3", "docker/alert_rules.yml defines SessionAvailabilitySlowBurn", p_w3_07),
    ("W3-08", "QI-W3", "docker/alertmanager.yml configures real webhook/alert receivers", p_w3_08),
    ("W3-09", "QI-W3", "docs/operations-guide.md scrubs RECONCILIATION_SECRET_KEY & Redis prereq", p_w3_09),
    ("W3-10", "QI-W3", "14/14 alert runbook_url #anchors resolve in docs/operations-guide.md", p_w3_10),
    ("W3-11", "QI-W3", "docs/architecture/ADR-0001-quasi-institutional-north-star.md present", p_w3_11),
]

selected = [p for p in ALL_PROBES if wave_filter == "ALL" or p[1] == wave_filter]
results = [run_probe(pid, w, d, fn) for pid, w, d, fn in selected]
passed_n = sum(1 for r in results if r["passed"])
failed_n = len(results) - passed_n

if mode == "baseline":
    # In baseline mode on clean HEAD bf6df47, EVERY selected probe MUST fail (0 false-passes)
    false_passes = [r["id"] for r in results if r["passed"]]
    ok = len(false_passes) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "confirmed_red_on_head": failed_n,
        "false_passes": false_passes,
        "status": "PASS_BASELINE" if ok else "FAIL_BASELINE_FALSE_PASS",
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
else:
    failing = [{"id": r["id"], "detail": r["detail"]} for r in results if not r["passed"]]
    ok = len(failing) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "passed": passed_n,
        "failed": failed_n,
        "status": "PASS_ENFORCE" if ok else "FAIL_ENFORCE",
        "failing": failing,
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
'@
python -c $guardBPy $Mode $Wave
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```
4. Full quality & branch coverage gates exit `0`:
```powershell
$ErrorActionPreference = 'Stop'
python -m ruff format --check quantflow tests scripts
python -m ruff check quantflow tests scripts
python -m mypy quantflow tests
python -m pytest --no-cov tests/unit/test_qi_w0_security_config.py tests/unit/test_architecture_layers.py tests/unit/test_w1_pr3_wal_hardguard_audit_chaos.py
python -m pytest tests --cov=quantflow --cov-branch --cov-fail-under=100
```
5. Independent Cross-Provider Dual-Verdict (Codex Host: strictly `agy` + `claude`, ZERO self-review) returns PASS on both diffs:
```powershell
$ErrorActionPreference = 'Stop'
$CodePrompt = 'Read-only independent code-diff audit for QI-W0 (qi-w0-security-config-foundation): verify 6-layer DAG (L0..L8), zero bypasses of live safety/redaction/audit/TCA/ML contracts, zero modification of the 8 user non-touch paths or 5 ADR-0001 frozen research docs. Return PASS/FAIL with file:line evidence.'
$TestPrompt = 'Read-only independent test & anti-Goodhart audit for QI-W0 (qi-w0-security-config-foundation): verify zero empty-assertion or assert-True-only tests, zero pragma/type-ignore/noqa creep, real behavioral coverage of W0-01..W0-10 (10 probes), and 100% branch coverage integrity. Return PASS/FAIL with file:line evidence.'
evolve agent exec $CodePrompt --to agy --mode analysis --model gemini-helium-xhigh
evolve agent exec $TestPrompt --to claude --mode analysis
```
````

#### 波次 `QI-W1` 三宿主执行契约


##### `QI-W1` × Antigravity（`/ew-orchestrate --goal ... --auto`）

````markdown
/ew-orchestrate --goal "Wave QI-W1: Quant Rigor, Non-Gaussian DSR/Model-5, 0-Fill IS Fix, Live Drift & ESMA ML Governance (qi-w1-quant-tca-ml-governance)" --auto

## Control-Plane Division & Hygiene
- **Evolve Runtime** = orchestration, Session/Run chain, Knowledge Gate (`evolve search --mode context`), and decision-gate SSOT.
- **Git** = code diff, clean-HEAD baseline, and worktree SSOT.
- **agy-fast** = parallel `read_file`, `batch_search`, `quick_outline`, `apply_edits`, and `run_checks` latency accelerator (explicit `cwd: "C:\Users\niko\Desktop\dev\Intelligent-Trading-System"`).
- **Hard Non-Touch**: NEVER touch the 8 uncommitted user paths (`AGENTS.md`, deleted `CLAUDE.md`, `scripts/kol_*.ps1`, `.codegraph/`, `wiki/`) or the 5 ADR-0001 frozen research docs (`README.md`, `Candidate-Baseline-(0, 3, 4, 5).md`).
- **Scope**: `quantflow/common/tca_models.py, quantflow/common/feature_protocol.py, quantflow/common/ml_governance.py, quantflow/data/cleaner.py, quantflow/indicators/meta_features.py, quantflow/strategy/research/tca_is.py, quantflow/strategy/validation/dsr.py, quantflow/strategy/validation/gate.py, quantflow/strategy/validation/cost_fidelity.py, quantflow/strategy/validation/pbo.py, quantflow/strategy/validation/barriers.py, quantflow/strategy/validation/quant_contracts.py, quantflow/strategy/ai_training.py, quantflow/strategy/model_artifact.py, quantflow/strategy/drift_monitor.py, quantflow/strategy/templates/ml_ensemble.py, quantflow/strategy/templates/ai_factor_strategy.py, quantflow/cli/main.py, scripts/ml_test_score_gate.py, tests/unit/test_qi_w1_quant_tca_ml.py`

## Wave Goals (QI-W1)
- **G1**: Seal 0-fill Implementation Shortfall fake pass and wire require_implementation_shortfall into promotion cost gate | Done when: ISDiagnosticBand defines INSUFFICIENT_SAMPLE, compute_implementation_shortfall([]) returns INSUFFICIENT_SAMPLE with blocks_live_promotion=True, and assert_promotion_cost_ready invokes require_implementation_shortfall
- **G2**: Upgrade DSR/MinTRL/CSCV-PBO/Model-5 statistical gates and causal PIT data contracts | Done when: dsr.py:167 uses >=0.95, gate.py forwards Lo DSR skew/kurtosis/returns + Model-5 slippage/funding/IS + enforces require_min_trl=True & CSCV-PBO<=0.25, cleaner.py bans fill_method=interpolate, and OpenInterestFeatures uses unit-pure OI
- **G3**: Wire live on_bar drift monitoring, purge_bars>0, causal AI training, signed CLI manifests, and unwrapped HMAC artifacts | Done when: on_bar() calls evaluate_drift() in both strategies, ml_ensemble purge_bars>0, ai_training drops tail NaN labels and requires real pipeline_dag_hash, CLI ai train/register uses CanonicalFeaturePipeline + saves signed artifact_manifest, and ModelArtifactLoader defaults require_hmac=True while unwrapping Pipeline/CalibratedClassifierCV attributions
- **G4**: Enforce ESMA cumulative recalibration drift guard and behavioral Google ML Test Score >3.5/7.0 CI gate | Done when: EsmaRecalibrationGuard enforces 30d cumulative PSI/param-L2/cadence ceilings, ml_test_score_gate.py eliminates substring 'def test_' grep for AST/behavioral verification with floor >3.5/7.0, and full test suite passes 100% branch coverage

## Step 1: Bootstrap Evolve Session (Machine-Valid Windows PowerShell)
```powershell
$ErrorActionPreference = 'Stop'
$SessionId = 'qi-w1-quant-tca-ml-governance'
$Objective = 'Eliminate all post-v0.12.0 Quant/TCA/ML behavioral gaps: fail-closed 0-fill IS (INSUFFICIENT_SAMPLE) + require_implementation_shortfall prod wiring, non-Gaussian Lo DSR skew/kurtosis/returns + dsr.py:167 >=0.95 alignment + Model-5 slippage/funding/IS + MinTRL/CSCV-PBO<=0.25, unit-pure OI & causal cleaner banning interpolate, ml_ensemble purge_bars>0, ai_training tail-NaN drop & real pipeline_dag_hash, CLI canonical training/signed manifest, live on_bar evaluate_drift wiring + ESMA cumulative recalibration guard, ModelArtifactLoader require_hmac=True + CalibratedClassifierCV/Pipeline attribution unwrapping, and behavioral ML Test Score >3.5/7.0.'
$DoD = 'All QI-W1 goals G1-G4 verified: Guard A exits 0, Guard B -Mode enforce -Wave QI-W1 exits 0 (16/16 probes green), behavioral ml_test_score_gate.py >3.5/7.0 passes, ruff + mypy quantflow tests + full pytest --cov=quantflow --cov-branch --cov-fail-under=100 pass, and cross-provider Dual-Verdict review passes.'
$BoundaryJson = @'
{"in_scope":["quantflow/common/tca_models.py","quantflow/common/feature_protocol.py","quantflow/common/ml_governance.py","quantflow/data/cleaner.py","quantflow/indicators/meta_features.py","quantflow/strategy/research/tca_is.py","quantflow/strategy/validation/dsr.py","quantflow/strategy/validation/gate.py","quantflow/strategy/validation/cost_fidelity.py","quantflow/strategy/validation/pbo.py","quantflow/strategy/validation/barriers.py","quantflow/strategy/validation/quant_contracts.py","quantflow/strategy/ai_training.py","quantflow/strategy/model_artifact.py","quantflow/strategy/drift_monitor.py","quantflow/strategy/templates/ml_ensemble.py","quantflow/strategy/templates/ai_factor_strategy.py","quantflow/cli/main.py","scripts/ml_test_score_gate.py","tests/unit/test_qi_w1_quant_tca_ml.py"],"out_of_scope":["AGENTS.md","CLAUDE.md","scripts/kol_export_loop.ps1","scripts/kol_near_realtime_tick.ps1","scripts/kol_notify_watch_folder.ps1","scripts/kol_on_notify_pull.ps1",".codegraph/","wiki/","docs/research/README.md","docs/research/Candidate-Baseline-0.md","docs/research/Candidate-Baseline-3.md","docs/research/Candidate-Baseline-4.md","docs/research/Candidate-Baseline-5.md","quantflow/signal/","quantflow/trading/","quantflow/strategy/model_registry.py","quantflow/strategy/validation/promotion_fsm.py","quantflow/web/","frontend/","docker/","docs/operations-guide.md","ZERO unattended online ML auto-retraining"],"constraints":["Disjoint write ownership from parallel QI-W2 (zero shared edited files)","All models emit structured Signal/Intent only — never direct order submission","Preserve L0..L8 dependency hierarchy, fail_under=100 + branch=true, pragma<=27, and 5/5 ADR-0001 frozen research docs","Never use substring grep ('def test_') in scripts/ml_test_score_gate.py — enforce AST/behavioral verification >3.5/7.0"],"definition_of_done":"All QI-W1 goals G1-G4 verified: Guard A exits 0, Guard B -Mode enforce -Wave QI-W1 exits 0 (16/16 probes green), behavioral ml_test_score_gate.py >3.5/7.0 passes, ruff + mypy quantflow tests + full pytest --cov=quantflow --cov-branch --cov-fail-under=100 pass, and cross-provider Dual-Verdict review passes."}
'@
$GoalsJson = @'
[{"id":"G1","goal":"Seal 0-fill Implementation Shortfall fake pass and wire require_implementation_shortfall into promotion cost gate","boundary":"quantflow/common/tca_models.py, quantflow/strategy/research/tca_is.py, quantflow/strategy/validation/cost_fidelity.py, quantflow/strategy/validation/quant_contracts.py","done_when":"ISDiagnosticBand defines INSUFFICIENT_SAMPLE, compute_implementation_shortfall([]) returns INSUFFICIENT_SAMPLE with blocks_live_promotion=True, and assert_promotion_cost_ready invokes require_implementation_shortfall","evidence":"pytest --no-cov tests/unit/test_qi_w1_quant_tca_ml.py tests/unit/test_w2_pr1_fidelity_and_is.py && Guard B -Mode enforce -Wave QI-W1 (W1-01, W1-02, W1-06)","lifecycle":["ew-analyze","ew-plan","ew-execute","ew-verify","ew-review"],"status":"pending"},{"id":"G2","goal":"Upgrade DSR/MinTRL/CSCV-PBO/Model-5 statistical gates and causal PIT data contracts","boundary":"quantflow/strategy/validation/{dsr,gate,pbo,barriers}.py, quantflow/data/cleaner.py, quantflow/common/feature_protocol.py, quantflow/indicators/meta_features.py","done_when":"dsr.py:167 uses >=0.95, gate.py forwards Lo DSR skew/kurtosis/returns + Model-5 slippage/funding/IS + enforces require_min_trl=True & CSCV-PBO<=0.25, cleaner.py bans fill_method=interpolate, and OpenInterestFeatures uses unit-pure OI","evidence":"pytest --no-cov tests/unit/test_qi_w1_quant_tca_ml.py tests/unit/test_w2_pr3_stat_gates_golden.py tests/unit/test_w1_pr2_canonical_pit_data.py && Guard B -Mode enforce -Wave QI-W1 (W1-03..W1-05, W1-07..W1-09)","lifecycle":["ew-plan","ew-execute","ew-verify","ew-review"],"status":"pending"},{"id":"G3","goal":"Wire live on_bar drift monitoring, purge_bars>0, causal AI training, signed CLI manifests, and unwrapped HMAC artifacts","boundary":"quantflow/strategy/templates/{ml_ensemble,ai_factor_strategy}.py, quantflow/strategy/{ai_training,model_artifact}.py, quantflow/cli/main.py","done_when":"on_bar() calls evaluate_drift() in both strategies, ml_ensemble purge_bars>0, ai_training drops tail NaN labels and requires real pipeline_dag_hash, CLI ai train/register uses CanonicalFeaturePipeline + saves signed artifact_manifest, and ModelArtifactLoader defaults require_hmac=True while unwrapping Pipeline/CalibratedClassifierCV attributions","evidence":"pytest --no-cov tests/unit/test_qi_w1_quant_tca_ml.py tests/unit/test_w3_pr1_drift_artifacts_trust.py && Guard B -Mode enforce -Wave QI-W1 (W1-10..W1-15)","lifecycle":["ew-plan","ew-execute","ew-verify","ew-review"],"status":"pending"},{"id":"G4","goal":"Enforce ESMA cumulative recalibration drift guard and behavioral Google ML Test Score >3.5/7.0 CI gate","boundary":"quantflow/common/ml_governance.py, quantflow/strategy/drift_monitor.py, scripts/ml_test_score_gate.py","done_when":"EsmaRecalibrationGuard enforces 30d cumulative PSI/param-L2/cadence ceilings, ml_test_score_gate.py eliminates substring 'def test_' grep for AST/behavioral verification with floor >3.5/7.0, and full test suite passes 100% branch coverage","evidence":"python scripts/ml_test_score_gate.py && python -m mypy quantflow tests && pytest tests --cov=quantflow --cov-branch --cov-fail-under=100 && Guard A + Guard B QI-W1","lifecycle":["ew-execute","ew-verify","ew-review"],"status":"pending"}]
'@
evolve search 'QuantFlow quasi-institutional governance constraints' --mode context
evolve session create $Objective --id $SessionId --definition-of-done $DoD --boundary-contract $BoundaryJson --goals $GoalsJson --auto --goal-mode
evolve session step add --session $SessionId --step-id 'step-1-analyze' --command 'ew-analyze' --arg 'Audit QI-W1 Quant/TCA/ML defects across tca_is.py:87,101-102, gate.py:61,67-69,158-167,278, dsr.py:167, cost_fidelity.py:376, cleaner.py:76, meta_features.py:88, ml_ensemble.py:47,138,165, ai_factor_strategy.py:152,186, ai_training.py:269,348, model_artifact.py:161,269, cli/main.py:1451,1465,1559, and ml_test_score_gate.py:427' --stage 'analyze' --goal-ref 'G1' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-2-plan' --command 'ew-plan' --stage 'plan' --goal-ref 'G1' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-3-execute-core' --command 'ew-execute' --stage 'execute' --goal-ref 'G2' --decision-ref 'post-execute' --retry-max 3
evolve session step add --session $SessionId --step-id 'reground-1' --decision-only --decision-ref 'post-reground-1'
evolve session step add --session $SessionId --step-id 'step-4-execute-hardening' --command 'ew-execute' --stage 'execute' --goal-ref 'G3' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-5-verify' --command 'ew-verify' --stage 'verify' --goal-ref 'G4' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-6-review' --command 'ew-review' --arg 'current-execution' --stage 'review' --goal-ref 'G4' --decision-ref 'post-review' --retry-max 3
evolve session step add --session $SessionId --step-id 'reground-2' --decision-only --decision-ref 'post-reground-2'
evolve session step add --session $SessionId --step-id 'step-7-auto-test' --command 'ew-auto-test' --stage 'auto-test' --goal-ref 'G4' --retry-max 3
evolve session step add --session $SessionId --step-id 'goal-audit' --decision-only --decision-ref 'post-goal-audit'
evolve session step add --session $SessionId --step-id 'session-complete' --decision-only --decision-ref 'post-execution'
```

## Step 2: Run Self-Contained Guard A (Hygiene, Frozen Docs, 8/8 User Paths & Anti-Goodhart)
```powershell
$ErrorActionPreference = 'Stop'
$guardAPy = @'
import ast, hashlib, json, subprocess, sys
from pathlib import Path

root = Path.cwd()
errors = []

# 1. Code hygiene ratchets (exact HEAD bf6df47 ceilings: pragma<=27, type:ignore<=3, noqa<=4)
pragma_count = 0
type_ignore_count = 0
noqa_count = 0
bad_dyn_imports = []
ALLOWED_DYN = {("quantflow/common/jsonable.py", 85)}

for py_file in sorted((root / "quantflow").rglob("*.py")):
    rel = py_file.relative_to(root).as_posix()
    txt = py_file.read_text(encoding="utf-8")
    for line in txt.splitlines():
        if "# pragma:" in line:
            pragma_count += 1
        if "# type: ignore" in line:
            type_ignore_count += 1
        if "# noqa" in line:
            noqa_count += 1
    tree = ast.parse(txt, filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fn = node.func
            is_dyn = (
                (isinstance(fn, ast.Attribute) and fn.attr == "import_module")
                or (isinstance(fn, ast.Name) and fn.id == "__import__")
            )
            if is_dyn and (rel, node.lineno) not in ALLOWED_DYN:
                bad_dyn_imports.append(f"{rel}:{node.lineno}")

if pragma_count > 27:
    errors.append(f"pragma ratchet exceeded: {pragma_count} > 27")
if type_ignore_count > 3:
    errors.append(f"type:ignore ratchet exceeded: {type_ignore_count} > 3")
if noqa_count > 4:
    errors.append(f"noqa ratchet exceeded: {noqa_count} > 4")
if bad_dyn_imports:
    errors.append(f"unallowlisted dynamic imports in quantflow/: {bad_dyn_imports}")

# 2. Frontend real-stack & stale-path guard (JSON key check — zero 'echarts' substring collision on recharts)
pkg = json.loads((root / "frontend/package.json").read_text(encoding="utf-8"))
all_deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
if "echarts" in all_deps:
    errors.append("forbidden echarts dependency detected in frontend/package.json")
for required_dep in ("recharts", "lightweight-charts", "@radix-ui/react-dialog"):
    if required_dep not in all_deps:
        errors.append(f"missing verified real frontend dep: {required_dep}")
if (root / "frontend/src/lib/station-types.ts").exists():
    errors.append("stale frontend/src/lib/station-types.ts must not exist; use generated/api-types.ts")
for gen_path in (
    "frontend/src/lib/generated/api-types.ts",
    "frontend/src/lib/generated/station-openapi.json",
):
    if not (root / gen_path).is_file():
        errors.append(f"missing generated OpenAPI/TS artifact: {gen_path}")

# 3. ADR-0001 5/5 frozen research baseline docs (full 64-hex SHA-256 locks)
frozen_docs = {
    "docs/research/README.md": "82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e",
    "docs/research/Candidate-Baseline-0.md": "f61b6aacea4eff2c3a3c89ca34ab3ebd6edde5140d823cf8dff80dc73da27c7f",
    "docs/research/Candidate-Baseline-3.md": "c0321e6df0ca5c97e2b9d0fd29ef7ec5ff219ec46cd490338f1e7fa67d24db2f",
    "docs/research/Candidate-Baseline-4.md": "89eb029e20ade478b14d697235764fb794b31b75bc8fa7885a46c0c027a81e8b",
    "docs/research/Candidate-Baseline-5.md": "bb9168b207c73ba2376df83334388b5ee326481a8b348d494266d1443ea7c265",
}
for rel, expected_sha in frozen_docs.items():
    p = root / rel
    if not p.is_file():
        errors.append(f"frozen doc missing: {rel}")
    else:
        actual_sha = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual_sha != expected_sha:
            errors.append(f"frozen doc mutated: {rel} actual={actual_sha} expected={expected_sha}")

# 4. 8/8 uncommitted user non-touch paths (tracked diff SHA-256 + staged check + untracked listing SHA-256)
tracked6 = [
    "AGENTS.md",
    "CLAUDE.md",
    "scripts/kol_export_loop.ps1",
    "scripts/kol_near_realtime_tick.ps1",
    "scripts/kol_notify_watch_folder.ps1",
    "scripts/kol_on_notify_pull.ps1",
]
nontouch_prefixes = tuple(tracked6) + (".codegraph/", "wiki/")
diff_bytes = subprocess.check_output(["git", "diff", "HEAD", "--", *tracked6])
diff_sha = hashlib.sha256(diff_bytes).hexdigest()
if diff_sha != "4b932b6b194ae97c116a79392792f8ddbace47d33beed596c090a98d834de2d9":
    errors.append(f"tracked user non-touch paths modified: sha256={diff_sha}")

staged = subprocess.check_output(["git", "diff", "--cached", "--name-only"], text=True).splitlines()
staged_hits = [s for s in staged if s in tracked6 or s.startswith((".codegraph/", "wiki/"))]
if staged_hits:
    errors.append(f"user non-touch paths staged in git index: {staged_hits}")

for dir_name, expected_list_sha in (
    (".codegraph", "0accd700b90b4d2265574f8164f9f0af4f5726ce3e981e535de6c547b08d0553"),
    ("wiki", "a33f9f9ae8e2672d7cc7024ab6d8bc70454efb263dd4dd00c6103b48c3f5382b"),
):
    dp = root / dir_name
    entries = []
    if dp.exists():
        for child in sorted(dp.rglob("*")):
            if child.is_file():
                entries.append(f"{child.relative_to(root).as_posix()}|{child.stat().st_size}")
    actual_list_sha = hashlib.sha256("\n".join(entries).encode("utf-8")).hexdigest()
    if actual_list_sha != expected_list_sha:
        errors.append(f"untracked user dir mutated: {dir_name} sha256={actual_list_sha}")

# 5. Dual empty-assertion & assert-True-only anti-Goodhart test armor
porcelain_lines = subprocess.check_output(["git", "status", "--porcelain"], text=True).splitlines()
touched_test_files = set()
for pl in porcelain_lines:
    if len(pl) > 3:
        candidate = pl[3:].strip().split(" -> ")[-1].replace("\\", "/")
        if candidate.startswith("tests/") and candidate.endswith(".py"):
            touched_test_files.add(candidate)

global_no_assert = 0
assert_true_only = []
strict_violations = []

for test_file in sorted((root / "tests").rglob("*.py")):
    rel = test_file.relative_to(root).as_posix()
    is_strict_file = rel in touched_test_files or test_file.name.startswith("test_qi_")
    tree = ast.parse(test_file.read_text(encoding="utf-8"), filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            asserts = [n for n in ast.walk(node) if isinstance(n, ast.Assert)]
            check_calls = [
                n for n in ast.walk(node)
                if isinstance(n, ast.Call) and (
                    (isinstance(n.func, ast.Attribute) and ("assert" in n.func.attr.lower() or n.func.attr in ("raises", "warns", "fail", "skip", "xfail")))
                    or (isinstance(n.func, ast.Name) and ("assert" in n.func.id.lower() or n.func.id in ("raises", "warns", "fail", "skip", "xfail")))
                )
            ]
            if asserts and not check_calls and all(
                isinstance(a.test, ast.Constant) and a.test.value is True for a in asserts
            ):
                assert_true_only.append(f"{rel}:{node.lineno}:{node.name}")
            if not asserts and not check_calls:
                global_no_assert += 1
                if is_strict_file:
                    strict_violations.append(f"{rel}:{node.lineno}:{node.name}")

if assert_true_only:
    errors.append(f"assert-True-only tests forbidden: {assert_true_only}")
if strict_violations:
    errors.append(f"zero-assertion tests in touched/test_qi_* files: {strict_violations}")
if global_no_assert > 84:
    errors.append(f"global no_assert test ratchet exceeded: {global_no_assert} > 84 (HEAD bf6df47 baseline)")

summary = {
    "guard": "GUARD_A",
    "status": "PASS" if not errors else "FAIL",
    "pragma": pragma_count,
    "type_ignore": type_ignore_count,
    "noqa": noqa_count,
    "global_no_assert": global_no_assert,
    "assert_true_only": len(assert_true_only),
    "frozen_docs_verified": len(frozen_docs),
    "nontouch_paths_verified": 8,
    "errors": errors,
}
print(json.dumps(summary, ensure_ascii=False))
sys.exit(0 if not errors else 1)
'@
python -c $guardAPy
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

## Step 3: Run Self-Contained Guard B (QI-W1 Behavioral + AST Probes: W1-01..W1-16 (16 probes))
```powershell
$ErrorActionPreference = 'Stop'
$Wave = 'QI-W1'
$Mode = 'enforce'
$guardBPy = @'
import ast, inspect, json, math, os, re, sys, tempfile
from pathlib import Path

mode = sys.argv[1] if len(sys.argv) > 1 else "enforce"
wave_filter = sys.argv[2] if len(sys.argv) > 2 else "ALL"
root = Path.cwd()

def parse_file(rel: str) -> ast.Module:
    p = root / rel
    return ast.parse(p.read_text(encoding="utf-8"), filename=rel)

def calls_outside_def(rel: str, target_name: str, *, within_func: str | None = None) -> int:
    p = root / rel
    if not p.is_file():
        return 0
    tree = parse_file(rel)
    scope_nodes = [tree]
    if within_func is not None:
        scope_nodes = [
            n for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == within_func
        ]
    count = 0
    for scope in scope_nodes:
        for node in ast.walk(scope):
            if isinstance(node, ast.Call):
                fn = node.func
                if isinstance(fn, ast.Name) and fn.id == target_name:
                    count += 1
                elif isinstance(fn, ast.Attribute) and fn.attr == target_name:
                    count += 1
    return count

def run_probe(pid: str, wave: str, desc: str, fn):
    try:
        ok, detail = fn()
    except Exception as exc:
        ok, detail = False, f"{type(exc).__name__}: {exc}"
    return {"id": pid, "wave": wave, "desc": desc, "passed": bool(ok), "detail": str(detail)}

# ---------------- QI-W0 Probes (10) ----------------
def p_w0_01():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig, _StrictModel
    va = bool(_StrictModel.model_config.get("validate_assignment", False))
    cfg = AppConfig()
    blocked = False
    try:
        cfg.execution.mode = "live"
    except (ValidationError, ValueError):
        blocked = True
    return (va and blocked), f"validate_assignment={va}, live_mutation_blocked={blocked}"

def p_w0_02():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": False}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.hard_limits.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_03():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": False}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.exchange_health.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_04():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": ""},
        )
        return False, "accepted live mode with empty state.audit_log_path"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_05():
    from quantflow.common.config import _OPERATIONAL_ENV_VARS, load_config
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        cfg = load_config()
        in_ops = "QUANTFLOW_ARTIFACT_HMAC_KEY" in _OPERATIONAL_ENV_VARS
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in _OPERATIONAL_ENV_VARS
        return (cfg is not None and in_ops and no_obsolete), f"in_ops={in_ops}, no_obsolete={no_obsolete}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_06():
    from quantflow.common.redaction import SECRET_ENV_NAMES, redact_secrets
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        in_names = "QUANTFLOW_ARTIFACT_HMAC_KEY" in SECRET_ENV_NAMES
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in SECRET_ENV_NAMES
        scrubbed = "qf-probe-hmac-secret-999" not in redact_secrets("err: qf-probe-hmac-secret-999")
        return (in_names and no_obsolete and scrubbed), f"in_names={in_names}, no_obsolete={no_obsolete}, scrubbed={scrubbed}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_07():
    from quantflow.common.audit import HashChainedAuditSink
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "audit.jsonl"
        sink = HashChainedAuditSink(p, hmac_secret="")
        sink.record(decision="ALLOW", reason="ok", symbol="BTC/USDT")
        raw = p.read_text(encoding="utf-8").replace("ALLOW", "TAMPERED")
        p.write_text(raw, encoding="utf-8")
        try:
            HashChainedAuditSink(p, hmac_secret="")
            return False, "_resume_from_disk accepted tampered audit chain without verify_chain()"
        except (ValueError, RuntimeError) as exc:
            return True, f"fail-closed on tampered chain: {exc}"

def p_w0_08():
    from quantflow.common.pretrade import HardRiskLimits, PreTradeCheckRequest
    from quantflow.execution.pretrade_guard import GatewayPreTradeGuard
    guard = GatewayPreTradeGuard(HardRiskLimits(enabled=True, price_collar_pct=0.05))
    dec = guard.check(PreTradeCheckRequest(
        symbol="BTC/USDT", side="sell", quantity=1.0, price=1.0, reference_price=100000.0, reduce_only=True
    ))
    return (not dec.allowed), f"reduce_only extreme collar allowed={dec.allowed}, code={dec.code}"

def p_w0_09():
    txt = (root / "tests/unit/test_architecture_layers.py").read_text(encoding="utf-8")
    ok = ("import_module" in txt) and ("__import__" in txt) and ("jsonable.py" in txt)
    return ok, f"dynamic_import_ast_gate_with_jsonable_allowlist={ok}"

def p_w0_10():
    def has_raw_mode_assign(rel: str) -> bool:
        tree = parse_file(rel)
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Attribute) and t.attr == "mode" and isinstance(t.value, ast.Attribute) and t.value.attr == "execution":
                        return True
        return False
    cli_bad = has_raw_mode_assign("quantflow/cli/main.py")
    web_bad = has_raw_mode_assign("quantflow/web/session_manager.py")
    return (not cli_bad and not web_bad), f"cli_raw_mode_assign={cli_bad}, web_raw_mode_assign={web_bad}"

# ---------------- QI-W1 Probes (16) ----------------
def p_w1_01():
    from quantflow.strategy.research.tca_is import compute_implementation_shortfall
    rep = compute_implementation_shortfall([])
    ok = (rep.diagnostic_band.value == "insufficient_sample") and (rep.blocks_live_promotion is True)
    return ok, f"band={rep.diagnostic_band.value}, blocks={rep.blocks_live_promotion}"

def p_w1_02():
    from quantflow.common.tca_models import ISDiagnosticBand
    ok = hasattr(ISDiagnosticBand, "INSUFFICIENT_SAMPLE")
    return ok, f"has_INSUFFICIENT_SAMPLE={ok}"

def p_w1_03():
    src = (root / "quantflow/strategy/validation/dsr.py").read_text(encoding="utf-8")
    ok = ('"passed": dsr >= 0.95' in src) or ("dsr >= 0.95" in src)
    return ok, f"dsr_ge_095_aligned={ok}"

def p_w1_04():
    tree = parse_file("quantflow/strategy/validation/gate.py")
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    forwards = any(k in src for k in ('"skew"', '"excess_kurtosis"', '"kurtosis"', '"returns"'))
    return forwards, f"gate_forwards_non_gaussian_dsr_moments={forwards}"

def p_w1_05():
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    m = re.search(r"BacktestEngine\(\)\.run_backtest\((.*?)\)", src, re.S)
    call_txt = m.group(1) if m else ""
    ok = ("slippage=" in call_txt) and ("funding" in call_txt or "funding_rate" in src)
    return ok, f"model5_backtest_args={call_txt.strip()[:80]}"

def p_w1_06():
    c1 = calls_outside_def("quantflow/strategy/validation/cost_fidelity.py", "require_implementation_shortfall")
    c2 = calls_outside_def("quantflow/strategy/model_registry.py", "require_implementation_shortfall")
    ok = (c1 + c2) >= 1
    return ok, f"prod_calls_cost_fidelity={c1}, model_registry={c2}"

def p_w1_07():
    from quantflow.strategy.validation.gate import validation_gate
    sig = inspect.signature(validation_gate)
    req_min = sig.parameters["require_min_trl"].default is True
    pbo_src = (root / "quantflow/strategy/validation/pbo.py").read_text(encoding="utf-8")
    pbo_param = ("pbo_ceiling" in pbo_src) or ("pbo < 0.25" in pbo_src) or ("pbo <= 0.25" in pbo_src)
    return (req_min and pbo_param), f"require_min_trl_default={req_min}, pbo_25_gate={pbo_param}"

def p_w1_08():
    import pandas as pd
    from quantflow.data.cleaner import clean_ohlcv
    df = pd.DataFrame({
        "timestamp": [1700000000000, 1700003600000, 1700007200000],
        "open": [100.0, float("nan"), 102.0],
        "high": [101.0, float("nan"), 103.0],
        "low": [99.0, float("nan"), 101.0],
        "close": [100.0, float("nan"), 102.0],
        "volume": [10.0, 10.0, 10.0],
    })
    try:
        clean_ohlcv(df, fill_method="interpolate", validate_no_future_leak=False)
        return False, "clean_ohlcv permitted non-causal fill_method='interpolate'"
    except Exception as exc:
        return True, f"rejected interpolate: {type(exc).__name__}"

def p_w1_09():
    import pandas as pd
    from quantflow.indicators.meta_features import OpenInterestFeatures
    oi = pd.DataFrame({
        "timestamp": [1000, 2000, 3000],
        "open_interest": [100.0, 1000000.0, 100.0],
        "open_interest_usd": [1000000.0, 1000000.0, 1000000.0],
        "oi_usd": [1000000.0, 1000000.0, 1000000.0],
    })
    out = OpenInterestFeatures().compute(oi)
    chg = float(out["oi_change_1"].iloc[1])
    ok = math.isfinite(chg) and abs(chg) < 1e-9
    return ok, f"unit_pure_oi_change_1={chg}"

def p_w1_10():
    from quantflow.strategy.templates.ml_ensemble import _time_series_splits
    default_purge = inspect.signature(_time_series_splits).parameters["purge_bars"].default
    ok = isinstance(default_purge, int) and default_purge > 0
    return ok, f"_time_series_splits default purge_bars={default_purge}"

def p_w1_11():
    c = calls_outside_def("quantflow/strategy/templates/ai_factor_strategy.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ai_factor.on_bar evaluate_drift ast.Call count={c}"

def p_w1_12():
    c = calls_outside_def("quantflow/strategy/templates/ml_ensemble.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ml_ensemble.on_bar evaluate_drift ast.Call count={c}"

def p_w1_13():
    src = (root / "quantflow/strategy/ai_training.py").read_text(encoding="utf-8")
    no_nan_zero = "np.where(np.isnan(y), 0, y)" not in src
    no_shape_fallback = "dag_hash = pipeline_dag_hash or f_hash" not in src
    return (no_nan_zero and no_shape_fallback), f"no_nan_zero={no_nan_zero}, no_shape_fallback={no_shape_fallback}"

def p_w1_14():
    src = (root / "quantflow/cli/main.py").read_text(encoding="utf-8")
    uses_canon = "DefaultCanonicalFeaturePipeline" in src
    passes_art = "artifact_dir=" in src
    passes_manifest = "artifact_manifest=" in src
    return (uses_canon and passes_art and passes_manifest), f"canon={uses_canon}, artifact_dir={passes_art}, manifest={passes_manifest}"

def p_w1_15():
    import numpy as np
    import pandas as pd
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
    from quantflow.strategy.model_artifact import ModelArtifactLoader, compute_local_attributions
    req_default = inspect.signature(ModelArtifactLoader.__init__).parameters["require_hmac"].default is True
    X = pd.DataFrame({"f1": np.linspace(-2, 2, 40), "f2": np.sin(np.linspace(0, 6, 40))})
    y = (X["f1"] > 0).astype(int)
    pipe = Pipeline([("s", StandardScaler()), ("clf", LogisticRegression())]).fit(X, y)
    cal = CalibratedClassifierCV(LogisticRegression(), cv=3).fit(X, y)
    row = pd.Series({"f1": 1.5, "f2": 0.5})
    a_pipe = compute_local_attributions(pipe, row, ["f1", "f2"], top_k=2)
    a_cal = compute_local_attributions(cal, row, ["f1", "f2"], top_k=2)
    unwrapped_pipe = any(abs(a.contribution - a.value) > 1e-6 for a in a_pipe)
    unwrapped_cal = any(abs(a.contribution - a.value) > 1e-6 for a in a_cal)
    return (req_default and unwrapped_pipe and unwrapped_cal), f"require_hmac={req_default}, pipe={unwrapped_pipe}, cal={unwrapped_cal}"

def p_w1_16():
    has_esma = (root / "quantflow/common/ml_governance.py").is_file() or (
        "EsmaRecalibrationGuard" in (root / "quantflow/strategy/drift_monitor.py").read_text(encoding="utf-8")
    )
    gate_src = (root / "scripts/ml_test_score_gate.py").read_text(encoding="utf-8")
    no_def_test_grep = '"def test_"' not in gate_src
    raised_floor = ("min_score: float = 3.5" in gate_src) or ("default=3.5" in gate_src)
    return (has_esma and no_def_test_grep and raised_floor), f"esma={has_esma}, no_def_test={no_def_test_grep}, floor_3_5={raised_floor}"

# ---------------- QI-W2 Probes (11) ----------------
def p_w2_01():
    p = root / "quantflow/common/portfolio_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/portfolio_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(sym in txt for sym in ("PendingReservationLedger", "SleeveRegistry", "CVaRConstraintRepairer"))
    return ok, f"portfolio_governance_symbols={ok}"

def p_w2_02():
    src = (root / "quantflow/signal/risk_engine.py").read_text(encoding="utf-8")
    ok = ("SleeveRegistry" in src) and ("def _infer_sleeve(" not in src)
    return ok, f"typed_sleeve_registry_wired={ok}"

def p_w2_03():
    src = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    ok = ("if self._risk_pauses.is_paused:" not in src) and ("is_paused_for" in src or "sleeve" in src.lower())
    return ok, f"per_sleeve_pause_isolation={ok}"

def p_w2_04():
    from quantflow.strategy.model_registry import ModelRegistry
    req_h = inspect.signature(ModelRegistry.__init__).parameters["require_human_approval"].default is True
    src = (root / "quantflow/strategy/model_registry.py").read_text(encoding="utf-8")
    no_skip_s1 = '"promotion_stage": PromotionStage.STAGE_1_CONFORMANCE.value' in src
    return (req_h and no_skip_s1), f"require_human_approval={req_h}, enforces_stage_1={no_skip_s1}"

def p_w2_05():
    from quantflow.strategy.validation.promotion_fsm import HumanLiveApproval
    pg = root / "quantflow/common/promotion_governance.py"
    required_syms = ("DualHumanApproval", "BlueGreenHandoverPlan", "HysteresisRollbackPolicy")
    found_syms = set()
    if pg.is_file():
        pg_tree = parse_file("quantflow/common/promotion_governance.py")
        found_syms = {
            n.name for n in ast.walk(pg_tree)
            if isinstance(n, (ast.ClassDef, ast.FunctionDef))
        }
    missing_syms = [s for s in required_syms if s not in found_syms]
    has_gov_symbols = pg.is_file() and not missing_syms
    weak = HumanLiveApproval(approved_by="alice", approval_signature="ok", notional_cap_usd=1000.0)
    rejects_weak = len(weak.validate()) > 0
    return (has_gov_symbols and rejects_weak), (
        f"promotion_governance={pg.is_file()}, missing_syms={missing_syms}, rejects_weak_sig={rejects_weak}"
    )

def p_w2_06():
    from quantflow.common.config import PaperReadinessConfig
    from quantflow.strategy.validation.promotion_fsm import PromotionGateFSM
    days_ok = PaperReadinessConfig().min_paper_days >= 28.0
    floor = inspect.signature(PromotionGateFSM.evaluate_stage_1_to_2).parameters["min_score_floor"].default
    floor_ok = float(floor) >= 3.5
    return (days_ok and floor_ok), f"min_paper_days={PaperReadinessConfig().min_paper_days}, min_score_floor={floor}"

def p_w2_07():
    c_wal = calls_outside_def("quantflow/trading/session.py", "SqliteOrderWal")
    c_aud = calls_outside_def("quantflow/trading/session.py", "HashChainedAuditSink")
    return (c_wal >= 1 and c_aud >= 1), f"session_calls SqliteOrderWal={c_wal}, HashChainedAuditSink={c_aud}"

def p_w2_08():
    c_clk = calls_outside_def("quantflow/trading/session.py", "check_clock_drift")
    c_prb = calls_outside_def("quantflow/trading/session.py", "probe_half_open") + calls_outside_def("quantflow/execution/engine.py", "probe_half_open")
    c_rec = calls_outside_def("quantflow/trading/session.py", "reconcile_wal_inflight")
    return (c_clk >= 1 and c_prb >= 1 and c_rec >= 1), f"clock={c_clk}, probe={c_prb}, wal_recon={c_rec}"

def p_w2_09():
    total = sum(
        calls_outside_def(p.relative_to(root).as_posix(), "retire_on_rollback")
        for p in sorted((root / "quantflow").rglob("*.py"))
    )
    return total >= 1, f"prod_calls_retire_on_rollback={total}"

def p_w2_10():
    src = (root / "quantflow/trading/replay.py").read_text(encoding="utf-8")
    ok = ("ReplayClock" in src) and ("DeterministicIdProvider" in src) and ("deterministic_replay=True" in src)
    return ok, f"replay_deterministic_wiring={ok}"

def p_w2_11():
    p = root / "quantflow/config/algo_inventory.yaml"
    if not p.is_file():
        return False, "missing quantflow/config/algo_inventory.yaml"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("owner", "operator", "venue", "strategy_version", "risk_limits", "status"))
    return ok, f"algo_inventory_valid={ok}"

# ---------------- QI-W3 Probes (11) ----------------
def p_w3_01():
    has_bridge = (root / "quantflow/common/signal_trust_bridge.py").is_file()
    sm_src = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    wired = ("confidence_lower" in sm_src) and ("factor_attributions" in sm_src)
    return (has_bridge and wired), f"bridge_file={has_bridge}, session_manager_wired={wired}"

def p_w3_02():
    src = (root / "frontend/src/hooks/use-session-stream.ts").read_text(encoding="utf-8")
    ok = ("setTimeout" in src) and ("backoff" in src.lower() or "retry" in src.lower() or "reconnect" in src.lower())
    return ok, f"sse_reconnect_loop={ok}"

def p_w3_03():
    src = (root / "quantflow/web/history.py").read_text(encoding="utf-8")
    has_30d = ("timedelta(days=30)" in src) or ("window_days" in src)
    has_fsync = "os.fsync" in src
    fail_closed_chain = ("if not chain_valid:" in src)
    return (has_30d and has_fsync and fail_closed_chain), f"30d={has_30d}, fsync={has_fsync}, fail_closed={fail_closed_chain}"

def p_w3_04():
    s1 = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    s2 = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    ok = ("override_rate_provider=" in s1) or ("override_rate_provider=" in s2)
    return ok, f"live_override_rate_provider_wired={ok}"

def p_w3_05():
    src = (root / "quantflow/web/app.py").read_text(encoding="utf-8")
    c_wi = calls_outside_def("quantflow/web/app.py", "what_if_session", within_func="_session_start")
    has_op = "operator_id" in src
    return (c_wi >= 1 and has_op), f"start_what_if_calls={c_wi}, operator_id_bound={has_op}"

def p_w3_06():
    p = root / "quantflow/common/sre_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/sre_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("ErrorBudgetPolicy", "ErrorBudgetTier", "FREEZE", "DUAL_REVIEW"))
    return ok, f"error_budget_policy_present={ok}"

def p_w3_07():
    txt = (root / "docker/alert_rules.yml").read_text(encoding="utf-8")
    ok = "SessionAvailabilitySlowBurn" in txt
    return ok, f"has_SessionAvailabilitySlowBurn={ok}"

def p_w3_08():
    txt = (root / "docker/alertmanager.yml").read_text(encoding="utf-8")
    ok = "webhook_configs:" in txt or "email_configs:" in txt or "slack_configs:" in txt
    return ok, f"alertmanager_real_receivers={ok}"

def p_w3_09():
    txt = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    no_obsolete = "RECONCILIATION_SECRET_KEY" not in txt
    no_redis_prereq = "Redis 服务可用（DQ Monitor 需要）" not in txt
    return (no_obsolete and no_redis_prereq), f"no_obsolete_key={no_obsolete}, no_redis_prereq={no_redis_prereq}"

def p_w3_10():
    rules = [root / "docker/alert_rules.yml", root / "docker/alert_rules_ops.yml"]
    anchors = sorted(set(
        m.group(1)
        for rf in rules
        for m in re.finditer(r"docs/operations-guide\.md#([a-z0-9\-]+)", rf.read_text(encoding="utf-8"))
    ))
    ops = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    headings = set()
    for line in ops.splitlines():
        hm = re.match(r"^#+\s+(.+)$", line)
        if hm:
            slug = re.sub(r"[^\w\s-]", "", hm.group(1).lower()).strip()
            headings.add(re.sub(r"[\s]+", "-", slug))
        for am in re.finditer(r'id="([^"]+)"|name="([^"]+)"', line):
            headings.add(am.group(1) or am.group(2))
    missing = [a for a in anchors if a not in headings]
    return (len(anchors) >= 14 and len(missing) == 0), f"anchors={len(anchors)}, missing={len(missing)}"

def p_w3_11():
    p = root / "docs/architecture/ADR-0001-quasi-institutional-north-star.md"
    if not p.is_file():
        return False, "missing ADR-0001"
    txt = p.read_text(encoding="utf-8")
    ok = ("82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e" in txt) and ("DORA" in txt)
    return ok, f"adr_0001_valid={ok}"

ALL_PROBES = [
    ("W0-01", "QI-W0", "_StrictModel validate_assignment + live mutation block", p_w0_01),
    ("W0-02", "QI-W0", "_validate_live_safety requires risk.hard_limits.enabled", p_w0_02),
    ("W0-03", "QI-W0", "_validate_live_safety requires risk.exchange_health.enabled", p_w0_03),
    ("W0-04", "QI-W0", "_validate_live_safety requires non-empty state.audit_log_path", p_w0_04),
    ("W0-05", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in _OPERATIONAL_ENV_VARS (load_config safe)", p_w0_05),
    ("W0-06", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in SECRET_ENV_NAMES & no obsolete key", p_w0_06),
    ("W0-07", "QI-W0", "HashChainedAuditSink._resume_from_disk fail-closed verify_chain()", p_w0_07),
    ("W0-08", "QI-W0", "GatewayPreTradeGuard enforces price sanity/collar on reduce_only", p_w0_08),
    ("W0-09", "QI-W0", "AST dynamic-import gate allowlisting jsonable.py:85", p_w0_09),
    ("W0-10", "QI-W0", "Zero raw post-load execution.mode mutation in CLI/Web", p_w0_10),
    ("W1-01", "QI-W1", "compute_implementation_shortfall([]) -> INSUFFICIENT_SAMPLE + blocks_live", p_w1_01),
    ("W1-02", "QI-W1", "ISDiagnosticBand.INSUFFICIENT_SAMPLE declared in L0 tca_models", p_w1_02),
    ("W1-03", "QI-W1", "dsr.py:167 >= 0.95 aligned with promotion_fsm.py:135", p_w1_03),
    ("W1-04", "QI-W1", "validation_gate forwards non-Gaussian Lo DSR skew/kurtosis/returns", p_w1_04),
    ("W1-05", "QI-W1", "validation_gate Model-5 backtest includes slippage & funding/IS", p_w1_05),
    ("W1-06", "QI-W1", "require_implementation_shortfall wired in production caller", p_w1_06),
    ("W1-07", "QI-W1", "require_min_trl=True default + CSCV-PBO <= 0.25 gate", p_w1_07),
    ("W1-08", "QI-W1", "clean_ohlcv rejects non-causal fill_method='interpolate'", p_w1_08),
    ("W1-09", "QI-W1", "OpenInterestFeatures uses unit-pure OI (no mixed-unit spikes)", p_w1_09),
    ("W1-10", "QI-W1", "ml_ensemble._time_series_splits default purge_bars > 0", p_w1_10),
    ("W1-11", "QI-W1", "AIFactorStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_11),
    ("W1-12", "QI-W1", "MLEnsembleStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_12),
    ("W1-13", "QI-W1", "AITrainingPipeline drops tail NaN labels & requires real dag_hash", p_w1_13),
    ("W1-14", "QI-W1", "CLI ai train/register uses CanonicalPipeline + saves signed manifest", p_w1_14),
    ("W1-15", "QI-W1", "ModelArtifactLoader require_hmac=True + unwraps Pipeline/CalibratedClassifierCV", p_w1_15),
    ("W1-16", "QI-W1", "EsmaRecalibrationGuard + behavioral ml_test_score_gate > 3.5", p_w1_16),
    ("W2-01", "QI-W2", "PendingReservationLedger + SleeveRegistry + CVaRConstraintRepairer", p_w2_01),
    ("W2-02", "QI-W2", "RiskEngine uses typed SleeveRegistry (no substring _infer_sleeve)", p_w2_02),
    ("W2-03", "QI-W2", "TradingSession per-sleeve/symbol soft risk pause isolation", p_w2_03),
    ("W2-04", "QI-W2", "ModelRegistry require_human_approval=True & enforces STAGE_1_CONFORMANCE", p_w2_04),
    ("W2-05", "QI-W2", "DualHumanApproval + BlueGreenHandoverPlan + HysteresisRollbackPolicy in promotion_governance.py & weak sig rejected", p_w2_05),
    ("W2-06", "QI-W2", "Quasi-Inst 28d shadow soak + ML Test Score floor >= 3.5", p_w2_06),
    ("W2-07", "QI-W2", "SqliteOrderWal & HashChainedAuditSink auto-wired in TradingSession", p_w2_07),
    ("W2-08", "QI-W2", "check_clock_drift + probe_half_open + reconcile_wal_inflight prod callers", p_w2_08),
    ("W2-09", "QI-W2", "retire_on_rollback wired in production caller", p_w2_09),
    ("W2-10", "QI-W2", "replay.py wires ReplayClock + DeterministicIdProvider + deterministic_replay", p_w2_10),
    ("W2-11", "QI-W2", "RTS 6 machine-readable quantflow/config/algo_inventory.yaml", p_w2_11),
    ("W3-01", "QI-W3", "Signal-Trust bridge translating confidence_interval/top_attributions", p_w3_01),
    ("W3-02", "QI-W3", "use-session-stream.ts exponential-backoff SSE reconnect loop", p_w3_02),
    ("W3-03", "QI-W3", "StationHistoryStore rolling 30d override window + fsync + fail-closed chain", p_w3_03),
    ("W3-04", "QI-W3", "override_rate_provider wired into live TradingSession/SessionManager", p_w3_04),
    ("W3-05", "QI-W3", "web/app.py pre-start what_if_session + authenticated operator_id", p_w3_05),
    ("W3-06", "QI-W3", "ErrorBudgetPolicy 3-tier rolling 28/30d release freeze", p_w3_06),
    ("W3-07", "QI-W3", "docker/alert_rules.yml defines SessionAvailabilitySlowBurn", p_w3_07),
    ("W3-08", "QI-W3", "docker/alertmanager.yml configures real webhook/alert receivers", p_w3_08),
    ("W3-09", "QI-W3", "docs/operations-guide.md scrubs RECONCILIATION_SECRET_KEY & Redis prereq", p_w3_09),
    ("W3-10", "QI-W3", "14/14 alert runbook_url #anchors resolve in docs/operations-guide.md", p_w3_10),
    ("W3-11", "QI-W3", "docs/architecture/ADR-0001-quasi-institutional-north-star.md present", p_w3_11),
]

selected = [p for p in ALL_PROBES if wave_filter == "ALL" or p[1] == wave_filter]
results = [run_probe(pid, w, d, fn) for pid, w, d, fn in selected]
passed_n = sum(1 for r in results if r["passed"])
failed_n = len(results) - passed_n

if mode == "baseline":
    # In baseline mode on clean HEAD bf6df47, EVERY selected probe MUST fail (0 false-passes)
    false_passes = [r["id"] for r in results if r["passed"]]
    ok = len(false_passes) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "confirmed_red_on_head": failed_n,
        "false_passes": false_passes,
        "status": "PASS_BASELINE" if ok else "FAIL_BASELINE_FALSE_PASS",
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
else:
    failing = [{"id": r["id"], "detail": r["detail"]} for r in results if not r["passed"]]
    ok = len(failing) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "passed": passed_n,
        "failed": failed_n,
        "status": "PASS_ENFORCE" if ok else "FAIL_ENFORCE",
        "failing": failing,
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
'@
python -c $guardBPy $Mode $Wave
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

## Step 4: Quality Gates & Full Branch Coverage Exit Gate
```powershell
$ErrorActionPreference = 'Stop'
python -m ruff format --check quantflow tests scripts
python -m ruff check quantflow tests scripts
python -m mypy quantflow tests
python -m pytest --no-cov tests/unit/test_qi_w1_quant_tca_ml.py tests/unit/test_w2_pr1_fidelity_and_is.py tests/unit/test_w2_pr3_stat_gates_golden.py tests/unit/test_w3_pr1_drift_artifacts_trust.py
python scripts/ml_test_score_gate.py
python -m pytest tests --cov=quantflow --cov-branch --cov-fail-under=100
```

## Step 5: Independent Cross-Provider Dual-Verdict Review (Antigravity Host: agy + codex; fallback claude)
```powershell
$ErrorActionPreference = 'Stop'
$CodePrompt = 'Read-only independent code-diff audit for QI-W1 (qi-w1-quant-tca-ml-governance): verify 6-layer DAG (L0..L8), zero bypasses of live safety/redaction/audit/TCA/ML contracts, zero modification of the 8 user non-touch paths or 5 ADR-0001 frozen research docs. Return PASS/FAIL with file:line evidence.'
$TestPrompt = 'Read-only independent test & anti-Goodhart audit for QI-W1 (qi-w1-quant-tca-ml-governance): verify zero empty-assertion or assert-True-only tests, zero pragma/type-ignore/noqa creep, real behavioral coverage of W1-01..W1-16 (16 probes), and 100% branch coverage integrity. Return PASS/FAIL with file:line evidence.'
evolve agent exec $CodePrompt --to agy --mode analysis --model gemini-helium-xhigh
evolve agent exec $TestPrompt --to codex --mode analysis
```

## Step 6: Decision Gate & Stop-Loss Escape Valves
- **3-Strike Cap**: `--retry-max 3` per step. On `Retry limit exceeded`, STOP and escalate.
- **Spec-Conflict / Confidence < 60 / `REGROUND_HALT`**: NEVER `proceed`; execute `escalate` or targeted `fix --target-step`.
- **Turn-Cap Valve**: Cap single-wave autonomous loop at 25 turns; checkpoint via `evolve run complete` before yielding.
```powershell
$ErrorActionPreference = 'Stop'
$SessionId = 'qi-w1-quant-tca-ml-governance'
# 1. Proceed after every-3-step reground (CONFIDENCE >= 60, zero boundary drift)
evolve run decide 'post-reground-1' --session $SessionId --verdict proceed --confidence 88 --evidence 'Guard A exit 0 + targeted pytest green' --summary 'QI wave reground-1 clean'
# 2. Fix loop back to concrete valid step-id when a probe or review fails
evolve run decide 'post-review' --session $SessionId --verdict fix --confidence 55 --target-step 'step-3-execute-core' --evidence 'Guard B probe failure' --summary 'Reopen core execution to close failing behavioral probe'
# 3. Mandatory escalate on REGROUND_HALT or CONFIDENCE < 60 without local fix
evolve run decide 'post-reground-2' --session $SessionId --verdict escalate --confidence 45 --evidence 'Spec conflict / retry exhaustion' --summary 'Escalate to human operator before proceeding'
# 4. Final Goal Audit & Session Complete (only after Guard A=0, Guard B=0, Dual-Verdict=PASS, cov100=PASS)
evolve run decide 'post-goal-audit' --session $SessionId --verdict proceed --confidence 95 --evidence 'All G1-G4 done_when + Guard B green' --summary 'All wave goals satisfied'
evolve run decide 'post-execution' --session $SessionId --verdict proceed --confidence 95 --evidence 'Full pytest cov100 + Dual-Verdict PASS' --summary 'Close wave session'
evolve session complete --session $SessionId
```
````

##### `QI-W1` × Claude Code（`/goal` 严格 Stdout 转录证据契约）

````markdown
/goal Wave QI-W1: Quant Rigor, Non-Gaussian DSR/Model-5, 0-Fill IS Fix, Live Drift & ESMA ML Governance (qi-w1-quant-tca-ml-governance)

## Strict Transcript-Only Stop-Evaluator Contract
Claude Code's Stop evaluator inspects **visible stdout transcript only**. You MUST execute EVERY verification command below in exact order (generate test/JUnit/coverage artifacts BEFORE parsing them) and print full machine-readable JSON/exit-code output directly to stdout before claiming DONE.

## Scope & Hard Guardrails (QI-W1)
- **Owned In-Scope Files**: `quantflow/common/tca_models.py, quantflow/common/feature_protocol.py, quantflow/common/ml_governance.py, quantflow/data/cleaner.py, quantflow/indicators/meta_features.py, quantflow/strategy/research/tca_is.py, quantflow/strategy/validation/dsr.py, quantflow/strategy/validation/gate.py, quantflow/strategy/validation/cost_fidelity.py, quantflow/strategy/validation/pbo.py, quantflow/strategy/validation/barriers.py, quantflow/strategy/validation/quant_contracts.py, quantflow/strategy/ai_training.py, quantflow/strategy/model_artifact.py, quantflow/strategy/drift_monitor.py, quantflow/strategy/templates/ml_ensemble.py, quantflow/strategy/templates/ai_factor_strategy.py, quantflow/cli/main.py, scripts/ml_test_score_gate.py, tests/unit/test_qi_w1_quant_tca_ml.py`
- **Forbidden Non-Touch**: 8 uncommitted user paths (`AGENTS.md`, deleted `CLAUDE.md`, `scripts/kol_*.ps1`, `.codegraph/`, `wiki/`) + 5 ADR-0001 frozen research docs (`README.md`, `Candidate-Baseline-(0, 3, 4, 5).md`).
- **Goals**:
- **G1**: Seal 0-fill Implementation Shortfall fake pass and wire require_implementation_shortfall into promotion cost gate | Done when: ISDiagnosticBand defines INSUFFICIENT_SAMPLE, compute_implementation_shortfall([]) returns INSUFFICIENT_SAMPLE with blocks_live_promotion=True, and assert_promotion_cost_ready invokes require_implementation_shortfall
- **G2**: Upgrade DSR/MinTRL/CSCV-PBO/Model-5 statistical gates and causal PIT data contracts | Done when: dsr.py:167 uses >=0.95, gate.py forwards Lo DSR skew/kurtosis/returns + Model-5 slippage/funding/IS + enforces require_min_trl=True & CSCV-PBO<=0.25, cleaner.py bans fill_method=interpolate, and OpenInterestFeatures uses unit-pure OI
- **G3**: Wire live on_bar drift monitoring, purge_bars>0, causal AI training, signed CLI manifests, and unwrapped HMAC artifacts | Done when: on_bar() calls evaluate_drift() in both strategies, ml_ensemble purge_bars>0, ai_training drops tail NaN labels and requires real pipeline_dag_hash, CLI ai train/register uses CanonicalFeaturePipeline + saves signed artifact_manifest, and ModelArtifactLoader defaults require_hmac=True while unwrapping Pipeline/CalibratedClassifierCV attributions
- **G4**: Enforce ESMA cumulative recalibration drift guard and behavioral Google ML Test Score >3.5/7.0 CI gate | Done when: EsmaRecalibrationGuard enforces 30d cumulative PSI/param-L2/cadence ceilings, ml_test_score_gate.py eliminates substring 'def test_' grep for AST/behavioral verification with floor >3.5/7.0, and full test suite passes 100% branch coverage

## Ordered Verification & Evidence Pipeline (Run in Exact Sequence)

### 1. Run Targeted Tests & Generate JUnit Receipt FIRST (Before Reading Receipt)
```powershell
$ErrorActionPreference = 'Stop'
$TmpDir = Join-Path (Get-Location) '.evolve/tmp'
New-Item -ItemType Directory -Force -Path $TmpDir | Out-Null
$JunitPath = Join-Path $TmpDir 'qi-w1_junit.xml'
python -m pytest --no-cov tests/unit/test_qi_w1_quant_tca_ml.py tests/unit/test_w2_pr1_fidelity_and_is.py tests/unit/test_w2_pr3_stat_gates_golden.py tests/unit/test_w3_pr1_drift_artifacts_trust.py --junitxml=$JunitPath
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$JunitCheckPy = @'
import sys
import xml.etree.ElementTree as ET

root = ET.parse(sys.argv[1]).getroot()
ts = root if root.tag == "testsuite" else root.find("testsuite")
errs = int(ts.attrib.get("errors", 0)) + int(ts.attrib.get("failures", 0))
print(f"JUNIT_VERIFIED tests={ts.attrib.get('tests')} failures={errs}")
sys.exit(0 if errs == 0 else 1)
'@
$JunitCheckPy | python - $JunitPath
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

### 2. Self-Contained Guard A (Hygiene, Frozen Docs, 8/8 User Paths & Anti-Goodhart)
```powershell
$ErrorActionPreference = 'Stop'
$guardAPy = @'
import ast, hashlib, json, subprocess, sys
from pathlib import Path

root = Path.cwd()
errors = []

# 1. Code hygiene ratchets (exact HEAD bf6df47 ceilings: pragma<=27, type:ignore<=3, noqa<=4)
pragma_count = 0
type_ignore_count = 0
noqa_count = 0
bad_dyn_imports = []
ALLOWED_DYN = {("quantflow/common/jsonable.py", 85)}

for py_file in sorted((root / "quantflow").rglob("*.py")):
    rel = py_file.relative_to(root).as_posix()
    txt = py_file.read_text(encoding="utf-8")
    for line in txt.splitlines():
        if "# pragma:" in line:
            pragma_count += 1
        if "# type: ignore" in line:
            type_ignore_count += 1
        if "# noqa" in line:
            noqa_count += 1
    tree = ast.parse(txt, filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fn = node.func
            is_dyn = (
                (isinstance(fn, ast.Attribute) and fn.attr == "import_module")
                or (isinstance(fn, ast.Name) and fn.id == "__import__")
            )
            if is_dyn and (rel, node.lineno) not in ALLOWED_DYN:
                bad_dyn_imports.append(f"{rel}:{node.lineno}")

if pragma_count > 27:
    errors.append(f"pragma ratchet exceeded: {pragma_count} > 27")
if type_ignore_count > 3:
    errors.append(f"type:ignore ratchet exceeded: {type_ignore_count} > 3")
if noqa_count > 4:
    errors.append(f"noqa ratchet exceeded: {noqa_count} > 4")
if bad_dyn_imports:
    errors.append(f"unallowlisted dynamic imports in quantflow/: {bad_dyn_imports}")

# 2. Frontend real-stack & stale-path guard (JSON key check — zero 'echarts' substring collision on recharts)
pkg = json.loads((root / "frontend/package.json").read_text(encoding="utf-8"))
all_deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
if "echarts" in all_deps:
    errors.append("forbidden echarts dependency detected in frontend/package.json")
for required_dep in ("recharts", "lightweight-charts", "@radix-ui/react-dialog"):
    if required_dep not in all_deps:
        errors.append(f"missing verified real frontend dep: {required_dep}")
if (root / "frontend/src/lib/station-types.ts").exists():
    errors.append("stale frontend/src/lib/station-types.ts must not exist; use generated/api-types.ts")
for gen_path in (
    "frontend/src/lib/generated/api-types.ts",
    "frontend/src/lib/generated/station-openapi.json",
):
    if not (root / gen_path).is_file():
        errors.append(f"missing generated OpenAPI/TS artifact: {gen_path}")

# 3. ADR-0001 5/5 frozen research baseline docs (full 64-hex SHA-256 locks)
frozen_docs = {
    "docs/research/README.md": "82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e",
    "docs/research/Candidate-Baseline-0.md": "f61b6aacea4eff2c3a3c89ca34ab3ebd6edde5140d823cf8dff80dc73da27c7f",
    "docs/research/Candidate-Baseline-3.md": "c0321e6df0ca5c97e2b9d0fd29ef7ec5ff219ec46cd490338f1e7fa67d24db2f",
    "docs/research/Candidate-Baseline-4.md": "89eb029e20ade478b14d697235764fb794b31b75bc8fa7885a46c0c027a81e8b",
    "docs/research/Candidate-Baseline-5.md": "bb9168b207c73ba2376df83334388b5ee326481a8b348d494266d1443ea7c265",
}
for rel, expected_sha in frozen_docs.items():
    p = root / rel
    if not p.is_file():
        errors.append(f"frozen doc missing: {rel}")
    else:
        actual_sha = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual_sha != expected_sha:
            errors.append(f"frozen doc mutated: {rel} actual={actual_sha} expected={expected_sha}")

# 4. 8/8 uncommitted user non-touch paths (tracked diff SHA-256 + staged check + untracked listing SHA-256)
tracked6 = [
    "AGENTS.md",
    "CLAUDE.md",
    "scripts/kol_export_loop.ps1",
    "scripts/kol_near_realtime_tick.ps1",
    "scripts/kol_notify_watch_folder.ps1",
    "scripts/kol_on_notify_pull.ps1",
]
nontouch_prefixes = tuple(tracked6) + (".codegraph/", "wiki/")
diff_bytes = subprocess.check_output(["git", "diff", "HEAD", "--", *tracked6])
diff_sha = hashlib.sha256(diff_bytes).hexdigest()
if diff_sha != "4b932b6b194ae97c116a79392792f8ddbace47d33beed596c090a98d834de2d9":
    errors.append(f"tracked user non-touch paths modified: sha256={diff_sha}")

staged = subprocess.check_output(["git", "diff", "--cached", "--name-only"], text=True).splitlines()
staged_hits = [s for s in staged if s in tracked6 or s.startswith((".codegraph/", "wiki/"))]
if staged_hits:
    errors.append(f"user non-touch paths staged in git index: {staged_hits}")

for dir_name, expected_list_sha in (
    (".codegraph", "0accd700b90b4d2265574f8164f9f0af4f5726ce3e981e535de6c547b08d0553"),
    ("wiki", "a33f9f9ae8e2672d7cc7024ab6d8bc70454efb263dd4dd00c6103b48c3f5382b"),
):
    dp = root / dir_name
    entries = []
    if dp.exists():
        for child in sorted(dp.rglob("*")):
            if child.is_file():
                entries.append(f"{child.relative_to(root).as_posix()}|{child.stat().st_size}")
    actual_list_sha = hashlib.sha256("\n".join(entries).encode("utf-8")).hexdigest()
    if actual_list_sha != expected_list_sha:
        errors.append(f"untracked user dir mutated: {dir_name} sha256={actual_list_sha}")

# 5. Dual empty-assertion & assert-True-only anti-Goodhart test armor
porcelain_lines = subprocess.check_output(["git", "status", "--porcelain"], text=True).splitlines()
touched_test_files = set()
for pl in porcelain_lines:
    if len(pl) > 3:
        candidate = pl[3:].strip().split(" -> ")[-1].replace("\\", "/")
        if candidate.startswith("tests/") and candidate.endswith(".py"):
            touched_test_files.add(candidate)

global_no_assert = 0
assert_true_only = []
strict_violations = []

for test_file in sorted((root / "tests").rglob("*.py")):
    rel = test_file.relative_to(root).as_posix()
    is_strict_file = rel in touched_test_files or test_file.name.startswith("test_qi_")
    tree = ast.parse(test_file.read_text(encoding="utf-8"), filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            asserts = [n for n in ast.walk(node) if isinstance(n, ast.Assert)]
            check_calls = [
                n for n in ast.walk(node)
                if isinstance(n, ast.Call) and (
                    (isinstance(n.func, ast.Attribute) and ("assert" in n.func.attr.lower() or n.func.attr in ("raises", "warns", "fail", "skip", "xfail")))
                    or (isinstance(n.func, ast.Name) and ("assert" in n.func.id.lower() or n.func.id in ("raises", "warns", "fail", "skip", "xfail")))
                )
            ]
            if asserts and not check_calls and all(
                isinstance(a.test, ast.Constant) and a.test.value is True for a in asserts
            ):
                assert_true_only.append(f"{rel}:{node.lineno}:{node.name}")
            if not asserts and not check_calls:
                global_no_assert += 1
                if is_strict_file:
                    strict_violations.append(f"{rel}:{node.lineno}:{node.name}")

if assert_true_only:
    errors.append(f"assert-True-only tests forbidden: {assert_true_only}")
if strict_violations:
    errors.append(f"zero-assertion tests in touched/test_qi_* files: {strict_violations}")
if global_no_assert > 84:
    errors.append(f"global no_assert test ratchet exceeded: {global_no_assert} > 84 (HEAD bf6df47 baseline)")

summary = {
    "guard": "GUARD_A",
    "status": "PASS" if not errors else "FAIL",
    "pragma": pragma_count,
    "type_ignore": type_ignore_count,
    "noqa": noqa_count,
    "global_no_assert": global_no_assert,
    "assert_true_only": len(assert_true_only),
    "frozen_docs_verified": len(frozen_docs),
    "nontouch_paths_verified": 8,
    "errors": errors,
}
print(json.dumps(summary, ensure_ascii=False))
sys.exit(0 if not errors else 1)
'@
python -c $guardAPy
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

### 3. Self-Contained Guard B (QI-W1 Behavioral + AST Probes: W1-01..W1-16 (16 probes))
```powershell
$ErrorActionPreference = 'Stop'
$Wave = 'QI-W1'
$Mode = 'enforce'
$guardBPy = @'
import ast, inspect, json, math, os, re, sys, tempfile
from pathlib import Path

mode = sys.argv[1] if len(sys.argv) > 1 else "enforce"
wave_filter = sys.argv[2] if len(sys.argv) > 2 else "ALL"
root = Path.cwd()

def parse_file(rel: str) -> ast.Module:
    p = root / rel
    return ast.parse(p.read_text(encoding="utf-8"), filename=rel)

def calls_outside_def(rel: str, target_name: str, *, within_func: str | None = None) -> int:
    p = root / rel
    if not p.is_file():
        return 0
    tree = parse_file(rel)
    scope_nodes = [tree]
    if within_func is not None:
        scope_nodes = [
            n for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == within_func
        ]
    count = 0
    for scope in scope_nodes:
        for node in ast.walk(scope):
            if isinstance(node, ast.Call):
                fn = node.func
                if isinstance(fn, ast.Name) and fn.id == target_name:
                    count += 1
                elif isinstance(fn, ast.Attribute) and fn.attr == target_name:
                    count += 1
    return count

def run_probe(pid: str, wave: str, desc: str, fn):
    try:
        ok, detail = fn()
    except Exception as exc:
        ok, detail = False, f"{type(exc).__name__}: {exc}"
    return {"id": pid, "wave": wave, "desc": desc, "passed": bool(ok), "detail": str(detail)}

# ---------------- QI-W0 Probes (10) ----------------
def p_w0_01():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig, _StrictModel
    va = bool(_StrictModel.model_config.get("validate_assignment", False))
    cfg = AppConfig()
    blocked = False
    try:
        cfg.execution.mode = "live"
    except (ValidationError, ValueError):
        blocked = True
    return (va and blocked), f"validate_assignment={va}, live_mutation_blocked={blocked}"

def p_w0_02():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": False}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.hard_limits.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_03():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": False}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.exchange_health.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_04():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": ""},
        )
        return False, "accepted live mode with empty state.audit_log_path"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_05():
    from quantflow.common.config import _OPERATIONAL_ENV_VARS, load_config
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        cfg = load_config()
        in_ops = "QUANTFLOW_ARTIFACT_HMAC_KEY" in _OPERATIONAL_ENV_VARS
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in _OPERATIONAL_ENV_VARS
        return (cfg is not None and in_ops and no_obsolete), f"in_ops={in_ops}, no_obsolete={no_obsolete}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_06():
    from quantflow.common.redaction import SECRET_ENV_NAMES, redact_secrets
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        in_names = "QUANTFLOW_ARTIFACT_HMAC_KEY" in SECRET_ENV_NAMES
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in SECRET_ENV_NAMES
        scrubbed = "qf-probe-hmac-secret-999" not in redact_secrets("err: qf-probe-hmac-secret-999")
        return (in_names and no_obsolete and scrubbed), f"in_names={in_names}, no_obsolete={no_obsolete}, scrubbed={scrubbed}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_07():
    from quantflow.common.audit import HashChainedAuditSink
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "audit.jsonl"
        sink = HashChainedAuditSink(p, hmac_secret="")
        sink.record(decision="ALLOW", reason="ok", symbol="BTC/USDT")
        raw = p.read_text(encoding="utf-8").replace("ALLOW", "TAMPERED")
        p.write_text(raw, encoding="utf-8")
        try:
            HashChainedAuditSink(p, hmac_secret="")
            return False, "_resume_from_disk accepted tampered audit chain without verify_chain()"
        except (ValueError, RuntimeError) as exc:
            return True, f"fail-closed on tampered chain: {exc}"

def p_w0_08():
    from quantflow.common.pretrade import HardRiskLimits, PreTradeCheckRequest
    from quantflow.execution.pretrade_guard import GatewayPreTradeGuard
    guard = GatewayPreTradeGuard(HardRiskLimits(enabled=True, price_collar_pct=0.05))
    dec = guard.check(PreTradeCheckRequest(
        symbol="BTC/USDT", side="sell", quantity=1.0, price=1.0, reference_price=100000.0, reduce_only=True
    ))
    return (not dec.allowed), f"reduce_only extreme collar allowed={dec.allowed}, code={dec.code}"

def p_w0_09():
    txt = (root / "tests/unit/test_architecture_layers.py").read_text(encoding="utf-8")
    ok = ("import_module" in txt) and ("__import__" in txt) and ("jsonable.py" in txt)
    return ok, f"dynamic_import_ast_gate_with_jsonable_allowlist={ok}"

def p_w0_10():
    def has_raw_mode_assign(rel: str) -> bool:
        tree = parse_file(rel)
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Attribute) and t.attr == "mode" and isinstance(t.value, ast.Attribute) and t.value.attr == "execution":
                        return True
        return False
    cli_bad = has_raw_mode_assign("quantflow/cli/main.py")
    web_bad = has_raw_mode_assign("quantflow/web/session_manager.py")
    return (not cli_bad and not web_bad), f"cli_raw_mode_assign={cli_bad}, web_raw_mode_assign={web_bad}"

# ---------------- QI-W1 Probes (16) ----------------
def p_w1_01():
    from quantflow.strategy.research.tca_is import compute_implementation_shortfall
    rep = compute_implementation_shortfall([])
    ok = (rep.diagnostic_band.value == "insufficient_sample") and (rep.blocks_live_promotion is True)
    return ok, f"band={rep.diagnostic_band.value}, blocks={rep.blocks_live_promotion}"

def p_w1_02():
    from quantflow.common.tca_models import ISDiagnosticBand
    ok = hasattr(ISDiagnosticBand, "INSUFFICIENT_SAMPLE")
    return ok, f"has_INSUFFICIENT_SAMPLE={ok}"

def p_w1_03():
    src = (root / "quantflow/strategy/validation/dsr.py").read_text(encoding="utf-8")
    ok = ('"passed": dsr >= 0.95' in src) or ("dsr >= 0.95" in src)
    return ok, f"dsr_ge_095_aligned={ok}"

def p_w1_04():
    tree = parse_file("quantflow/strategy/validation/gate.py")
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    forwards = any(k in src for k in ('"skew"', '"excess_kurtosis"', '"kurtosis"', '"returns"'))
    return forwards, f"gate_forwards_non_gaussian_dsr_moments={forwards}"

def p_w1_05():
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    m = re.search(r"BacktestEngine\(\)\.run_backtest\((.*?)\)", src, re.S)
    call_txt = m.group(1) if m else ""
    ok = ("slippage=" in call_txt) and ("funding" in call_txt or "funding_rate" in src)
    return ok, f"model5_backtest_args={call_txt.strip()[:80]}"

def p_w1_06():
    c1 = calls_outside_def("quantflow/strategy/validation/cost_fidelity.py", "require_implementation_shortfall")
    c2 = calls_outside_def("quantflow/strategy/model_registry.py", "require_implementation_shortfall")
    ok = (c1 + c2) >= 1
    return ok, f"prod_calls_cost_fidelity={c1}, model_registry={c2}"

def p_w1_07():
    from quantflow.strategy.validation.gate import validation_gate
    sig = inspect.signature(validation_gate)
    req_min = sig.parameters["require_min_trl"].default is True
    pbo_src = (root / "quantflow/strategy/validation/pbo.py").read_text(encoding="utf-8")
    pbo_param = ("pbo_ceiling" in pbo_src) or ("pbo < 0.25" in pbo_src) or ("pbo <= 0.25" in pbo_src)
    return (req_min and pbo_param), f"require_min_trl_default={req_min}, pbo_25_gate={pbo_param}"

def p_w1_08():
    import pandas as pd
    from quantflow.data.cleaner import clean_ohlcv
    df = pd.DataFrame({
        "timestamp": [1700000000000, 1700003600000, 1700007200000],
        "open": [100.0, float("nan"), 102.0],
        "high": [101.0, float("nan"), 103.0],
        "low": [99.0, float("nan"), 101.0],
        "close": [100.0, float("nan"), 102.0],
        "volume": [10.0, 10.0, 10.0],
    })
    try:
        clean_ohlcv(df, fill_method="interpolate", validate_no_future_leak=False)
        return False, "clean_ohlcv permitted non-causal fill_method='interpolate'"
    except Exception as exc:
        return True, f"rejected interpolate: {type(exc).__name__}"

def p_w1_09():
    import pandas as pd
    from quantflow.indicators.meta_features import OpenInterestFeatures
    oi = pd.DataFrame({
        "timestamp": [1000, 2000, 3000],
        "open_interest": [100.0, 1000000.0, 100.0],
        "open_interest_usd": [1000000.0, 1000000.0, 1000000.0],
        "oi_usd": [1000000.0, 1000000.0, 1000000.0],
    })
    out = OpenInterestFeatures().compute(oi)
    chg = float(out["oi_change_1"].iloc[1])
    ok = math.isfinite(chg) and abs(chg) < 1e-9
    return ok, f"unit_pure_oi_change_1={chg}"

def p_w1_10():
    from quantflow.strategy.templates.ml_ensemble import _time_series_splits
    default_purge = inspect.signature(_time_series_splits).parameters["purge_bars"].default
    ok = isinstance(default_purge, int) and default_purge > 0
    return ok, f"_time_series_splits default purge_bars={default_purge}"

def p_w1_11():
    c = calls_outside_def("quantflow/strategy/templates/ai_factor_strategy.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ai_factor.on_bar evaluate_drift ast.Call count={c}"

def p_w1_12():
    c = calls_outside_def("quantflow/strategy/templates/ml_ensemble.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ml_ensemble.on_bar evaluate_drift ast.Call count={c}"

def p_w1_13():
    src = (root / "quantflow/strategy/ai_training.py").read_text(encoding="utf-8")
    no_nan_zero = "np.where(np.isnan(y), 0, y)" not in src
    no_shape_fallback = "dag_hash = pipeline_dag_hash or f_hash" not in src
    return (no_nan_zero and no_shape_fallback), f"no_nan_zero={no_nan_zero}, no_shape_fallback={no_shape_fallback}"

def p_w1_14():
    src = (root / "quantflow/cli/main.py").read_text(encoding="utf-8")
    uses_canon = "DefaultCanonicalFeaturePipeline" in src
    passes_art = "artifact_dir=" in src
    passes_manifest = "artifact_manifest=" in src
    return (uses_canon and passes_art and passes_manifest), f"canon={uses_canon}, artifact_dir={passes_art}, manifest={passes_manifest}"

def p_w1_15():
    import numpy as np
    import pandas as pd
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
    from quantflow.strategy.model_artifact import ModelArtifactLoader, compute_local_attributions
    req_default = inspect.signature(ModelArtifactLoader.__init__).parameters["require_hmac"].default is True
    X = pd.DataFrame({"f1": np.linspace(-2, 2, 40), "f2": np.sin(np.linspace(0, 6, 40))})
    y = (X["f1"] > 0).astype(int)
    pipe = Pipeline([("s", StandardScaler()), ("clf", LogisticRegression())]).fit(X, y)
    cal = CalibratedClassifierCV(LogisticRegression(), cv=3).fit(X, y)
    row = pd.Series({"f1": 1.5, "f2": 0.5})
    a_pipe = compute_local_attributions(pipe, row, ["f1", "f2"], top_k=2)
    a_cal = compute_local_attributions(cal, row, ["f1", "f2"], top_k=2)
    unwrapped_pipe = any(abs(a.contribution - a.value) > 1e-6 for a in a_pipe)
    unwrapped_cal = any(abs(a.contribution - a.value) > 1e-6 for a in a_cal)
    return (req_default and unwrapped_pipe and unwrapped_cal), f"require_hmac={req_default}, pipe={unwrapped_pipe}, cal={unwrapped_cal}"

def p_w1_16():
    has_esma = (root / "quantflow/common/ml_governance.py").is_file() or (
        "EsmaRecalibrationGuard" in (root / "quantflow/strategy/drift_monitor.py").read_text(encoding="utf-8")
    )
    gate_src = (root / "scripts/ml_test_score_gate.py").read_text(encoding="utf-8")
    no_def_test_grep = '"def test_"' not in gate_src
    raised_floor = ("min_score: float = 3.5" in gate_src) or ("default=3.5" in gate_src)
    return (has_esma and no_def_test_grep and raised_floor), f"esma={has_esma}, no_def_test={no_def_test_grep}, floor_3_5={raised_floor}"

# ---------------- QI-W2 Probes (11) ----------------
def p_w2_01():
    p = root / "quantflow/common/portfolio_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/portfolio_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(sym in txt for sym in ("PendingReservationLedger", "SleeveRegistry", "CVaRConstraintRepairer"))
    return ok, f"portfolio_governance_symbols={ok}"

def p_w2_02():
    src = (root / "quantflow/signal/risk_engine.py").read_text(encoding="utf-8")
    ok = ("SleeveRegistry" in src) and ("def _infer_sleeve(" not in src)
    return ok, f"typed_sleeve_registry_wired={ok}"

def p_w2_03():
    src = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    ok = ("if self._risk_pauses.is_paused:" not in src) and ("is_paused_for" in src or "sleeve" in src.lower())
    return ok, f"per_sleeve_pause_isolation={ok}"

def p_w2_04():
    from quantflow.strategy.model_registry import ModelRegistry
    req_h = inspect.signature(ModelRegistry.__init__).parameters["require_human_approval"].default is True
    src = (root / "quantflow/strategy/model_registry.py").read_text(encoding="utf-8")
    no_skip_s1 = '"promotion_stage": PromotionStage.STAGE_1_CONFORMANCE.value' in src
    return (req_h and no_skip_s1), f"require_human_approval={req_h}, enforces_stage_1={no_skip_s1}"

def p_w2_05():
    from quantflow.strategy.validation.promotion_fsm import HumanLiveApproval
    pg = root / "quantflow/common/promotion_governance.py"
    required_syms = ("DualHumanApproval", "BlueGreenHandoverPlan", "HysteresisRollbackPolicy")
    found_syms = set()
    if pg.is_file():
        pg_tree = parse_file("quantflow/common/promotion_governance.py")
        found_syms = {
            n.name for n in ast.walk(pg_tree)
            if isinstance(n, (ast.ClassDef, ast.FunctionDef))
        }
    missing_syms = [s for s in required_syms if s not in found_syms]
    has_gov_symbols = pg.is_file() and not missing_syms
    weak = HumanLiveApproval(approved_by="alice", approval_signature="ok", notional_cap_usd=1000.0)
    rejects_weak = len(weak.validate()) > 0
    return (has_gov_symbols and rejects_weak), (
        f"promotion_governance={pg.is_file()}, missing_syms={missing_syms}, rejects_weak_sig={rejects_weak}"
    )

def p_w2_06():
    from quantflow.common.config import PaperReadinessConfig
    from quantflow.strategy.validation.promotion_fsm import PromotionGateFSM
    days_ok = PaperReadinessConfig().min_paper_days >= 28.0
    floor = inspect.signature(PromotionGateFSM.evaluate_stage_1_to_2).parameters["min_score_floor"].default
    floor_ok = float(floor) >= 3.5
    return (days_ok and floor_ok), f"min_paper_days={PaperReadinessConfig().min_paper_days}, min_score_floor={floor}"

def p_w2_07():
    c_wal = calls_outside_def("quantflow/trading/session.py", "SqliteOrderWal")
    c_aud = calls_outside_def("quantflow/trading/session.py", "HashChainedAuditSink")
    return (c_wal >= 1 and c_aud >= 1), f"session_calls SqliteOrderWal={c_wal}, HashChainedAuditSink={c_aud}"

def p_w2_08():
    c_clk = calls_outside_def("quantflow/trading/session.py", "check_clock_drift")
    c_prb = calls_outside_def("quantflow/trading/session.py", "probe_half_open") + calls_outside_def("quantflow/execution/engine.py", "probe_half_open")
    c_rec = calls_outside_def("quantflow/trading/session.py", "reconcile_wal_inflight")
    return (c_clk >= 1 and c_prb >= 1 and c_rec >= 1), f"clock={c_clk}, probe={c_prb}, wal_recon={c_rec}"

def p_w2_09():
    total = sum(
        calls_outside_def(p.relative_to(root).as_posix(), "retire_on_rollback")
        for p in sorted((root / "quantflow").rglob("*.py"))
    )
    return total >= 1, f"prod_calls_retire_on_rollback={total}"

def p_w2_10():
    src = (root / "quantflow/trading/replay.py").read_text(encoding="utf-8")
    ok = ("ReplayClock" in src) and ("DeterministicIdProvider" in src) and ("deterministic_replay=True" in src)
    return ok, f"replay_deterministic_wiring={ok}"

def p_w2_11():
    p = root / "quantflow/config/algo_inventory.yaml"
    if not p.is_file():
        return False, "missing quantflow/config/algo_inventory.yaml"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("owner", "operator", "venue", "strategy_version", "risk_limits", "status"))
    return ok, f"algo_inventory_valid={ok}"

# ---------------- QI-W3 Probes (11) ----------------
def p_w3_01():
    has_bridge = (root / "quantflow/common/signal_trust_bridge.py").is_file()
    sm_src = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    wired = ("confidence_lower" in sm_src) and ("factor_attributions" in sm_src)
    return (has_bridge and wired), f"bridge_file={has_bridge}, session_manager_wired={wired}"

def p_w3_02():
    src = (root / "frontend/src/hooks/use-session-stream.ts").read_text(encoding="utf-8")
    ok = ("setTimeout" in src) and ("backoff" in src.lower() or "retry" in src.lower() or "reconnect" in src.lower())
    return ok, f"sse_reconnect_loop={ok}"

def p_w3_03():
    src = (root / "quantflow/web/history.py").read_text(encoding="utf-8")
    has_30d = ("timedelta(days=30)" in src) or ("window_days" in src)
    has_fsync = "os.fsync" in src
    fail_closed_chain = ("if not chain_valid:" in src)
    return (has_30d and has_fsync and fail_closed_chain), f"30d={has_30d}, fsync={has_fsync}, fail_closed={fail_closed_chain}"

def p_w3_04():
    s1 = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    s2 = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    ok = ("override_rate_provider=" in s1) or ("override_rate_provider=" in s2)
    return ok, f"live_override_rate_provider_wired={ok}"

def p_w3_05():
    src = (root / "quantflow/web/app.py").read_text(encoding="utf-8")
    c_wi = calls_outside_def("quantflow/web/app.py", "what_if_session", within_func="_session_start")
    has_op = "operator_id" in src
    return (c_wi >= 1 and has_op), f"start_what_if_calls={c_wi}, operator_id_bound={has_op}"

def p_w3_06():
    p = root / "quantflow/common/sre_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/sre_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("ErrorBudgetPolicy", "ErrorBudgetTier", "FREEZE", "DUAL_REVIEW"))
    return ok, f"error_budget_policy_present={ok}"

def p_w3_07():
    txt = (root / "docker/alert_rules.yml").read_text(encoding="utf-8")
    ok = "SessionAvailabilitySlowBurn" in txt
    return ok, f"has_SessionAvailabilitySlowBurn={ok}"

def p_w3_08():
    txt = (root / "docker/alertmanager.yml").read_text(encoding="utf-8")
    ok = "webhook_configs:" in txt or "email_configs:" in txt or "slack_configs:" in txt
    return ok, f"alertmanager_real_receivers={ok}"

def p_w3_09():
    txt = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    no_obsolete = "RECONCILIATION_SECRET_KEY" not in txt
    no_redis_prereq = "Redis 服务可用（DQ Monitor 需要）" not in txt
    return (no_obsolete and no_redis_prereq), f"no_obsolete_key={no_obsolete}, no_redis_prereq={no_redis_prereq}"

def p_w3_10():
    rules = [root / "docker/alert_rules.yml", root / "docker/alert_rules_ops.yml"]
    anchors = sorted(set(
        m.group(1)
        for rf in rules
        for m in re.finditer(r"docs/operations-guide\.md#([a-z0-9\-]+)", rf.read_text(encoding="utf-8"))
    ))
    ops = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    headings = set()
    for line in ops.splitlines():
        hm = re.match(r"^#+\s+(.+)$", line)
        if hm:
            slug = re.sub(r"[^\w\s-]", "", hm.group(1).lower()).strip()
            headings.add(re.sub(r"[\s]+", "-", slug))
        for am in re.finditer(r'id="([^"]+)"|name="([^"]+)"', line):
            headings.add(am.group(1) or am.group(2))
    missing = [a for a in anchors if a not in headings]
    return (len(anchors) >= 14 and len(missing) == 0), f"anchors={len(anchors)}, missing={len(missing)}"

def p_w3_11():
    p = root / "docs/architecture/ADR-0001-quasi-institutional-north-star.md"
    if not p.is_file():
        return False, "missing ADR-0001"
    txt = p.read_text(encoding="utf-8")
    ok = ("82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e" in txt) and ("DORA" in txt)
    return ok, f"adr_0001_valid={ok}"

ALL_PROBES = [
    ("W0-01", "QI-W0", "_StrictModel validate_assignment + live mutation block", p_w0_01),
    ("W0-02", "QI-W0", "_validate_live_safety requires risk.hard_limits.enabled", p_w0_02),
    ("W0-03", "QI-W0", "_validate_live_safety requires risk.exchange_health.enabled", p_w0_03),
    ("W0-04", "QI-W0", "_validate_live_safety requires non-empty state.audit_log_path", p_w0_04),
    ("W0-05", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in _OPERATIONAL_ENV_VARS (load_config safe)", p_w0_05),
    ("W0-06", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in SECRET_ENV_NAMES & no obsolete key", p_w0_06),
    ("W0-07", "QI-W0", "HashChainedAuditSink._resume_from_disk fail-closed verify_chain()", p_w0_07),
    ("W0-08", "QI-W0", "GatewayPreTradeGuard enforces price sanity/collar on reduce_only", p_w0_08),
    ("W0-09", "QI-W0", "AST dynamic-import gate allowlisting jsonable.py:85", p_w0_09),
    ("W0-10", "QI-W0", "Zero raw post-load execution.mode mutation in CLI/Web", p_w0_10),
    ("W1-01", "QI-W1", "compute_implementation_shortfall([]) -> INSUFFICIENT_SAMPLE + blocks_live", p_w1_01),
    ("W1-02", "QI-W1", "ISDiagnosticBand.INSUFFICIENT_SAMPLE declared in L0 tca_models", p_w1_02),
    ("W1-03", "QI-W1", "dsr.py:167 >= 0.95 aligned with promotion_fsm.py:135", p_w1_03),
    ("W1-04", "QI-W1", "validation_gate forwards non-Gaussian Lo DSR skew/kurtosis/returns", p_w1_04),
    ("W1-05", "QI-W1", "validation_gate Model-5 backtest includes slippage & funding/IS", p_w1_05),
    ("W1-06", "QI-W1", "require_implementation_shortfall wired in production caller", p_w1_06),
    ("W1-07", "QI-W1", "require_min_trl=True default + CSCV-PBO <= 0.25 gate", p_w1_07),
    ("W1-08", "QI-W1", "clean_ohlcv rejects non-causal fill_method='interpolate'", p_w1_08),
    ("W1-09", "QI-W1", "OpenInterestFeatures uses unit-pure OI (no mixed-unit spikes)", p_w1_09),
    ("W1-10", "QI-W1", "ml_ensemble._time_series_splits default purge_bars > 0", p_w1_10),
    ("W1-11", "QI-W1", "AIFactorStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_11),
    ("W1-12", "QI-W1", "MLEnsembleStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_12),
    ("W1-13", "QI-W1", "AITrainingPipeline drops tail NaN labels & requires real dag_hash", p_w1_13),
    ("W1-14", "QI-W1", "CLI ai train/register uses CanonicalPipeline + saves signed manifest", p_w1_14),
    ("W1-15", "QI-W1", "ModelArtifactLoader require_hmac=True + unwraps Pipeline/CalibratedClassifierCV", p_w1_15),
    ("W1-16", "QI-W1", "EsmaRecalibrationGuard + behavioral ml_test_score_gate > 3.5", p_w1_16),
    ("W2-01", "QI-W2", "PendingReservationLedger + SleeveRegistry + CVaRConstraintRepairer", p_w2_01),
    ("W2-02", "QI-W2", "RiskEngine uses typed SleeveRegistry (no substring _infer_sleeve)", p_w2_02),
    ("W2-03", "QI-W2", "TradingSession per-sleeve/symbol soft risk pause isolation", p_w2_03),
    ("W2-04", "QI-W2", "ModelRegistry require_human_approval=True & enforces STAGE_1_CONFORMANCE", p_w2_04),
    ("W2-05", "QI-W2", "DualHumanApproval + BlueGreenHandoverPlan + HysteresisRollbackPolicy in promotion_governance.py & weak sig rejected", p_w2_05),
    ("W2-06", "QI-W2", "Quasi-Inst 28d shadow soak + ML Test Score floor >= 3.5", p_w2_06),
    ("W2-07", "QI-W2", "SqliteOrderWal & HashChainedAuditSink auto-wired in TradingSession", p_w2_07),
    ("W2-08", "QI-W2", "check_clock_drift + probe_half_open + reconcile_wal_inflight prod callers", p_w2_08),
    ("W2-09", "QI-W2", "retire_on_rollback wired in production caller", p_w2_09),
    ("W2-10", "QI-W2", "replay.py wires ReplayClock + DeterministicIdProvider + deterministic_replay", p_w2_10),
    ("W2-11", "QI-W2", "RTS 6 machine-readable quantflow/config/algo_inventory.yaml", p_w2_11),
    ("W3-01", "QI-W3", "Signal-Trust bridge translating confidence_interval/top_attributions", p_w3_01),
    ("W3-02", "QI-W3", "use-session-stream.ts exponential-backoff SSE reconnect loop", p_w3_02),
    ("W3-03", "QI-W3", "StationHistoryStore rolling 30d override window + fsync + fail-closed chain", p_w3_03),
    ("W3-04", "QI-W3", "override_rate_provider wired into live TradingSession/SessionManager", p_w3_04),
    ("W3-05", "QI-W3", "web/app.py pre-start what_if_session + authenticated operator_id", p_w3_05),
    ("W3-06", "QI-W3", "ErrorBudgetPolicy 3-tier rolling 28/30d release freeze", p_w3_06),
    ("W3-07", "QI-W3", "docker/alert_rules.yml defines SessionAvailabilitySlowBurn", p_w3_07),
    ("W3-08", "QI-W3", "docker/alertmanager.yml configures real webhook/alert receivers", p_w3_08),
    ("W3-09", "QI-W3", "docs/operations-guide.md scrubs RECONCILIATION_SECRET_KEY & Redis prereq", p_w3_09),
    ("W3-10", "QI-W3", "14/14 alert runbook_url #anchors resolve in docs/operations-guide.md", p_w3_10),
    ("W3-11", "QI-W3", "docs/architecture/ADR-0001-quasi-institutional-north-star.md present", p_w3_11),
]

selected = [p for p in ALL_PROBES if wave_filter == "ALL" or p[1] == wave_filter]
results = [run_probe(pid, w, d, fn) for pid, w, d, fn in selected]
passed_n = sum(1 for r in results if r["passed"])
failed_n = len(results) - passed_n

if mode == "baseline":
    # In baseline mode on clean HEAD bf6df47, EVERY selected probe MUST fail (0 false-passes)
    false_passes = [r["id"] for r in results if r["passed"]]
    ok = len(false_passes) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "confirmed_red_on_head": failed_n,
        "false_passes": false_passes,
        "status": "PASS_BASELINE" if ok else "FAIL_BASELINE_FALSE_PASS",
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
else:
    failing = [{"id": r["id"], "detail": r["detail"]} for r in results if not r["passed"]]
    ok = len(failing) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "passed": passed_n,
        "failed": failed_n,
        "status": "PASS_ENFORCE" if ok else "FAIL_ENFORCE",
        "failing": failing,
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
'@
python -c $guardBPy $Mode $Wave
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

### 4. Full Lint, Strict Mypy & Dual 100% Branch Coverage
```powershell
$ErrorActionPreference = 'Stop'
python -m ruff format --check quantflow tests scripts
python -m ruff check quantflow tests scripts
python -m mypy quantflow tests
python -m pytest --no-cov tests/unit/test_qi_w1_quant_tca_ml.py tests/unit/test_w2_pr1_fidelity_and_is.py tests/unit/test_w2_pr3_stat_gates_golden.py tests/unit/test_w3_pr1_drift_artifacts_trust.py
python scripts/ml_test_score_gate.py
python -m pytest tests --cov=quantflow --cov-branch --cov-fail-under=100
```

### 5. Independent Cross-Provider Dual-Verdict (Claude Host: agy + codex)
```powershell
$ErrorActionPreference = 'Stop'
$CodePrompt = 'Read-only independent code-diff audit for QI-W1 (qi-w1-quant-tca-ml-governance): verify 6-layer DAG (L0..L8), zero bypasses of live safety/redaction/audit/TCA/ML contracts, zero modification of the 8 user non-touch paths or 5 ADR-0001 frozen research docs. Return PASS/FAIL with file:line evidence.'
$TestPrompt = 'Read-only independent test & anti-Goodhart audit for QI-W1 (qi-w1-quant-tca-ml-governance): verify zero empty-assertion or assert-True-only tests, zero pragma/type-ignore/noqa creep, real behavioral coverage of W1-01..W1-16 (16 probes), and 100% branch coverage integrity. Return PASS/FAIL with file:line evidence.'
evolve agent exec $CodePrompt --to agy --mode analysis --model gemini-helium-xhigh
evolve agent exec $TestPrompt --to codex --mode analysis
```

## Stop-Loss Escape Valves
- **3-Strike Limit**: Max 3 fix cycles on any single failing check; after 3 strikes, STOP and output `ESCALATE: <root cause>` without mutating forbidden files.
- **Spec Conflict**: If any requirement contradicts live source contracts or frozen ADR-0001 hashes, STOP immediately and escalate.
- **Turn/Cost Cap**: Hard cap 20 tool turns per goal slice; emit structured blocker summary if exceeded.
````

##### `QI-W1` × Codex（`Goal / Context / Constraints / Done when` + Worktree + 零自审 `agy + claude`）

````markdown
Goal:
Wave QI-W1: Quant Rigor, Non-Gaussian DSR/Model-5, 0-Fill IS Fix, Live Drift & ESMA ML Governance (qi-w1-quant-tca-ml-governance) — Eliminate all post-v0.12.0 Quant/TCA/ML behavioral gaps: fail-closed 0-fill IS (INSUFFICIENT_SAMPLE) + require_implementation_shortfall prod wiring, non-Gaussian Lo DSR skew/kurtosis/returns + dsr.py:167 >=0.95 alignment + Model-5 slippage/funding/IS + MinTRL/CSCV-PBO<=0.25, unit-pure OI & causal cleaner banning interpolate, ml_ensemble purge_bars>0, ai_training tail-NaN drop & real pipeline_dag_hash, CLI canonical training/signed manifest, live on_bar evaluate_drift wiring + ESMA cumulative recalibration guard, ModelArtifactLoader require_hmac=True + CalibratedClassifierCV/Pipeline attribution unwrapping, and behavioral ML Test Score >3.5/7.0.

Context:
- Repo: `C:\Users\niko\Desktop\dev\Intelligent-Trading-System` (HEAD `bf6df47`, QuantFlow `v0.12.0` / Station `v0.5.0`, Quasi-Institutional / Small-Quant-Team Edition).
- Execute inside an isolated Git worktree (`git worktree add ../its-qi-w1 -b qi/qi-w1` or `evolve agent worktree`) and finish with native `/review` PLUS cross-provider Dual-Verdict (`agy` + `claude` — strictly ZERO self-review).
- Owned In-Scope Files: `quantflow/common/tca_models.py, quantflow/common/feature_protocol.py, quantflow/common/ml_governance.py, quantflow/data/cleaner.py, quantflow/indicators/meta_features.py, quantflow/strategy/research/tca_is.py, quantflow/strategy/validation/dsr.py, quantflow/strategy/validation/gate.py, quantflow/strategy/validation/cost_fidelity.py, quantflow/strategy/validation/pbo.py, quantflow/strategy/validation/barriers.py, quantflow/strategy/validation/quant_contracts.py, quantflow/strategy/ai_training.py, quantflow/strategy/model_artifact.py, quantflow/strategy/drift_monitor.py, quantflow/strategy/templates/ml_ensemble.py, quantflow/strategy/templates/ai_factor_strategy.py, quantflow/cli/main.py, scripts/ml_test_score_gate.py, tests/unit/test_qi_w1_quant_tca_ml.py`
- Wave Goals (QI-W1):
- **G1**: Seal 0-fill Implementation Shortfall fake pass and wire require_implementation_shortfall into promotion cost gate | Done when: ISDiagnosticBand defines INSUFFICIENT_SAMPLE, compute_implementation_shortfall([]) returns INSUFFICIENT_SAMPLE with blocks_live_promotion=True, and assert_promotion_cost_ready invokes require_implementation_shortfall
- **G2**: Upgrade DSR/MinTRL/CSCV-PBO/Model-5 statistical gates and causal PIT data contracts | Done when: dsr.py:167 uses >=0.95, gate.py forwards Lo DSR skew/kurtosis/returns + Model-5 slippage/funding/IS + enforces require_min_trl=True & CSCV-PBO<=0.25, cleaner.py bans fill_method=interpolate, and OpenInterestFeatures uses unit-pure OI
- **G3**: Wire live on_bar drift monitoring, purge_bars>0, causal AI training, signed CLI manifests, and unwrapped HMAC artifacts | Done when: on_bar() calls evaluate_drift() in both strategies, ml_ensemble purge_bars>0, ai_training drops tail NaN labels and requires real pipeline_dag_hash, CLI ai train/register uses CanonicalFeaturePipeline + saves signed artifact_manifest, and ModelArtifactLoader defaults require_hmac=True while unwrapping Pipeline/CalibratedClassifierCV attributions
- **G4**: Enforce ESMA cumulative recalibration drift guard and behavioral Google ML Test Score >3.5/7.0 CI gate | Done when: EsmaRecalibrationGuard enforces 30d cumulative PSI/param-L2/cadence ceilings, ml_test_score_gate.py eliminates substring 'def test_' grep for AST/behavioral verification with floor >3.5/7.0, and full test suite passes 100% branch coverage

Constraints:
- STRICT DO-NOT-TOUCH: 8 uncommitted user paths (`AGENTS.md`, deleted `CLAUDE.md`, `scripts/kol_*.ps1`, `.codegraph/`, `wiki/`) and 5 ADR-0001 frozen research docs (`README.md`, `Candidate-Baseline-(0, 3, 4, 5).md`).
- Zero upward `LAYER_RANK` imports (`L0..L8`), zero unallowlisted dynamic imports (`jsonable.py:85` sole allowlist), `pragma <= 27`, `type: ignore <= 3`, `noqa <= 4`, zero empty-assertion tests in touched/`test_qi_*.py` files.
- Never run subset pytest with `--cov=quantflow --cov-fail-under=100` (use `--no-cov` on subsets, full `--cov=quantflow --cov-branch --cov-fail-under=100` on full `tests`).
- Stop-Loss Escape Valves: max 3 repair retries per gate, immediate halt on spec conflict or non-touch boundary collision, max 20 turns per slice.

Done when:
1. All wave goals `G1..G4` are implemented with clean diffs verified via native `/review`.
2. Self-contained Guard A exits `0`:
```powershell
$ErrorActionPreference = 'Stop'
$guardAPy = @'
import ast, hashlib, json, subprocess, sys
from pathlib import Path

root = Path.cwd()
errors = []

# 1. Code hygiene ratchets (exact HEAD bf6df47 ceilings: pragma<=27, type:ignore<=3, noqa<=4)
pragma_count = 0
type_ignore_count = 0
noqa_count = 0
bad_dyn_imports = []
ALLOWED_DYN = {("quantflow/common/jsonable.py", 85)}

for py_file in sorted((root / "quantflow").rglob("*.py")):
    rel = py_file.relative_to(root).as_posix()
    txt = py_file.read_text(encoding="utf-8")
    for line in txt.splitlines():
        if "# pragma:" in line:
            pragma_count += 1
        if "# type: ignore" in line:
            type_ignore_count += 1
        if "# noqa" in line:
            noqa_count += 1
    tree = ast.parse(txt, filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fn = node.func
            is_dyn = (
                (isinstance(fn, ast.Attribute) and fn.attr == "import_module")
                or (isinstance(fn, ast.Name) and fn.id == "__import__")
            )
            if is_dyn and (rel, node.lineno) not in ALLOWED_DYN:
                bad_dyn_imports.append(f"{rel}:{node.lineno}")

if pragma_count > 27:
    errors.append(f"pragma ratchet exceeded: {pragma_count} > 27")
if type_ignore_count > 3:
    errors.append(f"type:ignore ratchet exceeded: {type_ignore_count} > 3")
if noqa_count > 4:
    errors.append(f"noqa ratchet exceeded: {noqa_count} > 4")
if bad_dyn_imports:
    errors.append(f"unallowlisted dynamic imports in quantflow/: {bad_dyn_imports}")

# 2. Frontend real-stack & stale-path guard (JSON key check — zero 'echarts' substring collision on recharts)
pkg = json.loads((root / "frontend/package.json").read_text(encoding="utf-8"))
all_deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
if "echarts" in all_deps:
    errors.append("forbidden echarts dependency detected in frontend/package.json")
for required_dep in ("recharts", "lightweight-charts", "@radix-ui/react-dialog"):
    if required_dep not in all_deps:
        errors.append(f"missing verified real frontend dep: {required_dep}")
if (root / "frontend/src/lib/station-types.ts").exists():
    errors.append("stale frontend/src/lib/station-types.ts must not exist; use generated/api-types.ts")
for gen_path in (
    "frontend/src/lib/generated/api-types.ts",
    "frontend/src/lib/generated/station-openapi.json",
):
    if not (root / gen_path).is_file():
        errors.append(f"missing generated OpenAPI/TS artifact: {gen_path}")

# 3. ADR-0001 5/5 frozen research baseline docs (full 64-hex SHA-256 locks)
frozen_docs = {
    "docs/research/README.md": "82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e",
    "docs/research/Candidate-Baseline-0.md": "f61b6aacea4eff2c3a3c89ca34ab3ebd6edde5140d823cf8dff80dc73da27c7f",
    "docs/research/Candidate-Baseline-3.md": "c0321e6df0ca5c97e2b9d0fd29ef7ec5ff219ec46cd490338f1e7fa67d24db2f",
    "docs/research/Candidate-Baseline-4.md": "89eb029e20ade478b14d697235764fb794b31b75bc8fa7885a46c0c027a81e8b",
    "docs/research/Candidate-Baseline-5.md": "bb9168b207c73ba2376df83334388b5ee326481a8b348d494266d1443ea7c265",
}
for rel, expected_sha in frozen_docs.items():
    p = root / rel
    if not p.is_file():
        errors.append(f"frozen doc missing: {rel}")
    else:
        actual_sha = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual_sha != expected_sha:
            errors.append(f"frozen doc mutated: {rel} actual={actual_sha} expected={expected_sha}")

# 4. 8/8 uncommitted user non-touch paths (tracked diff SHA-256 + staged check + untracked listing SHA-256)
tracked6 = [
    "AGENTS.md",
    "CLAUDE.md",
    "scripts/kol_export_loop.ps1",
    "scripts/kol_near_realtime_tick.ps1",
    "scripts/kol_notify_watch_folder.ps1",
    "scripts/kol_on_notify_pull.ps1",
]
nontouch_prefixes = tuple(tracked6) + (".codegraph/", "wiki/")
diff_bytes = subprocess.check_output(["git", "diff", "HEAD", "--", *tracked6])
diff_sha = hashlib.sha256(diff_bytes).hexdigest()
if diff_sha != "4b932b6b194ae97c116a79392792f8ddbace47d33beed596c090a98d834de2d9":
    errors.append(f"tracked user non-touch paths modified: sha256={diff_sha}")

staged = subprocess.check_output(["git", "diff", "--cached", "--name-only"], text=True).splitlines()
staged_hits = [s for s in staged if s in tracked6 or s.startswith((".codegraph/", "wiki/"))]
if staged_hits:
    errors.append(f"user non-touch paths staged in git index: {staged_hits}")

for dir_name, expected_list_sha in (
    (".codegraph", "0accd700b90b4d2265574f8164f9f0af4f5726ce3e981e535de6c547b08d0553"),
    ("wiki", "a33f9f9ae8e2672d7cc7024ab6d8bc70454efb263dd4dd00c6103b48c3f5382b"),
):
    dp = root / dir_name
    entries = []
    if dp.exists():
        for child in sorted(dp.rglob("*")):
            if child.is_file():
                entries.append(f"{child.relative_to(root).as_posix()}|{child.stat().st_size}")
    actual_list_sha = hashlib.sha256("\n".join(entries).encode("utf-8")).hexdigest()
    if actual_list_sha != expected_list_sha:
        errors.append(f"untracked user dir mutated: {dir_name} sha256={actual_list_sha}")

# 5. Dual empty-assertion & assert-True-only anti-Goodhart test armor
porcelain_lines = subprocess.check_output(["git", "status", "--porcelain"], text=True).splitlines()
touched_test_files = set()
for pl in porcelain_lines:
    if len(pl) > 3:
        candidate = pl[3:].strip().split(" -> ")[-1].replace("\\", "/")
        if candidate.startswith("tests/") and candidate.endswith(".py"):
            touched_test_files.add(candidate)

global_no_assert = 0
assert_true_only = []
strict_violations = []

for test_file in sorted((root / "tests").rglob("*.py")):
    rel = test_file.relative_to(root).as_posix()
    is_strict_file = rel in touched_test_files or test_file.name.startswith("test_qi_")
    tree = ast.parse(test_file.read_text(encoding="utf-8"), filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            asserts = [n for n in ast.walk(node) if isinstance(n, ast.Assert)]
            check_calls = [
                n for n in ast.walk(node)
                if isinstance(n, ast.Call) and (
                    (isinstance(n.func, ast.Attribute) and ("assert" in n.func.attr.lower() or n.func.attr in ("raises", "warns", "fail", "skip", "xfail")))
                    or (isinstance(n.func, ast.Name) and ("assert" in n.func.id.lower() or n.func.id in ("raises", "warns", "fail", "skip", "xfail")))
                )
            ]
            if asserts and not check_calls and all(
                isinstance(a.test, ast.Constant) and a.test.value is True for a in asserts
            ):
                assert_true_only.append(f"{rel}:{node.lineno}:{node.name}")
            if not asserts and not check_calls:
                global_no_assert += 1
                if is_strict_file:
                    strict_violations.append(f"{rel}:{node.lineno}:{node.name}")

if assert_true_only:
    errors.append(f"assert-True-only tests forbidden: {assert_true_only}")
if strict_violations:
    errors.append(f"zero-assertion tests in touched/test_qi_* files: {strict_violations}")
if global_no_assert > 84:
    errors.append(f"global no_assert test ratchet exceeded: {global_no_assert} > 84 (HEAD bf6df47 baseline)")

summary = {
    "guard": "GUARD_A",
    "status": "PASS" if not errors else "FAIL",
    "pragma": pragma_count,
    "type_ignore": type_ignore_count,
    "noqa": noqa_count,
    "global_no_assert": global_no_assert,
    "assert_true_only": len(assert_true_only),
    "frozen_docs_verified": len(frozen_docs),
    "nontouch_paths_verified": 8,
    "errors": errors,
}
print(json.dumps(summary, ensure_ascii=False))
sys.exit(0 if not errors else 1)
'@
python -c $guardAPy
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```
3. Self-contained Guard B (QI-W1: W1-01..W1-16 (16 probes)) exits `0`:
```powershell
$ErrorActionPreference = 'Stop'
$Wave = 'QI-W1'
$Mode = 'enforce'
$guardBPy = @'
import ast, inspect, json, math, os, re, sys, tempfile
from pathlib import Path

mode = sys.argv[1] if len(sys.argv) > 1 else "enforce"
wave_filter = sys.argv[2] if len(sys.argv) > 2 else "ALL"
root = Path.cwd()

def parse_file(rel: str) -> ast.Module:
    p = root / rel
    return ast.parse(p.read_text(encoding="utf-8"), filename=rel)

def calls_outside_def(rel: str, target_name: str, *, within_func: str | None = None) -> int:
    p = root / rel
    if not p.is_file():
        return 0
    tree = parse_file(rel)
    scope_nodes = [tree]
    if within_func is not None:
        scope_nodes = [
            n for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == within_func
        ]
    count = 0
    for scope in scope_nodes:
        for node in ast.walk(scope):
            if isinstance(node, ast.Call):
                fn = node.func
                if isinstance(fn, ast.Name) and fn.id == target_name:
                    count += 1
                elif isinstance(fn, ast.Attribute) and fn.attr == target_name:
                    count += 1
    return count

def run_probe(pid: str, wave: str, desc: str, fn):
    try:
        ok, detail = fn()
    except Exception as exc:
        ok, detail = False, f"{type(exc).__name__}: {exc}"
    return {"id": pid, "wave": wave, "desc": desc, "passed": bool(ok), "detail": str(detail)}

# ---------------- QI-W0 Probes (10) ----------------
def p_w0_01():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig, _StrictModel
    va = bool(_StrictModel.model_config.get("validate_assignment", False))
    cfg = AppConfig()
    blocked = False
    try:
        cfg.execution.mode = "live"
    except (ValidationError, ValueError):
        blocked = True
    return (va and blocked), f"validate_assignment={va}, live_mutation_blocked={blocked}"

def p_w0_02():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": False}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.hard_limits.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_03():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": False}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.exchange_health.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_04():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": ""},
        )
        return False, "accepted live mode with empty state.audit_log_path"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_05():
    from quantflow.common.config import _OPERATIONAL_ENV_VARS, load_config
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        cfg = load_config()
        in_ops = "QUANTFLOW_ARTIFACT_HMAC_KEY" in _OPERATIONAL_ENV_VARS
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in _OPERATIONAL_ENV_VARS
        return (cfg is not None and in_ops and no_obsolete), f"in_ops={in_ops}, no_obsolete={no_obsolete}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_06():
    from quantflow.common.redaction import SECRET_ENV_NAMES, redact_secrets
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        in_names = "QUANTFLOW_ARTIFACT_HMAC_KEY" in SECRET_ENV_NAMES
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in SECRET_ENV_NAMES
        scrubbed = "qf-probe-hmac-secret-999" not in redact_secrets("err: qf-probe-hmac-secret-999")
        return (in_names and no_obsolete and scrubbed), f"in_names={in_names}, no_obsolete={no_obsolete}, scrubbed={scrubbed}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_07():
    from quantflow.common.audit import HashChainedAuditSink
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "audit.jsonl"
        sink = HashChainedAuditSink(p, hmac_secret="")
        sink.record(decision="ALLOW", reason="ok", symbol="BTC/USDT")
        raw = p.read_text(encoding="utf-8").replace("ALLOW", "TAMPERED")
        p.write_text(raw, encoding="utf-8")
        try:
            HashChainedAuditSink(p, hmac_secret="")
            return False, "_resume_from_disk accepted tampered audit chain without verify_chain()"
        except (ValueError, RuntimeError) as exc:
            return True, f"fail-closed on tampered chain: {exc}"

def p_w0_08():
    from quantflow.common.pretrade import HardRiskLimits, PreTradeCheckRequest
    from quantflow.execution.pretrade_guard import GatewayPreTradeGuard
    guard = GatewayPreTradeGuard(HardRiskLimits(enabled=True, price_collar_pct=0.05))
    dec = guard.check(PreTradeCheckRequest(
        symbol="BTC/USDT", side="sell", quantity=1.0, price=1.0, reference_price=100000.0, reduce_only=True
    ))
    return (not dec.allowed), f"reduce_only extreme collar allowed={dec.allowed}, code={dec.code}"

def p_w0_09():
    txt = (root / "tests/unit/test_architecture_layers.py").read_text(encoding="utf-8")
    ok = ("import_module" in txt) and ("__import__" in txt) and ("jsonable.py" in txt)
    return ok, f"dynamic_import_ast_gate_with_jsonable_allowlist={ok}"

def p_w0_10():
    def has_raw_mode_assign(rel: str) -> bool:
        tree = parse_file(rel)
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Attribute) and t.attr == "mode" and isinstance(t.value, ast.Attribute) and t.value.attr == "execution":
                        return True
        return False
    cli_bad = has_raw_mode_assign("quantflow/cli/main.py")
    web_bad = has_raw_mode_assign("quantflow/web/session_manager.py")
    return (not cli_bad and not web_bad), f"cli_raw_mode_assign={cli_bad}, web_raw_mode_assign={web_bad}"

# ---------------- QI-W1 Probes (16) ----------------
def p_w1_01():
    from quantflow.strategy.research.tca_is import compute_implementation_shortfall
    rep = compute_implementation_shortfall([])
    ok = (rep.diagnostic_band.value == "insufficient_sample") and (rep.blocks_live_promotion is True)
    return ok, f"band={rep.diagnostic_band.value}, blocks={rep.blocks_live_promotion}"

def p_w1_02():
    from quantflow.common.tca_models import ISDiagnosticBand
    ok = hasattr(ISDiagnosticBand, "INSUFFICIENT_SAMPLE")
    return ok, f"has_INSUFFICIENT_SAMPLE={ok}"

def p_w1_03():
    src = (root / "quantflow/strategy/validation/dsr.py").read_text(encoding="utf-8")
    ok = ('"passed": dsr >= 0.95' in src) or ("dsr >= 0.95" in src)
    return ok, f"dsr_ge_095_aligned={ok}"

def p_w1_04():
    tree = parse_file("quantflow/strategy/validation/gate.py")
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    forwards = any(k in src for k in ('"skew"', '"excess_kurtosis"', '"kurtosis"', '"returns"'))
    return forwards, f"gate_forwards_non_gaussian_dsr_moments={forwards}"

def p_w1_05():
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    m = re.search(r"BacktestEngine\(\)\.run_backtest\((.*?)\)", src, re.S)
    call_txt = m.group(1) if m else ""
    ok = ("slippage=" in call_txt) and ("funding" in call_txt or "funding_rate" in src)
    return ok, f"model5_backtest_args={call_txt.strip()[:80]}"

def p_w1_06():
    c1 = calls_outside_def("quantflow/strategy/validation/cost_fidelity.py", "require_implementation_shortfall")
    c2 = calls_outside_def("quantflow/strategy/model_registry.py", "require_implementation_shortfall")
    ok = (c1 + c2) >= 1
    return ok, f"prod_calls_cost_fidelity={c1}, model_registry={c2}"

def p_w1_07():
    from quantflow.strategy.validation.gate import validation_gate
    sig = inspect.signature(validation_gate)
    req_min = sig.parameters["require_min_trl"].default is True
    pbo_src = (root / "quantflow/strategy/validation/pbo.py").read_text(encoding="utf-8")
    pbo_param = ("pbo_ceiling" in pbo_src) or ("pbo < 0.25" in pbo_src) or ("pbo <= 0.25" in pbo_src)
    return (req_min and pbo_param), f"require_min_trl_default={req_min}, pbo_25_gate={pbo_param}"

def p_w1_08():
    import pandas as pd
    from quantflow.data.cleaner import clean_ohlcv
    df = pd.DataFrame({
        "timestamp": [1700000000000, 1700003600000, 1700007200000],
        "open": [100.0, float("nan"), 102.0],
        "high": [101.0, float("nan"), 103.0],
        "low": [99.0, float("nan"), 101.0],
        "close": [100.0, float("nan"), 102.0],
        "volume": [10.0, 10.0, 10.0],
    })
    try:
        clean_ohlcv(df, fill_method="interpolate", validate_no_future_leak=False)
        return False, "clean_ohlcv permitted non-causal fill_method='interpolate'"
    except Exception as exc:
        return True, f"rejected interpolate: {type(exc).__name__}"

def p_w1_09():
    import pandas as pd
    from quantflow.indicators.meta_features import OpenInterestFeatures
    oi = pd.DataFrame({
        "timestamp": [1000, 2000, 3000],
        "open_interest": [100.0, 1000000.0, 100.0],
        "open_interest_usd": [1000000.0, 1000000.0, 1000000.0],
        "oi_usd": [1000000.0, 1000000.0, 1000000.0],
    })
    out = OpenInterestFeatures().compute(oi)
    chg = float(out["oi_change_1"].iloc[1])
    ok = math.isfinite(chg) and abs(chg) < 1e-9
    return ok, f"unit_pure_oi_change_1={chg}"

def p_w1_10():
    from quantflow.strategy.templates.ml_ensemble import _time_series_splits
    default_purge = inspect.signature(_time_series_splits).parameters["purge_bars"].default
    ok = isinstance(default_purge, int) and default_purge > 0
    return ok, f"_time_series_splits default purge_bars={default_purge}"

def p_w1_11():
    c = calls_outside_def("quantflow/strategy/templates/ai_factor_strategy.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ai_factor.on_bar evaluate_drift ast.Call count={c}"

def p_w1_12():
    c = calls_outside_def("quantflow/strategy/templates/ml_ensemble.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ml_ensemble.on_bar evaluate_drift ast.Call count={c}"

def p_w1_13():
    src = (root / "quantflow/strategy/ai_training.py").read_text(encoding="utf-8")
    no_nan_zero = "np.where(np.isnan(y), 0, y)" not in src
    no_shape_fallback = "dag_hash = pipeline_dag_hash or f_hash" not in src
    return (no_nan_zero and no_shape_fallback), f"no_nan_zero={no_nan_zero}, no_shape_fallback={no_shape_fallback}"

def p_w1_14():
    src = (root / "quantflow/cli/main.py").read_text(encoding="utf-8")
    uses_canon = "DefaultCanonicalFeaturePipeline" in src
    passes_art = "artifact_dir=" in src
    passes_manifest = "artifact_manifest=" in src
    return (uses_canon and passes_art and passes_manifest), f"canon={uses_canon}, artifact_dir={passes_art}, manifest={passes_manifest}"

def p_w1_15():
    import numpy as np
    import pandas as pd
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
    from quantflow.strategy.model_artifact import ModelArtifactLoader, compute_local_attributions
    req_default = inspect.signature(ModelArtifactLoader.__init__).parameters["require_hmac"].default is True
    X = pd.DataFrame({"f1": np.linspace(-2, 2, 40), "f2": np.sin(np.linspace(0, 6, 40))})
    y = (X["f1"] > 0).astype(int)
    pipe = Pipeline([("s", StandardScaler()), ("clf", LogisticRegression())]).fit(X, y)
    cal = CalibratedClassifierCV(LogisticRegression(), cv=3).fit(X, y)
    row = pd.Series({"f1": 1.5, "f2": 0.5})
    a_pipe = compute_local_attributions(pipe, row, ["f1", "f2"], top_k=2)
    a_cal = compute_local_attributions(cal, row, ["f1", "f2"], top_k=2)
    unwrapped_pipe = any(abs(a.contribution - a.value) > 1e-6 for a in a_pipe)
    unwrapped_cal = any(abs(a.contribution - a.value) > 1e-6 for a in a_cal)
    return (req_default and unwrapped_pipe and unwrapped_cal), f"require_hmac={req_default}, pipe={unwrapped_pipe}, cal={unwrapped_cal}"

def p_w1_16():
    has_esma = (root / "quantflow/common/ml_governance.py").is_file() or (
        "EsmaRecalibrationGuard" in (root / "quantflow/strategy/drift_monitor.py").read_text(encoding="utf-8")
    )
    gate_src = (root / "scripts/ml_test_score_gate.py").read_text(encoding="utf-8")
    no_def_test_grep = '"def test_"' not in gate_src
    raised_floor = ("min_score: float = 3.5" in gate_src) or ("default=3.5" in gate_src)
    return (has_esma and no_def_test_grep and raised_floor), f"esma={has_esma}, no_def_test={no_def_test_grep}, floor_3_5={raised_floor}"

# ---------------- QI-W2 Probes (11) ----------------
def p_w2_01():
    p = root / "quantflow/common/portfolio_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/portfolio_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(sym in txt for sym in ("PendingReservationLedger", "SleeveRegistry", "CVaRConstraintRepairer"))
    return ok, f"portfolio_governance_symbols={ok}"

def p_w2_02():
    src = (root / "quantflow/signal/risk_engine.py").read_text(encoding="utf-8")
    ok = ("SleeveRegistry" in src) and ("def _infer_sleeve(" not in src)
    return ok, f"typed_sleeve_registry_wired={ok}"

def p_w2_03():
    src = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    ok = ("if self._risk_pauses.is_paused:" not in src) and ("is_paused_for" in src or "sleeve" in src.lower())
    return ok, f"per_sleeve_pause_isolation={ok}"

def p_w2_04():
    from quantflow.strategy.model_registry import ModelRegistry
    req_h = inspect.signature(ModelRegistry.__init__).parameters["require_human_approval"].default is True
    src = (root / "quantflow/strategy/model_registry.py").read_text(encoding="utf-8")
    no_skip_s1 = '"promotion_stage": PromotionStage.STAGE_1_CONFORMANCE.value' in src
    return (req_h and no_skip_s1), f"require_human_approval={req_h}, enforces_stage_1={no_skip_s1}"

def p_w2_05():
    from quantflow.strategy.validation.promotion_fsm import HumanLiveApproval
    pg = root / "quantflow/common/promotion_governance.py"
    required_syms = ("DualHumanApproval", "BlueGreenHandoverPlan", "HysteresisRollbackPolicy")
    found_syms = set()
    if pg.is_file():
        pg_tree = parse_file("quantflow/common/promotion_governance.py")
        found_syms = {
            n.name for n in ast.walk(pg_tree)
            if isinstance(n, (ast.ClassDef, ast.FunctionDef))
        }
    missing_syms = [s for s in required_syms if s not in found_syms]
    has_gov_symbols = pg.is_file() and not missing_syms
    weak = HumanLiveApproval(approved_by="alice", approval_signature="ok", notional_cap_usd=1000.0)
    rejects_weak = len(weak.validate()) > 0
    return (has_gov_symbols and rejects_weak), (
        f"promotion_governance={pg.is_file()}, missing_syms={missing_syms}, rejects_weak_sig={rejects_weak}"
    )

def p_w2_06():
    from quantflow.common.config import PaperReadinessConfig
    from quantflow.strategy.validation.promotion_fsm import PromotionGateFSM
    days_ok = PaperReadinessConfig().min_paper_days >= 28.0
    floor = inspect.signature(PromotionGateFSM.evaluate_stage_1_to_2).parameters["min_score_floor"].default
    floor_ok = float(floor) >= 3.5
    return (days_ok and floor_ok), f"min_paper_days={PaperReadinessConfig().min_paper_days}, min_score_floor={floor}"

def p_w2_07():
    c_wal = calls_outside_def("quantflow/trading/session.py", "SqliteOrderWal")
    c_aud = calls_outside_def("quantflow/trading/session.py", "HashChainedAuditSink")
    return (c_wal >= 1 and c_aud >= 1), f"session_calls SqliteOrderWal={c_wal}, HashChainedAuditSink={c_aud}"

def p_w2_08():
    c_clk = calls_outside_def("quantflow/trading/session.py", "check_clock_drift")
    c_prb = calls_outside_def("quantflow/trading/session.py", "probe_half_open") + calls_outside_def("quantflow/execution/engine.py", "probe_half_open")
    c_rec = calls_outside_def("quantflow/trading/session.py", "reconcile_wal_inflight")
    return (c_clk >= 1 and c_prb >= 1 and c_rec >= 1), f"clock={c_clk}, probe={c_prb}, wal_recon={c_rec}"

def p_w2_09():
    total = sum(
        calls_outside_def(p.relative_to(root).as_posix(), "retire_on_rollback")
        for p in sorted((root / "quantflow").rglob("*.py"))
    )
    return total >= 1, f"prod_calls_retire_on_rollback={total}"

def p_w2_10():
    src = (root / "quantflow/trading/replay.py").read_text(encoding="utf-8")
    ok = ("ReplayClock" in src) and ("DeterministicIdProvider" in src) and ("deterministic_replay=True" in src)
    return ok, f"replay_deterministic_wiring={ok}"

def p_w2_11():
    p = root / "quantflow/config/algo_inventory.yaml"
    if not p.is_file():
        return False, "missing quantflow/config/algo_inventory.yaml"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("owner", "operator", "venue", "strategy_version", "risk_limits", "status"))
    return ok, f"algo_inventory_valid={ok}"

# ---------------- QI-W3 Probes (11) ----------------
def p_w3_01():
    has_bridge = (root / "quantflow/common/signal_trust_bridge.py").is_file()
    sm_src = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    wired = ("confidence_lower" in sm_src) and ("factor_attributions" in sm_src)
    return (has_bridge and wired), f"bridge_file={has_bridge}, session_manager_wired={wired}"

def p_w3_02():
    src = (root / "frontend/src/hooks/use-session-stream.ts").read_text(encoding="utf-8")
    ok = ("setTimeout" in src) and ("backoff" in src.lower() or "retry" in src.lower() or "reconnect" in src.lower())
    return ok, f"sse_reconnect_loop={ok}"

def p_w3_03():
    src = (root / "quantflow/web/history.py").read_text(encoding="utf-8")
    has_30d = ("timedelta(days=30)" in src) or ("window_days" in src)
    has_fsync = "os.fsync" in src
    fail_closed_chain = ("if not chain_valid:" in src)
    return (has_30d and has_fsync and fail_closed_chain), f"30d={has_30d}, fsync={has_fsync}, fail_closed={fail_closed_chain}"

def p_w3_04():
    s1 = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    s2 = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    ok = ("override_rate_provider=" in s1) or ("override_rate_provider=" in s2)
    return ok, f"live_override_rate_provider_wired={ok}"

def p_w3_05():
    src = (root / "quantflow/web/app.py").read_text(encoding="utf-8")
    c_wi = calls_outside_def("quantflow/web/app.py", "what_if_session", within_func="_session_start")
    has_op = "operator_id" in src
    return (c_wi >= 1 and has_op), f"start_what_if_calls={c_wi}, operator_id_bound={has_op}"

def p_w3_06():
    p = root / "quantflow/common/sre_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/sre_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("ErrorBudgetPolicy", "ErrorBudgetTier", "FREEZE", "DUAL_REVIEW"))
    return ok, f"error_budget_policy_present={ok}"

def p_w3_07():
    txt = (root / "docker/alert_rules.yml").read_text(encoding="utf-8")
    ok = "SessionAvailabilitySlowBurn" in txt
    return ok, f"has_SessionAvailabilitySlowBurn={ok}"

def p_w3_08():
    txt = (root / "docker/alertmanager.yml").read_text(encoding="utf-8")
    ok = "webhook_configs:" in txt or "email_configs:" in txt or "slack_configs:" in txt
    return ok, f"alertmanager_real_receivers={ok}"

def p_w3_09():
    txt = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    no_obsolete = "RECONCILIATION_SECRET_KEY" not in txt
    no_redis_prereq = "Redis 服务可用（DQ Monitor 需要）" not in txt
    return (no_obsolete and no_redis_prereq), f"no_obsolete_key={no_obsolete}, no_redis_prereq={no_redis_prereq}"

def p_w3_10():
    rules = [root / "docker/alert_rules.yml", root / "docker/alert_rules_ops.yml"]
    anchors = sorted(set(
        m.group(1)
        for rf in rules
        for m in re.finditer(r"docs/operations-guide\.md#([a-z0-9\-]+)", rf.read_text(encoding="utf-8"))
    ))
    ops = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    headings = set()
    for line in ops.splitlines():
        hm = re.match(r"^#+\s+(.+)$", line)
        if hm:
            slug = re.sub(r"[^\w\s-]", "", hm.group(1).lower()).strip()
            headings.add(re.sub(r"[\s]+", "-", slug))
        for am in re.finditer(r'id="([^"]+)"|name="([^"]+)"', line):
            headings.add(am.group(1) or am.group(2))
    missing = [a for a in anchors if a not in headings]
    return (len(anchors) >= 14 and len(missing) == 0), f"anchors={len(anchors)}, missing={len(missing)}"

def p_w3_11():
    p = root / "docs/architecture/ADR-0001-quasi-institutional-north-star.md"
    if not p.is_file():
        return False, "missing ADR-0001"
    txt = p.read_text(encoding="utf-8")
    ok = ("82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e" in txt) and ("DORA" in txt)
    return ok, f"adr_0001_valid={ok}"

ALL_PROBES = [
    ("W0-01", "QI-W0", "_StrictModel validate_assignment + live mutation block", p_w0_01),
    ("W0-02", "QI-W0", "_validate_live_safety requires risk.hard_limits.enabled", p_w0_02),
    ("W0-03", "QI-W0", "_validate_live_safety requires risk.exchange_health.enabled", p_w0_03),
    ("W0-04", "QI-W0", "_validate_live_safety requires non-empty state.audit_log_path", p_w0_04),
    ("W0-05", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in _OPERATIONAL_ENV_VARS (load_config safe)", p_w0_05),
    ("W0-06", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in SECRET_ENV_NAMES & no obsolete key", p_w0_06),
    ("W0-07", "QI-W0", "HashChainedAuditSink._resume_from_disk fail-closed verify_chain()", p_w0_07),
    ("W0-08", "QI-W0", "GatewayPreTradeGuard enforces price sanity/collar on reduce_only", p_w0_08),
    ("W0-09", "QI-W0", "AST dynamic-import gate allowlisting jsonable.py:85", p_w0_09),
    ("W0-10", "QI-W0", "Zero raw post-load execution.mode mutation in CLI/Web", p_w0_10),
    ("W1-01", "QI-W1", "compute_implementation_shortfall([]) -> INSUFFICIENT_SAMPLE + blocks_live", p_w1_01),
    ("W1-02", "QI-W1", "ISDiagnosticBand.INSUFFICIENT_SAMPLE declared in L0 tca_models", p_w1_02),
    ("W1-03", "QI-W1", "dsr.py:167 >= 0.95 aligned with promotion_fsm.py:135", p_w1_03),
    ("W1-04", "QI-W1", "validation_gate forwards non-Gaussian Lo DSR skew/kurtosis/returns", p_w1_04),
    ("W1-05", "QI-W1", "validation_gate Model-5 backtest includes slippage & funding/IS", p_w1_05),
    ("W1-06", "QI-W1", "require_implementation_shortfall wired in production caller", p_w1_06),
    ("W1-07", "QI-W1", "require_min_trl=True default + CSCV-PBO <= 0.25 gate", p_w1_07),
    ("W1-08", "QI-W1", "clean_ohlcv rejects non-causal fill_method='interpolate'", p_w1_08),
    ("W1-09", "QI-W1", "OpenInterestFeatures uses unit-pure OI (no mixed-unit spikes)", p_w1_09),
    ("W1-10", "QI-W1", "ml_ensemble._time_series_splits default purge_bars > 0", p_w1_10),
    ("W1-11", "QI-W1", "AIFactorStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_11),
    ("W1-12", "QI-W1", "MLEnsembleStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_12),
    ("W1-13", "QI-W1", "AITrainingPipeline drops tail NaN labels & requires real dag_hash", p_w1_13),
    ("W1-14", "QI-W1", "CLI ai train/register uses CanonicalPipeline + saves signed manifest", p_w1_14),
    ("W1-15", "QI-W1", "ModelArtifactLoader require_hmac=True + unwraps Pipeline/CalibratedClassifierCV", p_w1_15),
    ("W1-16", "QI-W1", "EsmaRecalibrationGuard + behavioral ml_test_score_gate > 3.5", p_w1_16),
    ("W2-01", "QI-W2", "PendingReservationLedger + SleeveRegistry + CVaRConstraintRepairer", p_w2_01),
    ("W2-02", "QI-W2", "RiskEngine uses typed SleeveRegistry (no substring _infer_sleeve)", p_w2_02),
    ("W2-03", "QI-W2", "TradingSession per-sleeve/symbol soft risk pause isolation", p_w2_03),
    ("W2-04", "QI-W2", "ModelRegistry require_human_approval=True & enforces STAGE_1_CONFORMANCE", p_w2_04),
    ("W2-05", "QI-W2", "DualHumanApproval + BlueGreenHandoverPlan + HysteresisRollbackPolicy in promotion_governance.py & weak sig rejected", p_w2_05),
    ("W2-06", "QI-W2", "Quasi-Inst 28d shadow soak + ML Test Score floor >= 3.5", p_w2_06),
    ("W2-07", "QI-W2", "SqliteOrderWal & HashChainedAuditSink auto-wired in TradingSession", p_w2_07),
    ("W2-08", "QI-W2", "check_clock_drift + probe_half_open + reconcile_wal_inflight prod callers", p_w2_08),
    ("W2-09", "QI-W2", "retire_on_rollback wired in production caller", p_w2_09),
    ("W2-10", "QI-W2", "replay.py wires ReplayClock + DeterministicIdProvider + deterministic_replay", p_w2_10),
    ("W2-11", "QI-W2", "RTS 6 machine-readable quantflow/config/algo_inventory.yaml", p_w2_11),
    ("W3-01", "QI-W3", "Signal-Trust bridge translating confidence_interval/top_attributions", p_w3_01),
    ("W3-02", "QI-W3", "use-session-stream.ts exponential-backoff SSE reconnect loop", p_w3_02),
    ("W3-03", "QI-W3", "StationHistoryStore rolling 30d override window + fsync + fail-closed chain", p_w3_03),
    ("W3-04", "QI-W3", "override_rate_provider wired into live TradingSession/SessionManager", p_w3_04),
    ("W3-05", "QI-W3", "web/app.py pre-start what_if_session + authenticated operator_id", p_w3_05),
    ("W3-06", "QI-W3", "ErrorBudgetPolicy 3-tier rolling 28/30d release freeze", p_w3_06),
    ("W3-07", "QI-W3", "docker/alert_rules.yml defines SessionAvailabilitySlowBurn", p_w3_07),
    ("W3-08", "QI-W3", "docker/alertmanager.yml configures real webhook/alert receivers", p_w3_08),
    ("W3-09", "QI-W3", "docs/operations-guide.md scrubs RECONCILIATION_SECRET_KEY & Redis prereq", p_w3_09),
    ("W3-10", "QI-W3", "14/14 alert runbook_url #anchors resolve in docs/operations-guide.md", p_w3_10),
    ("W3-11", "QI-W3", "docs/architecture/ADR-0001-quasi-institutional-north-star.md present", p_w3_11),
]

selected = [p for p in ALL_PROBES if wave_filter == "ALL" or p[1] == wave_filter]
results = [run_probe(pid, w, d, fn) for pid, w, d, fn in selected]
passed_n = sum(1 for r in results if r["passed"])
failed_n = len(results) - passed_n

if mode == "baseline":
    # In baseline mode on clean HEAD bf6df47, EVERY selected probe MUST fail (0 false-passes)
    false_passes = [r["id"] for r in results if r["passed"]]
    ok = len(false_passes) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "confirmed_red_on_head": failed_n,
        "false_passes": false_passes,
        "status": "PASS_BASELINE" if ok else "FAIL_BASELINE_FALSE_PASS",
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
else:
    failing = [{"id": r["id"], "detail": r["detail"]} for r in results if not r["passed"]]
    ok = len(failing) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "passed": passed_n,
        "failed": failed_n,
        "status": "PASS_ENFORCE" if ok else "FAIL_ENFORCE",
        "failing": failing,
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
'@
python -c $guardBPy $Mode $Wave
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```
4. Full quality & branch coverage gates exit `0`:
```powershell
$ErrorActionPreference = 'Stop'
python -m ruff format --check quantflow tests scripts
python -m ruff check quantflow tests scripts
python -m mypy quantflow tests
python -m pytest --no-cov tests/unit/test_qi_w1_quant_tca_ml.py tests/unit/test_w2_pr1_fidelity_and_is.py tests/unit/test_w2_pr3_stat_gates_golden.py tests/unit/test_w3_pr1_drift_artifacts_trust.py
python scripts/ml_test_score_gate.py
python -m pytest tests --cov=quantflow --cov-branch --cov-fail-under=100
```
5. Independent Cross-Provider Dual-Verdict (Codex Host: strictly `agy` + `claude`, ZERO self-review) returns PASS on both diffs:
```powershell
$ErrorActionPreference = 'Stop'
$CodePrompt = 'Read-only independent code-diff audit for QI-W1 (qi-w1-quant-tca-ml-governance): verify 6-layer DAG (L0..L8), zero bypasses of live safety/redaction/audit/TCA/ML contracts, zero modification of the 8 user non-touch paths or 5 ADR-0001 frozen research docs. Return PASS/FAIL with file:line evidence.'
$TestPrompt = 'Read-only independent test & anti-Goodhart audit for QI-W1 (qi-w1-quant-tca-ml-governance): verify zero empty-assertion or assert-True-only tests, zero pragma/type-ignore/noqa creep, real behavioral coverage of W1-01..W1-16 (16 probes), and 100% branch coverage integrity. Return PASS/FAIL with file:line evidence.'
evolve agent exec $CodePrompt --to agy --mode analysis --model gemini-helium-xhigh
evolve agent exec $TestPrompt --to claude --mode analysis
```
````

#### 波次 `QI-W2` 三宿主执行契约


##### `QI-W2` × Antigravity（`/ew-orchestrate --goal ... --auto`）

````markdown
/ew-orchestrate --goal "Wave QI-W2: Multi-Sleeve Capital, CVaR Repair, 4-Stage Canary Promotion FSM & Deterministic OMS/Replay Wiring (qi-w2-portfolio-canary-replay)" --auto

## Control-Plane Division & Hygiene
- **Evolve Runtime** = orchestration, Session/Run chain, Knowledge Gate (`evolve search --mode context`), and decision-gate SSOT.
- **Git** = code diff, clean-HEAD baseline, and worktree SSOT.
- **agy-fast** = parallel `read_file`, `batch_search`, `quick_outline`, `apply_edits`, and `run_checks` latency accelerator (explicit `cwd: "C:\Users\niko\Desktop\dev\Intelligent-Trading-System"`).
- **Hard Non-Touch**: NEVER touch the 8 uncommitted user paths (`AGENTS.md`, deleted `CLAUDE.md`, `scripts/kol_*.ps1`, `.codegraph/`, `wiki/`) or the 5 ADR-0001 frozen research docs (`README.md`, `Candidate-Baseline-(0, 3, 4, 5).md`).
- **Scope**: `quantflow/common/portfolio_governance.py, quantflow/common/promotion_governance.py, quantflow/signal/risk_engine.py, quantflow/signal/portfolio.py, quantflow/signal/book_risk_budget.py, quantflow/strategy/validation/promotion_fsm.py, quantflow/strategy/model_registry.py, quantflow/trading/session.py, quantflow/trading/replay.py, quantflow/config/default.yaml, quantflow/config/algo_inventory.yaml, tests/unit/test_qi_w2_portfolio_canary_replay.py`

## Wave Goals (QI-W2)
- **G1**: Implement PendingReservationLedger, typed SleeveRegistry, CVaRConstraintRepairer, and per-sleeve risk pause isolation | Done when: RiskEngine uses typed SleeveRegistry (removing substring _infer_sleeve), PendingReservationLedger tracks cross-symbol/cross-sleeve notional, CVaRConstraintRepairer repairs over-limit intents, and sibling sleeves are isolated from single-symbol funding pauses
- **G2**: Harden 4-stage PromotionGateFSM with STAGE_1_CONFORMANCE enforcement, 28-56d soak, cryptographic DualHumanApproval, and Blue/Green hysteresis rollback | Done when: ModelRegistry defaults require_human_approval=True, transitions register() into STAGE_1_CONFORMANCE, DualHumanApproval verifies two distinct HMAC signatures (rejecting .strip() stubs), min_paper_days>=28.0, min_score_floor>=3.5, and retire_on_rollback has live production caller
- **G3**: Auto-wire WAL, HashChainedAuditSink, clock drift, half-open exchange probe, WAL reconciliation, and deterministic Replay-as-Runtime-Mode | Done when: TradingSession auto-wires SqliteOrderWal, HashChainedAuditSink, check_clock_drift, probe_half_open, and reconcile_wal_inflight; replay.py wires ReplayClock, DeterministicIdProvider, and deterministic_replay=True with bit-for-bit reproducibility
- **G4**: Publish machine-readable RTS 6 Algorithm Inventory and close QI-W2 full-suite 100% branch coverage | Done when: quantflow/config/algo_inventory.yaml declares owner/operator/venue/strategy_version/risk_limits/status for all active strategies and full suite passes 100% branch coverage

## Step 1: Bootstrap Evolve Session (Machine-Valid Windows PowerShell)
```powershell
$ErrorActionPreference = 'Stop'
$SessionId = 'qi-w2-portfolio-canary-replay'
$Objective = 'Deliver Quasi-Institutional portfolio capital governance and non-bypassable canary lifecycle: typed PendingReservationLedger + SleeveRegistry + CVaRConstraintRepairer, per-sleeve/symbol risk pause isolation, strict 4-stage PromotionGateFSM (no STAGE_1_CONFORMANCE skip, 28-56d shadow soak, ML Test Score >=3.5, DualHumanApproval cryptographic sign-off, Blue/Green handover & hysteresis rollback), auto-wired WAL/Audit/clock-drift/probe_half_open/reconcile_wal_inflight/retire_on_rollback in production TradingSession, Replay-as-Runtime-Mode determinism in replay.py, and RTS 6 algo_inventory.yaml.'
$DoD = 'All QI-W2 goals G1-G4 verified: Guard A exits 0, Guard B -Mode enforce -Wave QI-W2 exits 0 (11/11 probes green), ruff + mypy quantflow tests + full pytest --cov=quantflow --cov-branch --cov-fail-under=100 pass, and cross-provider Dual-Verdict review passes.'
$BoundaryJson = @'
{"in_scope":["quantflow/common/portfolio_governance.py","quantflow/common/promotion_governance.py","quantflow/signal/risk_engine.py","quantflow/signal/portfolio.py","quantflow/signal/book_risk_budget.py","quantflow/strategy/validation/promotion_fsm.py","quantflow/strategy/model_registry.py","quantflow/trading/session.py","quantflow/trading/replay.py","quantflow/config/default.yaml","quantflow/config/algo_inventory.yaml","tests/unit/test_qi_w2_portfolio_canary_replay.py"],"out_of_scope":["AGENTS.md","CLAUDE.md","scripts/kol_export_loop.ps1","scripts/kol_near_realtime_tick.ps1","scripts/kol_notify_watch_folder.ps1","scripts/kol_on_notify_pull.ps1",".codegraph/","wiki/","docs/research/README.md","docs/research/Candidate-Baseline-0.md","docs/research/Candidate-Baseline-3.md","docs/research/Candidate-Baseline-4.md","docs/research/Candidate-Baseline-5.md","quantflow/strategy/research/","quantflow/strategy/templates/","quantflow/strategy/ai_training.py","quantflow/strategy/model_artifact.py","quantflow/strategy/drift_monitor.py","quantflow/cli/","quantflow/web/","frontend/","docker/"],"constraints":["Disjoint write ownership from parallel QI-W1 (zero shared edited files)","No live promotion without verified Stage-2 28-56d soak and cryptographic DualHumanApproval","Preserve L0..L8 dependency hierarchy, fail_under=100 + branch=true, pragma<=27, and 5/5 ADR-0001 frozen research docs","Use clock.monotonic_s() (never non-existent monotonic_ns) and wal.log_intent()/list_inflight()"],"definition_of_done":"All QI-W2 goals G1-G4 verified: Guard A exits 0, Guard B -Mode enforce -Wave QI-W2 exits 0 (11/11 probes green), ruff + mypy quantflow tests + full pytest --cov=quantflow --cov-branch --cov-fail-under=100 pass, and cross-provider Dual-Verdict review passes."}
'@
$GoalsJson = @'
[{"id":"G1","goal":"Implement PendingReservationLedger, typed SleeveRegistry, CVaRConstraintRepairer, and per-sleeve risk pause isolation","boundary":"quantflow/common/portfolio_governance.py, quantflow/signal/{risk_engine,portfolio,book_risk_budget}.py, quantflow/trading/session.py","done_when":"RiskEngine uses typed SleeveRegistry (removing substring _infer_sleeve), PendingReservationLedger tracks cross-symbol/cross-sleeve notional, CVaRConstraintRepairer repairs over-limit intents, and sibling sleeves are isolated from single-symbol funding pauses","evidence":"pytest --no-cov tests/unit/test_qi_w2_portfolio_canary_replay.py tests/unit/test_w0_pr3_risk_engine_hardening.py && Guard B -Mode enforce -Wave QI-W2 (W2-01..W2-03)","lifecycle":["ew-analyze","ew-plan","ew-execute","ew-verify","ew-review"],"status":"pending"},{"id":"G2","goal":"Harden 4-stage PromotionGateFSM with STAGE_1_CONFORMANCE enforcement, 28-56d soak, cryptographic DualHumanApproval, and Blue/Green hysteresis rollback","boundary":"quantflow/common/promotion_governance.py, quantflow/strategy/validation/promotion_fsm.py, quantflow/strategy/model_registry.py, quantflow/config/default.yaml","done_when":"ModelRegistry defaults require_human_approval=True, transitions register() into STAGE_1_CONFORMANCE, DualHumanApproval verifies two distinct HMAC signatures (rejecting .strip() stubs), min_paper_days>=28.0, min_score_floor>=3.5, and retire_on_rollback has live production caller","evidence":"pytest --no-cov tests/unit/test_qi_w2_portfolio_canary_replay.py tests/unit/test_w3_pr6_promotion_fsm_and_ml_score.py && Guard B -Mode enforce -Wave QI-W2 (W2-04..W2-06, W2-09)","lifecycle":["ew-plan","ew-execute","ew-verify","ew-review"],"status":"pending"},{"id":"G3","goal":"Auto-wire WAL, HashChainedAuditSink, clock drift, half-open exchange probe, WAL reconciliation, and deterministic Replay-as-Runtime-Mode","boundary":"quantflow/trading/session.py, quantflow/trading/replay.py","done_when":"TradingSession auto-wires SqliteOrderWal, HashChainedAuditSink, check_clock_drift, probe_half_open, and reconcile_wal_inflight; replay.py wires ReplayClock, DeterministicIdProvider, and deterministic_replay=True with bit-for-bit reproducibility","evidence":"pytest --no-cov tests/unit/test_qi_w2_portfolio_canary_replay.py tests/unit/test_paper_replay.py tests/unit/test_w1_pr1_deterministic_kernel.py && Guard B -Mode enforce -Wave QI-W2 (W2-07, W2-08, W2-10)","lifecycle":["ew-plan","ew-execute","ew-verify","ew-review"],"status":"pending"},{"id":"G4","goal":"Publish machine-readable RTS 6 Algorithm Inventory and close QI-W2 full-suite 100% branch coverage","boundary":"quantflow/config/algo_inventory.yaml, tests/unit/test_qi_w2_portfolio_canary_replay.py","done_when":"quantflow/config/algo_inventory.yaml declares owner/operator/venue/strategy_version/risk_limits/status for all active strategies and full suite passes 100% branch coverage","evidence":"python -m mypy quantflow tests && pytest tests --cov=quantflow --cov-branch --cov-fail-under=100 && Guard A + Guard B QI-W2 (W2-11)","lifecycle":["ew-execute","ew-verify","ew-review"],"status":"pending"}]
'@
evolve search 'QuantFlow quasi-institutional governance constraints' --mode context
evolve session create $Objective --id $SessionId --definition-of-done $DoD --boundary-contract $BoundaryJson --goals $GoalsJson --auto --goal-mode
evolve session step add --session $SessionId --step-id 'step-1-analyze' --command 'ew-analyze' --arg 'Audit QI-W2 portfolio/canary/replay wiring holes across risk_engine.py:55, session.py:124,592,985,1693, model_registry.py:72,163,284, promotion_fsm.py:66,75,168,200, config.py:139, replay.py:146,177-178,198,230-231, exchange_health.py:170, and reconciliation/engine.py:591' --stage 'analyze' --goal-ref 'G1' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-2-plan' --command 'ew-plan' --stage 'plan' --goal-ref 'G1' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-3-execute-core' --command 'ew-execute' --stage 'execute' --goal-ref 'G2' --decision-ref 'post-execute' --retry-max 3
evolve session step add --session $SessionId --step-id 'reground-1' --decision-only --decision-ref 'post-reground-1'
evolve session step add --session $SessionId --step-id 'step-4-execute-hardening' --command 'ew-execute' --stage 'execute' --goal-ref 'G3' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-5-verify' --command 'ew-verify' --stage 'verify' --goal-ref 'G4' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-6-review' --command 'ew-review' --arg 'current-execution' --stage 'review' --goal-ref 'G4' --decision-ref 'post-review' --retry-max 3
evolve session step add --session $SessionId --step-id 'reground-2' --decision-only --decision-ref 'post-reground-2'
evolve session step add --session $SessionId --step-id 'step-7-auto-test' --command 'ew-auto-test' --stage 'auto-test' --goal-ref 'G4' --retry-max 3
evolve session step add --session $SessionId --step-id 'goal-audit' --decision-only --decision-ref 'post-goal-audit'
evolve session step add --session $SessionId --step-id 'session-complete' --decision-only --decision-ref 'post-execution'
```

## Step 2: Run Self-Contained Guard A (Hygiene, Frozen Docs, 8/8 User Paths & Anti-Goodhart)
```powershell
$ErrorActionPreference = 'Stop'
$guardAPy = @'
import ast, hashlib, json, subprocess, sys
from pathlib import Path

root = Path.cwd()
errors = []

# 1. Code hygiene ratchets (exact HEAD bf6df47 ceilings: pragma<=27, type:ignore<=3, noqa<=4)
pragma_count = 0
type_ignore_count = 0
noqa_count = 0
bad_dyn_imports = []
ALLOWED_DYN = {("quantflow/common/jsonable.py", 85)}

for py_file in sorted((root / "quantflow").rglob("*.py")):
    rel = py_file.relative_to(root).as_posix()
    txt = py_file.read_text(encoding="utf-8")
    for line in txt.splitlines():
        if "# pragma:" in line:
            pragma_count += 1
        if "# type: ignore" in line:
            type_ignore_count += 1
        if "# noqa" in line:
            noqa_count += 1
    tree = ast.parse(txt, filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fn = node.func
            is_dyn = (
                (isinstance(fn, ast.Attribute) and fn.attr == "import_module")
                or (isinstance(fn, ast.Name) and fn.id == "__import__")
            )
            if is_dyn and (rel, node.lineno) not in ALLOWED_DYN:
                bad_dyn_imports.append(f"{rel}:{node.lineno}")

if pragma_count > 27:
    errors.append(f"pragma ratchet exceeded: {pragma_count} > 27")
if type_ignore_count > 3:
    errors.append(f"type:ignore ratchet exceeded: {type_ignore_count} > 3")
if noqa_count > 4:
    errors.append(f"noqa ratchet exceeded: {noqa_count} > 4")
if bad_dyn_imports:
    errors.append(f"unallowlisted dynamic imports in quantflow/: {bad_dyn_imports}")

# 2. Frontend real-stack & stale-path guard (JSON key check — zero 'echarts' substring collision on recharts)
pkg = json.loads((root / "frontend/package.json").read_text(encoding="utf-8"))
all_deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
if "echarts" in all_deps:
    errors.append("forbidden echarts dependency detected in frontend/package.json")
for required_dep in ("recharts", "lightweight-charts", "@radix-ui/react-dialog"):
    if required_dep not in all_deps:
        errors.append(f"missing verified real frontend dep: {required_dep}")
if (root / "frontend/src/lib/station-types.ts").exists():
    errors.append("stale frontend/src/lib/station-types.ts must not exist; use generated/api-types.ts")
for gen_path in (
    "frontend/src/lib/generated/api-types.ts",
    "frontend/src/lib/generated/station-openapi.json",
):
    if not (root / gen_path).is_file():
        errors.append(f"missing generated OpenAPI/TS artifact: {gen_path}")

# 3. ADR-0001 5/5 frozen research baseline docs (full 64-hex SHA-256 locks)
frozen_docs = {
    "docs/research/README.md": "82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e",
    "docs/research/Candidate-Baseline-0.md": "f61b6aacea4eff2c3a3c89ca34ab3ebd6edde5140d823cf8dff80dc73da27c7f",
    "docs/research/Candidate-Baseline-3.md": "c0321e6df0ca5c97e2b9d0fd29ef7ec5ff219ec46cd490338f1e7fa67d24db2f",
    "docs/research/Candidate-Baseline-4.md": "89eb029e20ade478b14d697235764fb794b31b75bc8fa7885a46c0c027a81e8b",
    "docs/research/Candidate-Baseline-5.md": "bb9168b207c73ba2376df83334388b5ee326481a8b348d494266d1443ea7c265",
}
for rel, expected_sha in frozen_docs.items():
    p = root / rel
    if not p.is_file():
        errors.append(f"frozen doc missing: {rel}")
    else:
        actual_sha = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual_sha != expected_sha:
            errors.append(f"frozen doc mutated: {rel} actual={actual_sha} expected={expected_sha}")

# 4. 8/8 uncommitted user non-touch paths (tracked diff SHA-256 + staged check + untracked listing SHA-256)
tracked6 = [
    "AGENTS.md",
    "CLAUDE.md",
    "scripts/kol_export_loop.ps1",
    "scripts/kol_near_realtime_tick.ps1",
    "scripts/kol_notify_watch_folder.ps1",
    "scripts/kol_on_notify_pull.ps1",
]
nontouch_prefixes = tuple(tracked6) + (".codegraph/", "wiki/")
diff_bytes = subprocess.check_output(["git", "diff", "HEAD", "--", *tracked6])
diff_sha = hashlib.sha256(diff_bytes).hexdigest()
if diff_sha != "4b932b6b194ae97c116a79392792f8ddbace47d33beed596c090a98d834de2d9":
    errors.append(f"tracked user non-touch paths modified: sha256={diff_sha}")

staged = subprocess.check_output(["git", "diff", "--cached", "--name-only"], text=True).splitlines()
staged_hits = [s for s in staged if s in tracked6 or s.startswith((".codegraph/", "wiki/"))]
if staged_hits:
    errors.append(f"user non-touch paths staged in git index: {staged_hits}")

for dir_name, expected_list_sha in (
    (".codegraph", "0accd700b90b4d2265574f8164f9f0af4f5726ce3e981e535de6c547b08d0553"),
    ("wiki", "a33f9f9ae8e2672d7cc7024ab6d8bc70454efb263dd4dd00c6103b48c3f5382b"),
):
    dp = root / dir_name
    entries = []
    if dp.exists():
        for child in sorted(dp.rglob("*")):
            if child.is_file():
                entries.append(f"{child.relative_to(root).as_posix()}|{child.stat().st_size}")
    actual_list_sha = hashlib.sha256("\n".join(entries).encode("utf-8")).hexdigest()
    if actual_list_sha != expected_list_sha:
        errors.append(f"untracked user dir mutated: {dir_name} sha256={actual_list_sha}")

# 5. Dual empty-assertion & assert-True-only anti-Goodhart test armor
porcelain_lines = subprocess.check_output(["git", "status", "--porcelain"], text=True).splitlines()
touched_test_files = set()
for pl in porcelain_lines:
    if len(pl) > 3:
        candidate = pl[3:].strip().split(" -> ")[-1].replace("\\", "/")
        if candidate.startswith("tests/") and candidate.endswith(".py"):
            touched_test_files.add(candidate)

global_no_assert = 0
assert_true_only = []
strict_violations = []

for test_file in sorted((root / "tests").rglob("*.py")):
    rel = test_file.relative_to(root).as_posix()
    is_strict_file = rel in touched_test_files or test_file.name.startswith("test_qi_")
    tree = ast.parse(test_file.read_text(encoding="utf-8"), filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            asserts = [n for n in ast.walk(node) if isinstance(n, ast.Assert)]
            check_calls = [
                n for n in ast.walk(node)
                if isinstance(n, ast.Call) and (
                    (isinstance(n.func, ast.Attribute) and ("assert" in n.func.attr.lower() or n.func.attr in ("raises", "warns", "fail", "skip", "xfail")))
                    or (isinstance(n.func, ast.Name) and ("assert" in n.func.id.lower() or n.func.id in ("raises", "warns", "fail", "skip", "xfail")))
                )
            ]
            if asserts and not check_calls and all(
                isinstance(a.test, ast.Constant) and a.test.value is True for a in asserts
            ):
                assert_true_only.append(f"{rel}:{node.lineno}:{node.name}")
            if not asserts and not check_calls:
                global_no_assert += 1
                if is_strict_file:
                    strict_violations.append(f"{rel}:{node.lineno}:{node.name}")

if assert_true_only:
    errors.append(f"assert-True-only tests forbidden: {assert_true_only}")
if strict_violations:
    errors.append(f"zero-assertion tests in touched/test_qi_* files: {strict_violations}")
if global_no_assert > 84:
    errors.append(f"global no_assert test ratchet exceeded: {global_no_assert} > 84 (HEAD bf6df47 baseline)")

summary = {
    "guard": "GUARD_A",
    "status": "PASS" if not errors else "FAIL",
    "pragma": pragma_count,
    "type_ignore": type_ignore_count,
    "noqa": noqa_count,
    "global_no_assert": global_no_assert,
    "assert_true_only": len(assert_true_only),
    "frozen_docs_verified": len(frozen_docs),
    "nontouch_paths_verified": 8,
    "errors": errors,
}
print(json.dumps(summary, ensure_ascii=False))
sys.exit(0 if not errors else 1)
'@
python -c $guardAPy
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

## Step 3: Run Self-Contained Guard B (QI-W2 Behavioral + AST Probes: W2-01..W2-11 (11 probes))
```powershell
$ErrorActionPreference = 'Stop'
$Wave = 'QI-W2'
$Mode = 'enforce'
$guardBPy = @'
import ast, inspect, json, math, os, re, sys, tempfile
from pathlib import Path

mode = sys.argv[1] if len(sys.argv) > 1 else "enforce"
wave_filter = sys.argv[2] if len(sys.argv) > 2 else "ALL"
root = Path.cwd()

def parse_file(rel: str) -> ast.Module:
    p = root / rel
    return ast.parse(p.read_text(encoding="utf-8"), filename=rel)

def calls_outside_def(rel: str, target_name: str, *, within_func: str | None = None) -> int:
    p = root / rel
    if not p.is_file():
        return 0
    tree = parse_file(rel)
    scope_nodes = [tree]
    if within_func is not None:
        scope_nodes = [
            n for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == within_func
        ]
    count = 0
    for scope in scope_nodes:
        for node in ast.walk(scope):
            if isinstance(node, ast.Call):
                fn = node.func
                if isinstance(fn, ast.Name) and fn.id == target_name:
                    count += 1
                elif isinstance(fn, ast.Attribute) and fn.attr == target_name:
                    count += 1
    return count

def run_probe(pid: str, wave: str, desc: str, fn):
    try:
        ok, detail = fn()
    except Exception as exc:
        ok, detail = False, f"{type(exc).__name__}: {exc}"
    return {"id": pid, "wave": wave, "desc": desc, "passed": bool(ok), "detail": str(detail)}

# ---------------- QI-W0 Probes (10) ----------------
def p_w0_01():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig, _StrictModel
    va = bool(_StrictModel.model_config.get("validate_assignment", False))
    cfg = AppConfig()
    blocked = False
    try:
        cfg.execution.mode = "live"
    except (ValidationError, ValueError):
        blocked = True
    return (va and blocked), f"validate_assignment={va}, live_mutation_blocked={blocked}"

def p_w0_02():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": False}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.hard_limits.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_03():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": False}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.exchange_health.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_04():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": ""},
        )
        return False, "accepted live mode with empty state.audit_log_path"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_05():
    from quantflow.common.config import _OPERATIONAL_ENV_VARS, load_config
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        cfg = load_config()
        in_ops = "QUANTFLOW_ARTIFACT_HMAC_KEY" in _OPERATIONAL_ENV_VARS
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in _OPERATIONAL_ENV_VARS
        return (cfg is not None and in_ops and no_obsolete), f"in_ops={in_ops}, no_obsolete={no_obsolete}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_06():
    from quantflow.common.redaction import SECRET_ENV_NAMES, redact_secrets
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        in_names = "QUANTFLOW_ARTIFACT_HMAC_KEY" in SECRET_ENV_NAMES
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in SECRET_ENV_NAMES
        scrubbed = "qf-probe-hmac-secret-999" not in redact_secrets("err: qf-probe-hmac-secret-999")
        return (in_names and no_obsolete and scrubbed), f"in_names={in_names}, no_obsolete={no_obsolete}, scrubbed={scrubbed}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_07():
    from quantflow.common.audit import HashChainedAuditSink
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "audit.jsonl"
        sink = HashChainedAuditSink(p, hmac_secret="")
        sink.record(decision="ALLOW", reason="ok", symbol="BTC/USDT")
        raw = p.read_text(encoding="utf-8").replace("ALLOW", "TAMPERED")
        p.write_text(raw, encoding="utf-8")
        try:
            HashChainedAuditSink(p, hmac_secret="")
            return False, "_resume_from_disk accepted tampered audit chain without verify_chain()"
        except (ValueError, RuntimeError) as exc:
            return True, f"fail-closed on tampered chain: {exc}"

def p_w0_08():
    from quantflow.common.pretrade import HardRiskLimits, PreTradeCheckRequest
    from quantflow.execution.pretrade_guard import GatewayPreTradeGuard
    guard = GatewayPreTradeGuard(HardRiskLimits(enabled=True, price_collar_pct=0.05))
    dec = guard.check(PreTradeCheckRequest(
        symbol="BTC/USDT", side="sell", quantity=1.0, price=1.0, reference_price=100000.0, reduce_only=True
    ))
    return (not dec.allowed), f"reduce_only extreme collar allowed={dec.allowed}, code={dec.code}"

def p_w0_09():
    txt = (root / "tests/unit/test_architecture_layers.py").read_text(encoding="utf-8")
    ok = ("import_module" in txt) and ("__import__" in txt) and ("jsonable.py" in txt)
    return ok, f"dynamic_import_ast_gate_with_jsonable_allowlist={ok}"

def p_w0_10():
    def has_raw_mode_assign(rel: str) -> bool:
        tree = parse_file(rel)
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Attribute) and t.attr == "mode" and isinstance(t.value, ast.Attribute) and t.value.attr == "execution":
                        return True
        return False
    cli_bad = has_raw_mode_assign("quantflow/cli/main.py")
    web_bad = has_raw_mode_assign("quantflow/web/session_manager.py")
    return (not cli_bad and not web_bad), f"cli_raw_mode_assign={cli_bad}, web_raw_mode_assign={web_bad}"

# ---------------- QI-W1 Probes (16) ----------------
def p_w1_01():
    from quantflow.strategy.research.tca_is import compute_implementation_shortfall
    rep = compute_implementation_shortfall([])
    ok = (rep.diagnostic_band.value == "insufficient_sample") and (rep.blocks_live_promotion is True)
    return ok, f"band={rep.diagnostic_band.value}, blocks={rep.blocks_live_promotion}"

def p_w1_02():
    from quantflow.common.tca_models import ISDiagnosticBand
    ok = hasattr(ISDiagnosticBand, "INSUFFICIENT_SAMPLE")
    return ok, f"has_INSUFFICIENT_SAMPLE={ok}"

def p_w1_03():
    src = (root / "quantflow/strategy/validation/dsr.py").read_text(encoding="utf-8")
    ok = ('"passed": dsr >= 0.95' in src) or ("dsr >= 0.95" in src)
    return ok, f"dsr_ge_095_aligned={ok}"

def p_w1_04():
    tree = parse_file("quantflow/strategy/validation/gate.py")
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    forwards = any(k in src for k in ('"skew"', '"excess_kurtosis"', '"kurtosis"', '"returns"'))
    return forwards, f"gate_forwards_non_gaussian_dsr_moments={forwards}"

def p_w1_05():
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    m = re.search(r"BacktestEngine\(\)\.run_backtest\((.*?)\)", src, re.S)
    call_txt = m.group(1) if m else ""
    ok = ("slippage=" in call_txt) and ("funding" in call_txt or "funding_rate" in src)
    return ok, f"model5_backtest_args={call_txt.strip()[:80]}"

def p_w1_06():
    c1 = calls_outside_def("quantflow/strategy/validation/cost_fidelity.py", "require_implementation_shortfall")
    c2 = calls_outside_def("quantflow/strategy/model_registry.py", "require_implementation_shortfall")
    ok = (c1 + c2) >= 1
    return ok, f"prod_calls_cost_fidelity={c1}, model_registry={c2}"

def p_w1_07():
    from quantflow.strategy.validation.gate import validation_gate
    sig = inspect.signature(validation_gate)
    req_min = sig.parameters["require_min_trl"].default is True
    pbo_src = (root / "quantflow/strategy/validation/pbo.py").read_text(encoding="utf-8")
    pbo_param = ("pbo_ceiling" in pbo_src) or ("pbo < 0.25" in pbo_src) or ("pbo <= 0.25" in pbo_src)
    return (req_min and pbo_param), f"require_min_trl_default={req_min}, pbo_25_gate={pbo_param}"

def p_w1_08():
    import pandas as pd
    from quantflow.data.cleaner import clean_ohlcv
    df = pd.DataFrame({
        "timestamp": [1700000000000, 1700003600000, 1700007200000],
        "open": [100.0, float("nan"), 102.0],
        "high": [101.0, float("nan"), 103.0],
        "low": [99.0, float("nan"), 101.0],
        "close": [100.0, float("nan"), 102.0],
        "volume": [10.0, 10.0, 10.0],
    })
    try:
        clean_ohlcv(df, fill_method="interpolate", validate_no_future_leak=False)
        return False, "clean_ohlcv permitted non-causal fill_method='interpolate'"
    except Exception as exc:
        return True, f"rejected interpolate: {type(exc).__name__}"

def p_w1_09():
    import pandas as pd
    from quantflow.indicators.meta_features import OpenInterestFeatures
    oi = pd.DataFrame({
        "timestamp": [1000, 2000, 3000],
        "open_interest": [100.0, 1000000.0, 100.0],
        "open_interest_usd": [1000000.0, 1000000.0, 1000000.0],
        "oi_usd": [1000000.0, 1000000.0, 1000000.0],
    })
    out = OpenInterestFeatures().compute(oi)
    chg = float(out["oi_change_1"].iloc[1])
    ok = math.isfinite(chg) and abs(chg) < 1e-9
    return ok, f"unit_pure_oi_change_1={chg}"

def p_w1_10():
    from quantflow.strategy.templates.ml_ensemble import _time_series_splits
    default_purge = inspect.signature(_time_series_splits).parameters["purge_bars"].default
    ok = isinstance(default_purge, int) and default_purge > 0
    return ok, f"_time_series_splits default purge_bars={default_purge}"

def p_w1_11():
    c = calls_outside_def("quantflow/strategy/templates/ai_factor_strategy.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ai_factor.on_bar evaluate_drift ast.Call count={c}"

def p_w1_12():
    c = calls_outside_def("quantflow/strategy/templates/ml_ensemble.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ml_ensemble.on_bar evaluate_drift ast.Call count={c}"

def p_w1_13():
    src = (root / "quantflow/strategy/ai_training.py").read_text(encoding="utf-8")
    no_nan_zero = "np.where(np.isnan(y), 0, y)" not in src
    no_shape_fallback = "dag_hash = pipeline_dag_hash or f_hash" not in src
    return (no_nan_zero and no_shape_fallback), f"no_nan_zero={no_nan_zero}, no_shape_fallback={no_shape_fallback}"

def p_w1_14():
    src = (root / "quantflow/cli/main.py").read_text(encoding="utf-8")
    uses_canon = "DefaultCanonicalFeaturePipeline" in src
    passes_art = "artifact_dir=" in src
    passes_manifest = "artifact_manifest=" in src
    return (uses_canon and passes_art and passes_manifest), f"canon={uses_canon}, artifact_dir={passes_art}, manifest={passes_manifest}"

def p_w1_15():
    import numpy as np
    import pandas as pd
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
    from quantflow.strategy.model_artifact import ModelArtifactLoader, compute_local_attributions
    req_default = inspect.signature(ModelArtifactLoader.__init__).parameters["require_hmac"].default is True
    X = pd.DataFrame({"f1": np.linspace(-2, 2, 40), "f2": np.sin(np.linspace(0, 6, 40))})
    y = (X["f1"] > 0).astype(int)
    pipe = Pipeline([("s", StandardScaler()), ("clf", LogisticRegression())]).fit(X, y)
    cal = CalibratedClassifierCV(LogisticRegression(), cv=3).fit(X, y)
    row = pd.Series({"f1": 1.5, "f2": 0.5})
    a_pipe = compute_local_attributions(pipe, row, ["f1", "f2"], top_k=2)
    a_cal = compute_local_attributions(cal, row, ["f1", "f2"], top_k=2)
    unwrapped_pipe = any(abs(a.contribution - a.value) > 1e-6 for a in a_pipe)
    unwrapped_cal = any(abs(a.contribution - a.value) > 1e-6 for a in a_cal)
    return (req_default and unwrapped_pipe and unwrapped_cal), f"require_hmac={req_default}, pipe={unwrapped_pipe}, cal={unwrapped_cal}"

def p_w1_16():
    has_esma = (root / "quantflow/common/ml_governance.py").is_file() or (
        "EsmaRecalibrationGuard" in (root / "quantflow/strategy/drift_monitor.py").read_text(encoding="utf-8")
    )
    gate_src = (root / "scripts/ml_test_score_gate.py").read_text(encoding="utf-8")
    no_def_test_grep = '"def test_"' not in gate_src
    raised_floor = ("min_score: float = 3.5" in gate_src) or ("default=3.5" in gate_src)
    return (has_esma and no_def_test_grep and raised_floor), f"esma={has_esma}, no_def_test={no_def_test_grep}, floor_3_5={raised_floor}"

# ---------------- QI-W2 Probes (11) ----------------
def p_w2_01():
    p = root / "quantflow/common/portfolio_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/portfolio_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(sym in txt for sym in ("PendingReservationLedger", "SleeveRegistry", "CVaRConstraintRepairer"))
    return ok, f"portfolio_governance_symbols={ok}"

def p_w2_02():
    src = (root / "quantflow/signal/risk_engine.py").read_text(encoding="utf-8")
    ok = ("SleeveRegistry" in src) and ("def _infer_sleeve(" not in src)
    return ok, f"typed_sleeve_registry_wired={ok}"

def p_w2_03():
    src = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    ok = ("if self._risk_pauses.is_paused:" not in src) and ("is_paused_for" in src or "sleeve" in src.lower())
    return ok, f"per_sleeve_pause_isolation={ok}"

def p_w2_04():
    from quantflow.strategy.model_registry import ModelRegistry
    req_h = inspect.signature(ModelRegistry.__init__).parameters["require_human_approval"].default is True
    src = (root / "quantflow/strategy/model_registry.py").read_text(encoding="utf-8")
    no_skip_s1 = '"promotion_stage": PromotionStage.STAGE_1_CONFORMANCE.value' in src
    return (req_h and no_skip_s1), f"require_human_approval={req_h}, enforces_stage_1={no_skip_s1}"

def p_w2_05():
    from quantflow.strategy.validation.promotion_fsm import HumanLiveApproval
    pg = root / "quantflow/common/promotion_governance.py"
    required_syms = ("DualHumanApproval", "BlueGreenHandoverPlan", "HysteresisRollbackPolicy")
    found_syms = set()
    if pg.is_file():
        pg_tree = parse_file("quantflow/common/promotion_governance.py")
        found_syms = {
            n.name for n in ast.walk(pg_tree)
            if isinstance(n, (ast.ClassDef, ast.FunctionDef))
        }
    missing_syms = [s for s in required_syms if s not in found_syms]
    has_gov_symbols = pg.is_file() and not missing_syms
    weak = HumanLiveApproval(approved_by="alice", approval_signature="ok", notional_cap_usd=1000.0)
    rejects_weak = len(weak.validate()) > 0
    return (has_gov_symbols and rejects_weak), (
        f"promotion_governance={pg.is_file()}, missing_syms={missing_syms}, rejects_weak_sig={rejects_weak}"
    )

def p_w2_06():
    from quantflow.common.config import PaperReadinessConfig
    from quantflow.strategy.validation.promotion_fsm import PromotionGateFSM
    days_ok = PaperReadinessConfig().min_paper_days >= 28.0
    floor = inspect.signature(PromotionGateFSM.evaluate_stage_1_to_2).parameters["min_score_floor"].default
    floor_ok = float(floor) >= 3.5
    return (days_ok and floor_ok), f"min_paper_days={PaperReadinessConfig().min_paper_days}, min_score_floor={floor}"

def p_w2_07():
    c_wal = calls_outside_def("quantflow/trading/session.py", "SqliteOrderWal")
    c_aud = calls_outside_def("quantflow/trading/session.py", "HashChainedAuditSink")
    return (c_wal >= 1 and c_aud >= 1), f"session_calls SqliteOrderWal={c_wal}, HashChainedAuditSink={c_aud}"

def p_w2_08():
    c_clk = calls_outside_def("quantflow/trading/session.py", "check_clock_drift")
    c_prb = calls_outside_def("quantflow/trading/session.py", "probe_half_open") + calls_outside_def("quantflow/execution/engine.py", "probe_half_open")
    c_rec = calls_outside_def("quantflow/trading/session.py", "reconcile_wal_inflight")
    return (c_clk >= 1 and c_prb >= 1 and c_rec >= 1), f"clock={c_clk}, probe={c_prb}, wal_recon={c_rec}"

def p_w2_09():
    total = sum(
        calls_outside_def(p.relative_to(root).as_posix(), "retire_on_rollback")
        for p in sorted((root / "quantflow").rglob("*.py"))
    )
    return total >= 1, f"prod_calls_retire_on_rollback={total}"

def p_w2_10():
    src = (root / "quantflow/trading/replay.py").read_text(encoding="utf-8")
    ok = ("ReplayClock" in src) and ("DeterministicIdProvider" in src) and ("deterministic_replay=True" in src)
    return ok, f"replay_deterministic_wiring={ok}"

def p_w2_11():
    p = root / "quantflow/config/algo_inventory.yaml"
    if not p.is_file():
        return False, "missing quantflow/config/algo_inventory.yaml"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("owner", "operator", "venue", "strategy_version", "risk_limits", "status"))
    return ok, f"algo_inventory_valid={ok}"

# ---------------- QI-W3 Probes (11) ----------------
def p_w3_01():
    has_bridge = (root / "quantflow/common/signal_trust_bridge.py").is_file()
    sm_src = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    wired = ("confidence_lower" in sm_src) and ("factor_attributions" in sm_src)
    return (has_bridge and wired), f"bridge_file={has_bridge}, session_manager_wired={wired}"

def p_w3_02():
    src = (root / "frontend/src/hooks/use-session-stream.ts").read_text(encoding="utf-8")
    ok = ("setTimeout" in src) and ("backoff" in src.lower() or "retry" in src.lower() or "reconnect" in src.lower())
    return ok, f"sse_reconnect_loop={ok}"

def p_w3_03():
    src = (root / "quantflow/web/history.py").read_text(encoding="utf-8")
    has_30d = ("timedelta(days=30)" in src) or ("window_days" in src)
    has_fsync = "os.fsync" in src
    fail_closed_chain = ("if not chain_valid:" in src)
    return (has_30d and has_fsync and fail_closed_chain), f"30d={has_30d}, fsync={has_fsync}, fail_closed={fail_closed_chain}"

def p_w3_04():
    s1 = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    s2 = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    ok = ("override_rate_provider=" in s1) or ("override_rate_provider=" in s2)
    return ok, f"live_override_rate_provider_wired={ok}"

def p_w3_05():
    src = (root / "quantflow/web/app.py").read_text(encoding="utf-8")
    c_wi = calls_outside_def("quantflow/web/app.py", "what_if_session", within_func="_session_start")
    has_op = "operator_id" in src
    return (c_wi >= 1 and has_op), f"start_what_if_calls={c_wi}, operator_id_bound={has_op}"

def p_w3_06():
    p = root / "quantflow/common/sre_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/sre_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("ErrorBudgetPolicy", "ErrorBudgetTier", "FREEZE", "DUAL_REVIEW"))
    return ok, f"error_budget_policy_present={ok}"

def p_w3_07():
    txt = (root / "docker/alert_rules.yml").read_text(encoding="utf-8")
    ok = "SessionAvailabilitySlowBurn" in txt
    return ok, f"has_SessionAvailabilitySlowBurn={ok}"

def p_w3_08():
    txt = (root / "docker/alertmanager.yml").read_text(encoding="utf-8")
    ok = "webhook_configs:" in txt or "email_configs:" in txt or "slack_configs:" in txt
    return ok, f"alertmanager_real_receivers={ok}"

def p_w3_09():
    txt = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    no_obsolete = "RECONCILIATION_SECRET_KEY" not in txt
    no_redis_prereq = "Redis 服务可用（DQ Monitor 需要）" not in txt
    return (no_obsolete and no_redis_prereq), f"no_obsolete_key={no_obsolete}, no_redis_prereq={no_redis_prereq}"

def p_w3_10():
    rules = [root / "docker/alert_rules.yml", root / "docker/alert_rules_ops.yml"]
    anchors = sorted(set(
        m.group(1)
        for rf in rules
        for m in re.finditer(r"docs/operations-guide\.md#([a-z0-9\-]+)", rf.read_text(encoding="utf-8"))
    ))
    ops = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    headings = set()
    for line in ops.splitlines():
        hm = re.match(r"^#+\s+(.+)$", line)
        if hm:
            slug = re.sub(r"[^\w\s-]", "", hm.group(1).lower()).strip()
            headings.add(re.sub(r"[\s]+", "-", slug))
        for am in re.finditer(r'id="([^"]+)"|name="([^"]+)"', line):
            headings.add(am.group(1) or am.group(2))
    missing = [a for a in anchors if a not in headings]
    return (len(anchors) >= 14 and len(missing) == 0), f"anchors={len(anchors)}, missing={len(missing)}"

def p_w3_11():
    p = root / "docs/architecture/ADR-0001-quasi-institutional-north-star.md"
    if not p.is_file():
        return False, "missing ADR-0001"
    txt = p.read_text(encoding="utf-8")
    ok = ("82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e" in txt) and ("DORA" in txt)
    return ok, f"adr_0001_valid={ok}"

ALL_PROBES = [
    ("W0-01", "QI-W0", "_StrictModel validate_assignment + live mutation block", p_w0_01),
    ("W0-02", "QI-W0", "_validate_live_safety requires risk.hard_limits.enabled", p_w0_02),
    ("W0-03", "QI-W0", "_validate_live_safety requires risk.exchange_health.enabled", p_w0_03),
    ("W0-04", "QI-W0", "_validate_live_safety requires non-empty state.audit_log_path", p_w0_04),
    ("W0-05", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in _OPERATIONAL_ENV_VARS (load_config safe)", p_w0_05),
    ("W0-06", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in SECRET_ENV_NAMES & no obsolete key", p_w0_06),
    ("W0-07", "QI-W0", "HashChainedAuditSink._resume_from_disk fail-closed verify_chain()", p_w0_07),
    ("W0-08", "QI-W0", "GatewayPreTradeGuard enforces price sanity/collar on reduce_only", p_w0_08),
    ("W0-09", "QI-W0", "AST dynamic-import gate allowlisting jsonable.py:85", p_w0_09),
    ("W0-10", "QI-W0", "Zero raw post-load execution.mode mutation in CLI/Web", p_w0_10),
    ("W1-01", "QI-W1", "compute_implementation_shortfall([]) -> INSUFFICIENT_SAMPLE + blocks_live", p_w1_01),
    ("W1-02", "QI-W1", "ISDiagnosticBand.INSUFFICIENT_SAMPLE declared in L0 tca_models", p_w1_02),
    ("W1-03", "QI-W1", "dsr.py:167 >= 0.95 aligned with promotion_fsm.py:135", p_w1_03),
    ("W1-04", "QI-W1", "validation_gate forwards non-Gaussian Lo DSR skew/kurtosis/returns", p_w1_04),
    ("W1-05", "QI-W1", "validation_gate Model-5 backtest includes slippage & funding/IS", p_w1_05),
    ("W1-06", "QI-W1", "require_implementation_shortfall wired in production caller", p_w1_06),
    ("W1-07", "QI-W1", "require_min_trl=True default + CSCV-PBO <= 0.25 gate", p_w1_07),
    ("W1-08", "QI-W1", "clean_ohlcv rejects non-causal fill_method='interpolate'", p_w1_08),
    ("W1-09", "QI-W1", "OpenInterestFeatures uses unit-pure OI (no mixed-unit spikes)", p_w1_09),
    ("W1-10", "QI-W1", "ml_ensemble._time_series_splits default purge_bars > 0", p_w1_10),
    ("W1-11", "QI-W1", "AIFactorStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_11),
    ("W1-12", "QI-W1", "MLEnsembleStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_12),
    ("W1-13", "QI-W1", "AITrainingPipeline drops tail NaN labels & requires real dag_hash", p_w1_13),
    ("W1-14", "QI-W1", "CLI ai train/register uses CanonicalPipeline + saves signed manifest", p_w1_14),
    ("W1-15", "QI-W1", "ModelArtifactLoader require_hmac=True + unwraps Pipeline/CalibratedClassifierCV", p_w1_15),
    ("W1-16", "QI-W1", "EsmaRecalibrationGuard + behavioral ml_test_score_gate > 3.5", p_w1_16),
    ("W2-01", "QI-W2", "PendingReservationLedger + SleeveRegistry + CVaRConstraintRepairer", p_w2_01),
    ("W2-02", "QI-W2", "RiskEngine uses typed SleeveRegistry (no substring _infer_sleeve)", p_w2_02),
    ("W2-03", "QI-W2", "TradingSession per-sleeve/symbol soft risk pause isolation", p_w2_03),
    ("W2-04", "QI-W2", "ModelRegistry require_human_approval=True & enforces STAGE_1_CONFORMANCE", p_w2_04),
    ("W2-05", "QI-W2", "DualHumanApproval + BlueGreenHandoverPlan + HysteresisRollbackPolicy in promotion_governance.py & weak sig rejected", p_w2_05),
    ("W2-06", "QI-W2", "Quasi-Inst 28d shadow soak + ML Test Score floor >= 3.5", p_w2_06),
    ("W2-07", "QI-W2", "SqliteOrderWal & HashChainedAuditSink auto-wired in TradingSession", p_w2_07),
    ("W2-08", "QI-W2", "check_clock_drift + probe_half_open + reconcile_wal_inflight prod callers", p_w2_08),
    ("W2-09", "QI-W2", "retire_on_rollback wired in production caller", p_w2_09),
    ("W2-10", "QI-W2", "replay.py wires ReplayClock + DeterministicIdProvider + deterministic_replay", p_w2_10),
    ("W2-11", "QI-W2", "RTS 6 machine-readable quantflow/config/algo_inventory.yaml", p_w2_11),
    ("W3-01", "QI-W3", "Signal-Trust bridge translating confidence_interval/top_attributions", p_w3_01),
    ("W3-02", "QI-W3", "use-session-stream.ts exponential-backoff SSE reconnect loop", p_w3_02),
    ("W3-03", "QI-W3", "StationHistoryStore rolling 30d override window + fsync + fail-closed chain", p_w3_03),
    ("W3-04", "QI-W3", "override_rate_provider wired into live TradingSession/SessionManager", p_w3_04),
    ("W3-05", "QI-W3", "web/app.py pre-start what_if_session + authenticated operator_id", p_w3_05),
    ("W3-06", "QI-W3", "ErrorBudgetPolicy 3-tier rolling 28/30d release freeze", p_w3_06),
    ("W3-07", "QI-W3", "docker/alert_rules.yml defines SessionAvailabilitySlowBurn", p_w3_07),
    ("W3-08", "QI-W3", "docker/alertmanager.yml configures real webhook/alert receivers", p_w3_08),
    ("W3-09", "QI-W3", "docs/operations-guide.md scrubs RECONCILIATION_SECRET_KEY & Redis prereq", p_w3_09),
    ("W3-10", "QI-W3", "14/14 alert runbook_url #anchors resolve in docs/operations-guide.md", p_w3_10),
    ("W3-11", "QI-W3", "docs/architecture/ADR-0001-quasi-institutional-north-star.md present", p_w3_11),
]

selected = [p for p in ALL_PROBES if wave_filter == "ALL" or p[1] == wave_filter]
results = [run_probe(pid, w, d, fn) for pid, w, d, fn in selected]
passed_n = sum(1 for r in results if r["passed"])
failed_n = len(results) - passed_n

if mode == "baseline":
    # In baseline mode on clean HEAD bf6df47, EVERY selected probe MUST fail (0 false-passes)
    false_passes = [r["id"] for r in results if r["passed"]]
    ok = len(false_passes) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "confirmed_red_on_head": failed_n,
        "false_passes": false_passes,
        "status": "PASS_BASELINE" if ok else "FAIL_BASELINE_FALSE_PASS",
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
else:
    failing = [{"id": r["id"], "detail": r["detail"]} for r in results if not r["passed"]]
    ok = len(failing) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "passed": passed_n,
        "failed": failed_n,
        "status": "PASS_ENFORCE" if ok else "FAIL_ENFORCE",
        "failing": failing,
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
'@
python -c $guardBPy $Mode $Wave
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

## Step 4: Quality Gates & Full Branch Coverage Exit Gate
```powershell
$ErrorActionPreference = 'Stop'
python -m ruff format --check quantflow tests scripts
python -m ruff check quantflow tests scripts
python -m mypy quantflow tests
python -m pytest --no-cov tests/unit/test_qi_w2_portfolio_canary_replay.py tests/unit/test_paper_replay.py tests/unit/test_w3_pr6_promotion_fsm_and_ml_score.py
python -m pytest tests --cov=quantflow --cov-branch --cov-fail-under=100
```

## Step 5: Independent Cross-Provider Dual-Verdict Review (Antigravity Host: agy + codex; fallback claude)
```powershell
$ErrorActionPreference = 'Stop'
$CodePrompt = 'Read-only independent code-diff audit for QI-W2 (qi-w2-portfolio-canary-replay): verify 6-layer DAG (L0..L8), zero bypasses of live safety/redaction/audit/TCA/ML contracts, zero modification of the 8 user non-touch paths or 5 ADR-0001 frozen research docs. Return PASS/FAIL with file:line evidence.'
$TestPrompt = 'Read-only independent test & anti-Goodhart audit for QI-W2 (qi-w2-portfolio-canary-replay): verify zero empty-assertion or assert-True-only tests, zero pragma/type-ignore/noqa creep, real behavioral coverage of W2-01..W2-11 (11 probes), and 100% branch coverage integrity. Return PASS/FAIL with file:line evidence.'
evolve agent exec $CodePrompt --to agy --mode analysis --model gemini-helium-xhigh
evolve agent exec $TestPrompt --to codex --mode analysis
```

## Step 6: Decision Gate & Stop-Loss Escape Valves
- **3-Strike Cap**: `--retry-max 3` per step. On `Retry limit exceeded`, STOP and escalate.
- **Spec-Conflict / Confidence < 60 / `REGROUND_HALT`**: NEVER `proceed`; execute `escalate` or targeted `fix --target-step`.
- **Turn-Cap Valve**: Cap single-wave autonomous loop at 25 turns; checkpoint via `evolve run complete` before yielding.
```powershell
$ErrorActionPreference = 'Stop'
$SessionId = 'qi-w2-portfolio-canary-replay'
# 1. Proceed after every-3-step reground (CONFIDENCE >= 60, zero boundary drift)
evolve run decide 'post-reground-1' --session $SessionId --verdict proceed --confidence 88 --evidence 'Guard A exit 0 + targeted pytest green' --summary 'QI wave reground-1 clean'
# 2. Fix loop back to concrete valid step-id when a probe or review fails
evolve run decide 'post-review' --session $SessionId --verdict fix --confidence 55 --target-step 'step-3-execute-core' --evidence 'Guard B probe failure' --summary 'Reopen core execution to close failing behavioral probe'
# 3. Mandatory escalate on REGROUND_HALT or CONFIDENCE < 60 without local fix
evolve run decide 'post-reground-2' --session $SessionId --verdict escalate --confidence 45 --evidence 'Spec conflict / retry exhaustion' --summary 'Escalate to human operator before proceeding'
# 4. Final Goal Audit & Session Complete (only after Guard A=0, Guard B=0, Dual-Verdict=PASS, cov100=PASS)
evolve run decide 'post-goal-audit' --session $SessionId --verdict proceed --confidence 95 --evidence 'All G1-G4 done_when + Guard B green' --summary 'All wave goals satisfied'
evolve run decide 'post-execution' --session $SessionId --verdict proceed --confidence 95 --evidence 'Full pytest cov100 + Dual-Verdict PASS' --summary 'Close wave session'
evolve session complete --session $SessionId
```
````

##### `QI-W2` × Claude Code（`/goal` 严格 Stdout 转录证据契约）

````markdown
/goal Wave QI-W2: Multi-Sleeve Capital, CVaR Repair, 4-Stage Canary Promotion FSM & Deterministic OMS/Replay Wiring (qi-w2-portfolio-canary-replay)

## Strict Transcript-Only Stop-Evaluator Contract
Claude Code's Stop evaluator inspects **visible stdout transcript only**. You MUST execute EVERY verification command below in exact order (generate test/JUnit/coverage artifacts BEFORE parsing them) and print full machine-readable JSON/exit-code output directly to stdout before claiming DONE.

## Scope & Hard Guardrails (QI-W2)
- **Owned In-Scope Files**: `quantflow/common/portfolio_governance.py, quantflow/common/promotion_governance.py, quantflow/signal/risk_engine.py, quantflow/signal/portfolio.py, quantflow/signal/book_risk_budget.py, quantflow/strategy/validation/promotion_fsm.py, quantflow/strategy/model_registry.py, quantflow/trading/session.py, quantflow/trading/replay.py, quantflow/config/default.yaml, quantflow/config/algo_inventory.yaml, tests/unit/test_qi_w2_portfolio_canary_replay.py`
- **Forbidden Non-Touch**: 8 uncommitted user paths (`AGENTS.md`, deleted `CLAUDE.md`, `scripts/kol_*.ps1`, `.codegraph/`, `wiki/`) + 5 ADR-0001 frozen research docs (`README.md`, `Candidate-Baseline-(0, 3, 4, 5).md`).
- **Goals**:
- **G1**: Implement PendingReservationLedger, typed SleeveRegistry, CVaRConstraintRepairer, and per-sleeve risk pause isolation | Done when: RiskEngine uses typed SleeveRegistry (removing substring _infer_sleeve), PendingReservationLedger tracks cross-symbol/cross-sleeve notional, CVaRConstraintRepairer repairs over-limit intents, and sibling sleeves are isolated from single-symbol funding pauses
- **G2**: Harden 4-stage PromotionGateFSM with STAGE_1_CONFORMANCE enforcement, 28-56d soak, cryptographic DualHumanApproval, and Blue/Green hysteresis rollback | Done when: ModelRegistry defaults require_human_approval=True, transitions register() into STAGE_1_CONFORMANCE, DualHumanApproval verifies two distinct HMAC signatures (rejecting .strip() stubs), min_paper_days>=28.0, min_score_floor>=3.5, and retire_on_rollback has live production caller
- **G3**: Auto-wire WAL, HashChainedAuditSink, clock drift, half-open exchange probe, WAL reconciliation, and deterministic Replay-as-Runtime-Mode | Done when: TradingSession auto-wires SqliteOrderWal, HashChainedAuditSink, check_clock_drift, probe_half_open, and reconcile_wal_inflight; replay.py wires ReplayClock, DeterministicIdProvider, and deterministic_replay=True with bit-for-bit reproducibility
- **G4**: Publish machine-readable RTS 6 Algorithm Inventory and close QI-W2 full-suite 100% branch coverage | Done when: quantflow/config/algo_inventory.yaml declares owner/operator/venue/strategy_version/risk_limits/status for all active strategies and full suite passes 100% branch coverage

## Ordered Verification & Evidence Pipeline (Run in Exact Sequence)

### 1. Run Targeted Tests & Generate JUnit Receipt FIRST (Before Reading Receipt)
```powershell
$ErrorActionPreference = 'Stop'
$TmpDir = Join-Path (Get-Location) '.evolve/tmp'
New-Item -ItemType Directory -Force -Path $TmpDir | Out-Null
$JunitPath = Join-Path $TmpDir 'qi-w2_junit.xml'
python -m pytest --no-cov tests/unit/test_qi_w2_portfolio_canary_replay.py tests/unit/test_paper_replay.py tests/unit/test_w3_pr6_promotion_fsm_and_ml_score.py --junitxml=$JunitPath
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$JunitCheckPy = @'
import sys
import xml.etree.ElementTree as ET

root = ET.parse(sys.argv[1]).getroot()
ts = root if root.tag == "testsuite" else root.find("testsuite")
errs = int(ts.attrib.get("errors", 0)) + int(ts.attrib.get("failures", 0))
print(f"JUNIT_VERIFIED tests={ts.attrib.get('tests')} failures={errs}")
sys.exit(0 if errs == 0 else 1)
'@
$JunitCheckPy | python - $JunitPath
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

### 2. Self-Contained Guard A (Hygiene, Frozen Docs, 8/8 User Paths & Anti-Goodhart)
```powershell
$ErrorActionPreference = 'Stop'
$guardAPy = @'
import ast, hashlib, json, subprocess, sys
from pathlib import Path

root = Path.cwd()
errors = []

# 1. Code hygiene ratchets (exact HEAD bf6df47 ceilings: pragma<=27, type:ignore<=3, noqa<=4)
pragma_count = 0
type_ignore_count = 0
noqa_count = 0
bad_dyn_imports = []
ALLOWED_DYN = {("quantflow/common/jsonable.py", 85)}

for py_file in sorted((root / "quantflow").rglob("*.py")):
    rel = py_file.relative_to(root).as_posix()
    txt = py_file.read_text(encoding="utf-8")
    for line in txt.splitlines():
        if "# pragma:" in line:
            pragma_count += 1
        if "# type: ignore" in line:
            type_ignore_count += 1
        if "# noqa" in line:
            noqa_count += 1
    tree = ast.parse(txt, filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fn = node.func
            is_dyn = (
                (isinstance(fn, ast.Attribute) and fn.attr == "import_module")
                or (isinstance(fn, ast.Name) and fn.id == "__import__")
            )
            if is_dyn and (rel, node.lineno) not in ALLOWED_DYN:
                bad_dyn_imports.append(f"{rel}:{node.lineno}")

if pragma_count > 27:
    errors.append(f"pragma ratchet exceeded: {pragma_count} > 27")
if type_ignore_count > 3:
    errors.append(f"type:ignore ratchet exceeded: {type_ignore_count} > 3")
if noqa_count > 4:
    errors.append(f"noqa ratchet exceeded: {noqa_count} > 4")
if bad_dyn_imports:
    errors.append(f"unallowlisted dynamic imports in quantflow/: {bad_dyn_imports}")

# 2. Frontend real-stack & stale-path guard (JSON key check — zero 'echarts' substring collision on recharts)
pkg = json.loads((root / "frontend/package.json").read_text(encoding="utf-8"))
all_deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
if "echarts" in all_deps:
    errors.append("forbidden echarts dependency detected in frontend/package.json")
for required_dep in ("recharts", "lightweight-charts", "@radix-ui/react-dialog"):
    if required_dep not in all_deps:
        errors.append(f"missing verified real frontend dep: {required_dep}")
if (root / "frontend/src/lib/station-types.ts").exists():
    errors.append("stale frontend/src/lib/station-types.ts must not exist; use generated/api-types.ts")
for gen_path in (
    "frontend/src/lib/generated/api-types.ts",
    "frontend/src/lib/generated/station-openapi.json",
):
    if not (root / gen_path).is_file():
        errors.append(f"missing generated OpenAPI/TS artifact: {gen_path}")

# 3. ADR-0001 5/5 frozen research baseline docs (full 64-hex SHA-256 locks)
frozen_docs = {
    "docs/research/README.md": "82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e",
    "docs/research/Candidate-Baseline-0.md": "f61b6aacea4eff2c3a3c89ca34ab3ebd6edde5140d823cf8dff80dc73da27c7f",
    "docs/research/Candidate-Baseline-3.md": "c0321e6df0ca5c97e2b9d0fd29ef7ec5ff219ec46cd490338f1e7fa67d24db2f",
    "docs/research/Candidate-Baseline-4.md": "89eb029e20ade478b14d697235764fb794b31b75bc8fa7885a46c0c027a81e8b",
    "docs/research/Candidate-Baseline-5.md": "bb9168b207c73ba2376df83334388b5ee326481a8b348d494266d1443ea7c265",
}
for rel, expected_sha in frozen_docs.items():
    p = root / rel
    if not p.is_file():
        errors.append(f"frozen doc missing: {rel}")
    else:
        actual_sha = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual_sha != expected_sha:
            errors.append(f"frozen doc mutated: {rel} actual={actual_sha} expected={expected_sha}")

# 4. 8/8 uncommitted user non-touch paths (tracked diff SHA-256 + staged check + untracked listing SHA-256)
tracked6 = [
    "AGENTS.md",
    "CLAUDE.md",
    "scripts/kol_export_loop.ps1",
    "scripts/kol_near_realtime_tick.ps1",
    "scripts/kol_notify_watch_folder.ps1",
    "scripts/kol_on_notify_pull.ps1",
]
nontouch_prefixes = tuple(tracked6) + (".codegraph/", "wiki/")
diff_bytes = subprocess.check_output(["git", "diff", "HEAD", "--", *tracked6])
diff_sha = hashlib.sha256(diff_bytes).hexdigest()
if diff_sha != "4b932b6b194ae97c116a79392792f8ddbace47d33beed596c090a98d834de2d9":
    errors.append(f"tracked user non-touch paths modified: sha256={diff_sha}")

staged = subprocess.check_output(["git", "diff", "--cached", "--name-only"], text=True).splitlines()
staged_hits = [s for s in staged if s in tracked6 or s.startswith((".codegraph/", "wiki/"))]
if staged_hits:
    errors.append(f"user non-touch paths staged in git index: {staged_hits}")

for dir_name, expected_list_sha in (
    (".codegraph", "0accd700b90b4d2265574f8164f9f0af4f5726ce3e981e535de6c547b08d0553"),
    ("wiki", "a33f9f9ae8e2672d7cc7024ab6d8bc70454efb263dd4dd00c6103b48c3f5382b"),
):
    dp = root / dir_name
    entries = []
    if dp.exists():
        for child in sorted(dp.rglob("*")):
            if child.is_file():
                entries.append(f"{child.relative_to(root).as_posix()}|{child.stat().st_size}")
    actual_list_sha = hashlib.sha256("\n".join(entries).encode("utf-8")).hexdigest()
    if actual_list_sha != expected_list_sha:
        errors.append(f"untracked user dir mutated: {dir_name} sha256={actual_list_sha}")

# 5. Dual empty-assertion & assert-True-only anti-Goodhart test armor
porcelain_lines = subprocess.check_output(["git", "status", "--porcelain"], text=True).splitlines()
touched_test_files = set()
for pl in porcelain_lines:
    if len(pl) > 3:
        candidate = pl[3:].strip().split(" -> ")[-1].replace("\\", "/")
        if candidate.startswith("tests/") and candidate.endswith(".py"):
            touched_test_files.add(candidate)

global_no_assert = 0
assert_true_only = []
strict_violations = []

for test_file in sorted((root / "tests").rglob("*.py")):
    rel = test_file.relative_to(root).as_posix()
    is_strict_file = rel in touched_test_files or test_file.name.startswith("test_qi_")
    tree = ast.parse(test_file.read_text(encoding="utf-8"), filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            asserts = [n for n in ast.walk(node) if isinstance(n, ast.Assert)]
            check_calls = [
                n for n in ast.walk(node)
                if isinstance(n, ast.Call) and (
                    (isinstance(n.func, ast.Attribute) and ("assert" in n.func.attr.lower() or n.func.attr in ("raises", "warns", "fail", "skip", "xfail")))
                    or (isinstance(n.func, ast.Name) and ("assert" in n.func.id.lower() or n.func.id in ("raises", "warns", "fail", "skip", "xfail")))
                )
            ]
            if asserts and not check_calls and all(
                isinstance(a.test, ast.Constant) and a.test.value is True for a in asserts
            ):
                assert_true_only.append(f"{rel}:{node.lineno}:{node.name}")
            if not asserts and not check_calls:
                global_no_assert += 1
                if is_strict_file:
                    strict_violations.append(f"{rel}:{node.lineno}:{node.name}")

if assert_true_only:
    errors.append(f"assert-True-only tests forbidden: {assert_true_only}")
if strict_violations:
    errors.append(f"zero-assertion tests in touched/test_qi_* files: {strict_violations}")
if global_no_assert > 84:
    errors.append(f"global no_assert test ratchet exceeded: {global_no_assert} > 84 (HEAD bf6df47 baseline)")

summary = {
    "guard": "GUARD_A",
    "status": "PASS" if not errors else "FAIL",
    "pragma": pragma_count,
    "type_ignore": type_ignore_count,
    "noqa": noqa_count,
    "global_no_assert": global_no_assert,
    "assert_true_only": len(assert_true_only),
    "frozen_docs_verified": len(frozen_docs),
    "nontouch_paths_verified": 8,
    "errors": errors,
}
print(json.dumps(summary, ensure_ascii=False))
sys.exit(0 if not errors else 1)
'@
python -c $guardAPy
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

### 3. Self-Contained Guard B (QI-W2 Behavioral + AST Probes: W2-01..W2-11 (11 probes))
```powershell
$ErrorActionPreference = 'Stop'
$Wave = 'QI-W2'
$Mode = 'enforce'
$guardBPy = @'
import ast, inspect, json, math, os, re, sys, tempfile
from pathlib import Path

mode = sys.argv[1] if len(sys.argv) > 1 else "enforce"
wave_filter = sys.argv[2] if len(sys.argv) > 2 else "ALL"
root = Path.cwd()

def parse_file(rel: str) -> ast.Module:
    p = root / rel
    return ast.parse(p.read_text(encoding="utf-8"), filename=rel)

def calls_outside_def(rel: str, target_name: str, *, within_func: str | None = None) -> int:
    p = root / rel
    if not p.is_file():
        return 0
    tree = parse_file(rel)
    scope_nodes = [tree]
    if within_func is not None:
        scope_nodes = [
            n for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == within_func
        ]
    count = 0
    for scope in scope_nodes:
        for node in ast.walk(scope):
            if isinstance(node, ast.Call):
                fn = node.func
                if isinstance(fn, ast.Name) and fn.id == target_name:
                    count += 1
                elif isinstance(fn, ast.Attribute) and fn.attr == target_name:
                    count += 1
    return count

def run_probe(pid: str, wave: str, desc: str, fn):
    try:
        ok, detail = fn()
    except Exception as exc:
        ok, detail = False, f"{type(exc).__name__}: {exc}"
    return {"id": pid, "wave": wave, "desc": desc, "passed": bool(ok), "detail": str(detail)}

# ---------------- QI-W0 Probes (10) ----------------
def p_w0_01():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig, _StrictModel
    va = bool(_StrictModel.model_config.get("validate_assignment", False))
    cfg = AppConfig()
    blocked = False
    try:
        cfg.execution.mode = "live"
    except (ValidationError, ValueError):
        blocked = True
    return (va and blocked), f"validate_assignment={va}, live_mutation_blocked={blocked}"

def p_w0_02():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": False}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.hard_limits.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_03():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": False}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.exchange_health.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_04():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": ""},
        )
        return False, "accepted live mode with empty state.audit_log_path"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_05():
    from quantflow.common.config import _OPERATIONAL_ENV_VARS, load_config
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        cfg = load_config()
        in_ops = "QUANTFLOW_ARTIFACT_HMAC_KEY" in _OPERATIONAL_ENV_VARS
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in _OPERATIONAL_ENV_VARS
        return (cfg is not None and in_ops and no_obsolete), f"in_ops={in_ops}, no_obsolete={no_obsolete}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_06():
    from quantflow.common.redaction import SECRET_ENV_NAMES, redact_secrets
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        in_names = "QUANTFLOW_ARTIFACT_HMAC_KEY" in SECRET_ENV_NAMES
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in SECRET_ENV_NAMES
        scrubbed = "qf-probe-hmac-secret-999" not in redact_secrets("err: qf-probe-hmac-secret-999")
        return (in_names and no_obsolete and scrubbed), f"in_names={in_names}, no_obsolete={no_obsolete}, scrubbed={scrubbed}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_07():
    from quantflow.common.audit import HashChainedAuditSink
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "audit.jsonl"
        sink = HashChainedAuditSink(p, hmac_secret="")
        sink.record(decision="ALLOW", reason="ok", symbol="BTC/USDT")
        raw = p.read_text(encoding="utf-8").replace("ALLOW", "TAMPERED")
        p.write_text(raw, encoding="utf-8")
        try:
            HashChainedAuditSink(p, hmac_secret="")
            return False, "_resume_from_disk accepted tampered audit chain without verify_chain()"
        except (ValueError, RuntimeError) as exc:
            return True, f"fail-closed on tampered chain: {exc}"

def p_w0_08():
    from quantflow.common.pretrade import HardRiskLimits, PreTradeCheckRequest
    from quantflow.execution.pretrade_guard import GatewayPreTradeGuard
    guard = GatewayPreTradeGuard(HardRiskLimits(enabled=True, price_collar_pct=0.05))
    dec = guard.check(PreTradeCheckRequest(
        symbol="BTC/USDT", side="sell", quantity=1.0, price=1.0, reference_price=100000.0, reduce_only=True
    ))
    return (not dec.allowed), f"reduce_only extreme collar allowed={dec.allowed}, code={dec.code}"

def p_w0_09():
    txt = (root / "tests/unit/test_architecture_layers.py").read_text(encoding="utf-8")
    ok = ("import_module" in txt) and ("__import__" in txt) and ("jsonable.py" in txt)
    return ok, f"dynamic_import_ast_gate_with_jsonable_allowlist={ok}"

def p_w0_10():
    def has_raw_mode_assign(rel: str) -> bool:
        tree = parse_file(rel)
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Attribute) and t.attr == "mode" and isinstance(t.value, ast.Attribute) and t.value.attr == "execution":
                        return True
        return False
    cli_bad = has_raw_mode_assign("quantflow/cli/main.py")
    web_bad = has_raw_mode_assign("quantflow/web/session_manager.py")
    return (not cli_bad and not web_bad), f"cli_raw_mode_assign={cli_bad}, web_raw_mode_assign={web_bad}"

# ---------------- QI-W1 Probes (16) ----------------
def p_w1_01():
    from quantflow.strategy.research.tca_is import compute_implementation_shortfall
    rep = compute_implementation_shortfall([])
    ok = (rep.diagnostic_band.value == "insufficient_sample") and (rep.blocks_live_promotion is True)
    return ok, f"band={rep.diagnostic_band.value}, blocks={rep.blocks_live_promotion}"

def p_w1_02():
    from quantflow.common.tca_models import ISDiagnosticBand
    ok = hasattr(ISDiagnosticBand, "INSUFFICIENT_SAMPLE")
    return ok, f"has_INSUFFICIENT_SAMPLE={ok}"

def p_w1_03():
    src = (root / "quantflow/strategy/validation/dsr.py").read_text(encoding="utf-8")
    ok = ('"passed": dsr >= 0.95' in src) or ("dsr >= 0.95" in src)
    return ok, f"dsr_ge_095_aligned={ok}"

def p_w1_04():
    tree = parse_file("quantflow/strategy/validation/gate.py")
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    forwards = any(k in src for k in ('"skew"', '"excess_kurtosis"', '"kurtosis"', '"returns"'))
    return forwards, f"gate_forwards_non_gaussian_dsr_moments={forwards}"

def p_w1_05():
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    m = re.search(r"BacktestEngine\(\)\.run_backtest\((.*?)\)", src, re.S)
    call_txt = m.group(1) if m else ""
    ok = ("slippage=" in call_txt) and ("funding" in call_txt or "funding_rate" in src)
    return ok, f"model5_backtest_args={call_txt.strip()[:80]}"

def p_w1_06():
    c1 = calls_outside_def("quantflow/strategy/validation/cost_fidelity.py", "require_implementation_shortfall")
    c2 = calls_outside_def("quantflow/strategy/model_registry.py", "require_implementation_shortfall")
    ok = (c1 + c2) >= 1
    return ok, f"prod_calls_cost_fidelity={c1}, model_registry={c2}"

def p_w1_07():
    from quantflow.strategy.validation.gate import validation_gate
    sig = inspect.signature(validation_gate)
    req_min = sig.parameters["require_min_trl"].default is True
    pbo_src = (root / "quantflow/strategy/validation/pbo.py").read_text(encoding="utf-8")
    pbo_param = ("pbo_ceiling" in pbo_src) or ("pbo < 0.25" in pbo_src) or ("pbo <= 0.25" in pbo_src)
    return (req_min and pbo_param), f"require_min_trl_default={req_min}, pbo_25_gate={pbo_param}"

def p_w1_08():
    import pandas as pd
    from quantflow.data.cleaner import clean_ohlcv
    df = pd.DataFrame({
        "timestamp": [1700000000000, 1700003600000, 1700007200000],
        "open": [100.0, float("nan"), 102.0],
        "high": [101.0, float("nan"), 103.0],
        "low": [99.0, float("nan"), 101.0],
        "close": [100.0, float("nan"), 102.0],
        "volume": [10.0, 10.0, 10.0],
    })
    try:
        clean_ohlcv(df, fill_method="interpolate", validate_no_future_leak=False)
        return False, "clean_ohlcv permitted non-causal fill_method='interpolate'"
    except Exception as exc:
        return True, f"rejected interpolate: {type(exc).__name__}"

def p_w1_09():
    import pandas as pd
    from quantflow.indicators.meta_features import OpenInterestFeatures
    oi = pd.DataFrame({
        "timestamp": [1000, 2000, 3000],
        "open_interest": [100.0, 1000000.0, 100.0],
        "open_interest_usd": [1000000.0, 1000000.0, 1000000.0],
        "oi_usd": [1000000.0, 1000000.0, 1000000.0],
    })
    out = OpenInterestFeatures().compute(oi)
    chg = float(out["oi_change_1"].iloc[1])
    ok = math.isfinite(chg) and abs(chg) < 1e-9
    return ok, f"unit_pure_oi_change_1={chg}"

def p_w1_10():
    from quantflow.strategy.templates.ml_ensemble import _time_series_splits
    default_purge = inspect.signature(_time_series_splits).parameters["purge_bars"].default
    ok = isinstance(default_purge, int) and default_purge > 0
    return ok, f"_time_series_splits default purge_bars={default_purge}"

def p_w1_11():
    c = calls_outside_def("quantflow/strategy/templates/ai_factor_strategy.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ai_factor.on_bar evaluate_drift ast.Call count={c}"

def p_w1_12():
    c = calls_outside_def("quantflow/strategy/templates/ml_ensemble.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ml_ensemble.on_bar evaluate_drift ast.Call count={c}"

def p_w1_13():
    src = (root / "quantflow/strategy/ai_training.py").read_text(encoding="utf-8")
    no_nan_zero = "np.where(np.isnan(y), 0, y)" not in src
    no_shape_fallback = "dag_hash = pipeline_dag_hash or f_hash" not in src
    return (no_nan_zero and no_shape_fallback), f"no_nan_zero={no_nan_zero}, no_shape_fallback={no_shape_fallback}"

def p_w1_14():
    src = (root / "quantflow/cli/main.py").read_text(encoding="utf-8")
    uses_canon = "DefaultCanonicalFeaturePipeline" in src
    passes_art = "artifact_dir=" in src
    passes_manifest = "artifact_manifest=" in src
    return (uses_canon and passes_art and passes_manifest), f"canon={uses_canon}, artifact_dir={passes_art}, manifest={passes_manifest}"

def p_w1_15():
    import numpy as np
    import pandas as pd
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
    from quantflow.strategy.model_artifact import ModelArtifactLoader, compute_local_attributions
    req_default = inspect.signature(ModelArtifactLoader.__init__).parameters["require_hmac"].default is True
    X = pd.DataFrame({"f1": np.linspace(-2, 2, 40), "f2": np.sin(np.linspace(0, 6, 40))})
    y = (X["f1"] > 0).astype(int)
    pipe = Pipeline([("s", StandardScaler()), ("clf", LogisticRegression())]).fit(X, y)
    cal = CalibratedClassifierCV(LogisticRegression(), cv=3).fit(X, y)
    row = pd.Series({"f1": 1.5, "f2": 0.5})
    a_pipe = compute_local_attributions(pipe, row, ["f1", "f2"], top_k=2)
    a_cal = compute_local_attributions(cal, row, ["f1", "f2"], top_k=2)
    unwrapped_pipe = any(abs(a.contribution - a.value) > 1e-6 for a in a_pipe)
    unwrapped_cal = any(abs(a.contribution - a.value) > 1e-6 for a in a_cal)
    return (req_default and unwrapped_pipe and unwrapped_cal), f"require_hmac={req_default}, pipe={unwrapped_pipe}, cal={unwrapped_cal}"

def p_w1_16():
    has_esma = (root / "quantflow/common/ml_governance.py").is_file() or (
        "EsmaRecalibrationGuard" in (root / "quantflow/strategy/drift_monitor.py").read_text(encoding="utf-8")
    )
    gate_src = (root / "scripts/ml_test_score_gate.py").read_text(encoding="utf-8")
    no_def_test_grep = '"def test_"' not in gate_src
    raised_floor = ("min_score: float = 3.5" in gate_src) or ("default=3.5" in gate_src)
    return (has_esma and no_def_test_grep and raised_floor), f"esma={has_esma}, no_def_test={no_def_test_grep}, floor_3_5={raised_floor}"

# ---------------- QI-W2 Probes (11) ----------------
def p_w2_01():
    p = root / "quantflow/common/portfolio_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/portfolio_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(sym in txt for sym in ("PendingReservationLedger", "SleeveRegistry", "CVaRConstraintRepairer"))
    return ok, f"portfolio_governance_symbols={ok}"

def p_w2_02():
    src = (root / "quantflow/signal/risk_engine.py").read_text(encoding="utf-8")
    ok = ("SleeveRegistry" in src) and ("def _infer_sleeve(" not in src)
    return ok, f"typed_sleeve_registry_wired={ok}"

def p_w2_03():
    src = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    ok = ("if self._risk_pauses.is_paused:" not in src) and ("is_paused_for" in src or "sleeve" in src.lower())
    return ok, f"per_sleeve_pause_isolation={ok}"

def p_w2_04():
    from quantflow.strategy.model_registry import ModelRegistry
    req_h = inspect.signature(ModelRegistry.__init__).parameters["require_human_approval"].default is True
    src = (root / "quantflow/strategy/model_registry.py").read_text(encoding="utf-8")
    no_skip_s1 = '"promotion_stage": PromotionStage.STAGE_1_CONFORMANCE.value' in src
    return (req_h and no_skip_s1), f"require_human_approval={req_h}, enforces_stage_1={no_skip_s1}"

def p_w2_05():
    from quantflow.strategy.validation.promotion_fsm import HumanLiveApproval
    pg = root / "quantflow/common/promotion_governance.py"
    required_syms = ("DualHumanApproval", "BlueGreenHandoverPlan", "HysteresisRollbackPolicy")
    found_syms = set()
    if pg.is_file():
        pg_tree = parse_file("quantflow/common/promotion_governance.py")
        found_syms = {
            n.name for n in ast.walk(pg_tree)
            if isinstance(n, (ast.ClassDef, ast.FunctionDef))
        }
    missing_syms = [s for s in required_syms if s not in found_syms]
    has_gov_symbols = pg.is_file() and not missing_syms
    weak = HumanLiveApproval(approved_by="alice", approval_signature="ok", notional_cap_usd=1000.0)
    rejects_weak = len(weak.validate()) > 0
    return (has_gov_symbols and rejects_weak), (
        f"promotion_governance={pg.is_file()}, missing_syms={missing_syms}, rejects_weak_sig={rejects_weak}"
    )

def p_w2_06():
    from quantflow.common.config import PaperReadinessConfig
    from quantflow.strategy.validation.promotion_fsm import PromotionGateFSM
    days_ok = PaperReadinessConfig().min_paper_days >= 28.0
    floor = inspect.signature(PromotionGateFSM.evaluate_stage_1_to_2).parameters["min_score_floor"].default
    floor_ok = float(floor) >= 3.5
    return (days_ok and floor_ok), f"min_paper_days={PaperReadinessConfig().min_paper_days}, min_score_floor={floor}"

def p_w2_07():
    c_wal = calls_outside_def("quantflow/trading/session.py", "SqliteOrderWal")
    c_aud = calls_outside_def("quantflow/trading/session.py", "HashChainedAuditSink")
    return (c_wal >= 1 and c_aud >= 1), f"session_calls SqliteOrderWal={c_wal}, HashChainedAuditSink={c_aud}"

def p_w2_08():
    c_clk = calls_outside_def("quantflow/trading/session.py", "check_clock_drift")
    c_prb = calls_outside_def("quantflow/trading/session.py", "probe_half_open") + calls_outside_def("quantflow/execution/engine.py", "probe_half_open")
    c_rec = calls_outside_def("quantflow/trading/session.py", "reconcile_wal_inflight")
    return (c_clk >= 1 and c_prb >= 1 and c_rec >= 1), f"clock={c_clk}, probe={c_prb}, wal_recon={c_rec}"

def p_w2_09():
    total = sum(
        calls_outside_def(p.relative_to(root).as_posix(), "retire_on_rollback")
        for p in sorted((root / "quantflow").rglob("*.py"))
    )
    return total >= 1, f"prod_calls_retire_on_rollback={total}"

def p_w2_10():
    src = (root / "quantflow/trading/replay.py").read_text(encoding="utf-8")
    ok = ("ReplayClock" in src) and ("DeterministicIdProvider" in src) and ("deterministic_replay=True" in src)
    return ok, f"replay_deterministic_wiring={ok}"

def p_w2_11():
    p = root / "quantflow/config/algo_inventory.yaml"
    if not p.is_file():
        return False, "missing quantflow/config/algo_inventory.yaml"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("owner", "operator", "venue", "strategy_version", "risk_limits", "status"))
    return ok, f"algo_inventory_valid={ok}"

# ---------------- QI-W3 Probes (11) ----------------
def p_w3_01():
    has_bridge = (root / "quantflow/common/signal_trust_bridge.py").is_file()
    sm_src = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    wired = ("confidence_lower" in sm_src) and ("factor_attributions" in sm_src)
    return (has_bridge and wired), f"bridge_file={has_bridge}, session_manager_wired={wired}"

def p_w3_02():
    src = (root / "frontend/src/hooks/use-session-stream.ts").read_text(encoding="utf-8")
    ok = ("setTimeout" in src) and ("backoff" in src.lower() or "retry" in src.lower() or "reconnect" in src.lower())
    return ok, f"sse_reconnect_loop={ok}"

def p_w3_03():
    src = (root / "quantflow/web/history.py").read_text(encoding="utf-8")
    has_30d = ("timedelta(days=30)" in src) or ("window_days" in src)
    has_fsync = "os.fsync" in src
    fail_closed_chain = ("if not chain_valid:" in src)
    return (has_30d and has_fsync and fail_closed_chain), f"30d={has_30d}, fsync={has_fsync}, fail_closed={fail_closed_chain}"

def p_w3_04():
    s1 = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    s2 = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    ok = ("override_rate_provider=" in s1) or ("override_rate_provider=" in s2)
    return ok, f"live_override_rate_provider_wired={ok}"

def p_w3_05():
    src = (root / "quantflow/web/app.py").read_text(encoding="utf-8")
    c_wi = calls_outside_def("quantflow/web/app.py", "what_if_session", within_func="_session_start")
    has_op = "operator_id" in src
    return (c_wi >= 1 and has_op), f"start_what_if_calls={c_wi}, operator_id_bound={has_op}"

def p_w3_06():
    p = root / "quantflow/common/sre_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/sre_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("ErrorBudgetPolicy", "ErrorBudgetTier", "FREEZE", "DUAL_REVIEW"))
    return ok, f"error_budget_policy_present={ok}"

def p_w3_07():
    txt = (root / "docker/alert_rules.yml").read_text(encoding="utf-8")
    ok = "SessionAvailabilitySlowBurn" in txt
    return ok, f"has_SessionAvailabilitySlowBurn={ok}"

def p_w3_08():
    txt = (root / "docker/alertmanager.yml").read_text(encoding="utf-8")
    ok = "webhook_configs:" in txt or "email_configs:" in txt or "slack_configs:" in txt
    return ok, f"alertmanager_real_receivers={ok}"

def p_w3_09():
    txt = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    no_obsolete = "RECONCILIATION_SECRET_KEY" not in txt
    no_redis_prereq = "Redis 服务可用（DQ Monitor 需要）" not in txt
    return (no_obsolete and no_redis_prereq), f"no_obsolete_key={no_obsolete}, no_redis_prereq={no_redis_prereq}"

def p_w3_10():
    rules = [root / "docker/alert_rules.yml", root / "docker/alert_rules_ops.yml"]
    anchors = sorted(set(
        m.group(1)
        for rf in rules
        for m in re.finditer(r"docs/operations-guide\.md#([a-z0-9\-]+)", rf.read_text(encoding="utf-8"))
    ))
    ops = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    headings = set()
    for line in ops.splitlines():
        hm = re.match(r"^#+\s+(.+)$", line)
        if hm:
            slug = re.sub(r"[^\w\s-]", "", hm.group(1).lower()).strip()
            headings.add(re.sub(r"[\s]+", "-", slug))
        for am in re.finditer(r'id="([^"]+)"|name="([^"]+)"', line):
            headings.add(am.group(1) or am.group(2))
    missing = [a for a in anchors if a not in headings]
    return (len(anchors) >= 14 and len(missing) == 0), f"anchors={len(anchors)}, missing={len(missing)}"

def p_w3_11():
    p = root / "docs/architecture/ADR-0001-quasi-institutional-north-star.md"
    if not p.is_file():
        return False, "missing ADR-0001"
    txt = p.read_text(encoding="utf-8")
    ok = ("82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e" in txt) and ("DORA" in txt)
    return ok, f"adr_0001_valid={ok}"

ALL_PROBES = [
    ("W0-01", "QI-W0", "_StrictModel validate_assignment + live mutation block", p_w0_01),
    ("W0-02", "QI-W0", "_validate_live_safety requires risk.hard_limits.enabled", p_w0_02),
    ("W0-03", "QI-W0", "_validate_live_safety requires risk.exchange_health.enabled", p_w0_03),
    ("W0-04", "QI-W0", "_validate_live_safety requires non-empty state.audit_log_path", p_w0_04),
    ("W0-05", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in _OPERATIONAL_ENV_VARS (load_config safe)", p_w0_05),
    ("W0-06", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in SECRET_ENV_NAMES & no obsolete key", p_w0_06),
    ("W0-07", "QI-W0", "HashChainedAuditSink._resume_from_disk fail-closed verify_chain()", p_w0_07),
    ("W0-08", "QI-W0", "GatewayPreTradeGuard enforces price sanity/collar on reduce_only", p_w0_08),
    ("W0-09", "QI-W0", "AST dynamic-import gate allowlisting jsonable.py:85", p_w0_09),
    ("W0-10", "QI-W0", "Zero raw post-load execution.mode mutation in CLI/Web", p_w0_10),
    ("W1-01", "QI-W1", "compute_implementation_shortfall([]) -> INSUFFICIENT_SAMPLE + blocks_live", p_w1_01),
    ("W1-02", "QI-W1", "ISDiagnosticBand.INSUFFICIENT_SAMPLE declared in L0 tca_models", p_w1_02),
    ("W1-03", "QI-W1", "dsr.py:167 >= 0.95 aligned with promotion_fsm.py:135", p_w1_03),
    ("W1-04", "QI-W1", "validation_gate forwards non-Gaussian Lo DSR skew/kurtosis/returns", p_w1_04),
    ("W1-05", "QI-W1", "validation_gate Model-5 backtest includes slippage & funding/IS", p_w1_05),
    ("W1-06", "QI-W1", "require_implementation_shortfall wired in production caller", p_w1_06),
    ("W1-07", "QI-W1", "require_min_trl=True default + CSCV-PBO <= 0.25 gate", p_w1_07),
    ("W1-08", "QI-W1", "clean_ohlcv rejects non-causal fill_method='interpolate'", p_w1_08),
    ("W1-09", "QI-W1", "OpenInterestFeatures uses unit-pure OI (no mixed-unit spikes)", p_w1_09),
    ("W1-10", "QI-W1", "ml_ensemble._time_series_splits default purge_bars > 0", p_w1_10),
    ("W1-11", "QI-W1", "AIFactorStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_11),
    ("W1-12", "QI-W1", "MLEnsembleStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_12),
    ("W1-13", "QI-W1", "AITrainingPipeline drops tail NaN labels & requires real dag_hash", p_w1_13),
    ("W1-14", "QI-W1", "CLI ai train/register uses CanonicalPipeline + saves signed manifest", p_w1_14),
    ("W1-15", "QI-W1", "ModelArtifactLoader require_hmac=True + unwraps Pipeline/CalibratedClassifierCV", p_w1_15),
    ("W1-16", "QI-W1", "EsmaRecalibrationGuard + behavioral ml_test_score_gate > 3.5", p_w1_16),
    ("W2-01", "QI-W2", "PendingReservationLedger + SleeveRegistry + CVaRConstraintRepairer", p_w2_01),
    ("W2-02", "QI-W2", "RiskEngine uses typed SleeveRegistry (no substring _infer_sleeve)", p_w2_02),
    ("W2-03", "QI-W2", "TradingSession per-sleeve/symbol soft risk pause isolation", p_w2_03),
    ("W2-04", "QI-W2", "ModelRegistry require_human_approval=True & enforces STAGE_1_CONFORMANCE", p_w2_04),
    ("W2-05", "QI-W2", "DualHumanApproval + BlueGreenHandoverPlan + HysteresisRollbackPolicy in promotion_governance.py & weak sig rejected", p_w2_05),
    ("W2-06", "QI-W2", "Quasi-Inst 28d shadow soak + ML Test Score floor >= 3.5", p_w2_06),
    ("W2-07", "QI-W2", "SqliteOrderWal & HashChainedAuditSink auto-wired in TradingSession", p_w2_07),
    ("W2-08", "QI-W2", "check_clock_drift + probe_half_open + reconcile_wal_inflight prod callers", p_w2_08),
    ("W2-09", "QI-W2", "retire_on_rollback wired in production caller", p_w2_09),
    ("W2-10", "QI-W2", "replay.py wires ReplayClock + DeterministicIdProvider + deterministic_replay", p_w2_10),
    ("W2-11", "QI-W2", "RTS 6 machine-readable quantflow/config/algo_inventory.yaml", p_w2_11),
    ("W3-01", "QI-W3", "Signal-Trust bridge translating confidence_interval/top_attributions", p_w3_01),
    ("W3-02", "QI-W3", "use-session-stream.ts exponential-backoff SSE reconnect loop", p_w3_02),
    ("W3-03", "QI-W3", "StationHistoryStore rolling 30d override window + fsync + fail-closed chain", p_w3_03),
    ("W3-04", "QI-W3", "override_rate_provider wired into live TradingSession/SessionManager", p_w3_04),
    ("W3-05", "QI-W3", "web/app.py pre-start what_if_session + authenticated operator_id", p_w3_05),
    ("W3-06", "QI-W3", "ErrorBudgetPolicy 3-tier rolling 28/30d release freeze", p_w3_06),
    ("W3-07", "QI-W3", "docker/alert_rules.yml defines SessionAvailabilitySlowBurn", p_w3_07),
    ("W3-08", "QI-W3", "docker/alertmanager.yml configures real webhook/alert receivers", p_w3_08),
    ("W3-09", "QI-W3", "docs/operations-guide.md scrubs RECONCILIATION_SECRET_KEY & Redis prereq", p_w3_09),
    ("W3-10", "QI-W3", "14/14 alert runbook_url #anchors resolve in docs/operations-guide.md", p_w3_10),
    ("W3-11", "QI-W3", "docs/architecture/ADR-0001-quasi-institutional-north-star.md present", p_w3_11),
]

selected = [p for p in ALL_PROBES if wave_filter == "ALL" or p[1] == wave_filter]
results = [run_probe(pid, w, d, fn) for pid, w, d, fn in selected]
passed_n = sum(1 for r in results if r["passed"])
failed_n = len(results) - passed_n

if mode == "baseline":
    # In baseline mode on clean HEAD bf6df47, EVERY selected probe MUST fail (0 false-passes)
    false_passes = [r["id"] for r in results if r["passed"]]
    ok = len(false_passes) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "confirmed_red_on_head": failed_n,
        "false_passes": false_passes,
        "status": "PASS_BASELINE" if ok else "FAIL_BASELINE_FALSE_PASS",
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
else:
    failing = [{"id": r["id"], "detail": r["detail"]} for r in results if not r["passed"]]
    ok = len(failing) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "passed": passed_n,
        "failed": failed_n,
        "status": "PASS_ENFORCE" if ok else "FAIL_ENFORCE",
        "failing": failing,
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
'@
python -c $guardBPy $Mode $Wave
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

### 4. Full Lint, Strict Mypy & Dual 100% Branch Coverage
```powershell
$ErrorActionPreference = 'Stop'
python -m ruff format --check quantflow tests scripts
python -m ruff check quantflow tests scripts
python -m mypy quantflow tests
python -m pytest --no-cov tests/unit/test_qi_w2_portfolio_canary_replay.py tests/unit/test_paper_replay.py tests/unit/test_w3_pr6_promotion_fsm_and_ml_score.py
python -m pytest tests --cov=quantflow --cov-branch --cov-fail-under=100
```

### 5. Independent Cross-Provider Dual-Verdict (Claude Host: agy + codex)
```powershell
$ErrorActionPreference = 'Stop'
$CodePrompt = 'Read-only independent code-diff audit for QI-W2 (qi-w2-portfolio-canary-replay): verify 6-layer DAG (L0..L8), zero bypasses of live safety/redaction/audit/TCA/ML contracts, zero modification of the 8 user non-touch paths or 5 ADR-0001 frozen research docs. Return PASS/FAIL with file:line evidence.'
$TestPrompt = 'Read-only independent test & anti-Goodhart audit for QI-W2 (qi-w2-portfolio-canary-replay): verify zero empty-assertion or assert-True-only tests, zero pragma/type-ignore/noqa creep, real behavioral coverage of W2-01..W2-11 (11 probes), and 100% branch coverage integrity. Return PASS/FAIL with file:line evidence.'
evolve agent exec $CodePrompt --to agy --mode analysis --model gemini-helium-xhigh
evolve agent exec $TestPrompt --to codex --mode analysis
```

## Stop-Loss Escape Valves
- **3-Strike Limit**: Max 3 fix cycles on any single failing check; after 3 strikes, STOP and output `ESCALATE: <root cause>` without mutating forbidden files.
- **Spec Conflict**: If any requirement contradicts live source contracts or frozen ADR-0001 hashes, STOP immediately and escalate.
- **Turn/Cost Cap**: Hard cap 20 tool turns per goal slice; emit structured blocker summary if exceeded.
````

##### `QI-W2` × Codex（`Goal / Context / Constraints / Done when` + Worktree + 零自审 `agy + claude`）

````markdown
Goal:
Wave QI-W2: Multi-Sleeve Capital, CVaR Repair, 4-Stage Canary Promotion FSM & Deterministic OMS/Replay Wiring (qi-w2-portfolio-canary-replay) — Deliver Quasi-Institutional portfolio capital governance and non-bypassable canary lifecycle: typed PendingReservationLedger + SleeveRegistry + CVaRConstraintRepairer, per-sleeve/symbol risk pause isolation, strict 4-stage PromotionGateFSM (no STAGE_1_CONFORMANCE skip, 28-56d shadow soak, ML Test Score >=3.5, DualHumanApproval cryptographic sign-off, Blue/Green handover & hysteresis rollback), auto-wired WAL/Audit/clock-drift/probe_half_open/reconcile_wal_inflight/retire_on_rollback in production TradingSession, Replay-as-Runtime-Mode determinism in replay.py, and RTS 6 algo_inventory.yaml.

Context:
- Repo: `C:\Users\niko\Desktop\dev\Intelligent-Trading-System` (HEAD `bf6df47`, QuantFlow `v0.12.0` / Station `v0.5.0`, Quasi-Institutional / Small-Quant-Team Edition).
- Execute inside an isolated Git worktree (`git worktree add ../its-qi-w2 -b qi/qi-w2` or `evolve agent worktree`) and finish with native `/review` PLUS cross-provider Dual-Verdict (`agy` + `claude` — strictly ZERO self-review).
- Owned In-Scope Files: `quantflow/common/portfolio_governance.py, quantflow/common/promotion_governance.py, quantflow/signal/risk_engine.py, quantflow/signal/portfolio.py, quantflow/signal/book_risk_budget.py, quantflow/strategy/validation/promotion_fsm.py, quantflow/strategy/model_registry.py, quantflow/trading/session.py, quantflow/trading/replay.py, quantflow/config/default.yaml, quantflow/config/algo_inventory.yaml, tests/unit/test_qi_w2_portfolio_canary_replay.py`
- Wave Goals (QI-W2):
- **G1**: Implement PendingReservationLedger, typed SleeveRegistry, CVaRConstraintRepairer, and per-sleeve risk pause isolation | Done when: RiskEngine uses typed SleeveRegistry (removing substring _infer_sleeve), PendingReservationLedger tracks cross-symbol/cross-sleeve notional, CVaRConstraintRepairer repairs over-limit intents, and sibling sleeves are isolated from single-symbol funding pauses
- **G2**: Harden 4-stage PromotionGateFSM with STAGE_1_CONFORMANCE enforcement, 28-56d soak, cryptographic DualHumanApproval, and Blue/Green hysteresis rollback | Done when: ModelRegistry defaults require_human_approval=True, transitions register() into STAGE_1_CONFORMANCE, DualHumanApproval verifies two distinct HMAC signatures (rejecting .strip() stubs), min_paper_days>=28.0, min_score_floor>=3.5, and retire_on_rollback has live production caller
- **G3**: Auto-wire WAL, HashChainedAuditSink, clock drift, half-open exchange probe, WAL reconciliation, and deterministic Replay-as-Runtime-Mode | Done when: TradingSession auto-wires SqliteOrderWal, HashChainedAuditSink, check_clock_drift, probe_half_open, and reconcile_wal_inflight; replay.py wires ReplayClock, DeterministicIdProvider, and deterministic_replay=True with bit-for-bit reproducibility
- **G4**: Publish machine-readable RTS 6 Algorithm Inventory and close QI-W2 full-suite 100% branch coverage | Done when: quantflow/config/algo_inventory.yaml declares owner/operator/venue/strategy_version/risk_limits/status for all active strategies and full suite passes 100% branch coverage

Constraints:
- STRICT DO-NOT-TOUCH: 8 uncommitted user paths (`AGENTS.md`, deleted `CLAUDE.md`, `scripts/kol_*.ps1`, `.codegraph/`, `wiki/`) and 5 ADR-0001 frozen research docs (`README.md`, `Candidate-Baseline-(0, 3, 4, 5).md`).
- Zero upward `LAYER_RANK` imports (`L0..L8`), zero unallowlisted dynamic imports (`jsonable.py:85` sole allowlist), `pragma <= 27`, `type: ignore <= 3`, `noqa <= 4`, zero empty-assertion tests in touched/`test_qi_*.py` files.
- Never run subset pytest with `--cov=quantflow --cov-fail-under=100` (use `--no-cov` on subsets, full `--cov=quantflow --cov-branch --cov-fail-under=100` on full `tests`).
- Stop-Loss Escape Valves: max 3 repair retries per gate, immediate halt on spec conflict or non-touch boundary collision, max 20 turns per slice.

Done when:
1. All wave goals `G1..G4` are implemented with clean diffs verified via native `/review`.
2. Self-contained Guard A exits `0`:
```powershell
$ErrorActionPreference = 'Stop'
$guardAPy = @'
import ast, hashlib, json, subprocess, sys
from pathlib import Path

root = Path.cwd()
errors = []

# 1. Code hygiene ratchets (exact HEAD bf6df47 ceilings: pragma<=27, type:ignore<=3, noqa<=4)
pragma_count = 0
type_ignore_count = 0
noqa_count = 0
bad_dyn_imports = []
ALLOWED_DYN = {("quantflow/common/jsonable.py", 85)}

for py_file in sorted((root / "quantflow").rglob("*.py")):
    rel = py_file.relative_to(root).as_posix()
    txt = py_file.read_text(encoding="utf-8")
    for line in txt.splitlines():
        if "# pragma:" in line:
            pragma_count += 1
        if "# type: ignore" in line:
            type_ignore_count += 1
        if "# noqa" in line:
            noqa_count += 1
    tree = ast.parse(txt, filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fn = node.func
            is_dyn = (
                (isinstance(fn, ast.Attribute) and fn.attr == "import_module")
                or (isinstance(fn, ast.Name) and fn.id == "__import__")
            )
            if is_dyn and (rel, node.lineno) not in ALLOWED_DYN:
                bad_dyn_imports.append(f"{rel}:{node.lineno}")

if pragma_count > 27:
    errors.append(f"pragma ratchet exceeded: {pragma_count} > 27")
if type_ignore_count > 3:
    errors.append(f"type:ignore ratchet exceeded: {type_ignore_count} > 3")
if noqa_count > 4:
    errors.append(f"noqa ratchet exceeded: {noqa_count} > 4")
if bad_dyn_imports:
    errors.append(f"unallowlisted dynamic imports in quantflow/: {bad_dyn_imports}")

# 2. Frontend real-stack & stale-path guard (JSON key check — zero 'echarts' substring collision on recharts)
pkg = json.loads((root / "frontend/package.json").read_text(encoding="utf-8"))
all_deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
if "echarts" in all_deps:
    errors.append("forbidden echarts dependency detected in frontend/package.json")
for required_dep in ("recharts", "lightweight-charts", "@radix-ui/react-dialog"):
    if required_dep not in all_deps:
        errors.append(f"missing verified real frontend dep: {required_dep}")
if (root / "frontend/src/lib/station-types.ts").exists():
    errors.append("stale frontend/src/lib/station-types.ts must not exist; use generated/api-types.ts")
for gen_path in (
    "frontend/src/lib/generated/api-types.ts",
    "frontend/src/lib/generated/station-openapi.json",
):
    if not (root / gen_path).is_file():
        errors.append(f"missing generated OpenAPI/TS artifact: {gen_path}")

# 3. ADR-0001 5/5 frozen research baseline docs (full 64-hex SHA-256 locks)
frozen_docs = {
    "docs/research/README.md": "82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e",
    "docs/research/Candidate-Baseline-0.md": "f61b6aacea4eff2c3a3c89ca34ab3ebd6edde5140d823cf8dff80dc73da27c7f",
    "docs/research/Candidate-Baseline-3.md": "c0321e6df0ca5c97e2b9d0fd29ef7ec5ff219ec46cd490338f1e7fa67d24db2f",
    "docs/research/Candidate-Baseline-4.md": "89eb029e20ade478b14d697235764fb794b31b75bc8fa7885a46c0c027a81e8b",
    "docs/research/Candidate-Baseline-5.md": "bb9168b207c73ba2376df83334388b5ee326481a8b348d494266d1443ea7c265",
}
for rel, expected_sha in frozen_docs.items():
    p = root / rel
    if not p.is_file():
        errors.append(f"frozen doc missing: {rel}")
    else:
        actual_sha = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual_sha != expected_sha:
            errors.append(f"frozen doc mutated: {rel} actual={actual_sha} expected={expected_sha}")

# 4. 8/8 uncommitted user non-touch paths (tracked diff SHA-256 + staged check + untracked listing SHA-256)
tracked6 = [
    "AGENTS.md",
    "CLAUDE.md",
    "scripts/kol_export_loop.ps1",
    "scripts/kol_near_realtime_tick.ps1",
    "scripts/kol_notify_watch_folder.ps1",
    "scripts/kol_on_notify_pull.ps1",
]
nontouch_prefixes = tuple(tracked6) + (".codegraph/", "wiki/")
diff_bytes = subprocess.check_output(["git", "diff", "HEAD", "--", *tracked6])
diff_sha = hashlib.sha256(diff_bytes).hexdigest()
if diff_sha != "4b932b6b194ae97c116a79392792f8ddbace47d33beed596c090a98d834de2d9":
    errors.append(f"tracked user non-touch paths modified: sha256={diff_sha}")

staged = subprocess.check_output(["git", "diff", "--cached", "--name-only"], text=True).splitlines()
staged_hits = [s for s in staged if s in tracked6 or s.startswith((".codegraph/", "wiki/"))]
if staged_hits:
    errors.append(f"user non-touch paths staged in git index: {staged_hits}")

for dir_name, expected_list_sha in (
    (".codegraph", "0accd700b90b4d2265574f8164f9f0af4f5726ce3e981e535de6c547b08d0553"),
    ("wiki", "a33f9f9ae8e2672d7cc7024ab6d8bc70454efb263dd4dd00c6103b48c3f5382b"),
):
    dp = root / dir_name
    entries = []
    if dp.exists():
        for child in sorted(dp.rglob("*")):
            if child.is_file():
                entries.append(f"{child.relative_to(root).as_posix()}|{child.stat().st_size}")
    actual_list_sha = hashlib.sha256("\n".join(entries).encode("utf-8")).hexdigest()
    if actual_list_sha != expected_list_sha:
        errors.append(f"untracked user dir mutated: {dir_name} sha256={actual_list_sha}")

# 5. Dual empty-assertion & assert-True-only anti-Goodhart test armor
porcelain_lines = subprocess.check_output(["git", "status", "--porcelain"], text=True).splitlines()
touched_test_files = set()
for pl in porcelain_lines:
    if len(pl) > 3:
        candidate = pl[3:].strip().split(" -> ")[-1].replace("\\", "/")
        if candidate.startswith("tests/") and candidate.endswith(".py"):
            touched_test_files.add(candidate)

global_no_assert = 0
assert_true_only = []
strict_violations = []

for test_file in sorted((root / "tests").rglob("*.py")):
    rel = test_file.relative_to(root).as_posix()
    is_strict_file = rel in touched_test_files or test_file.name.startswith("test_qi_")
    tree = ast.parse(test_file.read_text(encoding="utf-8"), filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            asserts = [n for n in ast.walk(node) if isinstance(n, ast.Assert)]
            check_calls = [
                n for n in ast.walk(node)
                if isinstance(n, ast.Call) and (
                    (isinstance(n.func, ast.Attribute) and ("assert" in n.func.attr.lower() or n.func.attr in ("raises", "warns", "fail", "skip", "xfail")))
                    or (isinstance(n.func, ast.Name) and ("assert" in n.func.id.lower() or n.func.id in ("raises", "warns", "fail", "skip", "xfail")))
                )
            ]
            if asserts and not check_calls and all(
                isinstance(a.test, ast.Constant) and a.test.value is True for a in asserts
            ):
                assert_true_only.append(f"{rel}:{node.lineno}:{node.name}")
            if not asserts and not check_calls:
                global_no_assert += 1
                if is_strict_file:
                    strict_violations.append(f"{rel}:{node.lineno}:{node.name}")

if assert_true_only:
    errors.append(f"assert-True-only tests forbidden: {assert_true_only}")
if strict_violations:
    errors.append(f"zero-assertion tests in touched/test_qi_* files: {strict_violations}")
if global_no_assert > 84:
    errors.append(f"global no_assert test ratchet exceeded: {global_no_assert} > 84 (HEAD bf6df47 baseline)")

summary = {
    "guard": "GUARD_A",
    "status": "PASS" if not errors else "FAIL",
    "pragma": pragma_count,
    "type_ignore": type_ignore_count,
    "noqa": noqa_count,
    "global_no_assert": global_no_assert,
    "assert_true_only": len(assert_true_only),
    "frozen_docs_verified": len(frozen_docs),
    "nontouch_paths_verified": 8,
    "errors": errors,
}
print(json.dumps(summary, ensure_ascii=False))
sys.exit(0 if not errors else 1)
'@
python -c $guardAPy
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```
3. Self-contained Guard B (QI-W2: W2-01..W2-11 (11 probes)) exits `0`:
```powershell
$ErrorActionPreference = 'Stop'
$Wave = 'QI-W2'
$Mode = 'enforce'
$guardBPy = @'
import ast, inspect, json, math, os, re, sys, tempfile
from pathlib import Path

mode = sys.argv[1] if len(sys.argv) > 1 else "enforce"
wave_filter = sys.argv[2] if len(sys.argv) > 2 else "ALL"
root = Path.cwd()

def parse_file(rel: str) -> ast.Module:
    p = root / rel
    return ast.parse(p.read_text(encoding="utf-8"), filename=rel)

def calls_outside_def(rel: str, target_name: str, *, within_func: str | None = None) -> int:
    p = root / rel
    if not p.is_file():
        return 0
    tree = parse_file(rel)
    scope_nodes = [tree]
    if within_func is not None:
        scope_nodes = [
            n for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == within_func
        ]
    count = 0
    for scope in scope_nodes:
        for node in ast.walk(scope):
            if isinstance(node, ast.Call):
                fn = node.func
                if isinstance(fn, ast.Name) and fn.id == target_name:
                    count += 1
                elif isinstance(fn, ast.Attribute) and fn.attr == target_name:
                    count += 1
    return count

def run_probe(pid: str, wave: str, desc: str, fn):
    try:
        ok, detail = fn()
    except Exception as exc:
        ok, detail = False, f"{type(exc).__name__}: {exc}"
    return {"id": pid, "wave": wave, "desc": desc, "passed": bool(ok), "detail": str(detail)}

# ---------------- QI-W0 Probes (10) ----------------
def p_w0_01():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig, _StrictModel
    va = bool(_StrictModel.model_config.get("validate_assignment", False))
    cfg = AppConfig()
    blocked = False
    try:
        cfg.execution.mode = "live"
    except (ValidationError, ValueError):
        blocked = True
    return (va and blocked), f"validate_assignment={va}, live_mutation_blocked={blocked}"

def p_w0_02():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": False}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.hard_limits.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_03():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": False}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.exchange_health.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_04():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": ""},
        )
        return False, "accepted live mode with empty state.audit_log_path"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_05():
    from quantflow.common.config import _OPERATIONAL_ENV_VARS, load_config
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        cfg = load_config()
        in_ops = "QUANTFLOW_ARTIFACT_HMAC_KEY" in _OPERATIONAL_ENV_VARS
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in _OPERATIONAL_ENV_VARS
        return (cfg is not None and in_ops and no_obsolete), f"in_ops={in_ops}, no_obsolete={no_obsolete}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_06():
    from quantflow.common.redaction import SECRET_ENV_NAMES, redact_secrets
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        in_names = "QUANTFLOW_ARTIFACT_HMAC_KEY" in SECRET_ENV_NAMES
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in SECRET_ENV_NAMES
        scrubbed = "qf-probe-hmac-secret-999" not in redact_secrets("err: qf-probe-hmac-secret-999")
        return (in_names and no_obsolete and scrubbed), f"in_names={in_names}, no_obsolete={no_obsolete}, scrubbed={scrubbed}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_07():
    from quantflow.common.audit import HashChainedAuditSink
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "audit.jsonl"
        sink = HashChainedAuditSink(p, hmac_secret="")
        sink.record(decision="ALLOW", reason="ok", symbol="BTC/USDT")
        raw = p.read_text(encoding="utf-8").replace("ALLOW", "TAMPERED")
        p.write_text(raw, encoding="utf-8")
        try:
            HashChainedAuditSink(p, hmac_secret="")
            return False, "_resume_from_disk accepted tampered audit chain without verify_chain()"
        except (ValueError, RuntimeError) as exc:
            return True, f"fail-closed on tampered chain: {exc}"

def p_w0_08():
    from quantflow.common.pretrade import HardRiskLimits, PreTradeCheckRequest
    from quantflow.execution.pretrade_guard import GatewayPreTradeGuard
    guard = GatewayPreTradeGuard(HardRiskLimits(enabled=True, price_collar_pct=0.05))
    dec = guard.check(PreTradeCheckRequest(
        symbol="BTC/USDT", side="sell", quantity=1.0, price=1.0, reference_price=100000.0, reduce_only=True
    ))
    return (not dec.allowed), f"reduce_only extreme collar allowed={dec.allowed}, code={dec.code}"

def p_w0_09():
    txt = (root / "tests/unit/test_architecture_layers.py").read_text(encoding="utf-8")
    ok = ("import_module" in txt) and ("__import__" in txt) and ("jsonable.py" in txt)
    return ok, f"dynamic_import_ast_gate_with_jsonable_allowlist={ok}"

def p_w0_10():
    def has_raw_mode_assign(rel: str) -> bool:
        tree = parse_file(rel)
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Attribute) and t.attr == "mode" and isinstance(t.value, ast.Attribute) and t.value.attr == "execution":
                        return True
        return False
    cli_bad = has_raw_mode_assign("quantflow/cli/main.py")
    web_bad = has_raw_mode_assign("quantflow/web/session_manager.py")
    return (not cli_bad and not web_bad), f"cli_raw_mode_assign={cli_bad}, web_raw_mode_assign={web_bad}"

# ---------------- QI-W1 Probes (16) ----------------
def p_w1_01():
    from quantflow.strategy.research.tca_is import compute_implementation_shortfall
    rep = compute_implementation_shortfall([])
    ok = (rep.diagnostic_band.value == "insufficient_sample") and (rep.blocks_live_promotion is True)
    return ok, f"band={rep.diagnostic_band.value}, blocks={rep.blocks_live_promotion}"

def p_w1_02():
    from quantflow.common.tca_models import ISDiagnosticBand
    ok = hasattr(ISDiagnosticBand, "INSUFFICIENT_SAMPLE")
    return ok, f"has_INSUFFICIENT_SAMPLE={ok}"

def p_w1_03():
    src = (root / "quantflow/strategy/validation/dsr.py").read_text(encoding="utf-8")
    ok = ('"passed": dsr >= 0.95' in src) or ("dsr >= 0.95" in src)
    return ok, f"dsr_ge_095_aligned={ok}"

def p_w1_04():
    tree = parse_file("quantflow/strategy/validation/gate.py")
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    forwards = any(k in src for k in ('"skew"', '"excess_kurtosis"', '"kurtosis"', '"returns"'))
    return forwards, f"gate_forwards_non_gaussian_dsr_moments={forwards}"

def p_w1_05():
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    m = re.search(r"BacktestEngine\(\)\.run_backtest\((.*?)\)", src, re.S)
    call_txt = m.group(1) if m else ""
    ok = ("slippage=" in call_txt) and ("funding" in call_txt or "funding_rate" in src)
    return ok, f"model5_backtest_args={call_txt.strip()[:80]}"

def p_w1_06():
    c1 = calls_outside_def("quantflow/strategy/validation/cost_fidelity.py", "require_implementation_shortfall")
    c2 = calls_outside_def("quantflow/strategy/model_registry.py", "require_implementation_shortfall")
    ok = (c1 + c2) >= 1
    return ok, f"prod_calls_cost_fidelity={c1}, model_registry={c2}"

def p_w1_07():
    from quantflow.strategy.validation.gate import validation_gate
    sig = inspect.signature(validation_gate)
    req_min = sig.parameters["require_min_trl"].default is True
    pbo_src = (root / "quantflow/strategy/validation/pbo.py").read_text(encoding="utf-8")
    pbo_param = ("pbo_ceiling" in pbo_src) or ("pbo < 0.25" in pbo_src) or ("pbo <= 0.25" in pbo_src)
    return (req_min and pbo_param), f"require_min_trl_default={req_min}, pbo_25_gate={pbo_param}"

def p_w1_08():
    import pandas as pd
    from quantflow.data.cleaner import clean_ohlcv
    df = pd.DataFrame({
        "timestamp": [1700000000000, 1700003600000, 1700007200000],
        "open": [100.0, float("nan"), 102.0],
        "high": [101.0, float("nan"), 103.0],
        "low": [99.0, float("nan"), 101.0],
        "close": [100.0, float("nan"), 102.0],
        "volume": [10.0, 10.0, 10.0],
    })
    try:
        clean_ohlcv(df, fill_method="interpolate", validate_no_future_leak=False)
        return False, "clean_ohlcv permitted non-causal fill_method='interpolate'"
    except Exception as exc:
        return True, f"rejected interpolate: {type(exc).__name__}"

def p_w1_09():
    import pandas as pd
    from quantflow.indicators.meta_features import OpenInterestFeatures
    oi = pd.DataFrame({
        "timestamp": [1000, 2000, 3000],
        "open_interest": [100.0, 1000000.0, 100.0],
        "open_interest_usd": [1000000.0, 1000000.0, 1000000.0],
        "oi_usd": [1000000.0, 1000000.0, 1000000.0],
    })
    out = OpenInterestFeatures().compute(oi)
    chg = float(out["oi_change_1"].iloc[1])
    ok = math.isfinite(chg) and abs(chg) < 1e-9
    return ok, f"unit_pure_oi_change_1={chg}"

def p_w1_10():
    from quantflow.strategy.templates.ml_ensemble import _time_series_splits
    default_purge = inspect.signature(_time_series_splits).parameters["purge_bars"].default
    ok = isinstance(default_purge, int) and default_purge > 0
    return ok, f"_time_series_splits default purge_bars={default_purge}"

def p_w1_11():
    c = calls_outside_def("quantflow/strategy/templates/ai_factor_strategy.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ai_factor.on_bar evaluate_drift ast.Call count={c}"

def p_w1_12():
    c = calls_outside_def("quantflow/strategy/templates/ml_ensemble.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ml_ensemble.on_bar evaluate_drift ast.Call count={c}"

def p_w1_13():
    src = (root / "quantflow/strategy/ai_training.py").read_text(encoding="utf-8")
    no_nan_zero = "np.where(np.isnan(y), 0, y)" not in src
    no_shape_fallback = "dag_hash = pipeline_dag_hash or f_hash" not in src
    return (no_nan_zero and no_shape_fallback), f"no_nan_zero={no_nan_zero}, no_shape_fallback={no_shape_fallback}"

def p_w1_14():
    src = (root / "quantflow/cli/main.py").read_text(encoding="utf-8")
    uses_canon = "DefaultCanonicalFeaturePipeline" in src
    passes_art = "artifact_dir=" in src
    passes_manifest = "artifact_manifest=" in src
    return (uses_canon and passes_art and passes_manifest), f"canon={uses_canon}, artifact_dir={passes_art}, manifest={passes_manifest}"

def p_w1_15():
    import numpy as np
    import pandas as pd
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
    from quantflow.strategy.model_artifact import ModelArtifactLoader, compute_local_attributions
    req_default = inspect.signature(ModelArtifactLoader.__init__).parameters["require_hmac"].default is True
    X = pd.DataFrame({"f1": np.linspace(-2, 2, 40), "f2": np.sin(np.linspace(0, 6, 40))})
    y = (X["f1"] > 0).astype(int)
    pipe = Pipeline([("s", StandardScaler()), ("clf", LogisticRegression())]).fit(X, y)
    cal = CalibratedClassifierCV(LogisticRegression(), cv=3).fit(X, y)
    row = pd.Series({"f1": 1.5, "f2": 0.5})
    a_pipe = compute_local_attributions(pipe, row, ["f1", "f2"], top_k=2)
    a_cal = compute_local_attributions(cal, row, ["f1", "f2"], top_k=2)
    unwrapped_pipe = any(abs(a.contribution - a.value) > 1e-6 for a in a_pipe)
    unwrapped_cal = any(abs(a.contribution - a.value) > 1e-6 for a in a_cal)
    return (req_default and unwrapped_pipe and unwrapped_cal), f"require_hmac={req_default}, pipe={unwrapped_pipe}, cal={unwrapped_cal}"

def p_w1_16():
    has_esma = (root / "quantflow/common/ml_governance.py").is_file() or (
        "EsmaRecalibrationGuard" in (root / "quantflow/strategy/drift_monitor.py").read_text(encoding="utf-8")
    )
    gate_src = (root / "scripts/ml_test_score_gate.py").read_text(encoding="utf-8")
    no_def_test_grep = '"def test_"' not in gate_src
    raised_floor = ("min_score: float = 3.5" in gate_src) or ("default=3.5" in gate_src)
    return (has_esma and no_def_test_grep and raised_floor), f"esma={has_esma}, no_def_test={no_def_test_grep}, floor_3_5={raised_floor}"

# ---------------- QI-W2 Probes (11) ----------------
def p_w2_01():
    p = root / "quantflow/common/portfolio_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/portfolio_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(sym in txt for sym in ("PendingReservationLedger", "SleeveRegistry", "CVaRConstraintRepairer"))
    return ok, f"portfolio_governance_symbols={ok}"

def p_w2_02():
    src = (root / "quantflow/signal/risk_engine.py").read_text(encoding="utf-8")
    ok = ("SleeveRegistry" in src) and ("def _infer_sleeve(" not in src)
    return ok, f"typed_sleeve_registry_wired={ok}"

def p_w2_03():
    src = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    ok = ("if self._risk_pauses.is_paused:" not in src) and ("is_paused_for" in src or "sleeve" in src.lower())
    return ok, f"per_sleeve_pause_isolation={ok}"

def p_w2_04():
    from quantflow.strategy.model_registry import ModelRegistry
    req_h = inspect.signature(ModelRegistry.__init__).parameters["require_human_approval"].default is True
    src = (root / "quantflow/strategy/model_registry.py").read_text(encoding="utf-8")
    no_skip_s1 = '"promotion_stage": PromotionStage.STAGE_1_CONFORMANCE.value' in src
    return (req_h and no_skip_s1), f"require_human_approval={req_h}, enforces_stage_1={no_skip_s1}"

def p_w2_05():
    from quantflow.strategy.validation.promotion_fsm import HumanLiveApproval
    pg = root / "quantflow/common/promotion_governance.py"
    required_syms = ("DualHumanApproval", "BlueGreenHandoverPlan", "HysteresisRollbackPolicy")
    found_syms = set()
    if pg.is_file():
        pg_tree = parse_file("quantflow/common/promotion_governance.py")
        found_syms = {
            n.name for n in ast.walk(pg_tree)
            if isinstance(n, (ast.ClassDef, ast.FunctionDef))
        }
    missing_syms = [s for s in required_syms if s not in found_syms]
    has_gov_symbols = pg.is_file() and not missing_syms
    weak = HumanLiveApproval(approved_by="alice", approval_signature="ok", notional_cap_usd=1000.0)
    rejects_weak = len(weak.validate()) > 0
    return (has_gov_symbols and rejects_weak), (
        f"promotion_governance={pg.is_file()}, missing_syms={missing_syms}, rejects_weak_sig={rejects_weak}"
    )

def p_w2_06():
    from quantflow.common.config import PaperReadinessConfig
    from quantflow.strategy.validation.promotion_fsm import PromotionGateFSM
    days_ok = PaperReadinessConfig().min_paper_days >= 28.0
    floor = inspect.signature(PromotionGateFSM.evaluate_stage_1_to_2).parameters["min_score_floor"].default
    floor_ok = float(floor) >= 3.5
    return (days_ok and floor_ok), f"min_paper_days={PaperReadinessConfig().min_paper_days}, min_score_floor={floor}"

def p_w2_07():
    c_wal = calls_outside_def("quantflow/trading/session.py", "SqliteOrderWal")
    c_aud = calls_outside_def("quantflow/trading/session.py", "HashChainedAuditSink")
    return (c_wal >= 1 and c_aud >= 1), f"session_calls SqliteOrderWal={c_wal}, HashChainedAuditSink={c_aud}"

def p_w2_08():
    c_clk = calls_outside_def("quantflow/trading/session.py", "check_clock_drift")
    c_prb = calls_outside_def("quantflow/trading/session.py", "probe_half_open") + calls_outside_def("quantflow/execution/engine.py", "probe_half_open")
    c_rec = calls_outside_def("quantflow/trading/session.py", "reconcile_wal_inflight")
    return (c_clk >= 1 and c_prb >= 1 and c_rec >= 1), f"clock={c_clk}, probe={c_prb}, wal_recon={c_rec}"

def p_w2_09():
    total = sum(
        calls_outside_def(p.relative_to(root).as_posix(), "retire_on_rollback")
        for p in sorted((root / "quantflow").rglob("*.py"))
    )
    return total >= 1, f"prod_calls_retire_on_rollback={total}"

def p_w2_10():
    src = (root / "quantflow/trading/replay.py").read_text(encoding="utf-8")
    ok = ("ReplayClock" in src) and ("DeterministicIdProvider" in src) and ("deterministic_replay=True" in src)
    return ok, f"replay_deterministic_wiring={ok}"

def p_w2_11():
    p = root / "quantflow/config/algo_inventory.yaml"
    if not p.is_file():
        return False, "missing quantflow/config/algo_inventory.yaml"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("owner", "operator", "venue", "strategy_version", "risk_limits", "status"))
    return ok, f"algo_inventory_valid={ok}"

# ---------------- QI-W3 Probes (11) ----------------
def p_w3_01():
    has_bridge = (root / "quantflow/common/signal_trust_bridge.py").is_file()
    sm_src = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    wired = ("confidence_lower" in sm_src) and ("factor_attributions" in sm_src)
    return (has_bridge and wired), f"bridge_file={has_bridge}, session_manager_wired={wired}"

def p_w3_02():
    src = (root / "frontend/src/hooks/use-session-stream.ts").read_text(encoding="utf-8")
    ok = ("setTimeout" in src) and ("backoff" in src.lower() or "retry" in src.lower() or "reconnect" in src.lower())
    return ok, f"sse_reconnect_loop={ok}"

def p_w3_03():
    src = (root / "quantflow/web/history.py").read_text(encoding="utf-8")
    has_30d = ("timedelta(days=30)" in src) or ("window_days" in src)
    has_fsync = "os.fsync" in src
    fail_closed_chain = ("if not chain_valid:" in src)
    return (has_30d and has_fsync and fail_closed_chain), f"30d={has_30d}, fsync={has_fsync}, fail_closed={fail_closed_chain}"

def p_w3_04():
    s1 = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    s2 = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    ok = ("override_rate_provider=" in s1) or ("override_rate_provider=" in s2)
    return ok, f"live_override_rate_provider_wired={ok}"

def p_w3_05():
    src = (root / "quantflow/web/app.py").read_text(encoding="utf-8")
    c_wi = calls_outside_def("quantflow/web/app.py", "what_if_session", within_func="_session_start")
    has_op = "operator_id" in src
    return (c_wi >= 1 and has_op), f"start_what_if_calls={c_wi}, operator_id_bound={has_op}"

def p_w3_06():
    p = root / "quantflow/common/sre_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/sre_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("ErrorBudgetPolicy", "ErrorBudgetTier", "FREEZE", "DUAL_REVIEW"))
    return ok, f"error_budget_policy_present={ok}"

def p_w3_07():
    txt = (root / "docker/alert_rules.yml").read_text(encoding="utf-8")
    ok = "SessionAvailabilitySlowBurn" in txt
    return ok, f"has_SessionAvailabilitySlowBurn={ok}"

def p_w3_08():
    txt = (root / "docker/alertmanager.yml").read_text(encoding="utf-8")
    ok = "webhook_configs:" in txt or "email_configs:" in txt or "slack_configs:" in txt
    return ok, f"alertmanager_real_receivers={ok}"

def p_w3_09():
    txt = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    no_obsolete = "RECONCILIATION_SECRET_KEY" not in txt
    no_redis_prereq = "Redis 服务可用（DQ Monitor 需要）" not in txt
    return (no_obsolete and no_redis_prereq), f"no_obsolete_key={no_obsolete}, no_redis_prereq={no_redis_prereq}"

def p_w3_10():
    rules = [root / "docker/alert_rules.yml", root / "docker/alert_rules_ops.yml"]
    anchors = sorted(set(
        m.group(1)
        for rf in rules
        for m in re.finditer(r"docs/operations-guide\.md#([a-z0-9\-]+)", rf.read_text(encoding="utf-8"))
    ))
    ops = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    headings = set()
    for line in ops.splitlines():
        hm = re.match(r"^#+\s+(.+)$", line)
        if hm:
            slug = re.sub(r"[^\w\s-]", "", hm.group(1).lower()).strip()
            headings.add(re.sub(r"[\s]+", "-", slug))
        for am in re.finditer(r'id="([^"]+)"|name="([^"]+)"', line):
            headings.add(am.group(1) or am.group(2))
    missing = [a for a in anchors if a not in headings]
    return (len(anchors) >= 14 and len(missing) == 0), f"anchors={len(anchors)}, missing={len(missing)}"

def p_w3_11():
    p = root / "docs/architecture/ADR-0001-quasi-institutional-north-star.md"
    if not p.is_file():
        return False, "missing ADR-0001"
    txt = p.read_text(encoding="utf-8")
    ok = ("82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e" in txt) and ("DORA" in txt)
    return ok, f"adr_0001_valid={ok}"

ALL_PROBES = [
    ("W0-01", "QI-W0", "_StrictModel validate_assignment + live mutation block", p_w0_01),
    ("W0-02", "QI-W0", "_validate_live_safety requires risk.hard_limits.enabled", p_w0_02),
    ("W0-03", "QI-W0", "_validate_live_safety requires risk.exchange_health.enabled", p_w0_03),
    ("W0-04", "QI-W0", "_validate_live_safety requires non-empty state.audit_log_path", p_w0_04),
    ("W0-05", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in _OPERATIONAL_ENV_VARS (load_config safe)", p_w0_05),
    ("W0-06", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in SECRET_ENV_NAMES & no obsolete key", p_w0_06),
    ("W0-07", "QI-W0", "HashChainedAuditSink._resume_from_disk fail-closed verify_chain()", p_w0_07),
    ("W0-08", "QI-W0", "GatewayPreTradeGuard enforces price sanity/collar on reduce_only", p_w0_08),
    ("W0-09", "QI-W0", "AST dynamic-import gate allowlisting jsonable.py:85", p_w0_09),
    ("W0-10", "QI-W0", "Zero raw post-load execution.mode mutation in CLI/Web", p_w0_10),
    ("W1-01", "QI-W1", "compute_implementation_shortfall([]) -> INSUFFICIENT_SAMPLE + blocks_live", p_w1_01),
    ("W1-02", "QI-W1", "ISDiagnosticBand.INSUFFICIENT_SAMPLE declared in L0 tca_models", p_w1_02),
    ("W1-03", "QI-W1", "dsr.py:167 >= 0.95 aligned with promotion_fsm.py:135", p_w1_03),
    ("W1-04", "QI-W1", "validation_gate forwards non-Gaussian Lo DSR skew/kurtosis/returns", p_w1_04),
    ("W1-05", "QI-W1", "validation_gate Model-5 backtest includes slippage & funding/IS", p_w1_05),
    ("W1-06", "QI-W1", "require_implementation_shortfall wired in production caller", p_w1_06),
    ("W1-07", "QI-W1", "require_min_trl=True default + CSCV-PBO <= 0.25 gate", p_w1_07),
    ("W1-08", "QI-W1", "clean_ohlcv rejects non-causal fill_method='interpolate'", p_w1_08),
    ("W1-09", "QI-W1", "OpenInterestFeatures uses unit-pure OI (no mixed-unit spikes)", p_w1_09),
    ("W1-10", "QI-W1", "ml_ensemble._time_series_splits default purge_bars > 0", p_w1_10),
    ("W1-11", "QI-W1", "AIFactorStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_11),
    ("W1-12", "QI-W1", "MLEnsembleStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_12),
    ("W1-13", "QI-W1", "AITrainingPipeline drops tail NaN labels & requires real dag_hash", p_w1_13),
    ("W1-14", "QI-W1", "CLI ai train/register uses CanonicalPipeline + saves signed manifest", p_w1_14),
    ("W1-15", "QI-W1", "ModelArtifactLoader require_hmac=True + unwraps Pipeline/CalibratedClassifierCV", p_w1_15),
    ("W1-16", "QI-W1", "EsmaRecalibrationGuard + behavioral ml_test_score_gate > 3.5", p_w1_16),
    ("W2-01", "QI-W2", "PendingReservationLedger + SleeveRegistry + CVaRConstraintRepairer", p_w2_01),
    ("W2-02", "QI-W2", "RiskEngine uses typed SleeveRegistry (no substring _infer_sleeve)", p_w2_02),
    ("W2-03", "QI-W2", "TradingSession per-sleeve/symbol soft risk pause isolation", p_w2_03),
    ("W2-04", "QI-W2", "ModelRegistry require_human_approval=True & enforces STAGE_1_CONFORMANCE", p_w2_04),
    ("W2-05", "QI-W2", "DualHumanApproval + BlueGreenHandoverPlan + HysteresisRollbackPolicy in promotion_governance.py & weak sig rejected", p_w2_05),
    ("W2-06", "QI-W2", "Quasi-Inst 28d shadow soak + ML Test Score floor >= 3.5", p_w2_06),
    ("W2-07", "QI-W2", "SqliteOrderWal & HashChainedAuditSink auto-wired in TradingSession", p_w2_07),
    ("W2-08", "QI-W2", "check_clock_drift + probe_half_open + reconcile_wal_inflight prod callers", p_w2_08),
    ("W2-09", "QI-W2", "retire_on_rollback wired in production caller", p_w2_09),
    ("W2-10", "QI-W2", "replay.py wires ReplayClock + DeterministicIdProvider + deterministic_replay", p_w2_10),
    ("W2-11", "QI-W2", "RTS 6 machine-readable quantflow/config/algo_inventory.yaml", p_w2_11),
    ("W3-01", "QI-W3", "Signal-Trust bridge translating confidence_interval/top_attributions", p_w3_01),
    ("W3-02", "QI-W3", "use-session-stream.ts exponential-backoff SSE reconnect loop", p_w3_02),
    ("W3-03", "QI-W3", "StationHistoryStore rolling 30d override window + fsync + fail-closed chain", p_w3_03),
    ("W3-04", "QI-W3", "override_rate_provider wired into live TradingSession/SessionManager", p_w3_04),
    ("W3-05", "QI-W3", "web/app.py pre-start what_if_session + authenticated operator_id", p_w3_05),
    ("W3-06", "QI-W3", "ErrorBudgetPolicy 3-tier rolling 28/30d release freeze", p_w3_06),
    ("W3-07", "QI-W3", "docker/alert_rules.yml defines SessionAvailabilitySlowBurn", p_w3_07),
    ("W3-08", "QI-W3", "docker/alertmanager.yml configures real webhook/alert receivers", p_w3_08),
    ("W3-09", "QI-W3", "docs/operations-guide.md scrubs RECONCILIATION_SECRET_KEY & Redis prereq", p_w3_09),
    ("W3-10", "QI-W3", "14/14 alert runbook_url #anchors resolve in docs/operations-guide.md", p_w3_10),
    ("W3-11", "QI-W3", "docs/architecture/ADR-0001-quasi-institutional-north-star.md present", p_w3_11),
]

selected = [p for p in ALL_PROBES if wave_filter == "ALL" or p[1] == wave_filter]
results = [run_probe(pid, w, d, fn) for pid, w, d, fn in selected]
passed_n = sum(1 for r in results if r["passed"])
failed_n = len(results) - passed_n

if mode == "baseline":
    # In baseline mode on clean HEAD bf6df47, EVERY selected probe MUST fail (0 false-passes)
    false_passes = [r["id"] for r in results if r["passed"]]
    ok = len(false_passes) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "confirmed_red_on_head": failed_n,
        "false_passes": false_passes,
        "status": "PASS_BASELINE" if ok else "FAIL_BASELINE_FALSE_PASS",
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
else:
    failing = [{"id": r["id"], "detail": r["detail"]} for r in results if not r["passed"]]
    ok = len(failing) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "passed": passed_n,
        "failed": failed_n,
        "status": "PASS_ENFORCE" if ok else "FAIL_ENFORCE",
        "failing": failing,
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
'@
python -c $guardBPy $Mode $Wave
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```
4. Full quality & branch coverage gates exit `0`:
```powershell
$ErrorActionPreference = 'Stop'
python -m ruff format --check quantflow tests scripts
python -m ruff check quantflow tests scripts
python -m mypy quantflow tests
python -m pytest --no-cov tests/unit/test_qi_w2_portfolio_canary_replay.py tests/unit/test_paper_replay.py tests/unit/test_w3_pr6_promotion_fsm_and_ml_score.py
python -m pytest tests --cov=quantflow --cov-branch --cov-fail-under=100
```
5. Independent Cross-Provider Dual-Verdict (Codex Host: strictly `agy` + `claude`, ZERO self-review) returns PASS on both diffs:
```powershell
$ErrorActionPreference = 'Stop'
$CodePrompt = 'Read-only independent code-diff audit for QI-W2 (qi-w2-portfolio-canary-replay): verify 6-layer DAG (L0..L8), zero bypasses of live safety/redaction/audit/TCA/ML contracts, zero modification of the 8 user non-touch paths or 5 ADR-0001 frozen research docs. Return PASS/FAIL with file:line evidence.'
$TestPrompt = 'Read-only independent test & anti-Goodhart audit for QI-W2 (qi-w2-portfolio-canary-replay): verify zero empty-assertion or assert-True-only tests, zero pragma/type-ignore/noqa creep, real behavioral coverage of W2-01..W2-11 (11 probes), and 100% branch coverage integrity. Return PASS/FAIL with file:line evidence.'
evolve agent exec $CodePrompt --to agy --mode analysis --model gemini-helium-xhigh
evolve agent exec $TestPrompt --to claude --mode analysis
```
````

#### 波次 `QI-W3` 三宿主执行契约


##### `QI-W3` × Antigravity（`/ew-orchestrate --goal ... --auto`）

````markdown
/ew-orchestrate --goal "Wave QI-W3: Station Calibrated Trust Bridge, SSE Reconnect, 30d Override Ledger, Error Budget Freeze & Ops/DR Closure (qi-w3-station-trust-sre-ops)" --auto

## Control-Plane Division & Hygiene
- **Evolve Runtime** = orchestration, Session/Run chain, Knowledge Gate (`evolve search --mode context`), and decision-gate SSOT.
- **Git** = code diff, clean-HEAD baseline, and worktree SSOT.
- **agy-fast** = parallel `read_file`, `batch_search`, `quick_outline`, `apply_edits`, and `run_checks` latency accelerator (explicit `cwd: "C:\Users\niko\Desktop\dev\Intelligent-Trading-System"`).
- **Hard Non-Touch**: NEVER touch the 8 uncommitted user paths (`AGENTS.md`, deleted `CLAUDE.md`, `scripts/kol_*.ps1`, `.codegraph/`, `wiki/`) or the 5 ADR-0001 frozen research docs (`README.md`, `Candidate-Baseline-(0, 3, 4, 5).md`).
- **Scope**: `quantflow/common/sre_governance.py, quantflow/common/signal_trust_bridge.py, quantflow/web/app.py, quantflow/web/session_manager.py, quantflow/web/history.py, quantflow/web/schemas.py, quantflow/web/service.py, frontend/src/hooks/use-session-stream.ts, frontend/src/panels/execution.tsx, frontend/src/lib/generated/api-types.ts, frontend/src/lib/generated/station-openapi.json, docker/alertmanager.yml, docker/alert_rules.yml, docker/alert_rules_ops.yml, docs/operations-guide.md, docs/architecture/ADR-0001-quasi-institutional-north-star.md, tests/unit/test_qi_w3_ux_sre_ops.py`

## Wave Goals (QI-W3)
- **G1**: Bridge Signal-Trust schema end-to-end and add exponential-backoff SSE reconnect in Station UI | Done when: session_manager translates confidence_interval/top_attributions into confidence_lower/confidence_upper/factor_attributions, use-session-stream.ts retries with bounded exponential backoff, and OpenAPI/TS --check + frontend lint/test/build pass
- **G2**: Upgrade Human Override ledger to rolling 30d window + fsync + fail-closed chain and wire live override_rate_provider + server-side whatIf + operator_id | Done when: history.py windows overrides by 30 days, fsyncs writes, rejects broken chains fail-closed; live TradingSession/SessionManager injects override_rate_provider; app.py runs what_if_session on _session_start and records authenticated operator_id on overrides
- **G3**: Implement 24x7 99.99% ErrorBudgetPolicy 3-tier freeze, SessionAvailabilitySlowBurn, and real Alertmanager receivers | Done when: ErrorBudgetPolicy evaluates >50% NORMAL / 25-50% DUAL_REVIEW / <25% FREEZE + >=20% burn postmortem, alert_rules.yml defines SessionAvailabilitySlowBurn (6x 30m/6h), and alertmanager.yml defines real webhook_configs receivers
- **G4**: Scrub obsolete RECONCILIATION_SECRET_KEY & retired Redis prereq, repair 14/14 runbook anchors, publish ADR-0001, and pass full 48/48 Guard B ALL | Done when: docs/operations-guide.md has 0 RECONCILIATION_SECRET_KEY, 0 Redis prereq, and 14/14 valid runbook #anchors; ADR-0001 locks all 5x64-hex frozen docs + quarterly KillSwitch & annual DORA DR calendar; Guard A + Guard B -Mode enforce -Wave ALL (48/48) + full coverage pass

## Step 1: Bootstrap Evolve Session (Machine-Valid Windows PowerShell)
```powershell
$ErrorActionPreference = 'Stop'
$SessionId = 'qi-w3-station-trust-sre-ops'
$Objective = 'Close Station UX, human-AI trust, 24x7 SRE Error Budget, and operational runbook/alerting gaps: bridge session.py:1037-1043 confidence_interval/top_attributions to execution.tsx:330-334, add exponential-backoff SSE reconnect in use-session-stream.ts:103,161, convert Override Rate ledger to rolling 30-day window + fsync + fail-closed chain verification & wire live override_rate_provider + server-side what_if_session + operator_id, implement 24x7 99.99% ErrorBudgetPolicy 3-tier release freeze + SessionAvailabilitySlowBurn + real Alertmanager receivers, scrub obsolete RECONCILIATION_SECRET_KEY & retired Redis prereq from docs/operations-guide.md while fixing 14/14 runbook anchors, and publish ADR-0001.'
$DoD = 'All QI-W3 goals G1-G4 verified: Guard A exits 0, Guard B -Mode enforce -Wave ALL exits 0 (48/48 probes green across QI-W0..QI-W3), OpenAPI/TS generated/api-types.ts --check + WCAG audit + frontend lint/test/build + ruff + mypy quantflow tests + full pytest --cov=quantflow --cov-branch --cov-fail-under=100 pass, and cross-provider Dual-Verdict review passes.'
$BoundaryJson = @'
{"in_scope":["quantflow/common/sre_governance.py","quantflow/common/signal_trust_bridge.py","quantflow/web/app.py","quantflow/web/session_manager.py","quantflow/web/history.py","quantflow/web/schemas.py","quantflow/web/service.py","frontend/src/hooks/use-session-stream.ts","frontend/src/panels/execution.tsx","frontend/src/lib/generated/api-types.ts","frontend/src/lib/generated/station-openapi.json","docker/alertmanager.yml","docker/alert_rules.yml","docker/alert_rules_ops.yml","docs/operations-guide.md","docs/architecture/ADR-0001-quasi-institutional-north-star.md","tests/unit/test_qi_w3_ux_sre_ops.py"],"out_of_scope":["AGENTS.md","CLAUDE.md","scripts/kol_export_loop.ps1","scripts/kol_near_realtime_tick.ps1","scripts/kol_notify_watch_folder.ps1","scripts/kol_on_notify_pull.ps1",".codegraph/","wiki/","docs/research/README.md","docs/research/Candidate-Baseline-0.md","docs/research/Candidate-Baseline-3.md","docs/research/Candidate-Baseline-4.md","docs/research/Candidate-Baseline-5.md","frontend/src/lib/station-types.ts (nonexistent stale CHANGELOG.md:30 path)","NO ECharts; preserve Recharts + lightweight-charts + Radix and zero unsafe-inline CSP","NO individual-level DORA/DevEx/SPACE surveillance metrics"],"constraints":["Use npm --prefix frontend (or Push-Location/Pop-Location) — NEVER POSIX subshell directory-change chains in PowerShell","Regenerate OpenAPI/TS into frontend/src/lib/generated/api-types.ts and verify via scripts/export_station_openapi.py --check","Scrub obsolete RECONCILIATION_SECRET_KEY from docs/operations-guide.md:64,75,119,299,317 in favor of QUANTFLOW_AUDIT_HMAC_KEY","Preserve fail_under=100 + branch=true, pragma<=27, 8/8 user paths, and 5/5 ADR-0001 frozen research docs"],"definition_of_done":"All QI-W3 goals G1-G4 verified: Guard A exits 0, Guard B -Mode enforce -Wave ALL exits 0 (48/48 probes green across QI-W0..QI-W3), OpenAPI/TS generated/api-types.ts --check + WCAG audit + frontend lint/test/build + ruff + mypy quantflow tests + full pytest --cov=quantflow --cov-branch --cov-fail-under=100 pass, and cross-provider Dual-Verdict review passes."}
'@
$GoalsJson = @'
[{"id":"G1","goal":"Bridge Signal-Trust schema end-to-end and add exponential-backoff SSE reconnect in Station UI","boundary":"quantflow/common/signal_trust_bridge.py, quantflow/web/{session_manager,schemas}.py, frontend/src/hooks/use-session-stream.ts, frontend/src/panels/execution.tsx, frontend/src/lib/generated/{api-types.ts,station-openapi.json}","done_when":"session_manager translates confidence_interval/top_attributions into confidence_lower/confidence_upper/factor_attributions, use-session-stream.ts retries with bounded exponential backoff, and OpenAPI/TS --check + frontend lint/test/build pass","evidence":"python scripts/export_station_openapi.py --check && npm --prefix frontend run lint && npm --prefix frontend test && npm --prefix frontend run build && Guard B -Mode enforce -Wave QI-W3 (W3-01, W3-02)","lifecycle":["ew-analyze","ew-plan","ew-execute","ew-verify","ew-review"],"status":"pending"},{"id":"G2","goal":"Upgrade Human Override ledger to rolling 30d window + fsync + fail-closed chain and wire live override_rate_provider + server-side whatIf + operator_id","boundary":"quantflow/web/{history,app,session_manager,service}.py","done_when":"history.py windows overrides by 30 days, fsyncs writes, rejects broken chains fail-closed; live TradingSession/SessionManager injects override_rate_provider; app.py runs what_if_session on _session_start and records authenticated operator_id on overrides","evidence":"pytest --no-cov tests/unit/test_qi_w3_ux_sre_ops.py tests/unit/test_whatif_and_override_ledger.py && Guard B -Mode enforce -Wave QI-W3 (W3-03..W3-05)","lifecycle":["ew-plan","ew-execute","ew-verify","ew-review"],"status":"pending"},{"id":"G3","goal":"Implement 24x7 99.99% ErrorBudgetPolicy 3-tier freeze, SessionAvailabilitySlowBurn, and real Alertmanager receivers","boundary":"quantflow/common/sre_governance.py, docker/{alert_rules.yml,alertmanager.yml}","done_when":"ErrorBudgetPolicy evaluates >50% NORMAL / 25-50% DUAL_REVIEW / <25% FREEZE + >=20% burn postmortem, alert_rules.yml defines SessionAvailabilitySlowBurn (6x 30m/6h), and alertmanager.yml defines real webhook_configs receivers","evidence":"pytest --no-cov tests/unit/test_qi_w3_ux_sre_ops.py && Guard B -Mode enforce -Wave QI-W3 (W3-06..W3-08)","lifecycle":["ew-plan","ew-execute","ew-verify","ew-review"],"status":"pending"},{"id":"G4","goal":"Scrub obsolete RECONCILIATION_SECRET_KEY & retired Redis prereq, repair 14/14 runbook anchors, publish ADR-0001, and pass full 48/48 Guard B ALL","boundary":"docs/operations-guide.md, docs/architecture/ADR-0001-quasi-institutional-north-star.md","done_when":"docs/operations-guide.md has 0 RECONCILIATION_SECRET_KEY, 0 Redis prereq, and 14/14 valid runbook #anchors; ADR-0001 locks all 5x64-hex frozen docs + quarterly KillSwitch & annual DORA DR calendar; Guard A + Guard B -Mode enforce -Wave ALL (48/48) + full coverage pass","evidence":"python scripts/wcag_audit.py && python -m mypy quantflow tests && pytest tests --cov=quantflow --cov-branch --cov-fail-under=100 && Guard A + Guard B -Mode enforce -Wave ALL","lifecycle":["ew-execute","ew-verify","ew-review"],"status":"pending"}]
'@
evolve search 'QuantFlow quasi-institutional governance constraints' --mode context
evolve session create $Objective --id $SessionId --definition-of-done $DoD --boundary-contract $BoundaryJson --goals $GoalsJson --auto --goal-mode
evolve session step add --session $SessionId --step-id 'step-1-analyze' --command 'ew-analyze' --arg 'Audit QI-W3 Station UX, Signal-Trust bridge, SSE reconnect, 30d override ledger, ErrorBudgetPolicy, Alertmanager receivers, SessionAvailabilitySlowBurn, and operations-guide.md 14/14 dead anchors + RECONCILIATION_SECRET_KEY scrub' --stage 'analyze' --goal-ref 'G1' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-2-plan' --command 'ew-plan' --stage 'plan' --goal-ref 'G1' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-3-execute-core' --command 'ew-execute' --stage 'execute' --goal-ref 'G2' --decision-ref 'post-execute' --retry-max 3
evolve session step add --session $SessionId --step-id 'reground-1' --decision-only --decision-ref 'post-reground-1'
evolve session step add --session $SessionId --step-id 'step-4-execute-hardening' --command 'ew-execute' --stage 'execute' --goal-ref 'G3' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-5-verify' --command 'ew-verify' --stage 'verify' --goal-ref 'G4' --retry-max 3
evolve session step add --session $SessionId --step-id 'step-6-review' --command 'ew-review' --arg 'current-execution' --stage 'review' --goal-ref 'G4' --decision-ref 'post-review' --retry-max 3
evolve session step add --session $SessionId --step-id 'reground-2' --decision-only --decision-ref 'post-reground-2'
evolve session step add --session $SessionId --step-id 'step-7-auto-test' --command 'ew-auto-test' --stage 'auto-test' --goal-ref 'G4' --retry-max 3
evolve session step add --session $SessionId --step-id 'goal-audit' --decision-only --decision-ref 'post-goal-audit'
evolve session step add --session $SessionId --step-id 'session-complete' --decision-only --decision-ref 'post-execution'
```

## Step 2: Run Self-Contained Guard A (Hygiene, Frozen Docs, 8/8 User Paths & Anti-Goodhart)
```powershell
$ErrorActionPreference = 'Stop'
$guardAPy = @'
import ast, hashlib, json, subprocess, sys
from pathlib import Path

root = Path.cwd()
errors = []

# 1. Code hygiene ratchets (exact HEAD bf6df47 ceilings: pragma<=27, type:ignore<=3, noqa<=4)
pragma_count = 0
type_ignore_count = 0
noqa_count = 0
bad_dyn_imports = []
ALLOWED_DYN = {("quantflow/common/jsonable.py", 85)}

for py_file in sorted((root / "quantflow").rglob("*.py")):
    rel = py_file.relative_to(root).as_posix()
    txt = py_file.read_text(encoding="utf-8")
    for line in txt.splitlines():
        if "# pragma:" in line:
            pragma_count += 1
        if "# type: ignore" in line:
            type_ignore_count += 1
        if "# noqa" in line:
            noqa_count += 1
    tree = ast.parse(txt, filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fn = node.func
            is_dyn = (
                (isinstance(fn, ast.Attribute) and fn.attr == "import_module")
                or (isinstance(fn, ast.Name) and fn.id == "__import__")
            )
            if is_dyn and (rel, node.lineno) not in ALLOWED_DYN:
                bad_dyn_imports.append(f"{rel}:{node.lineno}")

if pragma_count > 27:
    errors.append(f"pragma ratchet exceeded: {pragma_count} > 27")
if type_ignore_count > 3:
    errors.append(f"type:ignore ratchet exceeded: {type_ignore_count} > 3")
if noqa_count > 4:
    errors.append(f"noqa ratchet exceeded: {noqa_count} > 4")
if bad_dyn_imports:
    errors.append(f"unallowlisted dynamic imports in quantflow/: {bad_dyn_imports}")

# 2. Frontend real-stack & stale-path guard (JSON key check — zero 'echarts' substring collision on recharts)
pkg = json.loads((root / "frontend/package.json").read_text(encoding="utf-8"))
all_deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
if "echarts" in all_deps:
    errors.append("forbidden echarts dependency detected in frontend/package.json")
for required_dep in ("recharts", "lightweight-charts", "@radix-ui/react-dialog"):
    if required_dep not in all_deps:
        errors.append(f"missing verified real frontend dep: {required_dep}")
if (root / "frontend/src/lib/station-types.ts").exists():
    errors.append("stale frontend/src/lib/station-types.ts must not exist; use generated/api-types.ts")
for gen_path in (
    "frontend/src/lib/generated/api-types.ts",
    "frontend/src/lib/generated/station-openapi.json",
):
    if not (root / gen_path).is_file():
        errors.append(f"missing generated OpenAPI/TS artifact: {gen_path}")

# 3. ADR-0001 5/5 frozen research baseline docs (full 64-hex SHA-256 locks)
frozen_docs = {
    "docs/research/README.md": "82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e",
    "docs/research/Candidate-Baseline-0.md": "f61b6aacea4eff2c3a3c89ca34ab3ebd6edde5140d823cf8dff80dc73da27c7f",
    "docs/research/Candidate-Baseline-3.md": "c0321e6df0ca5c97e2b9d0fd29ef7ec5ff219ec46cd490338f1e7fa67d24db2f",
    "docs/research/Candidate-Baseline-4.md": "89eb029e20ade478b14d697235764fb794b31b75bc8fa7885a46c0c027a81e8b",
    "docs/research/Candidate-Baseline-5.md": "bb9168b207c73ba2376df83334388b5ee326481a8b348d494266d1443ea7c265",
}
for rel, expected_sha in frozen_docs.items():
    p = root / rel
    if not p.is_file():
        errors.append(f"frozen doc missing: {rel}")
    else:
        actual_sha = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual_sha != expected_sha:
            errors.append(f"frozen doc mutated: {rel} actual={actual_sha} expected={expected_sha}")

# 4. 8/8 uncommitted user non-touch paths (tracked diff SHA-256 + staged check + untracked listing SHA-256)
tracked6 = [
    "AGENTS.md",
    "CLAUDE.md",
    "scripts/kol_export_loop.ps1",
    "scripts/kol_near_realtime_tick.ps1",
    "scripts/kol_notify_watch_folder.ps1",
    "scripts/kol_on_notify_pull.ps1",
]
nontouch_prefixes = tuple(tracked6) + (".codegraph/", "wiki/")
diff_bytes = subprocess.check_output(["git", "diff", "HEAD", "--", *tracked6])
diff_sha = hashlib.sha256(diff_bytes).hexdigest()
if diff_sha != "4b932b6b194ae97c116a79392792f8ddbace47d33beed596c090a98d834de2d9":
    errors.append(f"tracked user non-touch paths modified: sha256={diff_sha}")

staged = subprocess.check_output(["git", "diff", "--cached", "--name-only"], text=True).splitlines()
staged_hits = [s for s in staged if s in tracked6 or s.startswith((".codegraph/", "wiki/"))]
if staged_hits:
    errors.append(f"user non-touch paths staged in git index: {staged_hits}")

for dir_name, expected_list_sha in (
    (".codegraph", "0accd700b90b4d2265574f8164f9f0af4f5726ce3e981e535de6c547b08d0553"),
    ("wiki", "a33f9f9ae8e2672d7cc7024ab6d8bc70454efb263dd4dd00c6103b48c3f5382b"),
):
    dp = root / dir_name
    entries = []
    if dp.exists():
        for child in sorted(dp.rglob("*")):
            if child.is_file():
                entries.append(f"{child.relative_to(root).as_posix()}|{child.stat().st_size}")
    actual_list_sha = hashlib.sha256("\n".join(entries).encode("utf-8")).hexdigest()
    if actual_list_sha != expected_list_sha:
        errors.append(f"untracked user dir mutated: {dir_name} sha256={actual_list_sha}")

# 5. Dual empty-assertion & assert-True-only anti-Goodhart test armor
porcelain_lines = subprocess.check_output(["git", "status", "--porcelain"], text=True).splitlines()
touched_test_files = set()
for pl in porcelain_lines:
    if len(pl) > 3:
        candidate = pl[3:].strip().split(" -> ")[-1].replace("\\", "/")
        if candidate.startswith("tests/") and candidate.endswith(".py"):
            touched_test_files.add(candidate)

global_no_assert = 0
assert_true_only = []
strict_violations = []

for test_file in sorted((root / "tests").rglob("*.py")):
    rel = test_file.relative_to(root).as_posix()
    is_strict_file = rel in touched_test_files or test_file.name.startswith("test_qi_")
    tree = ast.parse(test_file.read_text(encoding="utf-8"), filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            asserts = [n for n in ast.walk(node) if isinstance(n, ast.Assert)]
            check_calls = [
                n for n in ast.walk(node)
                if isinstance(n, ast.Call) and (
                    (isinstance(n.func, ast.Attribute) and ("assert" in n.func.attr.lower() or n.func.attr in ("raises", "warns", "fail", "skip", "xfail")))
                    or (isinstance(n.func, ast.Name) and ("assert" in n.func.id.lower() or n.func.id in ("raises", "warns", "fail", "skip", "xfail")))
                )
            ]
            if asserts and not check_calls and all(
                isinstance(a.test, ast.Constant) and a.test.value is True for a in asserts
            ):
                assert_true_only.append(f"{rel}:{node.lineno}:{node.name}")
            if not asserts and not check_calls:
                global_no_assert += 1
                if is_strict_file:
                    strict_violations.append(f"{rel}:{node.lineno}:{node.name}")

if assert_true_only:
    errors.append(f"assert-True-only tests forbidden: {assert_true_only}")
if strict_violations:
    errors.append(f"zero-assertion tests in touched/test_qi_* files: {strict_violations}")
if global_no_assert > 84:
    errors.append(f"global no_assert test ratchet exceeded: {global_no_assert} > 84 (HEAD bf6df47 baseline)")

summary = {
    "guard": "GUARD_A",
    "status": "PASS" if not errors else "FAIL",
    "pragma": pragma_count,
    "type_ignore": type_ignore_count,
    "noqa": noqa_count,
    "global_no_assert": global_no_assert,
    "assert_true_only": len(assert_true_only),
    "frozen_docs_verified": len(frozen_docs),
    "nontouch_paths_verified": 8,
    "errors": errors,
}
print(json.dumps(summary, ensure_ascii=False))
sys.exit(0 if not errors else 1)
'@
python -c $guardAPy
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

## Step 3: Run Self-Contained Guard B (QI-W3 Behavioral + AST Probes: W3-01..W3-11 (11 probes) + ALL (48 probes))
```powershell
$ErrorActionPreference = 'Stop'
$Wave = 'QI-W3'
$Mode = 'enforce'
$guardBPy = @'
import ast, inspect, json, math, os, re, sys, tempfile
from pathlib import Path

mode = sys.argv[1] if len(sys.argv) > 1 else "enforce"
wave_filter = sys.argv[2] if len(sys.argv) > 2 else "ALL"
root = Path.cwd()

def parse_file(rel: str) -> ast.Module:
    p = root / rel
    return ast.parse(p.read_text(encoding="utf-8"), filename=rel)

def calls_outside_def(rel: str, target_name: str, *, within_func: str | None = None) -> int:
    p = root / rel
    if not p.is_file():
        return 0
    tree = parse_file(rel)
    scope_nodes = [tree]
    if within_func is not None:
        scope_nodes = [
            n for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == within_func
        ]
    count = 0
    for scope in scope_nodes:
        for node in ast.walk(scope):
            if isinstance(node, ast.Call):
                fn = node.func
                if isinstance(fn, ast.Name) and fn.id == target_name:
                    count += 1
                elif isinstance(fn, ast.Attribute) and fn.attr == target_name:
                    count += 1
    return count

def run_probe(pid: str, wave: str, desc: str, fn):
    try:
        ok, detail = fn()
    except Exception as exc:
        ok, detail = False, f"{type(exc).__name__}: {exc}"
    return {"id": pid, "wave": wave, "desc": desc, "passed": bool(ok), "detail": str(detail)}

# ---------------- QI-W0 Probes (10) ----------------
def p_w0_01():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig, _StrictModel
    va = bool(_StrictModel.model_config.get("validate_assignment", False))
    cfg = AppConfig()
    blocked = False
    try:
        cfg.execution.mode = "live"
    except (ValidationError, ValueError):
        blocked = True
    return (va and blocked), f"validate_assignment={va}, live_mutation_blocked={blocked}"

def p_w0_02():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": False}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.hard_limits.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_03():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": False}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.exchange_health.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_04():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": ""},
        )
        return False, "accepted live mode with empty state.audit_log_path"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_05():
    from quantflow.common.config import _OPERATIONAL_ENV_VARS, load_config
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        cfg = load_config()
        in_ops = "QUANTFLOW_ARTIFACT_HMAC_KEY" in _OPERATIONAL_ENV_VARS
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in _OPERATIONAL_ENV_VARS
        return (cfg is not None and in_ops and no_obsolete), f"in_ops={in_ops}, no_obsolete={no_obsolete}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_06():
    from quantflow.common.redaction import SECRET_ENV_NAMES, redact_secrets
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        in_names = "QUANTFLOW_ARTIFACT_HMAC_KEY" in SECRET_ENV_NAMES
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in SECRET_ENV_NAMES
        scrubbed = "qf-probe-hmac-secret-999" not in redact_secrets("err: qf-probe-hmac-secret-999")
        return (in_names and no_obsolete and scrubbed), f"in_names={in_names}, no_obsolete={no_obsolete}, scrubbed={scrubbed}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_07():
    from quantflow.common.audit import HashChainedAuditSink
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "audit.jsonl"
        sink = HashChainedAuditSink(p, hmac_secret="")
        sink.record(decision="ALLOW", reason="ok", symbol="BTC/USDT")
        raw = p.read_text(encoding="utf-8").replace("ALLOW", "TAMPERED")
        p.write_text(raw, encoding="utf-8")
        try:
            HashChainedAuditSink(p, hmac_secret="")
            return False, "_resume_from_disk accepted tampered audit chain without verify_chain()"
        except (ValueError, RuntimeError) as exc:
            return True, f"fail-closed on tampered chain: {exc}"

def p_w0_08():
    from quantflow.common.pretrade import HardRiskLimits, PreTradeCheckRequest
    from quantflow.execution.pretrade_guard import GatewayPreTradeGuard
    guard = GatewayPreTradeGuard(HardRiskLimits(enabled=True, price_collar_pct=0.05))
    dec = guard.check(PreTradeCheckRequest(
        symbol="BTC/USDT", side="sell", quantity=1.0, price=1.0, reference_price=100000.0, reduce_only=True
    ))
    return (not dec.allowed), f"reduce_only extreme collar allowed={dec.allowed}, code={dec.code}"

def p_w0_09():
    txt = (root / "tests/unit/test_architecture_layers.py").read_text(encoding="utf-8")
    ok = ("import_module" in txt) and ("__import__" in txt) and ("jsonable.py" in txt)
    return ok, f"dynamic_import_ast_gate_with_jsonable_allowlist={ok}"

def p_w0_10():
    def has_raw_mode_assign(rel: str) -> bool:
        tree = parse_file(rel)
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Attribute) and t.attr == "mode" and isinstance(t.value, ast.Attribute) and t.value.attr == "execution":
                        return True
        return False
    cli_bad = has_raw_mode_assign("quantflow/cli/main.py")
    web_bad = has_raw_mode_assign("quantflow/web/session_manager.py")
    return (not cli_bad and not web_bad), f"cli_raw_mode_assign={cli_bad}, web_raw_mode_assign={web_bad}"

# ---------------- QI-W1 Probes (16) ----------------
def p_w1_01():
    from quantflow.strategy.research.tca_is import compute_implementation_shortfall
    rep = compute_implementation_shortfall([])
    ok = (rep.diagnostic_band.value == "insufficient_sample") and (rep.blocks_live_promotion is True)
    return ok, f"band={rep.diagnostic_band.value}, blocks={rep.blocks_live_promotion}"

def p_w1_02():
    from quantflow.common.tca_models import ISDiagnosticBand
    ok = hasattr(ISDiagnosticBand, "INSUFFICIENT_SAMPLE")
    return ok, f"has_INSUFFICIENT_SAMPLE={ok}"

def p_w1_03():
    src = (root / "quantflow/strategy/validation/dsr.py").read_text(encoding="utf-8")
    ok = ('"passed": dsr >= 0.95' in src) or ("dsr >= 0.95" in src)
    return ok, f"dsr_ge_095_aligned={ok}"

def p_w1_04():
    tree = parse_file("quantflow/strategy/validation/gate.py")
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    forwards = any(k in src for k in ('"skew"', '"excess_kurtosis"', '"kurtosis"', '"returns"'))
    return forwards, f"gate_forwards_non_gaussian_dsr_moments={forwards}"

def p_w1_05():
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    m = re.search(r"BacktestEngine\(\)\.run_backtest\((.*?)\)", src, re.S)
    call_txt = m.group(1) if m else ""
    ok = ("slippage=" in call_txt) and ("funding" in call_txt or "funding_rate" in src)
    return ok, f"model5_backtest_args={call_txt.strip()[:80]}"

def p_w1_06():
    c1 = calls_outside_def("quantflow/strategy/validation/cost_fidelity.py", "require_implementation_shortfall")
    c2 = calls_outside_def("quantflow/strategy/model_registry.py", "require_implementation_shortfall")
    ok = (c1 + c2) >= 1
    return ok, f"prod_calls_cost_fidelity={c1}, model_registry={c2}"

def p_w1_07():
    from quantflow.strategy.validation.gate import validation_gate
    sig = inspect.signature(validation_gate)
    req_min = sig.parameters["require_min_trl"].default is True
    pbo_src = (root / "quantflow/strategy/validation/pbo.py").read_text(encoding="utf-8")
    pbo_param = ("pbo_ceiling" in pbo_src) or ("pbo < 0.25" in pbo_src) or ("pbo <= 0.25" in pbo_src)
    return (req_min and pbo_param), f"require_min_trl_default={req_min}, pbo_25_gate={pbo_param}"

def p_w1_08():
    import pandas as pd
    from quantflow.data.cleaner import clean_ohlcv
    df = pd.DataFrame({
        "timestamp": [1700000000000, 1700003600000, 1700007200000],
        "open": [100.0, float("nan"), 102.0],
        "high": [101.0, float("nan"), 103.0],
        "low": [99.0, float("nan"), 101.0],
        "close": [100.0, float("nan"), 102.0],
        "volume": [10.0, 10.0, 10.0],
    })
    try:
        clean_ohlcv(df, fill_method="interpolate", validate_no_future_leak=False)
        return False, "clean_ohlcv permitted non-causal fill_method='interpolate'"
    except Exception as exc:
        return True, f"rejected interpolate: {type(exc).__name__}"

def p_w1_09():
    import pandas as pd
    from quantflow.indicators.meta_features import OpenInterestFeatures
    oi = pd.DataFrame({
        "timestamp": [1000, 2000, 3000],
        "open_interest": [100.0, 1000000.0, 100.0],
        "open_interest_usd": [1000000.0, 1000000.0, 1000000.0],
        "oi_usd": [1000000.0, 1000000.0, 1000000.0],
    })
    out = OpenInterestFeatures().compute(oi)
    chg = float(out["oi_change_1"].iloc[1])
    ok = math.isfinite(chg) and abs(chg) < 1e-9
    return ok, f"unit_pure_oi_change_1={chg}"

def p_w1_10():
    from quantflow.strategy.templates.ml_ensemble import _time_series_splits
    default_purge = inspect.signature(_time_series_splits).parameters["purge_bars"].default
    ok = isinstance(default_purge, int) and default_purge > 0
    return ok, f"_time_series_splits default purge_bars={default_purge}"

def p_w1_11():
    c = calls_outside_def("quantflow/strategy/templates/ai_factor_strategy.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ai_factor.on_bar evaluate_drift ast.Call count={c}"

def p_w1_12():
    c = calls_outside_def("quantflow/strategy/templates/ml_ensemble.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ml_ensemble.on_bar evaluate_drift ast.Call count={c}"

def p_w1_13():
    src = (root / "quantflow/strategy/ai_training.py").read_text(encoding="utf-8")
    no_nan_zero = "np.where(np.isnan(y), 0, y)" not in src
    no_shape_fallback = "dag_hash = pipeline_dag_hash or f_hash" not in src
    return (no_nan_zero and no_shape_fallback), f"no_nan_zero={no_nan_zero}, no_shape_fallback={no_shape_fallback}"

def p_w1_14():
    src = (root / "quantflow/cli/main.py").read_text(encoding="utf-8")
    uses_canon = "DefaultCanonicalFeaturePipeline" in src
    passes_art = "artifact_dir=" in src
    passes_manifest = "artifact_manifest=" in src
    return (uses_canon and passes_art and passes_manifest), f"canon={uses_canon}, artifact_dir={passes_art}, manifest={passes_manifest}"

def p_w1_15():
    import numpy as np
    import pandas as pd
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
    from quantflow.strategy.model_artifact import ModelArtifactLoader, compute_local_attributions
    req_default = inspect.signature(ModelArtifactLoader.__init__).parameters["require_hmac"].default is True
    X = pd.DataFrame({"f1": np.linspace(-2, 2, 40), "f2": np.sin(np.linspace(0, 6, 40))})
    y = (X["f1"] > 0).astype(int)
    pipe = Pipeline([("s", StandardScaler()), ("clf", LogisticRegression())]).fit(X, y)
    cal = CalibratedClassifierCV(LogisticRegression(), cv=3).fit(X, y)
    row = pd.Series({"f1": 1.5, "f2": 0.5})
    a_pipe = compute_local_attributions(pipe, row, ["f1", "f2"], top_k=2)
    a_cal = compute_local_attributions(cal, row, ["f1", "f2"], top_k=2)
    unwrapped_pipe = any(abs(a.contribution - a.value) > 1e-6 for a in a_pipe)
    unwrapped_cal = any(abs(a.contribution - a.value) > 1e-6 for a in a_cal)
    return (req_default and unwrapped_pipe and unwrapped_cal), f"require_hmac={req_default}, pipe={unwrapped_pipe}, cal={unwrapped_cal}"

def p_w1_16():
    has_esma = (root / "quantflow/common/ml_governance.py").is_file() or (
        "EsmaRecalibrationGuard" in (root / "quantflow/strategy/drift_monitor.py").read_text(encoding="utf-8")
    )
    gate_src = (root / "scripts/ml_test_score_gate.py").read_text(encoding="utf-8")
    no_def_test_grep = '"def test_"' not in gate_src
    raised_floor = ("min_score: float = 3.5" in gate_src) or ("default=3.5" in gate_src)
    return (has_esma and no_def_test_grep and raised_floor), f"esma={has_esma}, no_def_test={no_def_test_grep}, floor_3_5={raised_floor}"

# ---------------- QI-W2 Probes (11) ----------------
def p_w2_01():
    p = root / "quantflow/common/portfolio_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/portfolio_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(sym in txt for sym in ("PendingReservationLedger", "SleeveRegistry", "CVaRConstraintRepairer"))
    return ok, f"portfolio_governance_symbols={ok}"

def p_w2_02():
    src = (root / "quantflow/signal/risk_engine.py").read_text(encoding="utf-8")
    ok = ("SleeveRegistry" in src) and ("def _infer_sleeve(" not in src)
    return ok, f"typed_sleeve_registry_wired={ok}"

def p_w2_03():
    src = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    ok = ("if self._risk_pauses.is_paused:" not in src) and ("is_paused_for" in src or "sleeve" in src.lower())
    return ok, f"per_sleeve_pause_isolation={ok}"

def p_w2_04():
    from quantflow.strategy.model_registry import ModelRegistry
    req_h = inspect.signature(ModelRegistry.__init__).parameters["require_human_approval"].default is True
    src = (root / "quantflow/strategy/model_registry.py").read_text(encoding="utf-8")
    no_skip_s1 = '"promotion_stage": PromotionStage.STAGE_1_CONFORMANCE.value' in src
    return (req_h and no_skip_s1), f"require_human_approval={req_h}, enforces_stage_1={no_skip_s1}"

def p_w2_05():
    from quantflow.strategy.validation.promotion_fsm import HumanLiveApproval
    pg = root / "quantflow/common/promotion_governance.py"
    required_syms = ("DualHumanApproval", "BlueGreenHandoverPlan", "HysteresisRollbackPolicy")
    found_syms = set()
    if pg.is_file():
        pg_tree = parse_file("quantflow/common/promotion_governance.py")
        found_syms = {
            n.name for n in ast.walk(pg_tree)
            if isinstance(n, (ast.ClassDef, ast.FunctionDef))
        }
    missing_syms = [s for s in required_syms if s not in found_syms]
    has_gov_symbols = pg.is_file() and not missing_syms
    weak = HumanLiveApproval(approved_by="alice", approval_signature="ok", notional_cap_usd=1000.0)
    rejects_weak = len(weak.validate()) > 0
    return (has_gov_symbols and rejects_weak), (
        f"promotion_governance={pg.is_file()}, missing_syms={missing_syms}, rejects_weak_sig={rejects_weak}"
    )

def p_w2_06():
    from quantflow.common.config import PaperReadinessConfig
    from quantflow.strategy.validation.promotion_fsm import PromotionGateFSM
    days_ok = PaperReadinessConfig().min_paper_days >= 28.0
    floor = inspect.signature(PromotionGateFSM.evaluate_stage_1_to_2).parameters["min_score_floor"].default
    floor_ok = float(floor) >= 3.5
    return (days_ok and floor_ok), f"min_paper_days={PaperReadinessConfig().min_paper_days}, min_score_floor={floor}"

def p_w2_07():
    c_wal = calls_outside_def("quantflow/trading/session.py", "SqliteOrderWal")
    c_aud = calls_outside_def("quantflow/trading/session.py", "HashChainedAuditSink")
    return (c_wal >= 1 and c_aud >= 1), f"session_calls SqliteOrderWal={c_wal}, HashChainedAuditSink={c_aud}"

def p_w2_08():
    c_clk = calls_outside_def("quantflow/trading/session.py", "check_clock_drift")
    c_prb = calls_outside_def("quantflow/trading/session.py", "probe_half_open") + calls_outside_def("quantflow/execution/engine.py", "probe_half_open")
    c_rec = calls_outside_def("quantflow/trading/session.py", "reconcile_wal_inflight")
    return (c_clk >= 1 and c_prb >= 1 and c_rec >= 1), f"clock={c_clk}, probe={c_prb}, wal_recon={c_rec}"

def p_w2_09():
    total = sum(
        calls_outside_def(p.relative_to(root).as_posix(), "retire_on_rollback")
        for p in sorted((root / "quantflow").rglob("*.py"))
    )
    return total >= 1, f"prod_calls_retire_on_rollback={total}"

def p_w2_10():
    src = (root / "quantflow/trading/replay.py").read_text(encoding="utf-8")
    ok = ("ReplayClock" in src) and ("DeterministicIdProvider" in src) and ("deterministic_replay=True" in src)
    return ok, f"replay_deterministic_wiring={ok}"

def p_w2_11():
    p = root / "quantflow/config/algo_inventory.yaml"
    if not p.is_file():
        return False, "missing quantflow/config/algo_inventory.yaml"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("owner", "operator", "venue", "strategy_version", "risk_limits", "status"))
    return ok, f"algo_inventory_valid={ok}"

# ---------------- QI-W3 Probes (11) ----------------
def p_w3_01():
    has_bridge = (root / "quantflow/common/signal_trust_bridge.py").is_file()
    sm_src = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    wired = ("confidence_lower" in sm_src) and ("factor_attributions" in sm_src)
    return (has_bridge and wired), f"bridge_file={has_bridge}, session_manager_wired={wired}"

def p_w3_02():
    src = (root / "frontend/src/hooks/use-session-stream.ts").read_text(encoding="utf-8")
    ok = ("setTimeout" in src) and ("backoff" in src.lower() or "retry" in src.lower() or "reconnect" in src.lower())
    return ok, f"sse_reconnect_loop={ok}"

def p_w3_03():
    src = (root / "quantflow/web/history.py").read_text(encoding="utf-8")
    has_30d = ("timedelta(days=30)" in src) or ("window_days" in src)
    has_fsync = "os.fsync" in src
    fail_closed_chain = ("if not chain_valid:" in src)
    return (has_30d and has_fsync and fail_closed_chain), f"30d={has_30d}, fsync={has_fsync}, fail_closed={fail_closed_chain}"

def p_w3_04():
    s1 = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    s2 = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    ok = ("override_rate_provider=" in s1) or ("override_rate_provider=" in s2)
    return ok, f"live_override_rate_provider_wired={ok}"

def p_w3_05():
    src = (root / "quantflow/web/app.py").read_text(encoding="utf-8")
    c_wi = calls_outside_def("quantflow/web/app.py", "what_if_session", within_func="_session_start")
    has_op = "operator_id" in src
    return (c_wi >= 1 and has_op), f"start_what_if_calls={c_wi}, operator_id_bound={has_op}"

def p_w3_06():
    p = root / "quantflow/common/sre_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/sre_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("ErrorBudgetPolicy", "ErrorBudgetTier", "FREEZE", "DUAL_REVIEW"))
    return ok, f"error_budget_policy_present={ok}"

def p_w3_07():
    txt = (root / "docker/alert_rules.yml").read_text(encoding="utf-8")
    ok = "SessionAvailabilitySlowBurn" in txt
    return ok, f"has_SessionAvailabilitySlowBurn={ok}"

def p_w3_08():
    txt = (root / "docker/alertmanager.yml").read_text(encoding="utf-8")
    ok = "webhook_configs:" in txt or "email_configs:" in txt or "slack_configs:" in txt
    return ok, f"alertmanager_real_receivers={ok}"

def p_w3_09():
    txt = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    no_obsolete = "RECONCILIATION_SECRET_KEY" not in txt
    no_redis_prereq = "Redis 服务可用（DQ Monitor 需要）" not in txt
    return (no_obsolete and no_redis_prereq), f"no_obsolete_key={no_obsolete}, no_redis_prereq={no_redis_prereq}"

def p_w3_10():
    rules = [root / "docker/alert_rules.yml", root / "docker/alert_rules_ops.yml"]
    anchors = sorted(set(
        m.group(1)
        for rf in rules
        for m in re.finditer(r"docs/operations-guide\.md#([a-z0-9\-]+)", rf.read_text(encoding="utf-8"))
    ))
    ops = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    headings = set()
    for line in ops.splitlines():
        hm = re.match(r"^#+\s+(.+)$", line)
        if hm:
            slug = re.sub(r"[^\w\s-]", "", hm.group(1).lower()).strip()
            headings.add(re.sub(r"[\s]+", "-", slug))
        for am in re.finditer(r'id="([^"]+)"|name="([^"]+)"', line):
            headings.add(am.group(1) or am.group(2))
    missing = [a for a in anchors if a not in headings]
    return (len(anchors) >= 14 and len(missing) == 0), f"anchors={len(anchors)}, missing={len(missing)}"

def p_w3_11():
    p = root / "docs/architecture/ADR-0001-quasi-institutional-north-star.md"
    if not p.is_file():
        return False, "missing ADR-0001"
    txt = p.read_text(encoding="utf-8")
    ok = ("82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e" in txt) and ("DORA" in txt)
    return ok, f"adr_0001_valid={ok}"

ALL_PROBES = [
    ("W0-01", "QI-W0", "_StrictModel validate_assignment + live mutation block", p_w0_01),
    ("W0-02", "QI-W0", "_validate_live_safety requires risk.hard_limits.enabled", p_w0_02),
    ("W0-03", "QI-W0", "_validate_live_safety requires risk.exchange_health.enabled", p_w0_03),
    ("W0-04", "QI-W0", "_validate_live_safety requires non-empty state.audit_log_path", p_w0_04),
    ("W0-05", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in _OPERATIONAL_ENV_VARS (load_config safe)", p_w0_05),
    ("W0-06", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in SECRET_ENV_NAMES & no obsolete key", p_w0_06),
    ("W0-07", "QI-W0", "HashChainedAuditSink._resume_from_disk fail-closed verify_chain()", p_w0_07),
    ("W0-08", "QI-W0", "GatewayPreTradeGuard enforces price sanity/collar on reduce_only", p_w0_08),
    ("W0-09", "QI-W0", "AST dynamic-import gate allowlisting jsonable.py:85", p_w0_09),
    ("W0-10", "QI-W0", "Zero raw post-load execution.mode mutation in CLI/Web", p_w0_10),
    ("W1-01", "QI-W1", "compute_implementation_shortfall([]) -> INSUFFICIENT_SAMPLE + blocks_live", p_w1_01),
    ("W1-02", "QI-W1", "ISDiagnosticBand.INSUFFICIENT_SAMPLE declared in L0 tca_models", p_w1_02),
    ("W1-03", "QI-W1", "dsr.py:167 >= 0.95 aligned with promotion_fsm.py:135", p_w1_03),
    ("W1-04", "QI-W1", "validation_gate forwards non-Gaussian Lo DSR skew/kurtosis/returns", p_w1_04),
    ("W1-05", "QI-W1", "validation_gate Model-5 backtest includes slippage & funding/IS", p_w1_05),
    ("W1-06", "QI-W1", "require_implementation_shortfall wired in production caller", p_w1_06),
    ("W1-07", "QI-W1", "require_min_trl=True default + CSCV-PBO <= 0.25 gate", p_w1_07),
    ("W1-08", "QI-W1", "clean_ohlcv rejects non-causal fill_method='interpolate'", p_w1_08),
    ("W1-09", "QI-W1", "OpenInterestFeatures uses unit-pure OI (no mixed-unit spikes)", p_w1_09),
    ("W1-10", "QI-W1", "ml_ensemble._time_series_splits default purge_bars > 0", p_w1_10),
    ("W1-11", "QI-W1", "AIFactorStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_11),
    ("W1-12", "QI-W1", "MLEnsembleStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_12),
    ("W1-13", "QI-W1", "AITrainingPipeline drops tail NaN labels & requires real dag_hash", p_w1_13),
    ("W1-14", "QI-W1", "CLI ai train/register uses CanonicalPipeline + saves signed manifest", p_w1_14),
    ("W1-15", "QI-W1", "ModelArtifactLoader require_hmac=True + unwraps Pipeline/CalibratedClassifierCV", p_w1_15),
    ("W1-16", "QI-W1", "EsmaRecalibrationGuard + behavioral ml_test_score_gate > 3.5", p_w1_16),
    ("W2-01", "QI-W2", "PendingReservationLedger + SleeveRegistry + CVaRConstraintRepairer", p_w2_01),
    ("W2-02", "QI-W2", "RiskEngine uses typed SleeveRegistry (no substring _infer_sleeve)", p_w2_02),
    ("W2-03", "QI-W2", "TradingSession per-sleeve/symbol soft risk pause isolation", p_w2_03),
    ("W2-04", "QI-W2", "ModelRegistry require_human_approval=True & enforces STAGE_1_CONFORMANCE", p_w2_04),
    ("W2-05", "QI-W2", "DualHumanApproval + BlueGreenHandoverPlan + HysteresisRollbackPolicy in promotion_governance.py & weak sig rejected", p_w2_05),
    ("W2-06", "QI-W2", "Quasi-Inst 28d shadow soak + ML Test Score floor >= 3.5", p_w2_06),
    ("W2-07", "QI-W2", "SqliteOrderWal & HashChainedAuditSink auto-wired in TradingSession", p_w2_07),
    ("W2-08", "QI-W2", "check_clock_drift + probe_half_open + reconcile_wal_inflight prod callers", p_w2_08),
    ("W2-09", "QI-W2", "retire_on_rollback wired in production caller", p_w2_09),
    ("W2-10", "QI-W2", "replay.py wires ReplayClock + DeterministicIdProvider + deterministic_replay", p_w2_10),
    ("W2-11", "QI-W2", "RTS 6 machine-readable quantflow/config/algo_inventory.yaml", p_w2_11),
    ("W3-01", "QI-W3", "Signal-Trust bridge translating confidence_interval/top_attributions", p_w3_01),
    ("W3-02", "QI-W3", "use-session-stream.ts exponential-backoff SSE reconnect loop", p_w3_02),
    ("W3-03", "QI-W3", "StationHistoryStore rolling 30d override window + fsync + fail-closed chain", p_w3_03),
    ("W3-04", "QI-W3", "override_rate_provider wired into live TradingSession/SessionManager", p_w3_04),
    ("W3-05", "QI-W3", "web/app.py pre-start what_if_session + authenticated operator_id", p_w3_05),
    ("W3-06", "QI-W3", "ErrorBudgetPolicy 3-tier rolling 28/30d release freeze", p_w3_06),
    ("W3-07", "QI-W3", "docker/alert_rules.yml defines SessionAvailabilitySlowBurn", p_w3_07),
    ("W3-08", "QI-W3", "docker/alertmanager.yml configures real webhook/alert receivers", p_w3_08),
    ("W3-09", "QI-W3", "docs/operations-guide.md scrubs RECONCILIATION_SECRET_KEY & Redis prereq", p_w3_09),
    ("W3-10", "QI-W3", "14/14 alert runbook_url #anchors resolve in docs/operations-guide.md", p_w3_10),
    ("W3-11", "QI-W3", "docs/architecture/ADR-0001-quasi-institutional-north-star.md present", p_w3_11),
]

selected = [p for p in ALL_PROBES if wave_filter == "ALL" or p[1] == wave_filter]
results = [run_probe(pid, w, d, fn) for pid, w, d, fn in selected]
passed_n = sum(1 for r in results if r["passed"])
failed_n = len(results) - passed_n

if mode == "baseline":
    # In baseline mode on clean HEAD bf6df47, EVERY selected probe MUST fail (0 false-passes)
    false_passes = [r["id"] for r in results if r["passed"]]
    ok = len(false_passes) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "confirmed_red_on_head": failed_n,
        "false_passes": false_passes,
        "status": "PASS_BASELINE" if ok else "FAIL_BASELINE_FALSE_PASS",
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
else:
    failing = [{"id": r["id"], "detail": r["detail"]} for r in results if not r["passed"]]
    ok = len(failing) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "passed": passed_n,
        "failed": failed_n,
        "status": "PASS_ENFORCE" if ok else "FAIL_ENFORCE",
        "failing": failing,
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
'@
python -c $guardBPy $Mode $Wave
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

## Step 4: Quality Gates & Full Branch Coverage Exit Gate
```powershell
$ErrorActionPreference = 'Stop'
python -m ruff format --check quantflow tests scripts
python -m ruff check quantflow tests scripts
python -m mypy quantflow tests
python -m pytest --no-cov tests/unit/test_qi_w3_ux_sre_ops.py tests/unit/test_whatif_and_override_ledger.py tests/unit/test_web_contracts.py
python scripts/ml_test_score_gate.py
python scripts/export_station_openapi.py --check
python scripts/wcag_audit.py
npm --prefix frontend run lint
npm --prefix frontend test
npm --prefix frontend run build
python -m pytest tests --cov=quantflow --cov-branch --cov-fail-under=100
```
### Final Cross-Wave 48/48 Guard B Closure (QI-W3)
```powershell
$ErrorActionPreference = 'Stop'
$Wave = 'ALL'
$Mode = 'enforce'
$guardBPy = @'
import ast, inspect, json, math, os, re, sys, tempfile
from pathlib import Path

mode = sys.argv[1] if len(sys.argv) > 1 else "enforce"
wave_filter = sys.argv[2] if len(sys.argv) > 2 else "ALL"
root = Path.cwd()

def parse_file(rel: str) -> ast.Module:
    p = root / rel
    return ast.parse(p.read_text(encoding="utf-8"), filename=rel)

def calls_outside_def(rel: str, target_name: str, *, within_func: str | None = None) -> int:
    p = root / rel
    if not p.is_file():
        return 0
    tree = parse_file(rel)
    scope_nodes = [tree]
    if within_func is not None:
        scope_nodes = [
            n for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == within_func
        ]
    count = 0
    for scope in scope_nodes:
        for node in ast.walk(scope):
            if isinstance(node, ast.Call):
                fn = node.func
                if isinstance(fn, ast.Name) and fn.id == target_name:
                    count += 1
                elif isinstance(fn, ast.Attribute) and fn.attr == target_name:
                    count += 1
    return count

def run_probe(pid: str, wave: str, desc: str, fn):
    try:
        ok, detail = fn()
    except Exception as exc:
        ok, detail = False, f"{type(exc).__name__}: {exc}"
    return {"id": pid, "wave": wave, "desc": desc, "passed": bool(ok), "detail": str(detail)}

# ---------------- QI-W0 Probes (10) ----------------
def p_w0_01():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig, _StrictModel
    va = bool(_StrictModel.model_config.get("validate_assignment", False))
    cfg = AppConfig()
    blocked = False
    try:
        cfg.execution.mode = "live"
    except (ValidationError, ValueError):
        blocked = True
    return (va and blocked), f"validate_assignment={va}, live_mutation_blocked={blocked}"

def p_w0_02():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": False}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.hard_limits.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_03():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": False}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.exchange_health.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_04():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": ""},
        )
        return False, "accepted live mode with empty state.audit_log_path"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_05():
    from quantflow.common.config import _OPERATIONAL_ENV_VARS, load_config
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        cfg = load_config()
        in_ops = "QUANTFLOW_ARTIFACT_HMAC_KEY" in _OPERATIONAL_ENV_VARS
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in _OPERATIONAL_ENV_VARS
        return (cfg is not None and in_ops and no_obsolete), f"in_ops={in_ops}, no_obsolete={no_obsolete}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_06():
    from quantflow.common.redaction import SECRET_ENV_NAMES, redact_secrets
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        in_names = "QUANTFLOW_ARTIFACT_HMAC_KEY" in SECRET_ENV_NAMES
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in SECRET_ENV_NAMES
        scrubbed = "qf-probe-hmac-secret-999" not in redact_secrets("err: qf-probe-hmac-secret-999")
        return (in_names and no_obsolete and scrubbed), f"in_names={in_names}, no_obsolete={no_obsolete}, scrubbed={scrubbed}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_07():
    from quantflow.common.audit import HashChainedAuditSink
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "audit.jsonl"
        sink = HashChainedAuditSink(p, hmac_secret="")
        sink.record(decision="ALLOW", reason="ok", symbol="BTC/USDT")
        raw = p.read_text(encoding="utf-8").replace("ALLOW", "TAMPERED")
        p.write_text(raw, encoding="utf-8")
        try:
            HashChainedAuditSink(p, hmac_secret="")
            return False, "_resume_from_disk accepted tampered audit chain without verify_chain()"
        except (ValueError, RuntimeError) as exc:
            return True, f"fail-closed on tampered chain: {exc}"

def p_w0_08():
    from quantflow.common.pretrade import HardRiskLimits, PreTradeCheckRequest
    from quantflow.execution.pretrade_guard import GatewayPreTradeGuard
    guard = GatewayPreTradeGuard(HardRiskLimits(enabled=True, price_collar_pct=0.05))
    dec = guard.check(PreTradeCheckRequest(
        symbol="BTC/USDT", side="sell", quantity=1.0, price=1.0, reference_price=100000.0, reduce_only=True
    ))
    return (not dec.allowed), f"reduce_only extreme collar allowed={dec.allowed}, code={dec.code}"

def p_w0_09():
    txt = (root / "tests/unit/test_architecture_layers.py").read_text(encoding="utf-8")
    ok = ("import_module" in txt) and ("__import__" in txt) and ("jsonable.py" in txt)
    return ok, f"dynamic_import_ast_gate_with_jsonable_allowlist={ok}"

def p_w0_10():
    def has_raw_mode_assign(rel: str) -> bool:
        tree = parse_file(rel)
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Attribute) and t.attr == "mode" and isinstance(t.value, ast.Attribute) and t.value.attr == "execution":
                        return True
        return False
    cli_bad = has_raw_mode_assign("quantflow/cli/main.py")
    web_bad = has_raw_mode_assign("quantflow/web/session_manager.py")
    return (not cli_bad and not web_bad), f"cli_raw_mode_assign={cli_bad}, web_raw_mode_assign={web_bad}"

# ---------------- QI-W1 Probes (16) ----------------
def p_w1_01():
    from quantflow.strategy.research.tca_is import compute_implementation_shortfall
    rep = compute_implementation_shortfall([])
    ok = (rep.diagnostic_band.value == "insufficient_sample") and (rep.blocks_live_promotion is True)
    return ok, f"band={rep.diagnostic_band.value}, blocks={rep.blocks_live_promotion}"

def p_w1_02():
    from quantflow.common.tca_models import ISDiagnosticBand
    ok = hasattr(ISDiagnosticBand, "INSUFFICIENT_SAMPLE")
    return ok, f"has_INSUFFICIENT_SAMPLE={ok}"

def p_w1_03():
    src = (root / "quantflow/strategy/validation/dsr.py").read_text(encoding="utf-8")
    ok = ('"passed": dsr >= 0.95' in src) or ("dsr >= 0.95" in src)
    return ok, f"dsr_ge_095_aligned={ok}"

def p_w1_04():
    tree = parse_file("quantflow/strategy/validation/gate.py")
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    forwards = any(k in src for k in ('"skew"', '"excess_kurtosis"', '"kurtosis"', '"returns"'))
    return forwards, f"gate_forwards_non_gaussian_dsr_moments={forwards}"

def p_w1_05():
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    m = re.search(r"BacktestEngine\(\)\.run_backtest\((.*?)\)", src, re.S)
    call_txt = m.group(1) if m else ""
    ok = ("slippage=" in call_txt) and ("funding" in call_txt or "funding_rate" in src)
    return ok, f"model5_backtest_args={call_txt.strip()[:80]}"

def p_w1_06():
    c1 = calls_outside_def("quantflow/strategy/validation/cost_fidelity.py", "require_implementation_shortfall")
    c2 = calls_outside_def("quantflow/strategy/model_registry.py", "require_implementation_shortfall")
    ok = (c1 + c2) >= 1
    return ok, f"prod_calls_cost_fidelity={c1}, model_registry={c2}"

def p_w1_07():
    from quantflow.strategy.validation.gate import validation_gate
    sig = inspect.signature(validation_gate)
    req_min = sig.parameters["require_min_trl"].default is True
    pbo_src = (root / "quantflow/strategy/validation/pbo.py").read_text(encoding="utf-8")
    pbo_param = ("pbo_ceiling" in pbo_src) or ("pbo < 0.25" in pbo_src) or ("pbo <= 0.25" in pbo_src)
    return (req_min and pbo_param), f"require_min_trl_default={req_min}, pbo_25_gate={pbo_param}"

def p_w1_08():
    import pandas as pd
    from quantflow.data.cleaner import clean_ohlcv
    df = pd.DataFrame({
        "timestamp": [1700000000000, 1700003600000, 1700007200000],
        "open": [100.0, float("nan"), 102.0],
        "high": [101.0, float("nan"), 103.0],
        "low": [99.0, float("nan"), 101.0],
        "close": [100.0, float("nan"), 102.0],
        "volume": [10.0, 10.0, 10.0],
    })
    try:
        clean_ohlcv(df, fill_method="interpolate", validate_no_future_leak=False)
        return False, "clean_ohlcv permitted non-causal fill_method='interpolate'"
    except Exception as exc:
        return True, f"rejected interpolate: {type(exc).__name__}"

def p_w1_09():
    import pandas as pd
    from quantflow.indicators.meta_features import OpenInterestFeatures
    oi = pd.DataFrame({
        "timestamp": [1000, 2000, 3000],
        "open_interest": [100.0, 1000000.0, 100.0],
        "open_interest_usd": [1000000.0, 1000000.0, 1000000.0],
        "oi_usd": [1000000.0, 1000000.0, 1000000.0],
    })
    out = OpenInterestFeatures().compute(oi)
    chg = float(out["oi_change_1"].iloc[1])
    ok = math.isfinite(chg) and abs(chg) < 1e-9
    return ok, f"unit_pure_oi_change_1={chg}"

def p_w1_10():
    from quantflow.strategy.templates.ml_ensemble import _time_series_splits
    default_purge = inspect.signature(_time_series_splits).parameters["purge_bars"].default
    ok = isinstance(default_purge, int) and default_purge > 0
    return ok, f"_time_series_splits default purge_bars={default_purge}"

def p_w1_11():
    c = calls_outside_def("quantflow/strategy/templates/ai_factor_strategy.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ai_factor.on_bar evaluate_drift ast.Call count={c}"

def p_w1_12():
    c = calls_outside_def("quantflow/strategy/templates/ml_ensemble.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ml_ensemble.on_bar evaluate_drift ast.Call count={c}"

def p_w1_13():
    src = (root / "quantflow/strategy/ai_training.py").read_text(encoding="utf-8")
    no_nan_zero = "np.where(np.isnan(y), 0, y)" not in src
    no_shape_fallback = "dag_hash = pipeline_dag_hash or f_hash" not in src
    return (no_nan_zero and no_shape_fallback), f"no_nan_zero={no_nan_zero}, no_shape_fallback={no_shape_fallback}"

def p_w1_14():
    src = (root / "quantflow/cli/main.py").read_text(encoding="utf-8")
    uses_canon = "DefaultCanonicalFeaturePipeline" in src
    passes_art = "artifact_dir=" in src
    passes_manifest = "artifact_manifest=" in src
    return (uses_canon and passes_art and passes_manifest), f"canon={uses_canon}, artifact_dir={passes_art}, manifest={passes_manifest}"

def p_w1_15():
    import numpy as np
    import pandas as pd
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
    from quantflow.strategy.model_artifact import ModelArtifactLoader, compute_local_attributions
    req_default = inspect.signature(ModelArtifactLoader.__init__).parameters["require_hmac"].default is True
    X = pd.DataFrame({"f1": np.linspace(-2, 2, 40), "f2": np.sin(np.linspace(0, 6, 40))})
    y = (X["f1"] > 0).astype(int)
    pipe = Pipeline([("s", StandardScaler()), ("clf", LogisticRegression())]).fit(X, y)
    cal = CalibratedClassifierCV(LogisticRegression(), cv=3).fit(X, y)
    row = pd.Series({"f1": 1.5, "f2": 0.5})
    a_pipe = compute_local_attributions(pipe, row, ["f1", "f2"], top_k=2)
    a_cal = compute_local_attributions(cal, row, ["f1", "f2"], top_k=2)
    unwrapped_pipe = any(abs(a.contribution - a.value) > 1e-6 for a in a_pipe)
    unwrapped_cal = any(abs(a.contribution - a.value) > 1e-6 for a in a_cal)
    return (req_default and unwrapped_pipe and unwrapped_cal), f"require_hmac={req_default}, pipe={unwrapped_pipe}, cal={unwrapped_cal}"

def p_w1_16():
    has_esma = (root / "quantflow/common/ml_governance.py").is_file() or (
        "EsmaRecalibrationGuard" in (root / "quantflow/strategy/drift_monitor.py").read_text(encoding="utf-8")
    )
    gate_src = (root / "scripts/ml_test_score_gate.py").read_text(encoding="utf-8")
    no_def_test_grep = '"def test_"' not in gate_src
    raised_floor = ("min_score: float = 3.5" in gate_src) or ("default=3.5" in gate_src)
    return (has_esma and no_def_test_grep and raised_floor), f"esma={has_esma}, no_def_test={no_def_test_grep}, floor_3_5={raised_floor}"

# ---------------- QI-W2 Probes (11) ----------------
def p_w2_01():
    p = root / "quantflow/common/portfolio_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/portfolio_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(sym in txt for sym in ("PendingReservationLedger", "SleeveRegistry", "CVaRConstraintRepairer"))
    return ok, f"portfolio_governance_symbols={ok}"

def p_w2_02():
    src = (root / "quantflow/signal/risk_engine.py").read_text(encoding="utf-8")
    ok = ("SleeveRegistry" in src) and ("def _infer_sleeve(" not in src)
    return ok, f"typed_sleeve_registry_wired={ok}"

def p_w2_03():
    src = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    ok = ("if self._risk_pauses.is_paused:" not in src) and ("is_paused_for" in src or "sleeve" in src.lower())
    return ok, f"per_sleeve_pause_isolation={ok}"

def p_w2_04():
    from quantflow.strategy.model_registry import ModelRegistry
    req_h = inspect.signature(ModelRegistry.__init__).parameters["require_human_approval"].default is True
    src = (root / "quantflow/strategy/model_registry.py").read_text(encoding="utf-8")
    no_skip_s1 = '"promotion_stage": PromotionStage.STAGE_1_CONFORMANCE.value' in src
    return (req_h and no_skip_s1), f"require_human_approval={req_h}, enforces_stage_1={no_skip_s1}"

def p_w2_05():
    from quantflow.strategy.validation.promotion_fsm import HumanLiveApproval
    pg = root / "quantflow/common/promotion_governance.py"
    required_syms = ("DualHumanApproval", "BlueGreenHandoverPlan", "HysteresisRollbackPolicy")
    found_syms = set()
    if pg.is_file():
        pg_tree = parse_file("quantflow/common/promotion_governance.py")
        found_syms = {
            n.name for n in ast.walk(pg_tree)
            if isinstance(n, (ast.ClassDef, ast.FunctionDef))
        }
    missing_syms = [s for s in required_syms if s not in found_syms]
    has_gov_symbols = pg.is_file() and not missing_syms
    weak = HumanLiveApproval(approved_by="alice", approval_signature="ok", notional_cap_usd=1000.0)
    rejects_weak = len(weak.validate()) > 0
    return (has_gov_symbols and rejects_weak), (
        f"promotion_governance={pg.is_file()}, missing_syms={missing_syms}, rejects_weak_sig={rejects_weak}"
    )

def p_w2_06():
    from quantflow.common.config import PaperReadinessConfig
    from quantflow.strategy.validation.promotion_fsm import PromotionGateFSM
    days_ok = PaperReadinessConfig().min_paper_days >= 28.0
    floor = inspect.signature(PromotionGateFSM.evaluate_stage_1_to_2).parameters["min_score_floor"].default
    floor_ok = float(floor) >= 3.5
    return (days_ok and floor_ok), f"min_paper_days={PaperReadinessConfig().min_paper_days}, min_score_floor={floor}"

def p_w2_07():
    c_wal = calls_outside_def("quantflow/trading/session.py", "SqliteOrderWal")
    c_aud = calls_outside_def("quantflow/trading/session.py", "HashChainedAuditSink")
    return (c_wal >= 1 and c_aud >= 1), f"session_calls SqliteOrderWal={c_wal}, HashChainedAuditSink={c_aud}"

def p_w2_08():
    c_clk = calls_outside_def("quantflow/trading/session.py", "check_clock_drift")
    c_prb = calls_outside_def("quantflow/trading/session.py", "probe_half_open") + calls_outside_def("quantflow/execution/engine.py", "probe_half_open")
    c_rec = calls_outside_def("quantflow/trading/session.py", "reconcile_wal_inflight")
    return (c_clk >= 1 and c_prb >= 1 and c_rec >= 1), f"clock={c_clk}, probe={c_prb}, wal_recon={c_rec}"

def p_w2_09():
    total = sum(
        calls_outside_def(p.relative_to(root).as_posix(), "retire_on_rollback")
        for p in sorted((root / "quantflow").rglob("*.py"))
    )
    return total >= 1, f"prod_calls_retire_on_rollback={total}"

def p_w2_10():
    src = (root / "quantflow/trading/replay.py").read_text(encoding="utf-8")
    ok = ("ReplayClock" in src) and ("DeterministicIdProvider" in src) and ("deterministic_replay=True" in src)
    return ok, f"replay_deterministic_wiring={ok}"

def p_w2_11():
    p = root / "quantflow/config/algo_inventory.yaml"
    if not p.is_file():
        return False, "missing quantflow/config/algo_inventory.yaml"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("owner", "operator", "venue", "strategy_version", "risk_limits", "status"))
    return ok, f"algo_inventory_valid={ok}"

# ---------------- QI-W3 Probes (11) ----------------
def p_w3_01():
    has_bridge = (root / "quantflow/common/signal_trust_bridge.py").is_file()
    sm_src = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    wired = ("confidence_lower" in sm_src) and ("factor_attributions" in sm_src)
    return (has_bridge and wired), f"bridge_file={has_bridge}, session_manager_wired={wired}"

def p_w3_02():
    src = (root / "frontend/src/hooks/use-session-stream.ts").read_text(encoding="utf-8")
    ok = ("setTimeout" in src) and ("backoff" in src.lower() or "retry" in src.lower() or "reconnect" in src.lower())
    return ok, f"sse_reconnect_loop={ok}"

def p_w3_03():
    src = (root / "quantflow/web/history.py").read_text(encoding="utf-8")
    has_30d = ("timedelta(days=30)" in src) or ("window_days" in src)
    has_fsync = "os.fsync" in src
    fail_closed_chain = ("if not chain_valid:" in src)
    return (has_30d and has_fsync and fail_closed_chain), f"30d={has_30d}, fsync={has_fsync}, fail_closed={fail_closed_chain}"

def p_w3_04():
    s1 = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    s2 = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    ok = ("override_rate_provider=" in s1) or ("override_rate_provider=" in s2)
    return ok, f"live_override_rate_provider_wired={ok}"

def p_w3_05():
    src = (root / "quantflow/web/app.py").read_text(encoding="utf-8")
    c_wi = calls_outside_def("quantflow/web/app.py", "what_if_session", within_func="_session_start")
    has_op = "operator_id" in src
    return (c_wi >= 1 and has_op), f"start_what_if_calls={c_wi}, operator_id_bound={has_op}"

def p_w3_06():
    p = root / "quantflow/common/sre_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/sre_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("ErrorBudgetPolicy", "ErrorBudgetTier", "FREEZE", "DUAL_REVIEW"))
    return ok, f"error_budget_policy_present={ok}"

def p_w3_07():
    txt = (root / "docker/alert_rules.yml").read_text(encoding="utf-8")
    ok = "SessionAvailabilitySlowBurn" in txt
    return ok, f"has_SessionAvailabilitySlowBurn={ok}"

def p_w3_08():
    txt = (root / "docker/alertmanager.yml").read_text(encoding="utf-8")
    ok = "webhook_configs:" in txt or "email_configs:" in txt or "slack_configs:" in txt
    return ok, f"alertmanager_real_receivers={ok}"

def p_w3_09():
    txt = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    no_obsolete = "RECONCILIATION_SECRET_KEY" not in txt
    no_redis_prereq = "Redis 服务可用（DQ Monitor 需要）" not in txt
    return (no_obsolete and no_redis_prereq), f"no_obsolete_key={no_obsolete}, no_redis_prereq={no_redis_prereq}"

def p_w3_10():
    rules = [root / "docker/alert_rules.yml", root / "docker/alert_rules_ops.yml"]
    anchors = sorted(set(
        m.group(1)
        for rf in rules
        for m in re.finditer(r"docs/operations-guide\.md#([a-z0-9\-]+)", rf.read_text(encoding="utf-8"))
    ))
    ops = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    headings = set()
    for line in ops.splitlines():
        hm = re.match(r"^#+\s+(.+)$", line)
        if hm:
            slug = re.sub(r"[^\w\s-]", "", hm.group(1).lower()).strip()
            headings.add(re.sub(r"[\s]+", "-", slug))
        for am in re.finditer(r'id="([^"]+)"|name="([^"]+)"', line):
            headings.add(am.group(1) or am.group(2))
    missing = [a for a in anchors if a not in headings]
    return (len(anchors) >= 14 and len(missing) == 0), f"anchors={len(anchors)}, missing={len(missing)}"

def p_w3_11():
    p = root / "docs/architecture/ADR-0001-quasi-institutional-north-star.md"
    if not p.is_file():
        return False, "missing ADR-0001"
    txt = p.read_text(encoding="utf-8")
    ok = ("82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e" in txt) and ("DORA" in txt)
    return ok, f"adr_0001_valid={ok}"

ALL_PROBES = [
    ("W0-01", "QI-W0", "_StrictModel validate_assignment + live mutation block", p_w0_01),
    ("W0-02", "QI-W0", "_validate_live_safety requires risk.hard_limits.enabled", p_w0_02),
    ("W0-03", "QI-W0", "_validate_live_safety requires risk.exchange_health.enabled", p_w0_03),
    ("W0-04", "QI-W0", "_validate_live_safety requires non-empty state.audit_log_path", p_w0_04),
    ("W0-05", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in _OPERATIONAL_ENV_VARS (load_config safe)", p_w0_05),
    ("W0-06", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in SECRET_ENV_NAMES & no obsolete key", p_w0_06),
    ("W0-07", "QI-W0", "HashChainedAuditSink._resume_from_disk fail-closed verify_chain()", p_w0_07),
    ("W0-08", "QI-W0", "GatewayPreTradeGuard enforces price sanity/collar on reduce_only", p_w0_08),
    ("W0-09", "QI-W0", "AST dynamic-import gate allowlisting jsonable.py:85", p_w0_09),
    ("W0-10", "QI-W0", "Zero raw post-load execution.mode mutation in CLI/Web", p_w0_10),
    ("W1-01", "QI-W1", "compute_implementation_shortfall([]) -> INSUFFICIENT_SAMPLE + blocks_live", p_w1_01),
    ("W1-02", "QI-W1", "ISDiagnosticBand.INSUFFICIENT_SAMPLE declared in L0 tca_models", p_w1_02),
    ("W1-03", "QI-W1", "dsr.py:167 >= 0.95 aligned with promotion_fsm.py:135", p_w1_03),
    ("W1-04", "QI-W1", "validation_gate forwards non-Gaussian Lo DSR skew/kurtosis/returns", p_w1_04),
    ("W1-05", "QI-W1", "validation_gate Model-5 backtest includes slippage & funding/IS", p_w1_05),
    ("W1-06", "QI-W1", "require_implementation_shortfall wired in production caller", p_w1_06),
    ("W1-07", "QI-W1", "require_min_trl=True default + CSCV-PBO <= 0.25 gate", p_w1_07),
    ("W1-08", "QI-W1", "clean_ohlcv rejects non-causal fill_method='interpolate'", p_w1_08),
    ("W1-09", "QI-W1", "OpenInterestFeatures uses unit-pure OI (no mixed-unit spikes)", p_w1_09),
    ("W1-10", "QI-W1", "ml_ensemble._time_series_splits default purge_bars > 0", p_w1_10),
    ("W1-11", "QI-W1", "AIFactorStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_11),
    ("W1-12", "QI-W1", "MLEnsembleStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_12),
    ("W1-13", "QI-W1", "AITrainingPipeline drops tail NaN labels & requires real dag_hash", p_w1_13),
    ("W1-14", "QI-W1", "CLI ai train/register uses CanonicalPipeline + saves signed manifest", p_w1_14),
    ("W1-15", "QI-W1", "ModelArtifactLoader require_hmac=True + unwraps Pipeline/CalibratedClassifierCV", p_w1_15),
    ("W1-16", "QI-W1", "EsmaRecalibrationGuard + behavioral ml_test_score_gate > 3.5", p_w1_16),
    ("W2-01", "QI-W2", "PendingReservationLedger + SleeveRegistry + CVaRConstraintRepairer", p_w2_01),
    ("W2-02", "QI-W2", "RiskEngine uses typed SleeveRegistry (no substring _infer_sleeve)", p_w2_02),
    ("W2-03", "QI-W2", "TradingSession per-sleeve/symbol soft risk pause isolation", p_w2_03),
    ("W2-04", "QI-W2", "ModelRegistry require_human_approval=True & enforces STAGE_1_CONFORMANCE", p_w2_04),
    ("W2-05", "QI-W2", "DualHumanApproval + BlueGreenHandoverPlan + HysteresisRollbackPolicy in promotion_governance.py & weak sig rejected", p_w2_05),
    ("W2-06", "QI-W2", "Quasi-Inst 28d shadow soak + ML Test Score floor >= 3.5", p_w2_06),
    ("W2-07", "QI-W2", "SqliteOrderWal & HashChainedAuditSink auto-wired in TradingSession", p_w2_07),
    ("W2-08", "QI-W2", "check_clock_drift + probe_half_open + reconcile_wal_inflight prod callers", p_w2_08),
    ("W2-09", "QI-W2", "retire_on_rollback wired in production caller", p_w2_09),
    ("W2-10", "QI-W2", "replay.py wires ReplayClock + DeterministicIdProvider + deterministic_replay", p_w2_10),
    ("W2-11", "QI-W2", "RTS 6 machine-readable quantflow/config/algo_inventory.yaml", p_w2_11),
    ("W3-01", "QI-W3", "Signal-Trust bridge translating confidence_interval/top_attributions", p_w3_01),
    ("W3-02", "QI-W3", "use-session-stream.ts exponential-backoff SSE reconnect loop", p_w3_02),
    ("W3-03", "QI-W3", "StationHistoryStore rolling 30d override window + fsync + fail-closed chain", p_w3_03),
    ("W3-04", "QI-W3", "override_rate_provider wired into live TradingSession/SessionManager", p_w3_04),
    ("W3-05", "QI-W3", "web/app.py pre-start what_if_session + authenticated operator_id", p_w3_05),
    ("W3-06", "QI-W3", "ErrorBudgetPolicy 3-tier rolling 28/30d release freeze", p_w3_06),
    ("W3-07", "QI-W3", "docker/alert_rules.yml defines SessionAvailabilitySlowBurn", p_w3_07),
    ("W3-08", "QI-W3", "docker/alertmanager.yml configures real webhook/alert receivers", p_w3_08),
    ("W3-09", "QI-W3", "docs/operations-guide.md scrubs RECONCILIATION_SECRET_KEY & Redis prereq", p_w3_09),
    ("W3-10", "QI-W3", "14/14 alert runbook_url #anchors resolve in docs/operations-guide.md", p_w3_10),
    ("W3-11", "QI-W3", "docs/architecture/ADR-0001-quasi-institutional-north-star.md present", p_w3_11),
]

selected = [p for p in ALL_PROBES if wave_filter == "ALL" or p[1] == wave_filter]
results = [run_probe(pid, w, d, fn) for pid, w, d, fn in selected]
passed_n = sum(1 for r in results if r["passed"])
failed_n = len(results) - passed_n

if mode == "baseline":
    # In baseline mode on clean HEAD bf6df47, EVERY selected probe MUST fail (0 false-passes)
    false_passes = [r["id"] for r in results if r["passed"]]
    ok = len(false_passes) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "confirmed_red_on_head": failed_n,
        "false_passes": false_passes,
        "status": "PASS_BASELINE" if ok else "FAIL_BASELINE_FALSE_PASS",
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
else:
    failing = [{"id": r["id"], "detail": r["detail"]} for r in results if not r["passed"]]
    ok = len(failing) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "passed": passed_n,
        "failed": failed_n,
        "status": "PASS_ENFORCE" if ok else "FAIL_ENFORCE",
        "failing": failing,
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
'@
python -c $guardBPy $Mode $Wave
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

## Step 5: Independent Cross-Provider Dual-Verdict Review (Antigravity Host: agy + codex; fallback claude)
```powershell
$ErrorActionPreference = 'Stop'
$CodePrompt = 'Read-only independent code-diff audit for QI-W3 (qi-w3-station-trust-sre-ops): verify 6-layer DAG (L0..L8), zero bypasses of live safety/redaction/audit/TCA/ML contracts, zero modification of the 8 user non-touch paths or 5 ADR-0001 frozen research docs. Return PASS/FAIL with file:line evidence.'
$TestPrompt = 'Read-only independent test & anti-Goodhart audit for QI-W3 (qi-w3-station-trust-sre-ops): verify zero empty-assertion or assert-True-only tests, zero pragma/type-ignore/noqa creep, real behavioral coverage of W3-01..W3-11 (11 probes) + ALL (48 probes), and 100% branch coverage integrity. Return PASS/FAIL with file:line evidence.'
evolve agent exec $CodePrompt --to agy --mode analysis --model gemini-helium-xhigh
evolve agent exec $TestPrompt --to codex --mode analysis
```

## Step 6: Decision Gate & Stop-Loss Escape Valves
- **3-Strike Cap**: `--retry-max 3` per step. On `Retry limit exceeded`, STOP and escalate.
- **Spec-Conflict / Confidence < 60 / `REGROUND_HALT`**: NEVER `proceed`; execute `escalate` or targeted `fix --target-step`.
- **Turn-Cap Valve**: Cap single-wave autonomous loop at 25 turns; checkpoint via `evolve run complete` before yielding.
```powershell
$ErrorActionPreference = 'Stop'
$SessionId = 'qi-w3-station-trust-sre-ops'
# 1. Proceed after every-3-step reground (CONFIDENCE >= 60, zero boundary drift)
evolve run decide 'post-reground-1' --session $SessionId --verdict proceed --confidence 88 --evidence 'Guard A exit 0 + targeted pytest green' --summary 'QI wave reground-1 clean'
# 2. Fix loop back to concrete valid step-id when a probe or review fails
evolve run decide 'post-review' --session $SessionId --verdict fix --confidence 55 --target-step 'step-3-execute-core' --evidence 'Guard B probe failure' --summary 'Reopen core execution to close failing behavioral probe'
# 3. Mandatory escalate on REGROUND_HALT or CONFIDENCE < 60 without local fix
evolve run decide 'post-reground-2' --session $SessionId --verdict escalate --confidence 45 --evidence 'Spec conflict / retry exhaustion' --summary 'Escalate to human operator before proceeding'
# 4. Final Goal Audit & Session Complete (only after Guard A=0, Guard B=0, Dual-Verdict=PASS, cov100=PASS)
evolve run decide 'post-goal-audit' --session $SessionId --verdict proceed --confidence 95 --evidence 'All G1-G4 done_when + Guard B green' --summary 'All wave goals satisfied'
evolve run decide 'post-execution' --session $SessionId --verdict proceed --confidence 95 --evidence 'Full pytest cov100 + Dual-Verdict PASS' --summary 'Close wave session'
evolve session complete --session $SessionId
```
````

##### `QI-W3` × Claude Code（`/goal` 严格 Stdout 转录证据契约）

````markdown
/goal Wave QI-W3: Station Calibrated Trust Bridge, SSE Reconnect, 30d Override Ledger, Error Budget Freeze & Ops/DR Closure (qi-w3-station-trust-sre-ops)

## Strict Transcript-Only Stop-Evaluator Contract
Claude Code's Stop evaluator inspects **visible stdout transcript only**. You MUST execute EVERY verification command below in exact order (generate test/JUnit/coverage artifacts BEFORE parsing them) and print full machine-readable JSON/exit-code output directly to stdout before claiming DONE.

## Scope & Hard Guardrails (QI-W3)
- **Owned In-Scope Files**: `quantflow/common/sre_governance.py, quantflow/common/signal_trust_bridge.py, quantflow/web/app.py, quantflow/web/session_manager.py, quantflow/web/history.py, quantflow/web/schemas.py, quantflow/web/service.py, frontend/src/hooks/use-session-stream.ts, frontend/src/panels/execution.tsx, frontend/src/lib/generated/api-types.ts, frontend/src/lib/generated/station-openapi.json, docker/alertmanager.yml, docker/alert_rules.yml, docker/alert_rules_ops.yml, docs/operations-guide.md, docs/architecture/ADR-0001-quasi-institutional-north-star.md, tests/unit/test_qi_w3_ux_sre_ops.py`
- **Forbidden Non-Touch**: 8 uncommitted user paths (`AGENTS.md`, deleted `CLAUDE.md`, `scripts/kol_*.ps1`, `.codegraph/`, `wiki/`) + 5 ADR-0001 frozen research docs (`README.md`, `Candidate-Baseline-(0, 3, 4, 5).md`).
- **Goals**:
- **G1**: Bridge Signal-Trust schema end-to-end and add exponential-backoff SSE reconnect in Station UI | Done when: session_manager translates confidence_interval/top_attributions into confidence_lower/confidence_upper/factor_attributions, use-session-stream.ts retries with bounded exponential backoff, and OpenAPI/TS --check + frontend lint/test/build pass
- **G2**: Upgrade Human Override ledger to rolling 30d window + fsync + fail-closed chain and wire live override_rate_provider + server-side whatIf + operator_id | Done when: history.py windows overrides by 30 days, fsyncs writes, rejects broken chains fail-closed; live TradingSession/SessionManager injects override_rate_provider; app.py runs what_if_session on _session_start and records authenticated operator_id on overrides
- **G3**: Implement 24x7 99.99% ErrorBudgetPolicy 3-tier freeze, SessionAvailabilitySlowBurn, and real Alertmanager receivers | Done when: ErrorBudgetPolicy evaluates >50% NORMAL / 25-50% DUAL_REVIEW / <25% FREEZE + >=20% burn postmortem, alert_rules.yml defines SessionAvailabilitySlowBurn (6x 30m/6h), and alertmanager.yml defines real webhook_configs receivers
- **G4**: Scrub obsolete RECONCILIATION_SECRET_KEY & retired Redis prereq, repair 14/14 runbook anchors, publish ADR-0001, and pass full 48/48 Guard B ALL | Done when: docs/operations-guide.md has 0 RECONCILIATION_SECRET_KEY, 0 Redis prereq, and 14/14 valid runbook #anchors; ADR-0001 locks all 5x64-hex frozen docs + quarterly KillSwitch & annual DORA DR calendar; Guard A + Guard B -Mode enforce -Wave ALL (48/48) + full coverage pass

## Ordered Verification & Evidence Pipeline (Run in Exact Sequence)

### 1. Run Targeted Tests & Generate JUnit Receipt FIRST (Before Reading Receipt)
```powershell
$ErrorActionPreference = 'Stop'
$TmpDir = Join-Path (Get-Location) '.evolve/tmp'
New-Item -ItemType Directory -Force -Path $TmpDir | Out-Null
$JunitPath = Join-Path $TmpDir 'qi-w3_junit.xml'
python -m pytest --no-cov tests/unit/test_qi_w3_ux_sre_ops.py tests/unit/test_whatif_and_override_ledger.py tests/unit/test_web_contracts.py --junitxml=$JunitPath
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$JunitCheckPy = @'
import sys
import xml.etree.ElementTree as ET

root = ET.parse(sys.argv[1]).getroot()
ts = root if root.tag == "testsuite" else root.find("testsuite")
errs = int(ts.attrib.get("errors", 0)) + int(ts.attrib.get("failures", 0))
print(f"JUNIT_VERIFIED tests={ts.attrib.get('tests')} failures={errs}")
sys.exit(0 if errs == 0 else 1)
'@
$JunitCheckPy | python - $JunitPath
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

### 2. Self-Contained Guard A (Hygiene, Frozen Docs, 8/8 User Paths & Anti-Goodhart)
```powershell
$ErrorActionPreference = 'Stop'
$guardAPy = @'
import ast, hashlib, json, subprocess, sys
from pathlib import Path

root = Path.cwd()
errors = []

# 1. Code hygiene ratchets (exact HEAD bf6df47 ceilings: pragma<=27, type:ignore<=3, noqa<=4)
pragma_count = 0
type_ignore_count = 0
noqa_count = 0
bad_dyn_imports = []
ALLOWED_DYN = {("quantflow/common/jsonable.py", 85)}

for py_file in sorted((root / "quantflow").rglob("*.py")):
    rel = py_file.relative_to(root).as_posix()
    txt = py_file.read_text(encoding="utf-8")
    for line in txt.splitlines():
        if "# pragma:" in line:
            pragma_count += 1
        if "# type: ignore" in line:
            type_ignore_count += 1
        if "# noqa" in line:
            noqa_count += 1
    tree = ast.parse(txt, filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fn = node.func
            is_dyn = (
                (isinstance(fn, ast.Attribute) and fn.attr == "import_module")
                or (isinstance(fn, ast.Name) and fn.id == "__import__")
            )
            if is_dyn and (rel, node.lineno) not in ALLOWED_DYN:
                bad_dyn_imports.append(f"{rel}:{node.lineno}")

if pragma_count > 27:
    errors.append(f"pragma ratchet exceeded: {pragma_count} > 27")
if type_ignore_count > 3:
    errors.append(f"type:ignore ratchet exceeded: {type_ignore_count} > 3")
if noqa_count > 4:
    errors.append(f"noqa ratchet exceeded: {noqa_count} > 4")
if bad_dyn_imports:
    errors.append(f"unallowlisted dynamic imports in quantflow/: {bad_dyn_imports}")

# 2. Frontend real-stack & stale-path guard (JSON key check — zero 'echarts' substring collision on recharts)
pkg = json.loads((root / "frontend/package.json").read_text(encoding="utf-8"))
all_deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
if "echarts" in all_deps:
    errors.append("forbidden echarts dependency detected in frontend/package.json")
for required_dep in ("recharts", "lightweight-charts", "@radix-ui/react-dialog"):
    if required_dep not in all_deps:
        errors.append(f"missing verified real frontend dep: {required_dep}")
if (root / "frontend/src/lib/station-types.ts").exists():
    errors.append("stale frontend/src/lib/station-types.ts must not exist; use generated/api-types.ts")
for gen_path in (
    "frontend/src/lib/generated/api-types.ts",
    "frontend/src/lib/generated/station-openapi.json",
):
    if not (root / gen_path).is_file():
        errors.append(f"missing generated OpenAPI/TS artifact: {gen_path}")

# 3. ADR-0001 5/5 frozen research baseline docs (full 64-hex SHA-256 locks)
frozen_docs = {
    "docs/research/README.md": "82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e",
    "docs/research/Candidate-Baseline-0.md": "f61b6aacea4eff2c3a3c89ca34ab3ebd6edde5140d823cf8dff80dc73da27c7f",
    "docs/research/Candidate-Baseline-3.md": "c0321e6df0ca5c97e2b9d0fd29ef7ec5ff219ec46cd490338f1e7fa67d24db2f",
    "docs/research/Candidate-Baseline-4.md": "89eb029e20ade478b14d697235764fb794b31b75bc8fa7885a46c0c027a81e8b",
    "docs/research/Candidate-Baseline-5.md": "bb9168b207c73ba2376df83334388b5ee326481a8b348d494266d1443ea7c265",
}
for rel, expected_sha in frozen_docs.items():
    p = root / rel
    if not p.is_file():
        errors.append(f"frozen doc missing: {rel}")
    else:
        actual_sha = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual_sha != expected_sha:
            errors.append(f"frozen doc mutated: {rel} actual={actual_sha} expected={expected_sha}")

# 4. 8/8 uncommitted user non-touch paths (tracked diff SHA-256 + staged check + untracked listing SHA-256)
tracked6 = [
    "AGENTS.md",
    "CLAUDE.md",
    "scripts/kol_export_loop.ps1",
    "scripts/kol_near_realtime_tick.ps1",
    "scripts/kol_notify_watch_folder.ps1",
    "scripts/kol_on_notify_pull.ps1",
]
nontouch_prefixes = tuple(tracked6) + (".codegraph/", "wiki/")
diff_bytes = subprocess.check_output(["git", "diff", "HEAD", "--", *tracked6])
diff_sha = hashlib.sha256(diff_bytes).hexdigest()
if diff_sha != "4b932b6b194ae97c116a79392792f8ddbace47d33beed596c090a98d834de2d9":
    errors.append(f"tracked user non-touch paths modified: sha256={diff_sha}")

staged = subprocess.check_output(["git", "diff", "--cached", "--name-only"], text=True).splitlines()
staged_hits = [s for s in staged if s in tracked6 or s.startswith((".codegraph/", "wiki/"))]
if staged_hits:
    errors.append(f"user non-touch paths staged in git index: {staged_hits}")

for dir_name, expected_list_sha in (
    (".codegraph", "0accd700b90b4d2265574f8164f9f0af4f5726ce3e981e535de6c547b08d0553"),
    ("wiki", "a33f9f9ae8e2672d7cc7024ab6d8bc70454efb263dd4dd00c6103b48c3f5382b"),
):
    dp = root / dir_name
    entries = []
    if dp.exists():
        for child in sorted(dp.rglob("*")):
            if child.is_file():
                entries.append(f"{child.relative_to(root).as_posix()}|{child.stat().st_size}")
    actual_list_sha = hashlib.sha256("\n".join(entries).encode("utf-8")).hexdigest()
    if actual_list_sha != expected_list_sha:
        errors.append(f"untracked user dir mutated: {dir_name} sha256={actual_list_sha}")

# 5. Dual empty-assertion & assert-True-only anti-Goodhart test armor
porcelain_lines = subprocess.check_output(["git", "status", "--porcelain"], text=True).splitlines()
touched_test_files = set()
for pl in porcelain_lines:
    if len(pl) > 3:
        candidate = pl[3:].strip().split(" -> ")[-1].replace("\\", "/")
        if candidate.startswith("tests/") and candidate.endswith(".py"):
            touched_test_files.add(candidate)

global_no_assert = 0
assert_true_only = []
strict_violations = []

for test_file in sorted((root / "tests").rglob("*.py")):
    rel = test_file.relative_to(root).as_posix()
    is_strict_file = rel in touched_test_files or test_file.name.startswith("test_qi_")
    tree = ast.parse(test_file.read_text(encoding="utf-8"), filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            asserts = [n for n in ast.walk(node) if isinstance(n, ast.Assert)]
            check_calls = [
                n for n in ast.walk(node)
                if isinstance(n, ast.Call) and (
                    (isinstance(n.func, ast.Attribute) and ("assert" in n.func.attr.lower() or n.func.attr in ("raises", "warns", "fail", "skip", "xfail")))
                    or (isinstance(n.func, ast.Name) and ("assert" in n.func.id.lower() or n.func.id in ("raises", "warns", "fail", "skip", "xfail")))
                )
            ]
            if asserts and not check_calls and all(
                isinstance(a.test, ast.Constant) and a.test.value is True for a in asserts
            ):
                assert_true_only.append(f"{rel}:{node.lineno}:{node.name}")
            if not asserts and not check_calls:
                global_no_assert += 1
                if is_strict_file:
                    strict_violations.append(f"{rel}:{node.lineno}:{node.name}")

if assert_true_only:
    errors.append(f"assert-True-only tests forbidden: {assert_true_only}")
if strict_violations:
    errors.append(f"zero-assertion tests in touched/test_qi_* files: {strict_violations}")
if global_no_assert > 84:
    errors.append(f"global no_assert test ratchet exceeded: {global_no_assert} > 84 (HEAD bf6df47 baseline)")

summary = {
    "guard": "GUARD_A",
    "status": "PASS" if not errors else "FAIL",
    "pragma": pragma_count,
    "type_ignore": type_ignore_count,
    "noqa": noqa_count,
    "global_no_assert": global_no_assert,
    "assert_true_only": len(assert_true_only),
    "frozen_docs_verified": len(frozen_docs),
    "nontouch_paths_verified": 8,
    "errors": errors,
}
print(json.dumps(summary, ensure_ascii=False))
sys.exit(0 if not errors else 1)
'@
python -c $guardAPy
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

### 3. Self-Contained Guard B (QI-W3 Behavioral + AST Probes: W3-01..W3-11 (11 probes) + ALL (48 probes))
```powershell
$ErrorActionPreference = 'Stop'
$Wave = 'QI-W3'
$Mode = 'enforce'
$guardBPy = @'
import ast, inspect, json, math, os, re, sys, tempfile
from pathlib import Path

mode = sys.argv[1] if len(sys.argv) > 1 else "enforce"
wave_filter = sys.argv[2] if len(sys.argv) > 2 else "ALL"
root = Path.cwd()

def parse_file(rel: str) -> ast.Module:
    p = root / rel
    return ast.parse(p.read_text(encoding="utf-8"), filename=rel)

def calls_outside_def(rel: str, target_name: str, *, within_func: str | None = None) -> int:
    p = root / rel
    if not p.is_file():
        return 0
    tree = parse_file(rel)
    scope_nodes = [tree]
    if within_func is not None:
        scope_nodes = [
            n for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == within_func
        ]
    count = 0
    for scope in scope_nodes:
        for node in ast.walk(scope):
            if isinstance(node, ast.Call):
                fn = node.func
                if isinstance(fn, ast.Name) and fn.id == target_name:
                    count += 1
                elif isinstance(fn, ast.Attribute) and fn.attr == target_name:
                    count += 1
    return count

def run_probe(pid: str, wave: str, desc: str, fn):
    try:
        ok, detail = fn()
    except Exception as exc:
        ok, detail = False, f"{type(exc).__name__}: {exc}"
    return {"id": pid, "wave": wave, "desc": desc, "passed": bool(ok), "detail": str(detail)}

# ---------------- QI-W0 Probes (10) ----------------
def p_w0_01():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig, _StrictModel
    va = bool(_StrictModel.model_config.get("validate_assignment", False))
    cfg = AppConfig()
    blocked = False
    try:
        cfg.execution.mode = "live"
    except (ValidationError, ValueError):
        blocked = True
    return (va and blocked), f"validate_assignment={va}, live_mutation_blocked={blocked}"

def p_w0_02():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": False}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.hard_limits.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_03():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": False}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.exchange_health.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_04():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": ""},
        )
        return False, "accepted live mode with empty state.audit_log_path"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_05():
    from quantflow.common.config import _OPERATIONAL_ENV_VARS, load_config
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        cfg = load_config()
        in_ops = "QUANTFLOW_ARTIFACT_HMAC_KEY" in _OPERATIONAL_ENV_VARS
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in _OPERATIONAL_ENV_VARS
        return (cfg is not None and in_ops and no_obsolete), f"in_ops={in_ops}, no_obsolete={no_obsolete}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_06():
    from quantflow.common.redaction import SECRET_ENV_NAMES, redact_secrets
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        in_names = "QUANTFLOW_ARTIFACT_HMAC_KEY" in SECRET_ENV_NAMES
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in SECRET_ENV_NAMES
        scrubbed = "qf-probe-hmac-secret-999" not in redact_secrets("err: qf-probe-hmac-secret-999")
        return (in_names and no_obsolete and scrubbed), f"in_names={in_names}, no_obsolete={no_obsolete}, scrubbed={scrubbed}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_07():
    from quantflow.common.audit import HashChainedAuditSink
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "audit.jsonl"
        sink = HashChainedAuditSink(p, hmac_secret="")
        sink.record(decision="ALLOW", reason="ok", symbol="BTC/USDT")
        raw = p.read_text(encoding="utf-8").replace("ALLOW", "TAMPERED")
        p.write_text(raw, encoding="utf-8")
        try:
            HashChainedAuditSink(p, hmac_secret="")
            return False, "_resume_from_disk accepted tampered audit chain without verify_chain()"
        except (ValueError, RuntimeError) as exc:
            return True, f"fail-closed on tampered chain: {exc}"

def p_w0_08():
    from quantflow.common.pretrade import HardRiskLimits, PreTradeCheckRequest
    from quantflow.execution.pretrade_guard import GatewayPreTradeGuard
    guard = GatewayPreTradeGuard(HardRiskLimits(enabled=True, price_collar_pct=0.05))
    dec = guard.check(PreTradeCheckRequest(
        symbol="BTC/USDT", side="sell", quantity=1.0, price=1.0, reference_price=100000.0, reduce_only=True
    ))
    return (not dec.allowed), f"reduce_only extreme collar allowed={dec.allowed}, code={dec.code}"

def p_w0_09():
    txt = (root / "tests/unit/test_architecture_layers.py").read_text(encoding="utf-8")
    ok = ("import_module" in txt) and ("__import__" in txt) and ("jsonable.py" in txt)
    return ok, f"dynamic_import_ast_gate_with_jsonable_allowlist={ok}"

def p_w0_10():
    def has_raw_mode_assign(rel: str) -> bool:
        tree = parse_file(rel)
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Attribute) and t.attr == "mode" and isinstance(t.value, ast.Attribute) and t.value.attr == "execution":
                        return True
        return False
    cli_bad = has_raw_mode_assign("quantflow/cli/main.py")
    web_bad = has_raw_mode_assign("quantflow/web/session_manager.py")
    return (not cli_bad and not web_bad), f"cli_raw_mode_assign={cli_bad}, web_raw_mode_assign={web_bad}"

# ---------------- QI-W1 Probes (16) ----------------
def p_w1_01():
    from quantflow.strategy.research.tca_is import compute_implementation_shortfall
    rep = compute_implementation_shortfall([])
    ok = (rep.diagnostic_band.value == "insufficient_sample") and (rep.blocks_live_promotion is True)
    return ok, f"band={rep.diagnostic_band.value}, blocks={rep.blocks_live_promotion}"

def p_w1_02():
    from quantflow.common.tca_models import ISDiagnosticBand
    ok = hasattr(ISDiagnosticBand, "INSUFFICIENT_SAMPLE")
    return ok, f"has_INSUFFICIENT_SAMPLE={ok}"

def p_w1_03():
    src = (root / "quantflow/strategy/validation/dsr.py").read_text(encoding="utf-8")
    ok = ('"passed": dsr >= 0.95' in src) or ("dsr >= 0.95" in src)
    return ok, f"dsr_ge_095_aligned={ok}"

def p_w1_04():
    tree = parse_file("quantflow/strategy/validation/gate.py")
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    forwards = any(k in src for k in ('"skew"', '"excess_kurtosis"', '"kurtosis"', '"returns"'))
    return forwards, f"gate_forwards_non_gaussian_dsr_moments={forwards}"

def p_w1_05():
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    m = re.search(r"BacktestEngine\(\)\.run_backtest\((.*?)\)", src, re.S)
    call_txt = m.group(1) if m else ""
    ok = ("slippage=" in call_txt) and ("funding" in call_txt or "funding_rate" in src)
    return ok, f"model5_backtest_args={call_txt.strip()[:80]}"

def p_w1_06():
    c1 = calls_outside_def("quantflow/strategy/validation/cost_fidelity.py", "require_implementation_shortfall")
    c2 = calls_outside_def("quantflow/strategy/model_registry.py", "require_implementation_shortfall")
    ok = (c1 + c2) >= 1
    return ok, f"prod_calls_cost_fidelity={c1}, model_registry={c2}"

def p_w1_07():
    from quantflow.strategy.validation.gate import validation_gate
    sig = inspect.signature(validation_gate)
    req_min = sig.parameters["require_min_trl"].default is True
    pbo_src = (root / "quantflow/strategy/validation/pbo.py").read_text(encoding="utf-8")
    pbo_param = ("pbo_ceiling" in pbo_src) or ("pbo < 0.25" in pbo_src) or ("pbo <= 0.25" in pbo_src)
    return (req_min and pbo_param), f"require_min_trl_default={req_min}, pbo_25_gate={pbo_param}"

def p_w1_08():
    import pandas as pd
    from quantflow.data.cleaner import clean_ohlcv
    df = pd.DataFrame({
        "timestamp": [1700000000000, 1700003600000, 1700007200000],
        "open": [100.0, float("nan"), 102.0],
        "high": [101.0, float("nan"), 103.0],
        "low": [99.0, float("nan"), 101.0],
        "close": [100.0, float("nan"), 102.0],
        "volume": [10.0, 10.0, 10.0],
    })
    try:
        clean_ohlcv(df, fill_method="interpolate", validate_no_future_leak=False)
        return False, "clean_ohlcv permitted non-causal fill_method='interpolate'"
    except Exception as exc:
        return True, f"rejected interpolate: {type(exc).__name__}"

def p_w1_09():
    import pandas as pd
    from quantflow.indicators.meta_features import OpenInterestFeatures
    oi = pd.DataFrame({
        "timestamp": [1000, 2000, 3000],
        "open_interest": [100.0, 1000000.0, 100.0],
        "open_interest_usd": [1000000.0, 1000000.0, 1000000.0],
        "oi_usd": [1000000.0, 1000000.0, 1000000.0],
    })
    out = OpenInterestFeatures().compute(oi)
    chg = float(out["oi_change_1"].iloc[1])
    ok = math.isfinite(chg) and abs(chg) < 1e-9
    return ok, f"unit_pure_oi_change_1={chg}"

def p_w1_10():
    from quantflow.strategy.templates.ml_ensemble import _time_series_splits
    default_purge = inspect.signature(_time_series_splits).parameters["purge_bars"].default
    ok = isinstance(default_purge, int) and default_purge > 0
    return ok, f"_time_series_splits default purge_bars={default_purge}"

def p_w1_11():
    c = calls_outside_def("quantflow/strategy/templates/ai_factor_strategy.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ai_factor.on_bar evaluate_drift ast.Call count={c}"

def p_w1_12():
    c = calls_outside_def("quantflow/strategy/templates/ml_ensemble.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ml_ensemble.on_bar evaluate_drift ast.Call count={c}"

def p_w1_13():
    src = (root / "quantflow/strategy/ai_training.py").read_text(encoding="utf-8")
    no_nan_zero = "np.where(np.isnan(y), 0, y)" not in src
    no_shape_fallback = "dag_hash = pipeline_dag_hash or f_hash" not in src
    return (no_nan_zero and no_shape_fallback), f"no_nan_zero={no_nan_zero}, no_shape_fallback={no_shape_fallback}"

def p_w1_14():
    src = (root / "quantflow/cli/main.py").read_text(encoding="utf-8")
    uses_canon = "DefaultCanonicalFeaturePipeline" in src
    passes_art = "artifact_dir=" in src
    passes_manifest = "artifact_manifest=" in src
    return (uses_canon and passes_art and passes_manifest), f"canon={uses_canon}, artifact_dir={passes_art}, manifest={passes_manifest}"

def p_w1_15():
    import numpy as np
    import pandas as pd
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
    from quantflow.strategy.model_artifact import ModelArtifactLoader, compute_local_attributions
    req_default = inspect.signature(ModelArtifactLoader.__init__).parameters["require_hmac"].default is True
    X = pd.DataFrame({"f1": np.linspace(-2, 2, 40), "f2": np.sin(np.linspace(0, 6, 40))})
    y = (X["f1"] > 0).astype(int)
    pipe = Pipeline([("s", StandardScaler()), ("clf", LogisticRegression())]).fit(X, y)
    cal = CalibratedClassifierCV(LogisticRegression(), cv=3).fit(X, y)
    row = pd.Series({"f1": 1.5, "f2": 0.5})
    a_pipe = compute_local_attributions(pipe, row, ["f1", "f2"], top_k=2)
    a_cal = compute_local_attributions(cal, row, ["f1", "f2"], top_k=2)
    unwrapped_pipe = any(abs(a.contribution - a.value) > 1e-6 for a in a_pipe)
    unwrapped_cal = any(abs(a.contribution - a.value) > 1e-6 for a in a_cal)
    return (req_default and unwrapped_pipe and unwrapped_cal), f"require_hmac={req_default}, pipe={unwrapped_pipe}, cal={unwrapped_cal}"

def p_w1_16():
    has_esma = (root / "quantflow/common/ml_governance.py").is_file() or (
        "EsmaRecalibrationGuard" in (root / "quantflow/strategy/drift_monitor.py").read_text(encoding="utf-8")
    )
    gate_src = (root / "scripts/ml_test_score_gate.py").read_text(encoding="utf-8")
    no_def_test_grep = '"def test_"' not in gate_src
    raised_floor = ("min_score: float = 3.5" in gate_src) or ("default=3.5" in gate_src)
    return (has_esma and no_def_test_grep and raised_floor), f"esma={has_esma}, no_def_test={no_def_test_grep}, floor_3_5={raised_floor}"

# ---------------- QI-W2 Probes (11) ----------------
def p_w2_01():
    p = root / "quantflow/common/portfolio_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/portfolio_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(sym in txt for sym in ("PendingReservationLedger", "SleeveRegistry", "CVaRConstraintRepairer"))
    return ok, f"portfolio_governance_symbols={ok}"

def p_w2_02():
    src = (root / "quantflow/signal/risk_engine.py").read_text(encoding="utf-8")
    ok = ("SleeveRegistry" in src) and ("def _infer_sleeve(" not in src)
    return ok, f"typed_sleeve_registry_wired={ok}"

def p_w2_03():
    src = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    ok = ("if self._risk_pauses.is_paused:" not in src) and ("is_paused_for" in src or "sleeve" in src.lower())
    return ok, f"per_sleeve_pause_isolation={ok}"

def p_w2_04():
    from quantflow.strategy.model_registry import ModelRegistry
    req_h = inspect.signature(ModelRegistry.__init__).parameters["require_human_approval"].default is True
    src = (root / "quantflow/strategy/model_registry.py").read_text(encoding="utf-8")
    no_skip_s1 = '"promotion_stage": PromotionStage.STAGE_1_CONFORMANCE.value' in src
    return (req_h and no_skip_s1), f"require_human_approval={req_h}, enforces_stage_1={no_skip_s1}"

def p_w2_05():
    from quantflow.strategy.validation.promotion_fsm import HumanLiveApproval
    pg = root / "quantflow/common/promotion_governance.py"
    required_syms = ("DualHumanApproval", "BlueGreenHandoverPlan", "HysteresisRollbackPolicy")
    found_syms = set()
    if pg.is_file():
        pg_tree = parse_file("quantflow/common/promotion_governance.py")
        found_syms = {
            n.name for n in ast.walk(pg_tree)
            if isinstance(n, (ast.ClassDef, ast.FunctionDef))
        }
    missing_syms = [s for s in required_syms if s not in found_syms]
    has_gov_symbols = pg.is_file() and not missing_syms
    weak = HumanLiveApproval(approved_by="alice", approval_signature="ok", notional_cap_usd=1000.0)
    rejects_weak = len(weak.validate()) > 0
    return (has_gov_symbols and rejects_weak), (
        f"promotion_governance={pg.is_file()}, missing_syms={missing_syms}, rejects_weak_sig={rejects_weak}"
    )

def p_w2_06():
    from quantflow.common.config import PaperReadinessConfig
    from quantflow.strategy.validation.promotion_fsm import PromotionGateFSM
    days_ok = PaperReadinessConfig().min_paper_days >= 28.0
    floor = inspect.signature(PromotionGateFSM.evaluate_stage_1_to_2).parameters["min_score_floor"].default
    floor_ok = float(floor) >= 3.5
    return (days_ok and floor_ok), f"min_paper_days={PaperReadinessConfig().min_paper_days}, min_score_floor={floor}"

def p_w2_07():
    c_wal = calls_outside_def("quantflow/trading/session.py", "SqliteOrderWal")
    c_aud = calls_outside_def("quantflow/trading/session.py", "HashChainedAuditSink")
    return (c_wal >= 1 and c_aud >= 1), f"session_calls SqliteOrderWal={c_wal}, HashChainedAuditSink={c_aud}"

def p_w2_08():
    c_clk = calls_outside_def("quantflow/trading/session.py", "check_clock_drift")
    c_prb = calls_outside_def("quantflow/trading/session.py", "probe_half_open") + calls_outside_def("quantflow/execution/engine.py", "probe_half_open")
    c_rec = calls_outside_def("quantflow/trading/session.py", "reconcile_wal_inflight")
    return (c_clk >= 1 and c_prb >= 1 and c_rec >= 1), f"clock={c_clk}, probe={c_prb}, wal_recon={c_rec}"

def p_w2_09():
    total = sum(
        calls_outside_def(p.relative_to(root).as_posix(), "retire_on_rollback")
        for p in sorted((root / "quantflow").rglob("*.py"))
    )
    return total >= 1, f"prod_calls_retire_on_rollback={total}"

def p_w2_10():
    src = (root / "quantflow/trading/replay.py").read_text(encoding="utf-8")
    ok = ("ReplayClock" in src) and ("DeterministicIdProvider" in src) and ("deterministic_replay=True" in src)
    return ok, f"replay_deterministic_wiring={ok}"

def p_w2_11():
    p = root / "quantflow/config/algo_inventory.yaml"
    if not p.is_file():
        return False, "missing quantflow/config/algo_inventory.yaml"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("owner", "operator", "venue", "strategy_version", "risk_limits", "status"))
    return ok, f"algo_inventory_valid={ok}"

# ---------------- QI-W3 Probes (11) ----------------
def p_w3_01():
    has_bridge = (root / "quantflow/common/signal_trust_bridge.py").is_file()
    sm_src = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    wired = ("confidence_lower" in sm_src) and ("factor_attributions" in sm_src)
    return (has_bridge and wired), f"bridge_file={has_bridge}, session_manager_wired={wired}"

def p_w3_02():
    src = (root / "frontend/src/hooks/use-session-stream.ts").read_text(encoding="utf-8")
    ok = ("setTimeout" in src) and ("backoff" in src.lower() or "retry" in src.lower() or "reconnect" in src.lower())
    return ok, f"sse_reconnect_loop={ok}"

def p_w3_03():
    src = (root / "quantflow/web/history.py").read_text(encoding="utf-8")
    has_30d = ("timedelta(days=30)" in src) or ("window_days" in src)
    has_fsync = "os.fsync" in src
    fail_closed_chain = ("if not chain_valid:" in src)
    return (has_30d and has_fsync and fail_closed_chain), f"30d={has_30d}, fsync={has_fsync}, fail_closed={fail_closed_chain}"

def p_w3_04():
    s1 = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    s2 = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    ok = ("override_rate_provider=" in s1) or ("override_rate_provider=" in s2)
    return ok, f"live_override_rate_provider_wired={ok}"

def p_w3_05():
    src = (root / "quantflow/web/app.py").read_text(encoding="utf-8")
    c_wi = calls_outside_def("quantflow/web/app.py", "what_if_session", within_func="_session_start")
    has_op = "operator_id" in src
    return (c_wi >= 1 and has_op), f"start_what_if_calls={c_wi}, operator_id_bound={has_op}"

def p_w3_06():
    p = root / "quantflow/common/sre_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/sre_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("ErrorBudgetPolicy", "ErrorBudgetTier", "FREEZE", "DUAL_REVIEW"))
    return ok, f"error_budget_policy_present={ok}"

def p_w3_07():
    txt = (root / "docker/alert_rules.yml").read_text(encoding="utf-8")
    ok = "SessionAvailabilitySlowBurn" in txt
    return ok, f"has_SessionAvailabilitySlowBurn={ok}"

def p_w3_08():
    txt = (root / "docker/alertmanager.yml").read_text(encoding="utf-8")
    ok = "webhook_configs:" in txt or "email_configs:" in txt or "slack_configs:" in txt
    return ok, f"alertmanager_real_receivers={ok}"

def p_w3_09():
    txt = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    no_obsolete = "RECONCILIATION_SECRET_KEY" not in txt
    no_redis_prereq = "Redis 服务可用（DQ Monitor 需要）" not in txt
    return (no_obsolete and no_redis_prereq), f"no_obsolete_key={no_obsolete}, no_redis_prereq={no_redis_prereq}"

def p_w3_10():
    rules = [root / "docker/alert_rules.yml", root / "docker/alert_rules_ops.yml"]
    anchors = sorted(set(
        m.group(1)
        for rf in rules
        for m in re.finditer(r"docs/operations-guide\.md#([a-z0-9\-]+)", rf.read_text(encoding="utf-8"))
    ))
    ops = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    headings = set()
    for line in ops.splitlines():
        hm = re.match(r"^#+\s+(.+)$", line)
        if hm:
            slug = re.sub(r"[^\w\s-]", "", hm.group(1).lower()).strip()
            headings.add(re.sub(r"[\s]+", "-", slug))
        for am in re.finditer(r'id="([^"]+)"|name="([^"]+)"', line):
            headings.add(am.group(1) or am.group(2))
    missing = [a for a in anchors if a not in headings]
    return (len(anchors) >= 14 and len(missing) == 0), f"anchors={len(anchors)}, missing={len(missing)}"

def p_w3_11():
    p = root / "docs/architecture/ADR-0001-quasi-institutional-north-star.md"
    if not p.is_file():
        return False, "missing ADR-0001"
    txt = p.read_text(encoding="utf-8")
    ok = ("82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e" in txt) and ("DORA" in txt)
    return ok, f"adr_0001_valid={ok}"

ALL_PROBES = [
    ("W0-01", "QI-W0", "_StrictModel validate_assignment + live mutation block", p_w0_01),
    ("W0-02", "QI-W0", "_validate_live_safety requires risk.hard_limits.enabled", p_w0_02),
    ("W0-03", "QI-W0", "_validate_live_safety requires risk.exchange_health.enabled", p_w0_03),
    ("W0-04", "QI-W0", "_validate_live_safety requires non-empty state.audit_log_path", p_w0_04),
    ("W0-05", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in _OPERATIONAL_ENV_VARS (load_config safe)", p_w0_05),
    ("W0-06", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in SECRET_ENV_NAMES & no obsolete key", p_w0_06),
    ("W0-07", "QI-W0", "HashChainedAuditSink._resume_from_disk fail-closed verify_chain()", p_w0_07),
    ("W0-08", "QI-W0", "GatewayPreTradeGuard enforces price sanity/collar on reduce_only", p_w0_08),
    ("W0-09", "QI-W0", "AST dynamic-import gate allowlisting jsonable.py:85", p_w0_09),
    ("W0-10", "QI-W0", "Zero raw post-load execution.mode mutation in CLI/Web", p_w0_10),
    ("W1-01", "QI-W1", "compute_implementation_shortfall([]) -> INSUFFICIENT_SAMPLE + blocks_live", p_w1_01),
    ("W1-02", "QI-W1", "ISDiagnosticBand.INSUFFICIENT_SAMPLE declared in L0 tca_models", p_w1_02),
    ("W1-03", "QI-W1", "dsr.py:167 >= 0.95 aligned with promotion_fsm.py:135", p_w1_03),
    ("W1-04", "QI-W1", "validation_gate forwards non-Gaussian Lo DSR skew/kurtosis/returns", p_w1_04),
    ("W1-05", "QI-W1", "validation_gate Model-5 backtest includes slippage & funding/IS", p_w1_05),
    ("W1-06", "QI-W1", "require_implementation_shortfall wired in production caller", p_w1_06),
    ("W1-07", "QI-W1", "require_min_trl=True default + CSCV-PBO <= 0.25 gate", p_w1_07),
    ("W1-08", "QI-W1", "clean_ohlcv rejects non-causal fill_method='interpolate'", p_w1_08),
    ("W1-09", "QI-W1", "OpenInterestFeatures uses unit-pure OI (no mixed-unit spikes)", p_w1_09),
    ("W1-10", "QI-W1", "ml_ensemble._time_series_splits default purge_bars > 0", p_w1_10),
    ("W1-11", "QI-W1", "AIFactorStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_11),
    ("W1-12", "QI-W1", "MLEnsembleStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_12),
    ("W1-13", "QI-W1", "AITrainingPipeline drops tail NaN labels & requires real dag_hash", p_w1_13),
    ("W1-14", "QI-W1", "CLI ai train/register uses CanonicalPipeline + saves signed manifest", p_w1_14),
    ("W1-15", "QI-W1", "ModelArtifactLoader require_hmac=True + unwraps Pipeline/CalibratedClassifierCV", p_w1_15),
    ("W1-16", "QI-W1", "EsmaRecalibrationGuard + behavioral ml_test_score_gate > 3.5", p_w1_16),
    ("W2-01", "QI-W2", "PendingReservationLedger + SleeveRegistry + CVaRConstraintRepairer", p_w2_01),
    ("W2-02", "QI-W2", "RiskEngine uses typed SleeveRegistry (no substring _infer_sleeve)", p_w2_02),
    ("W2-03", "QI-W2", "TradingSession per-sleeve/symbol soft risk pause isolation", p_w2_03),
    ("W2-04", "QI-W2", "ModelRegistry require_human_approval=True & enforces STAGE_1_CONFORMANCE", p_w2_04),
    ("W2-05", "QI-W2", "DualHumanApproval + BlueGreenHandoverPlan + HysteresisRollbackPolicy in promotion_governance.py & weak sig rejected", p_w2_05),
    ("W2-06", "QI-W2", "Quasi-Inst 28d shadow soak + ML Test Score floor >= 3.5", p_w2_06),
    ("W2-07", "QI-W2", "SqliteOrderWal & HashChainedAuditSink auto-wired in TradingSession", p_w2_07),
    ("W2-08", "QI-W2", "check_clock_drift + probe_half_open + reconcile_wal_inflight prod callers", p_w2_08),
    ("W2-09", "QI-W2", "retire_on_rollback wired in production caller", p_w2_09),
    ("W2-10", "QI-W2", "replay.py wires ReplayClock + DeterministicIdProvider + deterministic_replay", p_w2_10),
    ("W2-11", "QI-W2", "RTS 6 machine-readable quantflow/config/algo_inventory.yaml", p_w2_11),
    ("W3-01", "QI-W3", "Signal-Trust bridge translating confidence_interval/top_attributions", p_w3_01),
    ("W3-02", "QI-W3", "use-session-stream.ts exponential-backoff SSE reconnect loop", p_w3_02),
    ("W3-03", "QI-W3", "StationHistoryStore rolling 30d override window + fsync + fail-closed chain", p_w3_03),
    ("W3-04", "QI-W3", "override_rate_provider wired into live TradingSession/SessionManager", p_w3_04),
    ("W3-05", "QI-W3", "web/app.py pre-start what_if_session + authenticated operator_id", p_w3_05),
    ("W3-06", "QI-W3", "ErrorBudgetPolicy 3-tier rolling 28/30d release freeze", p_w3_06),
    ("W3-07", "QI-W3", "docker/alert_rules.yml defines SessionAvailabilitySlowBurn", p_w3_07),
    ("W3-08", "QI-W3", "docker/alertmanager.yml configures real webhook/alert receivers", p_w3_08),
    ("W3-09", "QI-W3", "docs/operations-guide.md scrubs RECONCILIATION_SECRET_KEY & Redis prereq", p_w3_09),
    ("W3-10", "QI-W3", "14/14 alert runbook_url #anchors resolve in docs/operations-guide.md", p_w3_10),
    ("W3-11", "QI-W3", "docs/architecture/ADR-0001-quasi-institutional-north-star.md present", p_w3_11),
]

selected = [p for p in ALL_PROBES if wave_filter == "ALL" or p[1] == wave_filter]
results = [run_probe(pid, w, d, fn) for pid, w, d, fn in selected]
passed_n = sum(1 for r in results if r["passed"])
failed_n = len(results) - passed_n

if mode == "baseline":
    # In baseline mode on clean HEAD bf6df47, EVERY selected probe MUST fail (0 false-passes)
    false_passes = [r["id"] for r in results if r["passed"]]
    ok = len(false_passes) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "confirmed_red_on_head": failed_n,
        "false_passes": false_passes,
        "status": "PASS_BASELINE" if ok else "FAIL_BASELINE_FALSE_PASS",
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
else:
    failing = [{"id": r["id"], "detail": r["detail"]} for r in results if not r["passed"]]
    ok = len(failing) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "passed": passed_n,
        "failed": failed_n,
        "status": "PASS_ENFORCE" if ok else "FAIL_ENFORCE",
        "failing": failing,
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
'@
python -c $guardBPy $Mode $Wave
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

### 4. Full Lint, Strict Mypy & Dual 100% Branch Coverage
```powershell
$ErrorActionPreference = 'Stop'
python -m ruff format --check quantflow tests scripts
python -m ruff check quantflow tests scripts
python -m mypy quantflow tests
python -m pytest --no-cov tests/unit/test_qi_w3_ux_sre_ops.py tests/unit/test_whatif_and_override_ledger.py tests/unit/test_web_contracts.py
python scripts/ml_test_score_gate.py
python scripts/export_station_openapi.py --check
python scripts/wcag_audit.py
npm --prefix frontend run lint
npm --prefix frontend test
npm --prefix frontend run build
python -m pytest tests --cov=quantflow --cov-branch --cov-fail-under=100
```
### 4b. Final 48/48 Cross-Wave Guard B Closure (QI-W3)
```powershell
$ErrorActionPreference = 'Stop'
$Wave = 'ALL'
$Mode = 'enforce'
$guardBPy = @'
import ast, inspect, json, math, os, re, sys, tempfile
from pathlib import Path

mode = sys.argv[1] if len(sys.argv) > 1 else "enforce"
wave_filter = sys.argv[2] if len(sys.argv) > 2 else "ALL"
root = Path.cwd()

def parse_file(rel: str) -> ast.Module:
    p = root / rel
    return ast.parse(p.read_text(encoding="utf-8"), filename=rel)

def calls_outside_def(rel: str, target_name: str, *, within_func: str | None = None) -> int:
    p = root / rel
    if not p.is_file():
        return 0
    tree = parse_file(rel)
    scope_nodes = [tree]
    if within_func is not None:
        scope_nodes = [
            n for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == within_func
        ]
    count = 0
    for scope in scope_nodes:
        for node in ast.walk(scope):
            if isinstance(node, ast.Call):
                fn = node.func
                if isinstance(fn, ast.Name) and fn.id == target_name:
                    count += 1
                elif isinstance(fn, ast.Attribute) and fn.attr == target_name:
                    count += 1
    return count

def run_probe(pid: str, wave: str, desc: str, fn):
    try:
        ok, detail = fn()
    except Exception as exc:
        ok, detail = False, f"{type(exc).__name__}: {exc}"
    return {"id": pid, "wave": wave, "desc": desc, "passed": bool(ok), "detail": str(detail)}

# ---------------- QI-W0 Probes (10) ----------------
def p_w0_01():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig, _StrictModel
    va = bool(_StrictModel.model_config.get("validate_assignment", False))
    cfg = AppConfig()
    blocked = False
    try:
        cfg.execution.mode = "live"
    except (ValidationError, ValueError):
        blocked = True
    return (va and blocked), f"validate_assignment={va}, live_mutation_blocked={blocked}"

def p_w0_02():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": False}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.hard_limits.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_03():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": False}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.exchange_health.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_04():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": ""},
        )
        return False, "accepted live mode with empty state.audit_log_path"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_05():
    from quantflow.common.config import _OPERATIONAL_ENV_VARS, load_config
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        cfg = load_config()
        in_ops = "QUANTFLOW_ARTIFACT_HMAC_KEY" in _OPERATIONAL_ENV_VARS
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in _OPERATIONAL_ENV_VARS
        return (cfg is not None and in_ops and no_obsolete), f"in_ops={in_ops}, no_obsolete={no_obsolete}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_06():
    from quantflow.common.redaction import SECRET_ENV_NAMES, redact_secrets
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        in_names = "QUANTFLOW_ARTIFACT_HMAC_KEY" in SECRET_ENV_NAMES
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in SECRET_ENV_NAMES
        scrubbed = "qf-probe-hmac-secret-999" not in redact_secrets("err: qf-probe-hmac-secret-999")
        return (in_names and no_obsolete and scrubbed), f"in_names={in_names}, no_obsolete={no_obsolete}, scrubbed={scrubbed}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_07():
    from quantflow.common.audit import HashChainedAuditSink
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "audit.jsonl"
        sink = HashChainedAuditSink(p, hmac_secret="")
        sink.record(decision="ALLOW", reason="ok", symbol="BTC/USDT")
        raw = p.read_text(encoding="utf-8").replace("ALLOW", "TAMPERED")
        p.write_text(raw, encoding="utf-8")
        try:
            HashChainedAuditSink(p, hmac_secret="")
            return False, "_resume_from_disk accepted tampered audit chain without verify_chain()"
        except (ValueError, RuntimeError) as exc:
            return True, f"fail-closed on tampered chain: {exc}"

def p_w0_08():
    from quantflow.common.pretrade import HardRiskLimits, PreTradeCheckRequest
    from quantflow.execution.pretrade_guard import GatewayPreTradeGuard
    guard = GatewayPreTradeGuard(HardRiskLimits(enabled=True, price_collar_pct=0.05))
    dec = guard.check(PreTradeCheckRequest(
        symbol="BTC/USDT", side="sell", quantity=1.0, price=1.0, reference_price=100000.0, reduce_only=True
    ))
    return (not dec.allowed), f"reduce_only extreme collar allowed={dec.allowed}, code={dec.code}"

def p_w0_09():
    txt = (root / "tests/unit/test_architecture_layers.py").read_text(encoding="utf-8")
    ok = ("import_module" in txt) and ("__import__" in txt) and ("jsonable.py" in txt)
    return ok, f"dynamic_import_ast_gate_with_jsonable_allowlist={ok}"

def p_w0_10():
    def has_raw_mode_assign(rel: str) -> bool:
        tree = parse_file(rel)
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Attribute) and t.attr == "mode" and isinstance(t.value, ast.Attribute) and t.value.attr == "execution":
                        return True
        return False
    cli_bad = has_raw_mode_assign("quantflow/cli/main.py")
    web_bad = has_raw_mode_assign("quantflow/web/session_manager.py")
    return (not cli_bad and not web_bad), f"cli_raw_mode_assign={cli_bad}, web_raw_mode_assign={web_bad}"

# ---------------- QI-W1 Probes (16) ----------------
def p_w1_01():
    from quantflow.strategy.research.tca_is import compute_implementation_shortfall
    rep = compute_implementation_shortfall([])
    ok = (rep.diagnostic_band.value == "insufficient_sample") and (rep.blocks_live_promotion is True)
    return ok, f"band={rep.diagnostic_band.value}, blocks={rep.blocks_live_promotion}"

def p_w1_02():
    from quantflow.common.tca_models import ISDiagnosticBand
    ok = hasattr(ISDiagnosticBand, "INSUFFICIENT_SAMPLE")
    return ok, f"has_INSUFFICIENT_SAMPLE={ok}"

def p_w1_03():
    src = (root / "quantflow/strategy/validation/dsr.py").read_text(encoding="utf-8")
    ok = ('"passed": dsr >= 0.95' in src) or ("dsr >= 0.95" in src)
    return ok, f"dsr_ge_095_aligned={ok}"

def p_w1_04():
    tree = parse_file("quantflow/strategy/validation/gate.py")
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    forwards = any(k in src for k in ('"skew"', '"excess_kurtosis"', '"kurtosis"', '"returns"'))
    return forwards, f"gate_forwards_non_gaussian_dsr_moments={forwards}"

def p_w1_05():
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    m = re.search(r"BacktestEngine\(\)\.run_backtest\((.*?)\)", src, re.S)
    call_txt = m.group(1) if m else ""
    ok = ("slippage=" in call_txt) and ("funding" in call_txt or "funding_rate" in src)
    return ok, f"model5_backtest_args={call_txt.strip()[:80]}"

def p_w1_06():
    c1 = calls_outside_def("quantflow/strategy/validation/cost_fidelity.py", "require_implementation_shortfall")
    c2 = calls_outside_def("quantflow/strategy/model_registry.py", "require_implementation_shortfall")
    ok = (c1 + c2) >= 1
    return ok, f"prod_calls_cost_fidelity={c1}, model_registry={c2}"

def p_w1_07():
    from quantflow.strategy.validation.gate import validation_gate
    sig = inspect.signature(validation_gate)
    req_min = sig.parameters["require_min_trl"].default is True
    pbo_src = (root / "quantflow/strategy/validation/pbo.py").read_text(encoding="utf-8")
    pbo_param = ("pbo_ceiling" in pbo_src) or ("pbo < 0.25" in pbo_src) or ("pbo <= 0.25" in pbo_src)
    return (req_min and pbo_param), f"require_min_trl_default={req_min}, pbo_25_gate={pbo_param}"

def p_w1_08():
    import pandas as pd
    from quantflow.data.cleaner import clean_ohlcv
    df = pd.DataFrame({
        "timestamp": [1700000000000, 1700003600000, 1700007200000],
        "open": [100.0, float("nan"), 102.0],
        "high": [101.0, float("nan"), 103.0],
        "low": [99.0, float("nan"), 101.0],
        "close": [100.0, float("nan"), 102.0],
        "volume": [10.0, 10.0, 10.0],
    })
    try:
        clean_ohlcv(df, fill_method="interpolate", validate_no_future_leak=False)
        return False, "clean_ohlcv permitted non-causal fill_method='interpolate'"
    except Exception as exc:
        return True, f"rejected interpolate: {type(exc).__name__}"

def p_w1_09():
    import pandas as pd
    from quantflow.indicators.meta_features import OpenInterestFeatures
    oi = pd.DataFrame({
        "timestamp": [1000, 2000, 3000],
        "open_interest": [100.0, 1000000.0, 100.0],
        "open_interest_usd": [1000000.0, 1000000.0, 1000000.0],
        "oi_usd": [1000000.0, 1000000.0, 1000000.0],
    })
    out = OpenInterestFeatures().compute(oi)
    chg = float(out["oi_change_1"].iloc[1])
    ok = math.isfinite(chg) and abs(chg) < 1e-9
    return ok, f"unit_pure_oi_change_1={chg}"

def p_w1_10():
    from quantflow.strategy.templates.ml_ensemble import _time_series_splits
    default_purge = inspect.signature(_time_series_splits).parameters["purge_bars"].default
    ok = isinstance(default_purge, int) and default_purge > 0
    return ok, f"_time_series_splits default purge_bars={default_purge}"

def p_w1_11():
    c = calls_outside_def("quantflow/strategy/templates/ai_factor_strategy.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ai_factor.on_bar evaluate_drift ast.Call count={c}"

def p_w1_12():
    c = calls_outside_def("quantflow/strategy/templates/ml_ensemble.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ml_ensemble.on_bar evaluate_drift ast.Call count={c}"

def p_w1_13():
    src = (root / "quantflow/strategy/ai_training.py").read_text(encoding="utf-8")
    no_nan_zero = "np.where(np.isnan(y), 0, y)" not in src
    no_shape_fallback = "dag_hash = pipeline_dag_hash or f_hash" not in src
    return (no_nan_zero and no_shape_fallback), f"no_nan_zero={no_nan_zero}, no_shape_fallback={no_shape_fallback}"

def p_w1_14():
    src = (root / "quantflow/cli/main.py").read_text(encoding="utf-8")
    uses_canon = "DefaultCanonicalFeaturePipeline" in src
    passes_art = "artifact_dir=" in src
    passes_manifest = "artifact_manifest=" in src
    return (uses_canon and passes_art and passes_manifest), f"canon={uses_canon}, artifact_dir={passes_art}, manifest={passes_manifest}"

def p_w1_15():
    import numpy as np
    import pandas as pd
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
    from quantflow.strategy.model_artifact import ModelArtifactLoader, compute_local_attributions
    req_default = inspect.signature(ModelArtifactLoader.__init__).parameters["require_hmac"].default is True
    X = pd.DataFrame({"f1": np.linspace(-2, 2, 40), "f2": np.sin(np.linspace(0, 6, 40))})
    y = (X["f1"] > 0).astype(int)
    pipe = Pipeline([("s", StandardScaler()), ("clf", LogisticRegression())]).fit(X, y)
    cal = CalibratedClassifierCV(LogisticRegression(), cv=3).fit(X, y)
    row = pd.Series({"f1": 1.5, "f2": 0.5})
    a_pipe = compute_local_attributions(pipe, row, ["f1", "f2"], top_k=2)
    a_cal = compute_local_attributions(cal, row, ["f1", "f2"], top_k=2)
    unwrapped_pipe = any(abs(a.contribution - a.value) > 1e-6 for a in a_pipe)
    unwrapped_cal = any(abs(a.contribution - a.value) > 1e-6 for a in a_cal)
    return (req_default and unwrapped_pipe and unwrapped_cal), f"require_hmac={req_default}, pipe={unwrapped_pipe}, cal={unwrapped_cal}"

def p_w1_16():
    has_esma = (root / "quantflow/common/ml_governance.py").is_file() or (
        "EsmaRecalibrationGuard" in (root / "quantflow/strategy/drift_monitor.py").read_text(encoding="utf-8")
    )
    gate_src = (root / "scripts/ml_test_score_gate.py").read_text(encoding="utf-8")
    no_def_test_grep = '"def test_"' not in gate_src
    raised_floor = ("min_score: float = 3.5" in gate_src) or ("default=3.5" in gate_src)
    return (has_esma and no_def_test_grep and raised_floor), f"esma={has_esma}, no_def_test={no_def_test_grep}, floor_3_5={raised_floor}"

# ---------------- QI-W2 Probes (11) ----------------
def p_w2_01():
    p = root / "quantflow/common/portfolio_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/portfolio_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(sym in txt for sym in ("PendingReservationLedger", "SleeveRegistry", "CVaRConstraintRepairer"))
    return ok, f"portfolio_governance_symbols={ok}"

def p_w2_02():
    src = (root / "quantflow/signal/risk_engine.py").read_text(encoding="utf-8")
    ok = ("SleeveRegistry" in src) and ("def _infer_sleeve(" not in src)
    return ok, f"typed_sleeve_registry_wired={ok}"

def p_w2_03():
    src = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    ok = ("if self._risk_pauses.is_paused:" not in src) and ("is_paused_for" in src or "sleeve" in src.lower())
    return ok, f"per_sleeve_pause_isolation={ok}"

def p_w2_04():
    from quantflow.strategy.model_registry import ModelRegistry
    req_h = inspect.signature(ModelRegistry.__init__).parameters["require_human_approval"].default is True
    src = (root / "quantflow/strategy/model_registry.py").read_text(encoding="utf-8")
    no_skip_s1 = '"promotion_stage": PromotionStage.STAGE_1_CONFORMANCE.value' in src
    return (req_h and no_skip_s1), f"require_human_approval={req_h}, enforces_stage_1={no_skip_s1}"

def p_w2_05():
    from quantflow.strategy.validation.promotion_fsm import HumanLiveApproval
    pg = root / "quantflow/common/promotion_governance.py"
    required_syms = ("DualHumanApproval", "BlueGreenHandoverPlan", "HysteresisRollbackPolicy")
    found_syms = set()
    if pg.is_file():
        pg_tree = parse_file("quantflow/common/promotion_governance.py")
        found_syms = {
            n.name for n in ast.walk(pg_tree)
            if isinstance(n, (ast.ClassDef, ast.FunctionDef))
        }
    missing_syms = [s for s in required_syms if s not in found_syms]
    has_gov_symbols = pg.is_file() and not missing_syms
    weak = HumanLiveApproval(approved_by="alice", approval_signature="ok", notional_cap_usd=1000.0)
    rejects_weak = len(weak.validate()) > 0
    return (has_gov_symbols and rejects_weak), (
        f"promotion_governance={pg.is_file()}, missing_syms={missing_syms}, rejects_weak_sig={rejects_weak}"
    )

def p_w2_06():
    from quantflow.common.config import PaperReadinessConfig
    from quantflow.strategy.validation.promotion_fsm import PromotionGateFSM
    days_ok = PaperReadinessConfig().min_paper_days >= 28.0
    floor = inspect.signature(PromotionGateFSM.evaluate_stage_1_to_2).parameters["min_score_floor"].default
    floor_ok = float(floor) >= 3.5
    return (days_ok and floor_ok), f"min_paper_days={PaperReadinessConfig().min_paper_days}, min_score_floor={floor}"

def p_w2_07():
    c_wal = calls_outside_def("quantflow/trading/session.py", "SqliteOrderWal")
    c_aud = calls_outside_def("quantflow/trading/session.py", "HashChainedAuditSink")
    return (c_wal >= 1 and c_aud >= 1), f"session_calls SqliteOrderWal={c_wal}, HashChainedAuditSink={c_aud}"

def p_w2_08():
    c_clk = calls_outside_def("quantflow/trading/session.py", "check_clock_drift")
    c_prb = calls_outside_def("quantflow/trading/session.py", "probe_half_open") + calls_outside_def("quantflow/execution/engine.py", "probe_half_open")
    c_rec = calls_outside_def("quantflow/trading/session.py", "reconcile_wal_inflight")
    return (c_clk >= 1 and c_prb >= 1 and c_rec >= 1), f"clock={c_clk}, probe={c_prb}, wal_recon={c_rec}"

def p_w2_09():
    total = sum(
        calls_outside_def(p.relative_to(root).as_posix(), "retire_on_rollback")
        for p in sorted((root / "quantflow").rglob("*.py"))
    )
    return total >= 1, f"prod_calls_retire_on_rollback={total}"

def p_w2_10():
    src = (root / "quantflow/trading/replay.py").read_text(encoding="utf-8")
    ok = ("ReplayClock" in src) and ("DeterministicIdProvider" in src) and ("deterministic_replay=True" in src)
    return ok, f"replay_deterministic_wiring={ok}"

def p_w2_11():
    p = root / "quantflow/config/algo_inventory.yaml"
    if not p.is_file():
        return False, "missing quantflow/config/algo_inventory.yaml"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("owner", "operator", "venue", "strategy_version", "risk_limits", "status"))
    return ok, f"algo_inventory_valid={ok}"

# ---------------- QI-W3 Probes (11) ----------------
def p_w3_01():
    has_bridge = (root / "quantflow/common/signal_trust_bridge.py").is_file()
    sm_src = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    wired = ("confidence_lower" in sm_src) and ("factor_attributions" in sm_src)
    return (has_bridge and wired), f"bridge_file={has_bridge}, session_manager_wired={wired}"

def p_w3_02():
    src = (root / "frontend/src/hooks/use-session-stream.ts").read_text(encoding="utf-8")
    ok = ("setTimeout" in src) and ("backoff" in src.lower() or "retry" in src.lower() or "reconnect" in src.lower())
    return ok, f"sse_reconnect_loop={ok}"

def p_w3_03():
    src = (root / "quantflow/web/history.py").read_text(encoding="utf-8")
    has_30d = ("timedelta(days=30)" in src) or ("window_days" in src)
    has_fsync = "os.fsync" in src
    fail_closed_chain = ("if not chain_valid:" in src)
    return (has_30d and has_fsync and fail_closed_chain), f"30d={has_30d}, fsync={has_fsync}, fail_closed={fail_closed_chain}"

def p_w3_04():
    s1 = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    s2 = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    ok = ("override_rate_provider=" in s1) or ("override_rate_provider=" in s2)
    return ok, f"live_override_rate_provider_wired={ok}"

def p_w3_05():
    src = (root / "quantflow/web/app.py").read_text(encoding="utf-8")
    c_wi = calls_outside_def("quantflow/web/app.py", "what_if_session", within_func="_session_start")
    has_op = "operator_id" in src
    return (c_wi >= 1 and has_op), f"start_what_if_calls={c_wi}, operator_id_bound={has_op}"

def p_w3_06():
    p = root / "quantflow/common/sre_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/sre_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("ErrorBudgetPolicy", "ErrorBudgetTier", "FREEZE", "DUAL_REVIEW"))
    return ok, f"error_budget_policy_present={ok}"

def p_w3_07():
    txt = (root / "docker/alert_rules.yml").read_text(encoding="utf-8")
    ok = "SessionAvailabilitySlowBurn" in txt
    return ok, f"has_SessionAvailabilitySlowBurn={ok}"

def p_w3_08():
    txt = (root / "docker/alertmanager.yml").read_text(encoding="utf-8")
    ok = "webhook_configs:" in txt or "email_configs:" in txt or "slack_configs:" in txt
    return ok, f"alertmanager_real_receivers={ok}"

def p_w3_09():
    txt = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    no_obsolete = "RECONCILIATION_SECRET_KEY" not in txt
    no_redis_prereq = "Redis 服务可用（DQ Monitor 需要）" not in txt
    return (no_obsolete and no_redis_prereq), f"no_obsolete_key={no_obsolete}, no_redis_prereq={no_redis_prereq}"

def p_w3_10():
    rules = [root / "docker/alert_rules.yml", root / "docker/alert_rules_ops.yml"]
    anchors = sorted(set(
        m.group(1)
        for rf in rules
        for m in re.finditer(r"docs/operations-guide\.md#([a-z0-9\-]+)", rf.read_text(encoding="utf-8"))
    ))
    ops = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    headings = set()
    for line in ops.splitlines():
        hm = re.match(r"^#+\s+(.+)$", line)
        if hm:
            slug = re.sub(r"[^\w\s-]", "", hm.group(1).lower()).strip()
            headings.add(re.sub(r"[\s]+", "-", slug))
        for am in re.finditer(r'id="([^"]+)"|name="([^"]+)"', line):
            headings.add(am.group(1) or am.group(2))
    missing = [a for a in anchors if a not in headings]
    return (len(anchors) >= 14 and len(missing) == 0), f"anchors={len(anchors)}, missing={len(missing)}"

def p_w3_11():
    p = root / "docs/architecture/ADR-0001-quasi-institutional-north-star.md"
    if not p.is_file():
        return False, "missing ADR-0001"
    txt = p.read_text(encoding="utf-8")
    ok = ("82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e" in txt) and ("DORA" in txt)
    return ok, f"adr_0001_valid={ok}"

ALL_PROBES = [
    ("W0-01", "QI-W0", "_StrictModel validate_assignment + live mutation block", p_w0_01),
    ("W0-02", "QI-W0", "_validate_live_safety requires risk.hard_limits.enabled", p_w0_02),
    ("W0-03", "QI-W0", "_validate_live_safety requires risk.exchange_health.enabled", p_w0_03),
    ("W0-04", "QI-W0", "_validate_live_safety requires non-empty state.audit_log_path", p_w0_04),
    ("W0-05", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in _OPERATIONAL_ENV_VARS (load_config safe)", p_w0_05),
    ("W0-06", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in SECRET_ENV_NAMES & no obsolete key", p_w0_06),
    ("W0-07", "QI-W0", "HashChainedAuditSink._resume_from_disk fail-closed verify_chain()", p_w0_07),
    ("W0-08", "QI-W0", "GatewayPreTradeGuard enforces price sanity/collar on reduce_only", p_w0_08),
    ("W0-09", "QI-W0", "AST dynamic-import gate allowlisting jsonable.py:85", p_w0_09),
    ("W0-10", "QI-W0", "Zero raw post-load execution.mode mutation in CLI/Web", p_w0_10),
    ("W1-01", "QI-W1", "compute_implementation_shortfall([]) -> INSUFFICIENT_SAMPLE + blocks_live", p_w1_01),
    ("W1-02", "QI-W1", "ISDiagnosticBand.INSUFFICIENT_SAMPLE declared in L0 tca_models", p_w1_02),
    ("W1-03", "QI-W1", "dsr.py:167 >= 0.95 aligned with promotion_fsm.py:135", p_w1_03),
    ("W1-04", "QI-W1", "validation_gate forwards non-Gaussian Lo DSR skew/kurtosis/returns", p_w1_04),
    ("W1-05", "QI-W1", "validation_gate Model-5 backtest includes slippage & funding/IS", p_w1_05),
    ("W1-06", "QI-W1", "require_implementation_shortfall wired in production caller", p_w1_06),
    ("W1-07", "QI-W1", "require_min_trl=True default + CSCV-PBO <= 0.25 gate", p_w1_07),
    ("W1-08", "QI-W1", "clean_ohlcv rejects non-causal fill_method='interpolate'", p_w1_08),
    ("W1-09", "QI-W1", "OpenInterestFeatures uses unit-pure OI (no mixed-unit spikes)", p_w1_09),
    ("W1-10", "QI-W1", "ml_ensemble._time_series_splits default purge_bars > 0", p_w1_10),
    ("W1-11", "QI-W1", "AIFactorStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_11),
    ("W1-12", "QI-W1", "MLEnsembleStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_12),
    ("W1-13", "QI-W1", "AITrainingPipeline drops tail NaN labels & requires real dag_hash", p_w1_13),
    ("W1-14", "QI-W1", "CLI ai train/register uses CanonicalPipeline + saves signed manifest", p_w1_14),
    ("W1-15", "QI-W1", "ModelArtifactLoader require_hmac=True + unwraps Pipeline/CalibratedClassifierCV", p_w1_15),
    ("W1-16", "QI-W1", "EsmaRecalibrationGuard + behavioral ml_test_score_gate > 3.5", p_w1_16),
    ("W2-01", "QI-W2", "PendingReservationLedger + SleeveRegistry + CVaRConstraintRepairer", p_w2_01),
    ("W2-02", "QI-W2", "RiskEngine uses typed SleeveRegistry (no substring _infer_sleeve)", p_w2_02),
    ("W2-03", "QI-W2", "TradingSession per-sleeve/symbol soft risk pause isolation", p_w2_03),
    ("W2-04", "QI-W2", "ModelRegistry require_human_approval=True & enforces STAGE_1_CONFORMANCE", p_w2_04),
    ("W2-05", "QI-W2", "DualHumanApproval + BlueGreenHandoverPlan + HysteresisRollbackPolicy in promotion_governance.py & weak sig rejected", p_w2_05),
    ("W2-06", "QI-W2", "Quasi-Inst 28d shadow soak + ML Test Score floor >= 3.5", p_w2_06),
    ("W2-07", "QI-W2", "SqliteOrderWal & HashChainedAuditSink auto-wired in TradingSession", p_w2_07),
    ("W2-08", "QI-W2", "check_clock_drift + probe_half_open + reconcile_wal_inflight prod callers", p_w2_08),
    ("W2-09", "QI-W2", "retire_on_rollback wired in production caller", p_w2_09),
    ("W2-10", "QI-W2", "replay.py wires ReplayClock + DeterministicIdProvider + deterministic_replay", p_w2_10),
    ("W2-11", "QI-W2", "RTS 6 machine-readable quantflow/config/algo_inventory.yaml", p_w2_11),
    ("W3-01", "QI-W3", "Signal-Trust bridge translating confidence_interval/top_attributions", p_w3_01),
    ("W3-02", "QI-W3", "use-session-stream.ts exponential-backoff SSE reconnect loop", p_w3_02),
    ("W3-03", "QI-W3", "StationHistoryStore rolling 30d override window + fsync + fail-closed chain", p_w3_03),
    ("W3-04", "QI-W3", "override_rate_provider wired into live TradingSession/SessionManager", p_w3_04),
    ("W3-05", "QI-W3", "web/app.py pre-start what_if_session + authenticated operator_id", p_w3_05),
    ("W3-06", "QI-W3", "ErrorBudgetPolicy 3-tier rolling 28/30d release freeze", p_w3_06),
    ("W3-07", "QI-W3", "docker/alert_rules.yml defines SessionAvailabilitySlowBurn", p_w3_07),
    ("W3-08", "QI-W3", "docker/alertmanager.yml configures real webhook/alert receivers", p_w3_08),
    ("W3-09", "QI-W3", "docs/operations-guide.md scrubs RECONCILIATION_SECRET_KEY & Redis prereq", p_w3_09),
    ("W3-10", "QI-W3", "14/14 alert runbook_url #anchors resolve in docs/operations-guide.md", p_w3_10),
    ("W3-11", "QI-W3", "docs/architecture/ADR-0001-quasi-institutional-north-star.md present", p_w3_11),
]

selected = [p for p in ALL_PROBES if wave_filter == "ALL" or p[1] == wave_filter]
results = [run_probe(pid, w, d, fn) for pid, w, d, fn in selected]
passed_n = sum(1 for r in results if r["passed"])
failed_n = len(results) - passed_n

if mode == "baseline":
    # In baseline mode on clean HEAD bf6df47, EVERY selected probe MUST fail (0 false-passes)
    false_passes = [r["id"] for r in results if r["passed"]]
    ok = len(false_passes) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "confirmed_red_on_head": failed_n,
        "false_passes": false_passes,
        "status": "PASS_BASELINE" if ok else "FAIL_BASELINE_FALSE_PASS",
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
else:
    failing = [{"id": r["id"], "detail": r["detail"]} for r in results if not r["passed"]]
    ok = len(failing) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "passed": passed_n,
        "failed": failed_n,
        "status": "PASS_ENFORCE" if ok else "FAIL_ENFORCE",
        "failing": failing,
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
'@
python -c $guardBPy $Mode $Wave
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

### 5. Independent Cross-Provider Dual-Verdict (Claude Host: agy + codex)
```powershell
$ErrorActionPreference = 'Stop'
$CodePrompt = 'Read-only independent code-diff audit for QI-W3 (qi-w3-station-trust-sre-ops): verify 6-layer DAG (L0..L8), zero bypasses of live safety/redaction/audit/TCA/ML contracts, zero modification of the 8 user non-touch paths or 5 ADR-0001 frozen research docs. Return PASS/FAIL with file:line evidence.'
$TestPrompt = 'Read-only independent test & anti-Goodhart audit for QI-W3 (qi-w3-station-trust-sre-ops): verify zero empty-assertion or assert-True-only tests, zero pragma/type-ignore/noqa creep, real behavioral coverage of W3-01..W3-11 (11 probes) + ALL (48 probes), and 100% branch coverage integrity. Return PASS/FAIL with file:line evidence.'
evolve agent exec $CodePrompt --to agy --mode analysis --model gemini-helium-xhigh
evolve agent exec $TestPrompt --to codex --mode analysis
```

## Stop-Loss Escape Valves
- **3-Strike Limit**: Max 3 fix cycles on any single failing check; after 3 strikes, STOP and output `ESCALATE: <root cause>` without mutating forbidden files.
- **Spec Conflict**: If any requirement contradicts live source contracts or frozen ADR-0001 hashes, STOP immediately and escalate.
- **Turn/Cost Cap**: Hard cap 20 tool turns per goal slice; emit structured blocker summary if exceeded.
````

##### `QI-W3` × Codex（`Goal / Context / Constraints / Done when` + Worktree + 零自审 `agy + claude`）

````markdown
Goal:
Wave QI-W3: Station Calibrated Trust Bridge, SSE Reconnect, 30d Override Ledger, Error Budget Freeze & Ops/DR Closure (qi-w3-station-trust-sre-ops) — Close Station UX, human-AI trust, 24x7 SRE Error Budget, and operational runbook/alerting gaps: bridge session.py:1037-1043 confidence_interval/top_attributions to execution.tsx:330-334, add exponential-backoff SSE reconnect in use-session-stream.ts:103,161, convert Override Rate ledger to rolling 30-day window + fsync + fail-closed chain verification & wire live override_rate_provider + server-side what_if_session + operator_id, implement 24x7 99.99% ErrorBudgetPolicy 3-tier release freeze + SessionAvailabilitySlowBurn + real Alertmanager receivers, scrub obsolete RECONCILIATION_SECRET_KEY & retired Redis prereq from docs/operations-guide.md while fixing 14/14 runbook anchors, and publish ADR-0001.

Context:
- Repo: `C:\Users\niko\Desktop\dev\Intelligent-Trading-System` (HEAD `bf6df47`, QuantFlow `v0.12.0` / Station `v0.5.0`, Quasi-Institutional / Small-Quant-Team Edition).
- Execute inside an isolated Git worktree (`git worktree add ../its-qi-w3 -b qi/qi-w3` or `evolve agent worktree`) and finish with native `/review` PLUS cross-provider Dual-Verdict (`agy` + `claude` — strictly ZERO self-review).
- Owned In-Scope Files: `quantflow/common/sre_governance.py, quantflow/common/signal_trust_bridge.py, quantflow/web/app.py, quantflow/web/session_manager.py, quantflow/web/history.py, quantflow/web/schemas.py, quantflow/web/service.py, frontend/src/hooks/use-session-stream.ts, frontend/src/panels/execution.tsx, frontend/src/lib/generated/api-types.ts, frontend/src/lib/generated/station-openapi.json, docker/alertmanager.yml, docker/alert_rules.yml, docker/alert_rules_ops.yml, docs/operations-guide.md, docs/architecture/ADR-0001-quasi-institutional-north-star.md, tests/unit/test_qi_w3_ux_sre_ops.py`
- Wave Goals (QI-W3):
- **G1**: Bridge Signal-Trust schema end-to-end and add exponential-backoff SSE reconnect in Station UI | Done when: session_manager translates confidence_interval/top_attributions into confidence_lower/confidence_upper/factor_attributions, use-session-stream.ts retries with bounded exponential backoff, and OpenAPI/TS --check + frontend lint/test/build pass
- **G2**: Upgrade Human Override ledger to rolling 30d window + fsync + fail-closed chain and wire live override_rate_provider + server-side whatIf + operator_id | Done when: history.py windows overrides by 30 days, fsyncs writes, rejects broken chains fail-closed; live TradingSession/SessionManager injects override_rate_provider; app.py runs what_if_session on _session_start and records authenticated operator_id on overrides
- **G3**: Implement 24x7 99.99% ErrorBudgetPolicy 3-tier freeze, SessionAvailabilitySlowBurn, and real Alertmanager receivers | Done when: ErrorBudgetPolicy evaluates >50% NORMAL / 25-50% DUAL_REVIEW / <25% FREEZE + >=20% burn postmortem, alert_rules.yml defines SessionAvailabilitySlowBurn (6x 30m/6h), and alertmanager.yml defines real webhook_configs receivers
- **G4**: Scrub obsolete RECONCILIATION_SECRET_KEY & retired Redis prereq, repair 14/14 runbook anchors, publish ADR-0001, and pass full 48/48 Guard B ALL | Done when: docs/operations-guide.md has 0 RECONCILIATION_SECRET_KEY, 0 Redis prereq, and 14/14 valid runbook #anchors; ADR-0001 locks all 5x64-hex frozen docs + quarterly KillSwitch & annual DORA DR calendar; Guard A + Guard B -Mode enforce -Wave ALL (48/48) + full coverage pass

Constraints:
- STRICT DO-NOT-TOUCH: 8 uncommitted user paths (`AGENTS.md`, deleted `CLAUDE.md`, `scripts/kol_*.ps1`, `.codegraph/`, `wiki/`) and 5 ADR-0001 frozen research docs (`README.md`, `Candidate-Baseline-(0, 3, 4, 5).md`).
- Zero upward `LAYER_RANK` imports (`L0..L8`), zero unallowlisted dynamic imports (`jsonable.py:85` sole allowlist), `pragma <= 27`, `type: ignore <= 3`, `noqa <= 4`, zero empty-assertion tests in touched/`test_qi_*.py` files.
- Never run subset pytest with `--cov=quantflow --cov-fail-under=100` (use `--no-cov` on subsets, full `--cov=quantflow --cov-branch --cov-fail-under=100` on full `tests`).
- Stop-Loss Escape Valves: max 3 repair retries per gate, immediate halt on spec conflict or non-touch boundary collision, max 20 turns per slice.

Done when:
1. All wave goals `G1..G4` are implemented with clean diffs verified via native `/review`.
2. Self-contained Guard A exits `0`:
```powershell
$ErrorActionPreference = 'Stop'
$guardAPy = @'
import ast, hashlib, json, subprocess, sys
from pathlib import Path

root = Path.cwd()
errors = []

# 1. Code hygiene ratchets (exact HEAD bf6df47 ceilings: pragma<=27, type:ignore<=3, noqa<=4)
pragma_count = 0
type_ignore_count = 0
noqa_count = 0
bad_dyn_imports = []
ALLOWED_DYN = {("quantflow/common/jsonable.py", 85)}

for py_file in sorted((root / "quantflow").rglob("*.py")):
    rel = py_file.relative_to(root).as_posix()
    txt = py_file.read_text(encoding="utf-8")
    for line in txt.splitlines():
        if "# pragma:" in line:
            pragma_count += 1
        if "# type: ignore" in line:
            type_ignore_count += 1
        if "# noqa" in line:
            noqa_count += 1
    tree = ast.parse(txt, filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fn = node.func
            is_dyn = (
                (isinstance(fn, ast.Attribute) and fn.attr == "import_module")
                or (isinstance(fn, ast.Name) and fn.id == "__import__")
            )
            if is_dyn and (rel, node.lineno) not in ALLOWED_DYN:
                bad_dyn_imports.append(f"{rel}:{node.lineno}")

if pragma_count > 27:
    errors.append(f"pragma ratchet exceeded: {pragma_count} > 27")
if type_ignore_count > 3:
    errors.append(f"type:ignore ratchet exceeded: {type_ignore_count} > 3")
if noqa_count > 4:
    errors.append(f"noqa ratchet exceeded: {noqa_count} > 4")
if bad_dyn_imports:
    errors.append(f"unallowlisted dynamic imports in quantflow/: {bad_dyn_imports}")

# 2. Frontend real-stack & stale-path guard (JSON key check — zero 'echarts' substring collision on recharts)
pkg = json.loads((root / "frontend/package.json").read_text(encoding="utf-8"))
all_deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
if "echarts" in all_deps:
    errors.append("forbidden echarts dependency detected in frontend/package.json")
for required_dep in ("recharts", "lightweight-charts", "@radix-ui/react-dialog"):
    if required_dep not in all_deps:
        errors.append(f"missing verified real frontend dep: {required_dep}")
if (root / "frontend/src/lib/station-types.ts").exists():
    errors.append("stale frontend/src/lib/station-types.ts must not exist; use generated/api-types.ts")
for gen_path in (
    "frontend/src/lib/generated/api-types.ts",
    "frontend/src/lib/generated/station-openapi.json",
):
    if not (root / gen_path).is_file():
        errors.append(f"missing generated OpenAPI/TS artifact: {gen_path}")

# 3. ADR-0001 5/5 frozen research baseline docs (full 64-hex SHA-256 locks)
frozen_docs = {
    "docs/research/README.md": "82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e",
    "docs/research/Candidate-Baseline-0.md": "f61b6aacea4eff2c3a3c89ca34ab3ebd6edde5140d823cf8dff80dc73da27c7f",
    "docs/research/Candidate-Baseline-3.md": "c0321e6df0ca5c97e2b9d0fd29ef7ec5ff219ec46cd490338f1e7fa67d24db2f",
    "docs/research/Candidate-Baseline-4.md": "89eb029e20ade478b14d697235764fb794b31b75bc8fa7885a46c0c027a81e8b",
    "docs/research/Candidate-Baseline-5.md": "bb9168b207c73ba2376df83334388b5ee326481a8b348d494266d1443ea7c265",
}
for rel, expected_sha in frozen_docs.items():
    p = root / rel
    if not p.is_file():
        errors.append(f"frozen doc missing: {rel}")
    else:
        actual_sha = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual_sha != expected_sha:
            errors.append(f"frozen doc mutated: {rel} actual={actual_sha} expected={expected_sha}")

# 4. 8/8 uncommitted user non-touch paths (tracked diff SHA-256 + staged check + untracked listing SHA-256)
tracked6 = [
    "AGENTS.md",
    "CLAUDE.md",
    "scripts/kol_export_loop.ps1",
    "scripts/kol_near_realtime_tick.ps1",
    "scripts/kol_notify_watch_folder.ps1",
    "scripts/kol_on_notify_pull.ps1",
]
nontouch_prefixes = tuple(tracked6) + (".codegraph/", "wiki/")
diff_bytes = subprocess.check_output(["git", "diff", "HEAD", "--", *tracked6])
diff_sha = hashlib.sha256(diff_bytes).hexdigest()
if diff_sha != "4b932b6b194ae97c116a79392792f8ddbace47d33beed596c090a98d834de2d9":
    errors.append(f"tracked user non-touch paths modified: sha256={diff_sha}")

staged = subprocess.check_output(["git", "diff", "--cached", "--name-only"], text=True).splitlines()
staged_hits = [s for s in staged if s in tracked6 or s.startswith((".codegraph/", "wiki/"))]
if staged_hits:
    errors.append(f"user non-touch paths staged in git index: {staged_hits}")

for dir_name, expected_list_sha in (
    (".codegraph", "0accd700b90b4d2265574f8164f9f0af4f5726ce3e981e535de6c547b08d0553"),
    ("wiki", "a33f9f9ae8e2672d7cc7024ab6d8bc70454efb263dd4dd00c6103b48c3f5382b"),
):
    dp = root / dir_name
    entries = []
    if dp.exists():
        for child in sorted(dp.rglob("*")):
            if child.is_file():
                entries.append(f"{child.relative_to(root).as_posix()}|{child.stat().st_size}")
    actual_list_sha = hashlib.sha256("\n".join(entries).encode("utf-8")).hexdigest()
    if actual_list_sha != expected_list_sha:
        errors.append(f"untracked user dir mutated: {dir_name} sha256={actual_list_sha}")

# 5. Dual empty-assertion & assert-True-only anti-Goodhart test armor
porcelain_lines = subprocess.check_output(["git", "status", "--porcelain"], text=True).splitlines()
touched_test_files = set()
for pl in porcelain_lines:
    if len(pl) > 3:
        candidate = pl[3:].strip().split(" -> ")[-1].replace("\\", "/")
        if candidate.startswith("tests/") and candidate.endswith(".py"):
            touched_test_files.add(candidate)

global_no_assert = 0
assert_true_only = []
strict_violations = []

for test_file in sorted((root / "tests").rglob("*.py")):
    rel = test_file.relative_to(root).as_posix()
    is_strict_file = rel in touched_test_files or test_file.name.startswith("test_qi_")
    tree = ast.parse(test_file.read_text(encoding="utf-8"), filename=rel)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            asserts = [n for n in ast.walk(node) if isinstance(n, ast.Assert)]
            check_calls = [
                n for n in ast.walk(node)
                if isinstance(n, ast.Call) and (
                    (isinstance(n.func, ast.Attribute) and ("assert" in n.func.attr.lower() or n.func.attr in ("raises", "warns", "fail", "skip", "xfail")))
                    or (isinstance(n.func, ast.Name) and ("assert" in n.func.id.lower() or n.func.id in ("raises", "warns", "fail", "skip", "xfail")))
                )
            ]
            if asserts and not check_calls and all(
                isinstance(a.test, ast.Constant) and a.test.value is True for a in asserts
            ):
                assert_true_only.append(f"{rel}:{node.lineno}:{node.name}")
            if not asserts and not check_calls:
                global_no_assert += 1
                if is_strict_file:
                    strict_violations.append(f"{rel}:{node.lineno}:{node.name}")

if assert_true_only:
    errors.append(f"assert-True-only tests forbidden: {assert_true_only}")
if strict_violations:
    errors.append(f"zero-assertion tests in touched/test_qi_* files: {strict_violations}")
if global_no_assert > 84:
    errors.append(f"global no_assert test ratchet exceeded: {global_no_assert} > 84 (HEAD bf6df47 baseline)")

summary = {
    "guard": "GUARD_A",
    "status": "PASS" if not errors else "FAIL",
    "pragma": pragma_count,
    "type_ignore": type_ignore_count,
    "noqa": noqa_count,
    "global_no_assert": global_no_assert,
    "assert_true_only": len(assert_true_only),
    "frozen_docs_verified": len(frozen_docs),
    "nontouch_paths_verified": 8,
    "errors": errors,
}
print(json.dumps(summary, ensure_ascii=False))
sys.exit(0 if not errors else 1)
'@
python -c $guardAPy
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```
3. Self-contained Guard B (QI-W3: W3-01..W3-11 (11 probes) + ALL (48 probes)) exits `0`:
```powershell
$ErrorActionPreference = 'Stop'
$Wave = 'QI-W3'
$Mode = 'enforce'
$guardBPy = @'
import ast, inspect, json, math, os, re, sys, tempfile
from pathlib import Path

mode = sys.argv[1] if len(sys.argv) > 1 else "enforce"
wave_filter = sys.argv[2] if len(sys.argv) > 2 else "ALL"
root = Path.cwd()

def parse_file(rel: str) -> ast.Module:
    p = root / rel
    return ast.parse(p.read_text(encoding="utf-8"), filename=rel)

def calls_outside_def(rel: str, target_name: str, *, within_func: str | None = None) -> int:
    p = root / rel
    if not p.is_file():
        return 0
    tree = parse_file(rel)
    scope_nodes = [tree]
    if within_func is not None:
        scope_nodes = [
            n for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == within_func
        ]
    count = 0
    for scope in scope_nodes:
        for node in ast.walk(scope):
            if isinstance(node, ast.Call):
                fn = node.func
                if isinstance(fn, ast.Name) and fn.id == target_name:
                    count += 1
                elif isinstance(fn, ast.Attribute) and fn.attr == target_name:
                    count += 1
    return count

def run_probe(pid: str, wave: str, desc: str, fn):
    try:
        ok, detail = fn()
    except Exception as exc:
        ok, detail = False, f"{type(exc).__name__}: {exc}"
    return {"id": pid, "wave": wave, "desc": desc, "passed": bool(ok), "detail": str(detail)}

# ---------------- QI-W0 Probes (10) ----------------
def p_w0_01():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig, _StrictModel
    va = bool(_StrictModel.model_config.get("validate_assignment", False))
    cfg = AppConfig()
    blocked = False
    try:
        cfg.execution.mode = "live"
    except (ValidationError, ValueError):
        blocked = True
    return (va and blocked), f"validate_assignment={va}, live_mutation_blocked={blocked}"

def p_w0_02():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": False}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.hard_limits.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_03():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": False}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.exchange_health.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_04():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": ""},
        )
        return False, "accepted live mode with empty state.audit_log_path"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_05():
    from quantflow.common.config import _OPERATIONAL_ENV_VARS, load_config
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        cfg = load_config()
        in_ops = "QUANTFLOW_ARTIFACT_HMAC_KEY" in _OPERATIONAL_ENV_VARS
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in _OPERATIONAL_ENV_VARS
        return (cfg is not None and in_ops and no_obsolete), f"in_ops={in_ops}, no_obsolete={no_obsolete}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_06():
    from quantflow.common.redaction import SECRET_ENV_NAMES, redact_secrets
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        in_names = "QUANTFLOW_ARTIFACT_HMAC_KEY" in SECRET_ENV_NAMES
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in SECRET_ENV_NAMES
        scrubbed = "qf-probe-hmac-secret-999" not in redact_secrets("err: qf-probe-hmac-secret-999")
        return (in_names and no_obsolete and scrubbed), f"in_names={in_names}, no_obsolete={no_obsolete}, scrubbed={scrubbed}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_07():
    from quantflow.common.audit import HashChainedAuditSink
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "audit.jsonl"
        sink = HashChainedAuditSink(p, hmac_secret="")
        sink.record(decision="ALLOW", reason="ok", symbol="BTC/USDT")
        raw = p.read_text(encoding="utf-8").replace("ALLOW", "TAMPERED")
        p.write_text(raw, encoding="utf-8")
        try:
            HashChainedAuditSink(p, hmac_secret="")
            return False, "_resume_from_disk accepted tampered audit chain without verify_chain()"
        except (ValueError, RuntimeError) as exc:
            return True, f"fail-closed on tampered chain: {exc}"

def p_w0_08():
    from quantflow.common.pretrade import HardRiskLimits, PreTradeCheckRequest
    from quantflow.execution.pretrade_guard import GatewayPreTradeGuard
    guard = GatewayPreTradeGuard(HardRiskLimits(enabled=True, price_collar_pct=0.05))
    dec = guard.check(PreTradeCheckRequest(
        symbol="BTC/USDT", side="sell", quantity=1.0, price=1.0, reference_price=100000.0, reduce_only=True
    ))
    return (not dec.allowed), f"reduce_only extreme collar allowed={dec.allowed}, code={dec.code}"

def p_w0_09():
    txt = (root / "tests/unit/test_architecture_layers.py").read_text(encoding="utf-8")
    ok = ("import_module" in txt) and ("__import__" in txt) and ("jsonable.py" in txt)
    return ok, f"dynamic_import_ast_gate_with_jsonable_allowlist={ok}"

def p_w0_10():
    def has_raw_mode_assign(rel: str) -> bool:
        tree = parse_file(rel)
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Attribute) and t.attr == "mode" and isinstance(t.value, ast.Attribute) and t.value.attr == "execution":
                        return True
        return False
    cli_bad = has_raw_mode_assign("quantflow/cli/main.py")
    web_bad = has_raw_mode_assign("quantflow/web/session_manager.py")
    return (not cli_bad and not web_bad), f"cli_raw_mode_assign={cli_bad}, web_raw_mode_assign={web_bad}"

# ---------------- QI-W1 Probes (16) ----------------
def p_w1_01():
    from quantflow.strategy.research.tca_is import compute_implementation_shortfall
    rep = compute_implementation_shortfall([])
    ok = (rep.diagnostic_band.value == "insufficient_sample") and (rep.blocks_live_promotion is True)
    return ok, f"band={rep.diagnostic_band.value}, blocks={rep.blocks_live_promotion}"

def p_w1_02():
    from quantflow.common.tca_models import ISDiagnosticBand
    ok = hasattr(ISDiagnosticBand, "INSUFFICIENT_SAMPLE")
    return ok, f"has_INSUFFICIENT_SAMPLE={ok}"

def p_w1_03():
    src = (root / "quantflow/strategy/validation/dsr.py").read_text(encoding="utf-8")
    ok = ('"passed": dsr >= 0.95' in src) or ("dsr >= 0.95" in src)
    return ok, f"dsr_ge_095_aligned={ok}"

def p_w1_04():
    tree = parse_file("quantflow/strategy/validation/gate.py")
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    forwards = any(k in src for k in ('"skew"', '"excess_kurtosis"', '"kurtosis"', '"returns"'))
    return forwards, f"gate_forwards_non_gaussian_dsr_moments={forwards}"

def p_w1_05():
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    m = re.search(r"BacktestEngine\(\)\.run_backtest\((.*?)\)", src, re.S)
    call_txt = m.group(1) if m else ""
    ok = ("slippage=" in call_txt) and ("funding" in call_txt or "funding_rate" in src)
    return ok, f"model5_backtest_args={call_txt.strip()[:80]}"

def p_w1_06():
    c1 = calls_outside_def("quantflow/strategy/validation/cost_fidelity.py", "require_implementation_shortfall")
    c2 = calls_outside_def("quantflow/strategy/model_registry.py", "require_implementation_shortfall")
    ok = (c1 + c2) >= 1
    return ok, f"prod_calls_cost_fidelity={c1}, model_registry={c2}"

def p_w1_07():
    from quantflow.strategy.validation.gate import validation_gate
    sig = inspect.signature(validation_gate)
    req_min = sig.parameters["require_min_trl"].default is True
    pbo_src = (root / "quantflow/strategy/validation/pbo.py").read_text(encoding="utf-8")
    pbo_param = ("pbo_ceiling" in pbo_src) or ("pbo < 0.25" in pbo_src) or ("pbo <= 0.25" in pbo_src)
    return (req_min and pbo_param), f"require_min_trl_default={req_min}, pbo_25_gate={pbo_param}"

def p_w1_08():
    import pandas as pd
    from quantflow.data.cleaner import clean_ohlcv
    df = pd.DataFrame({
        "timestamp": [1700000000000, 1700003600000, 1700007200000],
        "open": [100.0, float("nan"), 102.0],
        "high": [101.0, float("nan"), 103.0],
        "low": [99.0, float("nan"), 101.0],
        "close": [100.0, float("nan"), 102.0],
        "volume": [10.0, 10.0, 10.0],
    })
    try:
        clean_ohlcv(df, fill_method="interpolate", validate_no_future_leak=False)
        return False, "clean_ohlcv permitted non-causal fill_method='interpolate'"
    except Exception as exc:
        return True, f"rejected interpolate: {type(exc).__name__}"

def p_w1_09():
    import pandas as pd
    from quantflow.indicators.meta_features import OpenInterestFeatures
    oi = pd.DataFrame({
        "timestamp": [1000, 2000, 3000],
        "open_interest": [100.0, 1000000.0, 100.0],
        "open_interest_usd": [1000000.0, 1000000.0, 1000000.0],
        "oi_usd": [1000000.0, 1000000.0, 1000000.0],
    })
    out = OpenInterestFeatures().compute(oi)
    chg = float(out["oi_change_1"].iloc[1])
    ok = math.isfinite(chg) and abs(chg) < 1e-9
    return ok, f"unit_pure_oi_change_1={chg}"

def p_w1_10():
    from quantflow.strategy.templates.ml_ensemble import _time_series_splits
    default_purge = inspect.signature(_time_series_splits).parameters["purge_bars"].default
    ok = isinstance(default_purge, int) and default_purge > 0
    return ok, f"_time_series_splits default purge_bars={default_purge}"

def p_w1_11():
    c = calls_outside_def("quantflow/strategy/templates/ai_factor_strategy.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ai_factor.on_bar evaluate_drift ast.Call count={c}"

def p_w1_12():
    c = calls_outside_def("quantflow/strategy/templates/ml_ensemble.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ml_ensemble.on_bar evaluate_drift ast.Call count={c}"

def p_w1_13():
    src = (root / "quantflow/strategy/ai_training.py").read_text(encoding="utf-8")
    no_nan_zero = "np.where(np.isnan(y), 0, y)" not in src
    no_shape_fallback = "dag_hash = pipeline_dag_hash or f_hash" not in src
    return (no_nan_zero and no_shape_fallback), f"no_nan_zero={no_nan_zero}, no_shape_fallback={no_shape_fallback}"

def p_w1_14():
    src = (root / "quantflow/cli/main.py").read_text(encoding="utf-8")
    uses_canon = "DefaultCanonicalFeaturePipeline" in src
    passes_art = "artifact_dir=" in src
    passes_manifest = "artifact_manifest=" in src
    return (uses_canon and passes_art and passes_manifest), f"canon={uses_canon}, artifact_dir={passes_art}, manifest={passes_manifest}"

def p_w1_15():
    import numpy as np
    import pandas as pd
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
    from quantflow.strategy.model_artifact import ModelArtifactLoader, compute_local_attributions
    req_default = inspect.signature(ModelArtifactLoader.__init__).parameters["require_hmac"].default is True
    X = pd.DataFrame({"f1": np.linspace(-2, 2, 40), "f2": np.sin(np.linspace(0, 6, 40))})
    y = (X["f1"] > 0).astype(int)
    pipe = Pipeline([("s", StandardScaler()), ("clf", LogisticRegression())]).fit(X, y)
    cal = CalibratedClassifierCV(LogisticRegression(), cv=3).fit(X, y)
    row = pd.Series({"f1": 1.5, "f2": 0.5})
    a_pipe = compute_local_attributions(pipe, row, ["f1", "f2"], top_k=2)
    a_cal = compute_local_attributions(cal, row, ["f1", "f2"], top_k=2)
    unwrapped_pipe = any(abs(a.contribution - a.value) > 1e-6 for a in a_pipe)
    unwrapped_cal = any(abs(a.contribution - a.value) > 1e-6 for a in a_cal)
    return (req_default and unwrapped_pipe and unwrapped_cal), f"require_hmac={req_default}, pipe={unwrapped_pipe}, cal={unwrapped_cal}"

def p_w1_16():
    has_esma = (root / "quantflow/common/ml_governance.py").is_file() or (
        "EsmaRecalibrationGuard" in (root / "quantflow/strategy/drift_monitor.py").read_text(encoding="utf-8")
    )
    gate_src = (root / "scripts/ml_test_score_gate.py").read_text(encoding="utf-8")
    no_def_test_grep = '"def test_"' not in gate_src
    raised_floor = ("min_score: float = 3.5" in gate_src) or ("default=3.5" in gate_src)
    return (has_esma and no_def_test_grep and raised_floor), f"esma={has_esma}, no_def_test={no_def_test_grep}, floor_3_5={raised_floor}"

# ---------------- QI-W2 Probes (11) ----------------
def p_w2_01():
    p = root / "quantflow/common/portfolio_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/portfolio_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(sym in txt for sym in ("PendingReservationLedger", "SleeveRegistry", "CVaRConstraintRepairer"))
    return ok, f"portfolio_governance_symbols={ok}"

def p_w2_02():
    src = (root / "quantflow/signal/risk_engine.py").read_text(encoding="utf-8")
    ok = ("SleeveRegistry" in src) and ("def _infer_sleeve(" not in src)
    return ok, f"typed_sleeve_registry_wired={ok}"

def p_w2_03():
    src = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    ok = ("if self._risk_pauses.is_paused:" not in src) and ("is_paused_for" in src or "sleeve" in src.lower())
    return ok, f"per_sleeve_pause_isolation={ok}"

def p_w2_04():
    from quantflow.strategy.model_registry import ModelRegistry
    req_h = inspect.signature(ModelRegistry.__init__).parameters["require_human_approval"].default is True
    src = (root / "quantflow/strategy/model_registry.py").read_text(encoding="utf-8")
    no_skip_s1 = '"promotion_stage": PromotionStage.STAGE_1_CONFORMANCE.value' in src
    return (req_h and no_skip_s1), f"require_human_approval={req_h}, enforces_stage_1={no_skip_s1}"

def p_w2_05():
    from quantflow.strategy.validation.promotion_fsm import HumanLiveApproval
    pg = root / "quantflow/common/promotion_governance.py"
    required_syms = ("DualHumanApproval", "BlueGreenHandoverPlan", "HysteresisRollbackPolicy")
    found_syms = set()
    if pg.is_file():
        pg_tree = parse_file("quantflow/common/promotion_governance.py")
        found_syms = {
            n.name for n in ast.walk(pg_tree)
            if isinstance(n, (ast.ClassDef, ast.FunctionDef))
        }
    missing_syms = [s for s in required_syms if s not in found_syms]
    has_gov_symbols = pg.is_file() and not missing_syms
    weak = HumanLiveApproval(approved_by="alice", approval_signature="ok", notional_cap_usd=1000.0)
    rejects_weak = len(weak.validate()) > 0
    return (has_gov_symbols and rejects_weak), (
        f"promotion_governance={pg.is_file()}, missing_syms={missing_syms}, rejects_weak_sig={rejects_weak}"
    )

def p_w2_06():
    from quantflow.common.config import PaperReadinessConfig
    from quantflow.strategy.validation.promotion_fsm import PromotionGateFSM
    days_ok = PaperReadinessConfig().min_paper_days >= 28.0
    floor = inspect.signature(PromotionGateFSM.evaluate_stage_1_to_2).parameters["min_score_floor"].default
    floor_ok = float(floor) >= 3.5
    return (days_ok and floor_ok), f"min_paper_days={PaperReadinessConfig().min_paper_days}, min_score_floor={floor}"

def p_w2_07():
    c_wal = calls_outside_def("quantflow/trading/session.py", "SqliteOrderWal")
    c_aud = calls_outside_def("quantflow/trading/session.py", "HashChainedAuditSink")
    return (c_wal >= 1 and c_aud >= 1), f"session_calls SqliteOrderWal={c_wal}, HashChainedAuditSink={c_aud}"

def p_w2_08():
    c_clk = calls_outside_def("quantflow/trading/session.py", "check_clock_drift")
    c_prb = calls_outside_def("quantflow/trading/session.py", "probe_half_open") + calls_outside_def("quantflow/execution/engine.py", "probe_half_open")
    c_rec = calls_outside_def("quantflow/trading/session.py", "reconcile_wal_inflight")
    return (c_clk >= 1 and c_prb >= 1 and c_rec >= 1), f"clock={c_clk}, probe={c_prb}, wal_recon={c_rec}"

def p_w2_09():
    total = sum(
        calls_outside_def(p.relative_to(root).as_posix(), "retire_on_rollback")
        for p in sorted((root / "quantflow").rglob("*.py"))
    )
    return total >= 1, f"prod_calls_retire_on_rollback={total}"

def p_w2_10():
    src = (root / "quantflow/trading/replay.py").read_text(encoding="utf-8")
    ok = ("ReplayClock" in src) and ("DeterministicIdProvider" in src) and ("deterministic_replay=True" in src)
    return ok, f"replay_deterministic_wiring={ok}"

def p_w2_11():
    p = root / "quantflow/config/algo_inventory.yaml"
    if not p.is_file():
        return False, "missing quantflow/config/algo_inventory.yaml"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("owner", "operator", "venue", "strategy_version", "risk_limits", "status"))
    return ok, f"algo_inventory_valid={ok}"

# ---------------- QI-W3 Probes (11) ----------------
def p_w3_01():
    has_bridge = (root / "quantflow/common/signal_trust_bridge.py").is_file()
    sm_src = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    wired = ("confidence_lower" in sm_src) and ("factor_attributions" in sm_src)
    return (has_bridge and wired), f"bridge_file={has_bridge}, session_manager_wired={wired}"

def p_w3_02():
    src = (root / "frontend/src/hooks/use-session-stream.ts").read_text(encoding="utf-8")
    ok = ("setTimeout" in src) and ("backoff" in src.lower() or "retry" in src.lower() or "reconnect" in src.lower())
    return ok, f"sse_reconnect_loop={ok}"

def p_w3_03():
    src = (root / "quantflow/web/history.py").read_text(encoding="utf-8")
    has_30d = ("timedelta(days=30)" in src) or ("window_days" in src)
    has_fsync = "os.fsync" in src
    fail_closed_chain = ("if not chain_valid:" in src)
    return (has_30d and has_fsync and fail_closed_chain), f"30d={has_30d}, fsync={has_fsync}, fail_closed={fail_closed_chain}"

def p_w3_04():
    s1 = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    s2 = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    ok = ("override_rate_provider=" in s1) or ("override_rate_provider=" in s2)
    return ok, f"live_override_rate_provider_wired={ok}"

def p_w3_05():
    src = (root / "quantflow/web/app.py").read_text(encoding="utf-8")
    c_wi = calls_outside_def("quantflow/web/app.py", "what_if_session", within_func="_session_start")
    has_op = "operator_id" in src
    return (c_wi >= 1 and has_op), f"start_what_if_calls={c_wi}, operator_id_bound={has_op}"

def p_w3_06():
    p = root / "quantflow/common/sre_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/sre_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("ErrorBudgetPolicy", "ErrorBudgetTier", "FREEZE", "DUAL_REVIEW"))
    return ok, f"error_budget_policy_present={ok}"

def p_w3_07():
    txt = (root / "docker/alert_rules.yml").read_text(encoding="utf-8")
    ok = "SessionAvailabilitySlowBurn" in txt
    return ok, f"has_SessionAvailabilitySlowBurn={ok}"

def p_w3_08():
    txt = (root / "docker/alertmanager.yml").read_text(encoding="utf-8")
    ok = "webhook_configs:" in txt or "email_configs:" in txt or "slack_configs:" in txt
    return ok, f"alertmanager_real_receivers={ok}"

def p_w3_09():
    txt = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    no_obsolete = "RECONCILIATION_SECRET_KEY" not in txt
    no_redis_prereq = "Redis 服务可用（DQ Monitor 需要）" not in txt
    return (no_obsolete and no_redis_prereq), f"no_obsolete_key={no_obsolete}, no_redis_prereq={no_redis_prereq}"

def p_w3_10():
    rules = [root / "docker/alert_rules.yml", root / "docker/alert_rules_ops.yml"]
    anchors = sorted(set(
        m.group(1)
        for rf in rules
        for m in re.finditer(r"docs/operations-guide\.md#([a-z0-9\-]+)", rf.read_text(encoding="utf-8"))
    ))
    ops = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    headings = set()
    for line in ops.splitlines():
        hm = re.match(r"^#+\s+(.+)$", line)
        if hm:
            slug = re.sub(r"[^\w\s-]", "", hm.group(1).lower()).strip()
            headings.add(re.sub(r"[\s]+", "-", slug))
        for am in re.finditer(r'id="([^"]+)"|name="([^"]+)"', line):
            headings.add(am.group(1) or am.group(2))
    missing = [a for a in anchors if a not in headings]
    return (len(anchors) >= 14 and len(missing) == 0), f"anchors={len(anchors)}, missing={len(missing)}"

def p_w3_11():
    p = root / "docs/architecture/ADR-0001-quasi-institutional-north-star.md"
    if not p.is_file():
        return False, "missing ADR-0001"
    txt = p.read_text(encoding="utf-8")
    ok = ("82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e" in txt) and ("DORA" in txt)
    return ok, f"adr_0001_valid={ok}"

ALL_PROBES = [
    ("W0-01", "QI-W0", "_StrictModel validate_assignment + live mutation block", p_w0_01),
    ("W0-02", "QI-W0", "_validate_live_safety requires risk.hard_limits.enabled", p_w0_02),
    ("W0-03", "QI-W0", "_validate_live_safety requires risk.exchange_health.enabled", p_w0_03),
    ("W0-04", "QI-W0", "_validate_live_safety requires non-empty state.audit_log_path", p_w0_04),
    ("W0-05", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in _OPERATIONAL_ENV_VARS (load_config safe)", p_w0_05),
    ("W0-06", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in SECRET_ENV_NAMES & no obsolete key", p_w0_06),
    ("W0-07", "QI-W0", "HashChainedAuditSink._resume_from_disk fail-closed verify_chain()", p_w0_07),
    ("W0-08", "QI-W0", "GatewayPreTradeGuard enforces price sanity/collar on reduce_only", p_w0_08),
    ("W0-09", "QI-W0", "AST dynamic-import gate allowlisting jsonable.py:85", p_w0_09),
    ("W0-10", "QI-W0", "Zero raw post-load execution.mode mutation in CLI/Web", p_w0_10),
    ("W1-01", "QI-W1", "compute_implementation_shortfall([]) -> INSUFFICIENT_SAMPLE + blocks_live", p_w1_01),
    ("W1-02", "QI-W1", "ISDiagnosticBand.INSUFFICIENT_SAMPLE declared in L0 tca_models", p_w1_02),
    ("W1-03", "QI-W1", "dsr.py:167 >= 0.95 aligned with promotion_fsm.py:135", p_w1_03),
    ("W1-04", "QI-W1", "validation_gate forwards non-Gaussian Lo DSR skew/kurtosis/returns", p_w1_04),
    ("W1-05", "QI-W1", "validation_gate Model-5 backtest includes slippage & funding/IS", p_w1_05),
    ("W1-06", "QI-W1", "require_implementation_shortfall wired in production caller", p_w1_06),
    ("W1-07", "QI-W1", "require_min_trl=True default + CSCV-PBO <= 0.25 gate", p_w1_07),
    ("W1-08", "QI-W1", "clean_ohlcv rejects non-causal fill_method='interpolate'", p_w1_08),
    ("W1-09", "QI-W1", "OpenInterestFeatures uses unit-pure OI (no mixed-unit spikes)", p_w1_09),
    ("W1-10", "QI-W1", "ml_ensemble._time_series_splits default purge_bars > 0", p_w1_10),
    ("W1-11", "QI-W1", "AIFactorStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_11),
    ("W1-12", "QI-W1", "MLEnsembleStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_12),
    ("W1-13", "QI-W1", "AITrainingPipeline drops tail NaN labels & requires real dag_hash", p_w1_13),
    ("W1-14", "QI-W1", "CLI ai train/register uses CanonicalPipeline + saves signed manifest", p_w1_14),
    ("W1-15", "QI-W1", "ModelArtifactLoader require_hmac=True + unwraps Pipeline/CalibratedClassifierCV", p_w1_15),
    ("W1-16", "QI-W1", "EsmaRecalibrationGuard + behavioral ml_test_score_gate > 3.5", p_w1_16),
    ("W2-01", "QI-W2", "PendingReservationLedger + SleeveRegistry + CVaRConstraintRepairer", p_w2_01),
    ("W2-02", "QI-W2", "RiskEngine uses typed SleeveRegistry (no substring _infer_sleeve)", p_w2_02),
    ("W2-03", "QI-W2", "TradingSession per-sleeve/symbol soft risk pause isolation", p_w2_03),
    ("W2-04", "QI-W2", "ModelRegistry require_human_approval=True & enforces STAGE_1_CONFORMANCE", p_w2_04),
    ("W2-05", "QI-W2", "DualHumanApproval + BlueGreenHandoverPlan + HysteresisRollbackPolicy in promotion_governance.py & weak sig rejected", p_w2_05),
    ("W2-06", "QI-W2", "Quasi-Inst 28d shadow soak + ML Test Score floor >= 3.5", p_w2_06),
    ("W2-07", "QI-W2", "SqliteOrderWal & HashChainedAuditSink auto-wired in TradingSession", p_w2_07),
    ("W2-08", "QI-W2", "check_clock_drift + probe_half_open + reconcile_wal_inflight prod callers", p_w2_08),
    ("W2-09", "QI-W2", "retire_on_rollback wired in production caller", p_w2_09),
    ("W2-10", "QI-W2", "replay.py wires ReplayClock + DeterministicIdProvider + deterministic_replay", p_w2_10),
    ("W2-11", "QI-W2", "RTS 6 machine-readable quantflow/config/algo_inventory.yaml", p_w2_11),
    ("W3-01", "QI-W3", "Signal-Trust bridge translating confidence_interval/top_attributions", p_w3_01),
    ("W3-02", "QI-W3", "use-session-stream.ts exponential-backoff SSE reconnect loop", p_w3_02),
    ("W3-03", "QI-W3", "StationHistoryStore rolling 30d override window + fsync + fail-closed chain", p_w3_03),
    ("W3-04", "QI-W3", "override_rate_provider wired into live TradingSession/SessionManager", p_w3_04),
    ("W3-05", "QI-W3", "web/app.py pre-start what_if_session + authenticated operator_id", p_w3_05),
    ("W3-06", "QI-W3", "ErrorBudgetPolicy 3-tier rolling 28/30d release freeze", p_w3_06),
    ("W3-07", "QI-W3", "docker/alert_rules.yml defines SessionAvailabilitySlowBurn", p_w3_07),
    ("W3-08", "QI-W3", "docker/alertmanager.yml configures real webhook/alert receivers", p_w3_08),
    ("W3-09", "QI-W3", "docs/operations-guide.md scrubs RECONCILIATION_SECRET_KEY & Redis prereq", p_w3_09),
    ("W3-10", "QI-W3", "14/14 alert runbook_url #anchors resolve in docs/operations-guide.md", p_w3_10),
    ("W3-11", "QI-W3", "docs/architecture/ADR-0001-quasi-institutional-north-star.md present", p_w3_11),
]

selected = [p for p in ALL_PROBES if wave_filter == "ALL" or p[1] == wave_filter]
results = [run_probe(pid, w, d, fn) for pid, w, d, fn in selected]
passed_n = sum(1 for r in results if r["passed"])
failed_n = len(results) - passed_n

if mode == "baseline":
    # In baseline mode on clean HEAD bf6df47, EVERY selected probe MUST fail (0 false-passes)
    false_passes = [r["id"] for r in results if r["passed"]]
    ok = len(false_passes) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "confirmed_red_on_head": failed_n,
        "false_passes": false_passes,
        "status": "PASS_BASELINE" if ok else "FAIL_BASELINE_FALSE_PASS",
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
else:
    failing = [{"id": r["id"], "detail": r["detail"]} for r in results if not r["passed"]]
    ok = len(failing) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "passed": passed_n,
        "failed": failed_n,
        "status": "PASS_ENFORCE" if ok else "FAIL_ENFORCE",
        "failing": failing,
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
'@
python -c $guardBPy $Mode $Wave
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```
4. Full quality & branch coverage gates exit `0`:
```powershell
$ErrorActionPreference = 'Stop'
python -m ruff format --check quantflow tests scripts
python -m ruff check quantflow tests scripts
python -m mypy quantflow tests
python -m pytest --no-cov tests/unit/test_qi_w3_ux_sre_ops.py tests/unit/test_whatif_and_override_ledger.py tests/unit/test_web_contracts.py
python scripts/ml_test_score_gate.py
python scripts/export_station_openapi.py --check
python scripts/wcag_audit.py
npm --prefix frontend run lint
npm --prefix frontend test
npm --prefix frontend run build
python -m pytest tests --cov=quantflow --cov-branch --cov-fail-under=100
```
5. Final 48/48 Cross-Wave Guard B Closure exits `0`:
```powershell
$ErrorActionPreference = 'Stop'
$Wave = 'ALL'
$Mode = 'enforce'
$guardBPy = @'
import ast, inspect, json, math, os, re, sys, tempfile
from pathlib import Path

mode = sys.argv[1] if len(sys.argv) > 1 else "enforce"
wave_filter = sys.argv[2] if len(sys.argv) > 2 else "ALL"
root = Path.cwd()

def parse_file(rel: str) -> ast.Module:
    p = root / rel
    return ast.parse(p.read_text(encoding="utf-8"), filename=rel)

def calls_outside_def(rel: str, target_name: str, *, within_func: str | None = None) -> int:
    p = root / rel
    if not p.is_file():
        return 0
    tree = parse_file(rel)
    scope_nodes = [tree]
    if within_func is not None:
        scope_nodes = [
            n for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == within_func
        ]
    count = 0
    for scope in scope_nodes:
        for node in ast.walk(scope):
            if isinstance(node, ast.Call):
                fn = node.func
                if isinstance(fn, ast.Name) and fn.id == target_name:
                    count += 1
                elif isinstance(fn, ast.Attribute) and fn.attr == target_name:
                    count += 1
    return count

def run_probe(pid: str, wave: str, desc: str, fn):
    try:
        ok, detail = fn()
    except Exception as exc:
        ok, detail = False, f"{type(exc).__name__}: {exc}"
    return {"id": pid, "wave": wave, "desc": desc, "passed": bool(ok), "detail": str(detail)}

# ---------------- QI-W0 Probes (10) ----------------
def p_w0_01():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig, _StrictModel
    va = bool(_StrictModel.model_config.get("validate_assignment", False))
    cfg = AppConfig()
    blocked = False
    try:
        cfg.execution.mode = "live"
    except (ValidationError, ValueError):
        blocked = True
    return (va and blocked), f"validate_assignment={va}, live_mutation_blocked={blocked}"

def p_w0_02():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": False}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.hard_limits.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_03():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": False}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": "./data/audit/decisions.jsonl"},
        )
        return False, "accepted live mode with risk.exchange_health.enabled=False"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_04():
    from pydantic import ValidationError
    from quantflow.common.config import AppConfig
    try:
        AppConfig(
            execution={"mode": "live"},
            risk={"kill_switch_enabled": True, "hard_limits": {"enabled": True}, "exchange_health": {"enabled": True}},
            reconciliation={"enabled": True},
            state={"enabled": True, "wal_path": "./data/oms_wal.sqlite", "audit_log_path": ""},
        )
        return False, "accepted live mode with empty state.audit_log_path"
    except (ValidationError, ValueError) as exc:
        return True, f"rejected: {exc}"

def p_w0_05():
    from quantflow.common.config import _OPERATIONAL_ENV_VARS, load_config
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        cfg = load_config()
        in_ops = "QUANTFLOW_ARTIFACT_HMAC_KEY" in _OPERATIONAL_ENV_VARS
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in _OPERATIONAL_ENV_VARS
        return (cfg is not None and in_ops and no_obsolete), f"in_ops={in_ops}, no_obsolete={no_obsolete}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_06():
    from quantflow.common.redaction import SECRET_ENV_NAMES, redact_secrets
    prev = os.environ.get("QUANTFLOW_ARTIFACT_HMAC_KEY")
    os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = "qf-probe-hmac-secret-999"
    try:
        in_names = "QUANTFLOW_ARTIFACT_HMAC_KEY" in SECRET_ENV_NAMES
        no_obsolete = "RECONCILIATION_SECRET_KEY" not in SECRET_ENV_NAMES
        scrubbed = "qf-probe-hmac-secret-999" not in redact_secrets("err: qf-probe-hmac-secret-999")
        return (in_names and no_obsolete and scrubbed), f"in_names={in_names}, no_obsolete={no_obsolete}, scrubbed={scrubbed}"
    finally:
        if prev is None:
            os.environ.pop("QUANTFLOW_ARTIFACT_HMAC_KEY", None)
        else:
            os.environ["QUANTFLOW_ARTIFACT_HMAC_KEY"] = prev

def p_w0_07():
    from quantflow.common.audit import HashChainedAuditSink
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "audit.jsonl"
        sink = HashChainedAuditSink(p, hmac_secret="")
        sink.record(decision="ALLOW", reason="ok", symbol="BTC/USDT")
        raw = p.read_text(encoding="utf-8").replace("ALLOW", "TAMPERED")
        p.write_text(raw, encoding="utf-8")
        try:
            HashChainedAuditSink(p, hmac_secret="")
            return False, "_resume_from_disk accepted tampered audit chain without verify_chain()"
        except (ValueError, RuntimeError) as exc:
            return True, f"fail-closed on tampered chain: {exc}"

def p_w0_08():
    from quantflow.common.pretrade import HardRiskLimits, PreTradeCheckRequest
    from quantflow.execution.pretrade_guard import GatewayPreTradeGuard
    guard = GatewayPreTradeGuard(HardRiskLimits(enabled=True, price_collar_pct=0.05))
    dec = guard.check(PreTradeCheckRequest(
        symbol="BTC/USDT", side="sell", quantity=1.0, price=1.0, reference_price=100000.0, reduce_only=True
    ))
    return (not dec.allowed), f"reduce_only extreme collar allowed={dec.allowed}, code={dec.code}"

def p_w0_09():
    txt = (root / "tests/unit/test_architecture_layers.py").read_text(encoding="utf-8")
    ok = ("import_module" in txt) and ("__import__" in txt) and ("jsonable.py" in txt)
    return ok, f"dynamic_import_ast_gate_with_jsonable_allowlist={ok}"

def p_w0_10():
    def has_raw_mode_assign(rel: str) -> bool:
        tree = parse_file(rel)
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Attribute) and t.attr == "mode" and isinstance(t.value, ast.Attribute) and t.value.attr == "execution":
                        return True
        return False
    cli_bad = has_raw_mode_assign("quantflow/cli/main.py")
    web_bad = has_raw_mode_assign("quantflow/web/session_manager.py")
    return (not cli_bad and not web_bad), f"cli_raw_mode_assign={cli_bad}, web_raw_mode_assign={web_bad}"

# ---------------- QI-W1 Probes (16) ----------------
def p_w1_01():
    from quantflow.strategy.research.tca_is import compute_implementation_shortfall
    rep = compute_implementation_shortfall([])
    ok = (rep.diagnostic_band.value == "insufficient_sample") and (rep.blocks_live_promotion is True)
    return ok, f"band={rep.diagnostic_band.value}, blocks={rep.blocks_live_promotion}"

def p_w1_02():
    from quantflow.common.tca_models import ISDiagnosticBand
    ok = hasattr(ISDiagnosticBand, "INSUFFICIENT_SAMPLE")
    return ok, f"has_INSUFFICIENT_SAMPLE={ok}"

def p_w1_03():
    src = (root / "quantflow/strategy/validation/dsr.py").read_text(encoding="utf-8")
    ok = ('"passed": dsr >= 0.95' in src) or ("dsr >= 0.95" in src)
    return ok, f"dsr_ge_095_aligned={ok}"

def p_w1_04():
    tree = parse_file("quantflow/strategy/validation/gate.py")
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    forwards = any(k in src for k in ('"skew"', '"excess_kurtosis"', '"kurtosis"', '"returns"'))
    return forwards, f"gate_forwards_non_gaussian_dsr_moments={forwards}"

def p_w1_05():
    src = (root / "quantflow/strategy/validation/gate.py").read_text(encoding="utf-8")
    m = re.search(r"BacktestEngine\(\)\.run_backtest\((.*?)\)", src, re.S)
    call_txt = m.group(1) if m else ""
    ok = ("slippage=" in call_txt) and ("funding" in call_txt or "funding_rate" in src)
    return ok, f"model5_backtest_args={call_txt.strip()[:80]}"

def p_w1_06():
    c1 = calls_outside_def("quantflow/strategy/validation/cost_fidelity.py", "require_implementation_shortfall")
    c2 = calls_outside_def("quantflow/strategy/model_registry.py", "require_implementation_shortfall")
    ok = (c1 + c2) >= 1
    return ok, f"prod_calls_cost_fidelity={c1}, model_registry={c2}"

def p_w1_07():
    from quantflow.strategy.validation.gate import validation_gate
    sig = inspect.signature(validation_gate)
    req_min = sig.parameters["require_min_trl"].default is True
    pbo_src = (root / "quantflow/strategy/validation/pbo.py").read_text(encoding="utf-8")
    pbo_param = ("pbo_ceiling" in pbo_src) or ("pbo < 0.25" in pbo_src) or ("pbo <= 0.25" in pbo_src)
    return (req_min and pbo_param), f"require_min_trl_default={req_min}, pbo_25_gate={pbo_param}"

def p_w1_08():
    import pandas as pd
    from quantflow.data.cleaner import clean_ohlcv
    df = pd.DataFrame({
        "timestamp": [1700000000000, 1700003600000, 1700007200000],
        "open": [100.0, float("nan"), 102.0],
        "high": [101.0, float("nan"), 103.0],
        "low": [99.0, float("nan"), 101.0],
        "close": [100.0, float("nan"), 102.0],
        "volume": [10.0, 10.0, 10.0],
    })
    try:
        clean_ohlcv(df, fill_method="interpolate", validate_no_future_leak=False)
        return False, "clean_ohlcv permitted non-causal fill_method='interpolate'"
    except Exception as exc:
        return True, f"rejected interpolate: {type(exc).__name__}"

def p_w1_09():
    import pandas as pd
    from quantflow.indicators.meta_features import OpenInterestFeatures
    oi = pd.DataFrame({
        "timestamp": [1000, 2000, 3000],
        "open_interest": [100.0, 1000000.0, 100.0],
        "open_interest_usd": [1000000.0, 1000000.0, 1000000.0],
        "oi_usd": [1000000.0, 1000000.0, 1000000.0],
    })
    out = OpenInterestFeatures().compute(oi)
    chg = float(out["oi_change_1"].iloc[1])
    ok = math.isfinite(chg) and abs(chg) < 1e-9
    return ok, f"unit_pure_oi_change_1={chg}"

def p_w1_10():
    from quantflow.strategy.templates.ml_ensemble import _time_series_splits
    default_purge = inspect.signature(_time_series_splits).parameters["purge_bars"].default
    ok = isinstance(default_purge, int) and default_purge > 0
    return ok, f"_time_series_splits default purge_bars={default_purge}"

def p_w1_11():
    c = calls_outside_def("quantflow/strategy/templates/ai_factor_strategy.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ai_factor.on_bar evaluate_drift ast.Call count={c}"

def p_w1_12():
    c = calls_outside_def("quantflow/strategy/templates/ml_ensemble.py", "evaluate_drift", within_func="on_bar")
    return c >= 1, f"ml_ensemble.on_bar evaluate_drift ast.Call count={c}"

def p_w1_13():
    src = (root / "quantflow/strategy/ai_training.py").read_text(encoding="utf-8")
    no_nan_zero = "np.where(np.isnan(y), 0, y)" not in src
    no_shape_fallback = "dag_hash = pipeline_dag_hash or f_hash" not in src
    return (no_nan_zero and no_shape_fallback), f"no_nan_zero={no_nan_zero}, no_shape_fallback={no_shape_fallback}"

def p_w1_14():
    src = (root / "quantflow/cli/main.py").read_text(encoding="utf-8")
    uses_canon = "DefaultCanonicalFeaturePipeline" in src
    passes_art = "artifact_dir=" in src
    passes_manifest = "artifact_manifest=" in src
    return (uses_canon and passes_art and passes_manifest), f"canon={uses_canon}, artifact_dir={passes_art}, manifest={passes_manifest}"

def p_w1_15():
    import numpy as np
    import pandas as pd
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
    from quantflow.strategy.model_artifact import ModelArtifactLoader, compute_local_attributions
    req_default = inspect.signature(ModelArtifactLoader.__init__).parameters["require_hmac"].default is True
    X = pd.DataFrame({"f1": np.linspace(-2, 2, 40), "f2": np.sin(np.linspace(0, 6, 40))})
    y = (X["f1"] > 0).astype(int)
    pipe = Pipeline([("s", StandardScaler()), ("clf", LogisticRegression())]).fit(X, y)
    cal = CalibratedClassifierCV(LogisticRegression(), cv=3).fit(X, y)
    row = pd.Series({"f1": 1.5, "f2": 0.5})
    a_pipe = compute_local_attributions(pipe, row, ["f1", "f2"], top_k=2)
    a_cal = compute_local_attributions(cal, row, ["f1", "f2"], top_k=2)
    unwrapped_pipe = any(abs(a.contribution - a.value) > 1e-6 for a in a_pipe)
    unwrapped_cal = any(abs(a.contribution - a.value) > 1e-6 for a in a_cal)
    return (req_default and unwrapped_pipe and unwrapped_cal), f"require_hmac={req_default}, pipe={unwrapped_pipe}, cal={unwrapped_cal}"

def p_w1_16():
    has_esma = (root / "quantflow/common/ml_governance.py").is_file() or (
        "EsmaRecalibrationGuard" in (root / "quantflow/strategy/drift_monitor.py").read_text(encoding="utf-8")
    )
    gate_src = (root / "scripts/ml_test_score_gate.py").read_text(encoding="utf-8")
    no_def_test_grep = '"def test_"' not in gate_src
    raised_floor = ("min_score: float = 3.5" in gate_src) or ("default=3.5" in gate_src)
    return (has_esma and no_def_test_grep and raised_floor), f"esma={has_esma}, no_def_test={no_def_test_grep}, floor_3_5={raised_floor}"

# ---------------- QI-W2 Probes (11) ----------------
def p_w2_01():
    p = root / "quantflow/common/portfolio_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/portfolio_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(sym in txt for sym in ("PendingReservationLedger", "SleeveRegistry", "CVaRConstraintRepairer"))
    return ok, f"portfolio_governance_symbols={ok}"

def p_w2_02():
    src = (root / "quantflow/signal/risk_engine.py").read_text(encoding="utf-8")
    ok = ("SleeveRegistry" in src) and ("def _infer_sleeve(" not in src)
    return ok, f"typed_sleeve_registry_wired={ok}"

def p_w2_03():
    src = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    ok = ("if self._risk_pauses.is_paused:" not in src) and ("is_paused_for" in src or "sleeve" in src.lower())
    return ok, f"per_sleeve_pause_isolation={ok}"

def p_w2_04():
    from quantflow.strategy.model_registry import ModelRegistry
    req_h = inspect.signature(ModelRegistry.__init__).parameters["require_human_approval"].default is True
    src = (root / "quantflow/strategy/model_registry.py").read_text(encoding="utf-8")
    no_skip_s1 = '"promotion_stage": PromotionStage.STAGE_1_CONFORMANCE.value' in src
    return (req_h and no_skip_s1), f"require_human_approval={req_h}, enforces_stage_1={no_skip_s1}"

def p_w2_05():
    from quantflow.strategy.validation.promotion_fsm import HumanLiveApproval
    pg = root / "quantflow/common/promotion_governance.py"
    required_syms = ("DualHumanApproval", "BlueGreenHandoverPlan", "HysteresisRollbackPolicy")
    found_syms = set()
    if pg.is_file():
        pg_tree = parse_file("quantflow/common/promotion_governance.py")
        found_syms = {
            n.name for n in ast.walk(pg_tree)
            if isinstance(n, (ast.ClassDef, ast.FunctionDef))
        }
    missing_syms = [s for s in required_syms if s not in found_syms]
    has_gov_symbols = pg.is_file() and not missing_syms
    weak = HumanLiveApproval(approved_by="alice", approval_signature="ok", notional_cap_usd=1000.0)
    rejects_weak = len(weak.validate()) > 0
    return (has_gov_symbols and rejects_weak), (
        f"promotion_governance={pg.is_file()}, missing_syms={missing_syms}, rejects_weak_sig={rejects_weak}"
    )

def p_w2_06():
    from quantflow.common.config import PaperReadinessConfig
    from quantflow.strategy.validation.promotion_fsm import PromotionGateFSM
    days_ok = PaperReadinessConfig().min_paper_days >= 28.0
    floor = inspect.signature(PromotionGateFSM.evaluate_stage_1_to_2).parameters["min_score_floor"].default
    floor_ok = float(floor) >= 3.5
    return (days_ok and floor_ok), f"min_paper_days={PaperReadinessConfig().min_paper_days}, min_score_floor={floor}"

def p_w2_07():
    c_wal = calls_outside_def("quantflow/trading/session.py", "SqliteOrderWal")
    c_aud = calls_outside_def("quantflow/trading/session.py", "HashChainedAuditSink")
    return (c_wal >= 1 and c_aud >= 1), f"session_calls SqliteOrderWal={c_wal}, HashChainedAuditSink={c_aud}"

def p_w2_08():
    c_clk = calls_outside_def("quantflow/trading/session.py", "check_clock_drift")
    c_prb = calls_outside_def("quantflow/trading/session.py", "probe_half_open") + calls_outside_def("quantflow/execution/engine.py", "probe_half_open")
    c_rec = calls_outside_def("quantflow/trading/session.py", "reconcile_wal_inflight")
    return (c_clk >= 1 and c_prb >= 1 and c_rec >= 1), f"clock={c_clk}, probe={c_prb}, wal_recon={c_rec}"

def p_w2_09():
    total = sum(
        calls_outside_def(p.relative_to(root).as_posix(), "retire_on_rollback")
        for p in sorted((root / "quantflow").rglob("*.py"))
    )
    return total >= 1, f"prod_calls_retire_on_rollback={total}"

def p_w2_10():
    src = (root / "quantflow/trading/replay.py").read_text(encoding="utf-8")
    ok = ("ReplayClock" in src) and ("DeterministicIdProvider" in src) and ("deterministic_replay=True" in src)
    return ok, f"replay_deterministic_wiring={ok}"

def p_w2_11():
    p = root / "quantflow/config/algo_inventory.yaml"
    if not p.is_file():
        return False, "missing quantflow/config/algo_inventory.yaml"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("owner", "operator", "venue", "strategy_version", "risk_limits", "status"))
    return ok, f"algo_inventory_valid={ok}"

# ---------------- QI-W3 Probes (11) ----------------
def p_w3_01():
    has_bridge = (root / "quantflow/common/signal_trust_bridge.py").is_file()
    sm_src = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    wired = ("confidence_lower" in sm_src) and ("factor_attributions" in sm_src)
    return (has_bridge and wired), f"bridge_file={has_bridge}, session_manager_wired={wired}"

def p_w3_02():
    src = (root / "frontend/src/hooks/use-session-stream.ts").read_text(encoding="utf-8")
    ok = ("setTimeout" in src) and ("backoff" in src.lower() or "retry" in src.lower() or "reconnect" in src.lower())
    return ok, f"sse_reconnect_loop={ok}"

def p_w3_03():
    src = (root / "quantflow/web/history.py").read_text(encoding="utf-8")
    has_30d = ("timedelta(days=30)" in src) or ("window_days" in src)
    has_fsync = "os.fsync" in src
    fail_closed_chain = ("if not chain_valid:" in src)
    return (has_30d and has_fsync and fail_closed_chain), f"30d={has_30d}, fsync={has_fsync}, fail_closed={fail_closed_chain}"

def p_w3_04():
    s1 = (root / "quantflow/trading/session.py").read_text(encoding="utf-8")
    s2 = (root / "quantflow/web/session_manager.py").read_text(encoding="utf-8")
    ok = ("override_rate_provider=" in s1) or ("override_rate_provider=" in s2)
    return ok, f"live_override_rate_provider_wired={ok}"

def p_w3_05():
    src = (root / "quantflow/web/app.py").read_text(encoding="utf-8")
    c_wi = calls_outside_def("quantflow/web/app.py", "what_if_session", within_func="_session_start")
    has_op = "operator_id" in src
    return (c_wi >= 1 and has_op), f"start_what_if_calls={c_wi}, operator_id_bound={has_op}"

def p_w3_06():
    p = root / "quantflow/common/sre_governance.py"
    if not p.is_file():
        return False, "missing quantflow/common/sre_governance.py"
    txt = p.read_text(encoding="utf-8")
    ok = all(k in txt for k in ("ErrorBudgetPolicy", "ErrorBudgetTier", "FREEZE", "DUAL_REVIEW"))
    return ok, f"error_budget_policy_present={ok}"

def p_w3_07():
    txt = (root / "docker/alert_rules.yml").read_text(encoding="utf-8")
    ok = "SessionAvailabilitySlowBurn" in txt
    return ok, f"has_SessionAvailabilitySlowBurn={ok}"

def p_w3_08():
    txt = (root / "docker/alertmanager.yml").read_text(encoding="utf-8")
    ok = "webhook_configs:" in txt or "email_configs:" in txt or "slack_configs:" in txt
    return ok, f"alertmanager_real_receivers={ok}"

def p_w3_09():
    txt = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    no_obsolete = "RECONCILIATION_SECRET_KEY" not in txt
    no_redis_prereq = "Redis 服务可用（DQ Monitor 需要）" not in txt
    return (no_obsolete and no_redis_prereq), f"no_obsolete_key={no_obsolete}, no_redis_prereq={no_redis_prereq}"

def p_w3_10():
    rules = [root / "docker/alert_rules.yml", root / "docker/alert_rules_ops.yml"]
    anchors = sorted(set(
        m.group(1)
        for rf in rules
        for m in re.finditer(r"docs/operations-guide\.md#([a-z0-9\-]+)", rf.read_text(encoding="utf-8"))
    ))
    ops = (root / "docs/operations-guide.md").read_text(encoding="utf-8")
    headings = set()
    for line in ops.splitlines():
        hm = re.match(r"^#+\s+(.+)$", line)
        if hm:
            slug = re.sub(r"[^\w\s-]", "", hm.group(1).lower()).strip()
            headings.add(re.sub(r"[\s]+", "-", slug))
        for am in re.finditer(r'id="([^"]+)"|name="([^"]+)"', line):
            headings.add(am.group(1) or am.group(2))
    missing = [a for a in anchors if a not in headings]
    return (len(anchors) >= 14 and len(missing) == 0), f"anchors={len(anchors)}, missing={len(missing)}"

def p_w3_11():
    p = root / "docs/architecture/ADR-0001-quasi-institutional-north-star.md"
    if not p.is_file():
        return False, "missing ADR-0001"
    txt = p.read_text(encoding="utf-8")
    ok = ("82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e" in txt) and ("DORA" in txt)
    return ok, f"adr_0001_valid={ok}"

ALL_PROBES = [
    ("W0-01", "QI-W0", "_StrictModel validate_assignment + live mutation block", p_w0_01),
    ("W0-02", "QI-W0", "_validate_live_safety requires risk.hard_limits.enabled", p_w0_02),
    ("W0-03", "QI-W0", "_validate_live_safety requires risk.exchange_health.enabled", p_w0_03),
    ("W0-04", "QI-W0", "_validate_live_safety requires non-empty state.audit_log_path", p_w0_04),
    ("W0-05", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in _OPERATIONAL_ENV_VARS (load_config safe)", p_w0_05),
    ("W0-06", "QI-W0", "QUANTFLOW_ARTIFACT_HMAC_KEY in SECRET_ENV_NAMES & no obsolete key", p_w0_06),
    ("W0-07", "QI-W0", "HashChainedAuditSink._resume_from_disk fail-closed verify_chain()", p_w0_07),
    ("W0-08", "QI-W0", "GatewayPreTradeGuard enforces price sanity/collar on reduce_only", p_w0_08),
    ("W0-09", "QI-W0", "AST dynamic-import gate allowlisting jsonable.py:85", p_w0_09),
    ("W0-10", "QI-W0", "Zero raw post-load execution.mode mutation in CLI/Web", p_w0_10),
    ("W1-01", "QI-W1", "compute_implementation_shortfall([]) -> INSUFFICIENT_SAMPLE + blocks_live", p_w1_01),
    ("W1-02", "QI-W1", "ISDiagnosticBand.INSUFFICIENT_SAMPLE declared in L0 tca_models", p_w1_02),
    ("W1-03", "QI-W1", "dsr.py:167 >= 0.95 aligned with promotion_fsm.py:135", p_w1_03),
    ("W1-04", "QI-W1", "validation_gate forwards non-Gaussian Lo DSR skew/kurtosis/returns", p_w1_04),
    ("W1-05", "QI-W1", "validation_gate Model-5 backtest includes slippage & funding/IS", p_w1_05),
    ("W1-06", "QI-W1", "require_implementation_shortfall wired in production caller", p_w1_06),
    ("W1-07", "QI-W1", "require_min_trl=True default + CSCV-PBO <= 0.25 gate", p_w1_07),
    ("W1-08", "QI-W1", "clean_ohlcv rejects non-causal fill_method='interpolate'", p_w1_08),
    ("W1-09", "QI-W1", "OpenInterestFeatures uses unit-pure OI (no mixed-unit spikes)", p_w1_09),
    ("W1-10", "QI-W1", "ml_ensemble._time_series_splits default purge_bars > 0", p_w1_10),
    ("W1-11", "QI-W1", "AIFactorStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_11),
    ("W1-12", "QI-W1", "MLEnsembleStrategy.on_bar live ast.Call to evaluate_drift()", p_w1_12),
    ("W1-13", "QI-W1", "AITrainingPipeline drops tail NaN labels & requires real dag_hash", p_w1_13),
    ("W1-14", "QI-W1", "CLI ai train/register uses CanonicalPipeline + saves signed manifest", p_w1_14),
    ("W1-15", "QI-W1", "ModelArtifactLoader require_hmac=True + unwraps Pipeline/CalibratedClassifierCV", p_w1_15),
    ("W1-16", "QI-W1", "EsmaRecalibrationGuard + behavioral ml_test_score_gate > 3.5", p_w1_16),
    ("W2-01", "QI-W2", "PendingReservationLedger + SleeveRegistry + CVaRConstraintRepairer", p_w2_01),
    ("W2-02", "QI-W2", "RiskEngine uses typed SleeveRegistry (no substring _infer_sleeve)", p_w2_02),
    ("W2-03", "QI-W2", "TradingSession per-sleeve/symbol soft risk pause isolation", p_w2_03),
    ("W2-04", "QI-W2", "ModelRegistry require_human_approval=True & enforces STAGE_1_CONFORMANCE", p_w2_04),
    ("W2-05", "QI-W2", "DualHumanApproval + BlueGreenHandoverPlan + HysteresisRollbackPolicy in promotion_governance.py & weak sig rejected", p_w2_05),
    ("W2-06", "QI-W2", "Quasi-Inst 28d shadow soak + ML Test Score floor >= 3.5", p_w2_06),
    ("W2-07", "QI-W2", "SqliteOrderWal & HashChainedAuditSink auto-wired in TradingSession", p_w2_07),
    ("W2-08", "QI-W2", "check_clock_drift + probe_half_open + reconcile_wal_inflight prod callers", p_w2_08),
    ("W2-09", "QI-W2", "retire_on_rollback wired in production caller", p_w2_09),
    ("W2-10", "QI-W2", "replay.py wires ReplayClock + DeterministicIdProvider + deterministic_replay", p_w2_10),
    ("W2-11", "QI-W2", "RTS 6 machine-readable quantflow/config/algo_inventory.yaml", p_w2_11),
    ("W3-01", "QI-W3", "Signal-Trust bridge translating confidence_interval/top_attributions", p_w3_01),
    ("W3-02", "QI-W3", "use-session-stream.ts exponential-backoff SSE reconnect loop", p_w3_02),
    ("W3-03", "QI-W3", "StationHistoryStore rolling 30d override window + fsync + fail-closed chain", p_w3_03),
    ("W3-04", "QI-W3", "override_rate_provider wired into live TradingSession/SessionManager", p_w3_04),
    ("W3-05", "QI-W3", "web/app.py pre-start what_if_session + authenticated operator_id", p_w3_05),
    ("W3-06", "QI-W3", "ErrorBudgetPolicy 3-tier rolling 28/30d release freeze", p_w3_06),
    ("W3-07", "QI-W3", "docker/alert_rules.yml defines SessionAvailabilitySlowBurn", p_w3_07),
    ("W3-08", "QI-W3", "docker/alertmanager.yml configures real webhook/alert receivers", p_w3_08),
    ("W3-09", "QI-W3", "docs/operations-guide.md scrubs RECONCILIATION_SECRET_KEY & Redis prereq", p_w3_09),
    ("W3-10", "QI-W3", "14/14 alert runbook_url #anchors resolve in docs/operations-guide.md", p_w3_10),
    ("W3-11", "QI-W3", "docs/architecture/ADR-0001-quasi-institutional-north-star.md present", p_w3_11),
]

selected = [p for p in ALL_PROBES if wave_filter == "ALL" or p[1] == wave_filter]
results = [run_probe(pid, w, d, fn) for pid, w, d, fn in selected]
passed_n = sum(1 for r in results if r["passed"])
failed_n = len(results) - passed_n

if mode == "baseline":
    # In baseline mode on clean HEAD bf6df47, EVERY selected probe MUST fail (0 false-passes)
    false_passes = [r["id"] for r in results if r["passed"]]
    ok = len(false_passes) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "confirmed_red_on_head": failed_n,
        "false_passes": false_passes,
        "status": "PASS_BASELINE" if ok else "FAIL_BASELINE_FALSE_PASS",
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
else:
    failing = [{"id": r["id"], "detail": r["detail"]} for r in results if not r["passed"]]
    ok = len(failing) == 0
    out = {
        "guard": "GUARD_B",
        "mode": mode,
        "wave": wave_filter,
        "total": len(results),
        "passed": passed_n,
        "failed": failed_n,
        "status": "PASS_ENFORCE" if ok else "FAIL_ENFORCE",
        "failing": failing,
    }
    print(json.dumps(out, ensure_ascii=False))
    sys.exit(0 if ok else 1)
'@
python -c $guardBPy $Mode $Wave
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```
6. Independent Cross-Provider Dual-Verdict (Codex Host: strictly `agy` + `claude`, ZERO self-review) returns PASS on both diffs:
```powershell
$ErrorActionPreference = 'Stop'
$CodePrompt = 'Read-only independent code-diff audit for QI-W3 (qi-w3-station-trust-sre-ops): verify 6-layer DAG (L0..L8), zero bypasses of live safety/redaction/audit/TCA/ML contracts, zero modification of the 8 user non-touch paths or 5 ADR-0001 frozen research docs. Return PASS/FAIL with file:line evidence.'
$TestPrompt = 'Read-only independent test & anti-Goodhart audit for QI-W3 (qi-w3-station-trust-sre-ops): verify zero empty-assertion or assert-True-only tests, zero pragma/type-ignore/noqa creep, real behavioral coverage of W3-01..W3-11 (11 probes) + ALL (48 probes), and 100% branch coverage integrity. Return PASS/FAIL with file:line evidence.'
evolve agent exec $CodePrompt --to agy --mode analysis --model gemini-helium-xhigh
evolve agent exec $TestPrompt --to claude --mode analysis
```
````

---

## 5. 局限性、运维注意与可复现性（Caveats & Reproducibility）

### 5.1 诚实局限性与风险提示（Caveats）

1. **终局合成微升级说明**：本报告在 `ANT-5-2`（`0.98`）金标主干上合入了 `SCORE-5` 指定的 3 项零缺陷微升级（强化 Guard B `W2-05` 显式 AST 校验 `BlueGreenHandoverPlan` 与 `HysteresisRollbackPolicy`、补充 `.codegraph/` 清单哈希与 `EVOLVE_SKIP_CODEGRAPH_REFRESH=1` 说明、在 Layer A 交叉补充 `ANT-5-3` 强类型与 `ANT-5-4` 刚性演练周期），并在生成后对 `outputs/best-solution.md` 全文进行了 Windows `pwsh 7.6.6` 实测回归校验。
2. **存量无断言历史测试棘轮边界**：`HEAD bf6df47` 全仓 `tests/` 中现存 `84` 个未包含显式 `assert`/`pytest.raises` 的历史测试函数（多为烟测或辅助验证函数）。Guard A 采取“对所有新建 `test_qi_*.py` 及本波次修改测试文件严格零容忍（`0` 空断言、`0` `assert True`），并对全仓存量施加 `<= 84` 只降不升棘轮”策略，而非在波次内贸然重写全部历史测试以防引入范围蔓延。
3. **28–56 日实盘/影子浸泡的时间刚性约束**：`QI-W0..QI-W3` 全部代码合入并通过 `48/48` Guard B 与双 `100%` 分支覆盖率门禁后，系统仅完成工程与治理就绪；任何策略从 `STAGE_2_SHADOW` 晋级至 `STAGE_3_CANARY_LIVE` 仍必须走满真实的 28–56 日连续影子浸泡周期（`min_paper_days >= 28.0`、`min_fills >= 20`、4 分量 IS `<= 50%`）并取得双人加密签名审批，不可通过回测或快进时钟替代。
4. **软件级时钟与审计链边界**：依据准机构比例原则，本方案主动拒绝 IEEE 1588 PTP 硬件网卡与物理 SEC 17a-4 WORM 存储设备，采用软件 NTP/OKX 漂移告警（`>500ms WARN` / `>2000ms CANCEL_ONLY`）与 SHA-256 哈希链 JSONL/SQLite 轻量 WORM；若未来团队演进至持牌做市或欧盟直接受 MiFID II RTS 25 约束业务，需另行立项硬件升级 ADR。
5. **Windows `mise`/`evolve.cmd` 命令行换行约束**：所有自动脚本向 `evolve` CLI 传参时均须保持单行紧凑 JSON；若人工在 PowerShell 中自行修改 `--boundary-contract` 或 `--goals` 载荷，切勿格式化为带换行符的多行 JSON。
6. **多波次执行环境前置要求**：执行 `QI-W3` 前端构建与测试门禁时需使用 `npm --prefix frontend` 或 `Push-Location frontend; try { ... } finally { Pop-Location }`，避免 POSIX 风格 `(cd frontend && ...)` 在 PowerShell 中永久污染工作目录；跨供应商 Dual-Verdict 依赖本机已鉴权 `agy`、`codex`、`claude` CLI。

### 5.2 可复现性指针（Reproducibility）

- **蜂群配置（Pinned Config）**：`.evolve/runs/20261226-ew-swarm-its-northstar-goal/run-001/work/team/swarm-config.json`
- **最优决策记录（Best Pointer）**：`.evolve/runs/20261226-ew-swarm-its-northstar-goal/run-001/work/team/best.json`
- **最优蚂蚁全量产物（Primary Backbone）**：`.evolve/runs/20261226-ew-swarm-its-northstar-goal/run-001/outputs/ant-5-2.json`（辅以 `outputs/ant-5-3.json`、`outputs/ant-5-4.json`）
- **全量蜂群报告与收敛曲线**：`.evolve/runs/20261226-ew-swarm-its-northstar-goal/run-001/outputs/swarm-report.json`
- **5 轮探索轨迹与盲评分数**：`work/team/trails/1.jsonl`..`5.jsonl` 及 `work/team/scores/iter-1-scores.json`..`iter-5-scores.json`
- **知识沉淀与法证审计台账**：`work/team/wisdom/goal-contract-baseline.md`、`work/team/wisdom/learnings.md`、`work/team/wisdom/issues.md`
- **目标仓库实测基线**：`C:/Users/niko/Desktop/dev/Intelligent-Trading-System` @ `HEAD bf6df47`（8 项用户未提交路径严格零改动）
