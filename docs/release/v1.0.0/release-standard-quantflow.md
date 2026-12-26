# QuantFlow 发布标准（v1.0.0 适用）

## 版本语义

- 本正式版（GA）将后端 `quantflow` 与前端 `quantflow-station` 同步对齐至 `1.0.0`（后续维护迭代继续遵循 SemVer，兼容窗口内保持非破坏性演进）。
- 发布提交必须保持同步：`pyproject.toml` `version`、`quantflow/__init__.py` `__version__`、`frontend/package.json` + `frontend/package-lock.json` `version`、`frontend/src/lib/generated/station-openapi.json` + `api-types.ts`、`quantflow/web/static/dist/`、`CHANGELOG.md` 定稿段以及 `docs/release/v1.0.0/` 完整 7 文件。

## 发布前置门禁（全部实测通过，不可复用旧产物）

1. **前端**：`cd frontend && npm ci && npm run lint && npm test && npm run build` 全绿，且生成 `quantflow/web/static/dist/index.html`（7 test files, 27 tests passed）。
2. **后端静态与契约**：
   - `ruff format --check quantflow tests scripts`（560 files）
   - `ruff check quantflow tests scripts`（0 errors）
   - `python -m mypy quantflow`（211 files, 0 errors）与 `python -m mypy quantflow tests`（496 files, 0 errors）
   - `python scripts/wcag_audit.py`（28/28）
   - `python scripts/export_station_openapi.py --check`（73 schemas）
   - `python scripts/ml_test_score_gate.py`（4 支柱全 7.0/7.0）
   - `python scripts/demo_public_pack.py --check`
   - Pragma 棘轮门禁：`# pragma:` 总数 `<= 31`（当前 27）
3. **依赖安全审计**：`pip-audit --requirement requirements-lock.txt --strict --no-deps --disable-pip` 与 `--local` 零 CVE。
4. **测试与双 100% 覆盖率**：
   - `pytest tests/unit/test_architecture_layers.py -q`（6/6）
   - `pytest tests --cov=quantflow --cov-branch --cov-report=term-missing -q`（行 100.00% + 分支 100.00%，25,597 stmts / 7,238 branches，3,761 passed, 0 failed）
5. **冻结文档与红线校验**：
   - 5 份 Track A 冻结研究文档 SHA-256 与 `ADR-0001` 一致
   - P3 实盘安全门禁与诚实状态声明完整保留（未伪造 `T023`、28 天浸泡或演练回执）
6. **构建与洁净 Wheel 冒烟**：
   - `python scripts/build_release.py --tag v1.0.0` 通过版本、7 文件文档与前端资产校验
   - 洁净临时 venv 安装 `dist/quantflow-1.0.0-py3-none-any.whl` 并验证 `quantflow --help`、`quantflow status` 与包内 `quantflow/web/static/dist/index.html`

## Tag 与远端发布规范

- 格式 `v1.0.0`，使用 **annotated tag**（`git tag -a v1.0.0 -m "发布 QuantFlow v1.0.0 GA (Station v1.0.0)"`），严禁改写或删除历史标签 `v0.12.0`、`v0.13.0`、`v0.13.1`、`v0.13.2`。
- 先 `git push origin main` 触发 `CI` 工作流，再 `git push origin v1.0.0` 触发 `Release` 工作流，并验证远端 `CI` + `Release` 在 Ubuntu Linux / Python 3.11 下双绿及 GitHub Release `QuantFlow v1.0.0` 全部 6 项资产完整上传。

## 发布文档形态

- 目录 `docs/release/v1.0.0/` 须完整包含 7 个文件：`release-notes.md`、`upgrade-guide.md`、`rollback-plan.md`、`known-issues.md`、`test-report.md`、`security-report.md`、`release-standard-quantflow.md`。
