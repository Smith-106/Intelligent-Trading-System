# v0.13.0 回滚计划

## 代码与包回滚

1. **Git 回滚**：
   - 使用 `git revert` 撤销 v0.13.0 相关提交，或回切至上一已发布 GitHub Release 标签 `v0.11.2`（`c5dcf94`）或提交 `v0.12.0`（注：`v0.12.0` 未发布 GitHub Release 资产，建议以 `v0.11.2` 或 `git revert` 为回退锚点）。
2. **安装包回滚**：
   ```bash
   pip install quantflow==0.11.2
   ```
3. **前端回滚**：
   - 前端 `quantflow-station` 维持 `0.5.0`；回退代码后执行 `cd frontend && npm ci && npm run build` 即可重建对应 `quantflow/web/static/dist/`。

## 数据与状态回滚

- **Parquet / DuckDB / WAL / 审计链**：本版本无底层存储 schema 破坏性变更，回滚无需迁移。
- **人机覆盖日志 `human_overrides.jsonl`**：仅增强读取过滤与写入原子校验，日志格式向后兼容。

## 治理与安全回滚注意事项

- 若既有脚本仍调用旧单人 `HumanLiveApproval` 晋升路径，请迁移至 `sign_human_approval()` + `DualHumanApproval` 与 `QUANTFLOW_APPROVAL_HMAC_KEY`，**不得**通过降低晋升门安全强度规避。
- 若已创建标签或 GitHub Release 且需紧急撤回：
  ```bash
  gh release delete v0.13.0 --yes
  git push origin :refs/tags/v0.13.0
  git tag -d v0.13.0
  ```
