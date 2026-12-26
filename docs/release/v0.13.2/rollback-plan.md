# v0.13.2 回滚计划

## 代码与包回滚

1. **Git 回滚**：
   - 使用 `git revert` 撤销 `v0.13.2` 相关提交，或回切至上一绿灯 GitHub Release 标签 `v0.13.1`（`8e4739a`）。
2. **安装包回滚**：
   ```bash
   pip install quantflow==0.13.1
   ```
3. **前端回滚**：
   - 前端 `quantflow-station` 维持 `0.5.0`；回退代码后执行 `cd frontend && npm ci && npm run build` 即可重建对应 `quantflow/web/static/dist/`。

## 数据与状态回滚

- **Parquet / DuckDB / WAL / 审计链 / JSONL**：本版本无底层存储 schema 破坏性变更，回滚无需数据迁移。

## 安全与治理注意事项

- 若外部脚本依赖历史 `v0.13.1` 未拦截 `BlueGreenHandoverPlan.reconciled_before_cutover=False` 或容忍空白 `hmac_key` 的宽松行为，请升级调用方完成对账与有效密钥配置，**不得**通过回退弱化安全门禁。
- 若需紧急撤回本版本 GitHub Release：
  ```bash
  gh release delete v0.13.2 --yes
  git push origin :refs/tags/v0.13.2
  git tag -d v0.13.2
  ```
