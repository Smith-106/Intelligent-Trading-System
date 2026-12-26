# v0.13.2 测试报告

测试日期：2026-12-26  
测试环境：Windows · Python 3.14.11（本地全量） + GitHub Actions Ubuntu Linux · Python 3.11.18（远端 CI/Release 洁净环境）

## 1. 后端单元测试与双 100% 覆盖率门禁

- **命令**：`pytest tests --cov=quantflow --cov-branch --cov-report=term-missing -q`
- **结果**：**3,761 passed, 3 skipped, 1 xpassed**（0 failed）
- **覆盖率**：
  - 语句覆盖（Statements）：**25,597 / 25,597（100.00%，0 miss）**
  - 分支覆盖（Branches）：**7,238 / 7,238（100.00%，0 partial）**
  - `pyproject.toml` 启用 `branch = true` + `fail_under = 100` 双门禁
- **本次审查硬缺陷专项回归覆盖（`tests/unit/test_p1_closure_v0130.py` 17 用例）**：
  - `test_v0132_ledger_rekey_collision_atomic_upsert_and_risk_engine_strategy_abs`（`PendingReservationLedger.upsert`/`rekey` 碰撞保护、`PortfolioManager` 复合策略与非正/NaN 清理、`RiskEngine` ledger-only `strategy_abs` + `sleeve_abs`）
  - `test_v0132_promotion_governance_hmac_and_field_validation`（空白 `hmac_key`、非正/NaN 限额、空字段、`|` 分隔符拦截）
  - `test_v0132_session_clock_drift_half_open_handover_and_rollback_failure`（`BlueGreenHandoverPlan` 实盘前置 fail-closed、`check_clock_drift` 异常类型拒绝、`HALF_OPEN` `fetch_time` 包装器拒绝 `None` 与不可调用探针、回滚失败不消耗 24h 配额）
  - `test_v0132_honest_sre_error_budget_and_shared_drill_receipt`（10 条错误事件下 Station 仍汇报 `NORMAL` / `100.0%` 与 `unmeasured_downtime` 诚实标注、CLI `status` 输出与 `pending_quarterly_drill_receipt`）
- **六层单向架构门禁**：`pytest tests/unit/test_architecture_layers.py -q` **6/6 PASS**
- **Pragma 棘轮门禁**：**27 ≤ 31**（零新增 `# pragma:`）
- **Track A 冻结文档完整性**：5 份 `docs/research/` 冻结文档 SHA-256 全部与 `ADR-0001` 一致

## 2. 静态检查与契约门禁

| 门禁 | 命令 | 结果 |
|------|------|------|
| Ruff Format | `ruff format --check quantflow tests scripts` | PASS（560 files） |
| Ruff Lint | `ruff check quantflow tests scripts` | PASS（0 errors） |
| Mypy（生产包 strict） | `python -m mypy quantflow` | PASS（211 files, 0 errors） |
| Mypy（全仓含测试） | `python -m mypy quantflow tests` | PASS（496 files, 0 errors） |
| OpenAPI / TS 单源契约 | `python scripts/export_station_openapi.py --check` | PASS（73 schemas in sync） |
| WCAG 对比度审计 | `python scripts/wcag_audit.py` | PASS（28/28 pairs，0 豁免） |
| Google ML Test Score 门禁 | `python scripts/ml_test_score_gate.py` | PASS（28 items，4 支柱全 7.0/7.0） |
| 公开 Demo 包校验 | `python scripts/demo_public_pack.py --check` | PASS |
| 依赖漏洞审计 | `.venv\Scripts\pip-audit.exe --requirement requirements-lock.txt --strict --no-deps --disable-pip` | PASS（0 CVEs） |

## 3. 前端验证（QuantFlow Station v0.5.0）

| 门禁 | 命令 | 结果 |
|------|------|------|
| Oxlint | `npm run lint` | PASS（71 files, 101 rules, 0 warnings, 0 errors） |
| Vitest + Testing Library | `npm test` | PASS（7 test files, 27 tests passed） |
| TypeScript & Vite 构建 | `npm run build` | PASS（生成 `quantflow/web/static/dist/index.html`） |

## 4. 打包与洁净 venv Wheel 冒烟

- `python scripts/build_release.py --tag v0.13.2`：校验版本号、7 文件发布文档、前端 dist 打包完整性并产出 `quantflow-0.13.2.tar.gz`、`quantflow-0.13.2-py3-none-any.whl`、`SHA256SUMS.txt`、`release-manifest.json`。
- 洁净临时 venv 安装 `quantflow-0.13.2-py3-none-any.whl` 后验证 `quantflow --help`、`quantflow status` 与包内 `quantflow/web/static/dist/index.html` 均正常通过。
