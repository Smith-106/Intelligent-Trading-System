# QuantFlow 发布标准（v0.12.0 适用）

## 版本语义

- 后端 `quantflow` 与前端 `quantflow-station` 各自独立 SemVer 演进（本版：后端 `0.12.0` / 前端 `0.5.0`）。
- 发布提交必须同时保持同步：`pyproject.toml` `version`、`quantflow/__init__.py` `__version__`、`frontend/package.json` + `frontend/package-lock.json` `version`、`frontend/src/lib/generated/station-openapi.json`、`CHANGELOG.md` 定稿段、刷新后的 `requirements-lock.txt` 以及 `docs/release/vX.Y.Z/` 完整 7 文件。

## 发布前置门禁（全部本地实测通过，不可复用旧产物）

1. **前端**：`cd frontend && npm run lint && npm test && npm run build` 全绿，且生成 `quantflow/web/static/dist/index.html`。
2. **后端静态与契约**：
   - `python -m ruff format --check quantflow tests scripts`
   - `python -m ruff check quantflow tests scripts`
   - `python -m mypy quantflow` 与 `python -m mypy quantflow tests` 全零报错
   - `python scripts/wcag_audit.py`
   - `python scripts/export_station_openapi.py --check`
   - `python scripts/ml_test_score_gate.py`
   - `python scripts/demo_public_pack.py --check`
   - Pragma 棘轮门禁：`# pragma:` 总数 `<= 31`
3. **依赖安全审计**：`python -m pip_audit --requirement requirements-lock.txt --strict --no-deps --disable-pip` 零 CVE。
4. **测试与双 100% 覆盖率**：
   - `python -m pytest tests/unit/test_architecture_layers.py -v`
   - `python -m pytest tests --cov=quantflow --cov-branch --cov-report=term-missing -q`（行 + 分支双 100%，0 failed）
5. **构建与洁净 Wheel 冒烟**：
   - `python scripts/build_release.py --tag vX.Y.Z` 通过版本、文档与前端资产校验
   - 洁净 venv 安装 `dist/quantflow-X.Y.Z-py3-none-any.whl` 并验证 `quantflow --help`、`quantflow status` 与包内 `quantflow/web/static/dist/index.html`

## Tag 规范

- 格式 `vX.Y.Z`，使用 **annotated tag**（`git tag -a v0.12.0 -m "发布 QuantFlow v0.12.0 (Station v0.5.0)"`）。
- 仅在用户明确要求时推送远程（先 push `main`，再 push tag 触发 `release.yml`）。

## 发布文档形态

- **目录形态** `docs/release/vX.Y.Z/`（7 文件：`release-notes.md`、`upgrade-guide.md`、`rollback-plan.md`、`known-issues.md`、`test-report.md`、`security-report.md`、`release-standard-quantflow.md`）是 `scripts/build_release.py` 与 `release.yml` 的硬依赖，缺一不可。
