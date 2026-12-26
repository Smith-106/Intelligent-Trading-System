# ADR-0001: Quasi-Institutional / Small-Quant-Team North-Star Architecture

- **Status**: Accepted
- **Date**: 2026-12-26
- **Scope**: QuantFlow (`Intelligent-Trading-System`) — Quasi-Institutional Upgrade (`QI-W0` -> `QI-W1 || QI-W2` -> `QI-W3`)

---

## 1. Context & Dual-Track Strategy

QuantFlow transitions from an individual research-and-paper trading codebase into a quasi-institutional / small-quant-team trading platform without breaking historical research reproducibility or inflating scope into unnecessary enterprise bureaucracy.

To eliminate narrative and governance conflicts, this ADR formally establishes a **Dual-Track Governance Model**:

### Track A — Frozen Paper-First Research Baselines (Immutable Historical Archive)

The 5 historical research baseline documents remain **permanently frozen and bit-exact** (verified continuously via SHA-256 locks):

| File | Frozen SHA-256 Digest |
| :--- | :--- |
| `docs/research/README.md` | `82674af0c027b74b805ff563ff2c84267f0ee52399cb221183fb3eb41fe5a92e` |
| `docs/research/Candidate-Baseline-0.md` | `f61b6aacea4eff2c3a3c89ca34ab3ebd6edde5140d823cf8dff80dc73da27c7f` |
| `docs/research/Candidate-Baseline-3.md` | `c0321e6df0ca5c97e2b9d0fd29ef7ec5ff219ec46cd490338f1e7fa67d24db2f` |
| `docs/research/Candidate-Baseline-4.md` | `89eb029e20ade478b14d697235764fb794b31b75bc8fa7885a46c0c027a81e8b` |
| `docs/research/Candidate-Baseline-5.md` | `bb9168b207c73ba2376df83334388b5ee326481a8b348d494266d1443ea7c265` |

### Track B — Quasi-Institutional Capital Products (BTC-HODL-Benchmarked)

All new live-bound capital products operate under versioned Track B contracts with strict empirical honesty:

- **Primary Benchmark**: Honest comparison against **BTC HODL** (net excess return, risk-adjusted Sharpe, max drawdown, and funding-inclusive TCA / Implementation Shortfall).
- **Anti-Overfitting & Causal Integrity**: Non-Gaussian Lo DSR (`>= 0.95` inclusive boundary), CSCV-PBO (`<= 0.25`), `require_min_trl=True`, zero-sample IS fail-closed (`INSUFFICIENT_SAMPLE`), unit-pure OI features, purged time-series splits (`purge_bars > 0`), and rejection of non-causal `interpolate` filling.
- **Promotion & ML Governance**: Mandatory `STAGE_1_CONFORMANCE -> STAGE_2_SHADOW -> STAGE_3_LIVE` lifecycle, 28-day shadow soak (`min_paper_days=28.0`), cryptographic dual-human approval (`HumanLiveApproval` / `DualHumanApproval`), `ML Test Score >= 3.5/7.0`, signed HMAC model artifact manifests, and ESMA recalibration budget guard (`EsmaRecalibrationGuard`).

---

## 2. Explicit Non-Goals (9 Hard Boundaries)

1. **No HFT / Co-location / FPGA / Sub-Millisecond Execution**: Target cadence remains crypto hourly/intraday systematic trading on OKX.
2. **No Multi-Tenant Custody or Third-Party AUM Accounting**: System serves proprietary personal / small-quant-team capital only.
3. **No Kubernetes / Microservice Sprawl**: Single-host Docker Compose + single-process `TradingSession` / `Station` remains the canonical topology.
4. **No Rewrite of the BacktestEngine / TradingSession Split**: Parity scope remains strictly `paper <-> live`; vectorized `BacktestEngine` remains independent.
5. **No Unverified Frontend Stack Rewrite**: Real Station stack (`recharts`, `lightweight-charts`, `@radix-ui/react-dialog`, generated OpenAPI TS types) is preserved; `echarts` is prohibited.
6. **No Weakening of Quality or Security Ratchets**: 100% line & branch coverage, `mypy --strict`, `ruff`, `# pragma` / `# type: ignore` / `# noqa` ceilings, and AST dynamic-import lock (`jsonable.py:85` sole allowlist) are non-negotiable.
7. **No Mutation of Frozen Track A Research Docs**: All 5 research baseline files remain immutable.
8. **No Non-Causal Backtest Inflation**: Backfill/interpolation lookahead and cost-free / funding-free promotion claims are permanently banned.
9. **No Individual Developer Surveillance**: Engineering metrics are strictly team-aggregate and anonymous (see Section 5).

---

## 3. Canonical L0 Contract Seams & Execution Architecture

| Seam | Module | Responsibility |
| :--- | :--- | :--- |
| `SEAM-QI-01` | `quantflow/common/portfolio_governance.py` | Typed `SleeveRegistry`, `PendingReservationLedger`, `CVaRConstraintRepairer` |
| `SEAM-QI-02` | `quantflow/common/promotion_governance.py` | `DualHumanApproval`, `BlueGreenHandoverPlan`, `HysteresisRollbackPolicy`, `AlgorithmInventoryRecord` |
| `SEAM-QI-03` | `quantflow/common/tca_models.py` | `ISDiagnosticBand.INSUFFICIENT_SAMPLE`, funding-inclusive TCA contract |
| `SEAM-QI-04` | `quantflow/common/ml_governance.py` | `EsmaRecalibrationGuard`, recalibration drift budget |
| `SEAM-QI-05` | `quantflow/common/sre_governance.py` | 24x7 99.99% `ErrorBudgetPolicy` (3-tier release freeze) & `RehearsalDrillReceipt` |
| `SEAM-QI-06` | `quantflow/common/signal_trust_bridge.py` | Station signal-trust payload bridge (`confidence_lower`/`upper`, `factor_attributions`) & 30d override window policy |

---

## 4. 24x7 SRE Error Budget & DORA / RTS 6 Operational Resilience Calendar

- **Availability SLO**: `99.99%` over rolling 30-day window (`4.32 minutes` total error budget).
- **Multi-Window Burn Alerts** (`docker/alert_rules.yml`): `14.4x` fast burn (`5m`/`1h`) and `6x` slow burn (`30m`/`6h`) for both Gateway and `TradingSession` (`GatewayAvailability*`, `SessionAvailability*`).
- **3-Tier Release Governance (`ErrorBudgetPolicy`)**:
  - `> 50%` remaining -> `NORMAL` (standard release velocity)
  - `25% - 50%` remaining -> `DUAL_REVIEW` (dual sign-off required)
  - `< 25%` remaining -> `FREEZE` (feature releases frozen; reliability/safety fixes or signed exception only)
  - Single incident burning `>= 20%` error budget -> mandatory blameless postmortem within 48 hours.
- **RTS 6 Machine-Readable Algorithm Inventory**: Maintained in `quantflow/config/algo_inventory.yaml` with `owner`, `operator`, `venue`, `strategy_version`, `risk_limits`, `status`, and `last_conformance_utc`.
- **Mandatory Drill & Resilience Calendar** (evidenced via `RehearsalDrillReceipt`):
  - **Quarterly**: KillSwitch end-to-end activation, order-cancel, and WAL recovery drill (`kill_switch_quarterly`).
  - **Annual (DORA ICT Operational Resilience)**: Full disaster-recovery, secret rotation (`QUANTFLOW_AUDIT_HMAC_KEY`, `QUANTFLOW_ARTIFACT_HMAC_KEY`), and replay reconciliation drill (`dora_dr_annual`).
  - **Event-Driven**: Post-major-change conformance retest (`post_major_change_retest`) before resuming live exposure.

---

## 5. Engineering Effectiveness Redline (DORA / DevEx / SPACE)

Team delivery health may be evaluated using **DORA** (Deployment Frequency, Lead Time for Changes, Change Failure Rate, Failed Deployment Recovery Time), **DevEx**, and **SPACE** dimensions under one absolute governance redline:

- **Anonymous Team-Level Aggregation Only**: Metrics are collected and reviewed strictly at the repository / team-system aggregate level to remove workflow friction, flaky tests, and operational toil.
- **Zero Individual Surveillance or Ranking**: DORA, DevEx, SPACE, commit counts, override counts, or review latencies **MUST NEVER** be attributed to, ranked by, or used to evaluate individual engineers or operators.
