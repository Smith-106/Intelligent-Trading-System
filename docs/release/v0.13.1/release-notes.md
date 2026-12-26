# QuantFlow v0.13.1

发布日期：2026-12-26  
前端版本：QuantFlow Station `v0.5.0`（独立 SemVer）

## 亮点

**Linux / Python 3.11 洁净环境 CI/Release 绿灯补丁版本**——在不改写或删除历史标签 `v0.12.0` / `v0.13.0` 的前提下，完整包含 `v0.13.0` 全部准机构北极星（QI-W0..QI-W3）生产接线与 6 组 P1 审计收口，并彻底清偿 `v0.13.0` 解除 Mypy 阻塞后首次在 Ubuntu Linux / Python 3.11 洁净 CI（无 Pillow、无本地 `data/`）暴露的跨平台测试与覆盖率问题：

1. **修复 `StationHistoryStore._read_tail_lines` 多块回读拼接缺陷**：修正 `quantflow/web/history.py` 跨 64 KB 分块边界时行拼接顺序（`parts[-1] + lines[0]`），修复此前多块尾部读取丢失首行及跨块断行错位问题，并移除冗余 `if pos == 0: break`。
2. **修复 3 处 Linux / Python 3.11 跨平台测试失败**：
   - `test_config_path_safe_rejects_absolute_and_parent_paths` 改用 OS 无关的 `(tmp_path / ...).resolve()` 绝对路径。
   - `test_tesseract_success_mocked` 改为在 `sys.modules` 中同时 mock `pytesseract` 与 `PIL`/`PIL.Image`，消除对可选依赖 Pillow 的硬依赖。
   - `test_append_rotate_oserror` 将 `Path.stat` 补丁作用域限定在 `monkeypatch.context()` 内，避免 Python 3.11 `Path.is_file()` 触发未撤销补丁。
3. **跨平台 100.00% 分支覆盖自包含化**：
   - `quantflow/web/session_manager.py` 的 `events()` / `session_history()` 改用条件表达式消除 Python 3.11 `async with` 尾随 `if` 分支弧差异（零新增 `# pragma:`）。
   - 补齐 `DataStore.resolve_symbol` 共存分区、`DataStore.symbol_summary` 旧分区非零回退、`multi_tf` `include_candles=False`、`resolve_config_path` 缺失相对路径及 `_read_tail_lines` 空文件与跨 64 KB 分块读取的 `tmp_path` 自包含单元测试。

## 验证摘要

- 全仓 `pytest`：**3,757 passed, 3 skipped, 1 xpassed**（0 failed）
- 行+分支双 100% 覆盖率：**25,558 / 25,558 stmts（100.00%）· 7,214 / 7,214 branches（100.00%）**
- 静态与契约门禁：Ruff（560 files）、Mypy（496 files）、前端 Station（Oxlint 71 files · Vitest 27/27 · Vite build）、WCAG（28/28）、OpenAPI/TS（73 schemas）、ML Test Score（7.0/7.0）、Pragma（27 ≤ 31）、AST 架构层门禁（6/6）、`pip-audit`（0 CVEs）全绿。

完整变更列表见 [CHANGELOG.md](../../../CHANGELOG.md)，详细测试与安全证据见 [test-report.md](test-report.md) 与 [security-report.md](security-report.md)。
