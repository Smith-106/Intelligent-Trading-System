# v0.12.0 回滚计划

## 代码回滚

1. **Git 回滚**：
   - 使用 `git revert` 撤销 v0.12.0 相关提交，或回切至上一稳定发布标签 `v0.11.2`（`c5dcf94`）。
2. **安装包回滚**：
   - 使用旧版 wheel / 锁文件重装：
     ```bash
     pip install quantflow==0.11.2
     ```
3. **前端回滚**：
   - 前端 `quantflow-station` 独立版本（`0.5.0` → `0.4.0`），切换至 `v0.11.2` 后执行 `cd frontend && npm ci && npm run build` 即可重建旧版 `quantflow/web/static/dist/`。

## 数据与状态回滚

- **Parquet / DuckDB**：本版无 Hive 分区或行情 schema 破坏性变更，回滚无需数据迁移。
- **新增 WAL / 审计 / 试验账本文件**：`data/oms_wal.sqlite`、`data/audit/decisions.jsonl` 与试验账本 SQLite 文件为只增产物；回滚到 v0.11.2 后旧版本不会读取这些文件，建议备份保留以供事后审计。

## 配置回滚要点

- 若旧版自定义 YAML 在 `ConfigDict(extra="forbid")` 下触发校验错误，优先对照 `quantflow/config/default.yaml` 修正拼写或移除废键，而非回退配置严格度。
- 若使用 Docker Compose 回滚至 v0.11.2，请记得重新在 `.env` 中补回 `QUANTFLOW_REDIS_PASSWORD`。
- 若全端点 Bearer 鉴权误伤本地只读脚本，请为脚本请求头补充 `Authorization: Bearer <QUANTFLOW_STATION_TOKEN>`，或仅在环回本机环境留空 token。

## 发布回滚

若已创建 Git 标签或 GitHub Release：

```bash
gh release delete v0.12.0 --yes
git push origin :refs/tags/v0.12.0
git tag -d v0.12.0
```
