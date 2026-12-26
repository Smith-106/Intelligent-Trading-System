# v1.0.0 回滚计划

## 代码与包回滚

1. **Git 回滚**：
   - 使用 `git revert` 撤销 `v1.0.0` 发布提交，或回切至上一绿灯 GitHub Release 标签 `v0.13.2`（`2f2b201`）。
2. **安装包回滚**：
   ```bash
   pip install quantflow==0.13.2
   ```
   或从 GitHub Releases 下载 `quantflow-0.13.2-py3-none-any.whl` 安装。
3. **前端回滚**：
   - 回切至 `v0.13.2`（对应 `quantflow-station` `0.5.0`）后执行 `cd frontend && npm ci && npm run build` 即可重建对应 `quantflow/web/static/dist/`。

## 数据与状态回滚

- **Parquet / DuckDB / WAL / 审计链 / TrialLedger / JSONL**：`v1.0.0` 与 `v0.13.2` 底层存储 Schema 完全一致，回滚无需数据迁移。

## 远端发布紧急撤回（仅在发现严重发布产物瑕疵且经人工授权时执行）

- 严禁强推或改写已发布的 `main` 历史与既有历史标签（`v0.12.0`、`v0.13.0`、`v0.13.1`、`v0.13.2`）。
- 若需撤回 `v1.0.0` GitHub Release（建议优先发布 `v1.0.1` 前向补丁而非删标签）：
  ```bash
  gh release delete v1.0.0 --yes
  git push origin :refs/tags/v1.0.0
  git tag -d v1.0.0
  ```
