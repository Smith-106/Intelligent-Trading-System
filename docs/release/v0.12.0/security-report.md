# v0.12.0 安全报告

审计日期：2026-12-26

## 1. 安全架构与高危修复清单

| 类别 | 修复与加固内容 | 对应波次 |
|------|----------------|----------|
| **CWE-532 全链路凭证脱敏** | `SECRET_ENV_NAMES` 补齐 `QUANTFLOW_REDIS_PASSWORD`/`QUANTFLOW_AUDIT_HMAC_KEY`/`LINE_NOTIFY_TOKEN`/`OPENAI_API_KEY`/`LITELLM_API_KEY`；修 `rediss?://` 正则；`logger.py` 调整 `format_exc_info` 顺序并递归脱敏嵌套载荷 | W0-PR1 |
| **输入防御与 KOL SSRF/OOM 封堵** | `validators.py` 新增有限数/价格校验并拒绝 `bool`；`kol_signals/chart_ocr.py` 强制 `https` + Discord CDN 白名单 + 10MB 体积上限；`alerts.py` 补全 Telegram HTML 转义 | W0-PR1 |
| **不可绕过网关硬风控与 Kill Switch** | L5 新增独立 `PreTradeHardGuard`（价格笼子/单笔与总名义/日损/回撤/频率）；Kill Switch 升级为可重试状态机并解除限流阻塞；修复 OKX 空头平仓方向与撤单 fail-closed | W0-PR2 / W1-PR3 / W3-PR4 |
| **9 字段哈希链审计与 WAL 完整性** | 落地 `SqliteOrderWal`（下单前落盘意图 + `(venue, exec_id)` 去重）与 9 字段 SHA-256 哈希链 `DecisionAuditSink`，以及 SQLite WAL 哈希链 `TrialLedger` 防篡改校验 | W1-PR3 / W2-PR2 |
| **签名模型包防投毒** | 淘汰裸 `joblib.load`，改为 `ModelArtifactManifest` + `ModelArtifactLoader` 强校验 SHA-256、特征管道 `pipeline_dag_hash` 与 TTL，篡改权重直接拒载 | W3-PR1 |
| **零 `unsafe-inline` 严格 CSP 与全端点鉴权** | 外置 `theme-init.js`、服务端每请求随机 nonce、关闭 `lightweight-charts` 内联 logo；配置 `QUANTFLOW_STATION_TOKEN` 后所有 GET/POST/SSE 端点强制 Bearer 鉴权 | W3-PR3 / W3-PR4 |
| **容器最小权限与减面** | 退役未使用的 Redis 容器；锁定 `Dockerfile` 基础镜像 SHA-256 digest；`quantflow` 保持非 root + `read_only` + `no-new-privileges`；Alertmanager 仅绑定 `127.0.0.1:9093`；GitHub Actions 全部 SHA-pinned | W1-PR5 / W2-PR4 |

## 2. 依赖漏洞审计（`pip-audit`）

- 刷新 `requirements-lock.txt` 至 v0.12.0 精确 59 项运行依赖闭包（移除退役的 `redis`，纳入 `filelock==4.7.0`、`aiohttp==3.14.5`、`cryptography==51.0.1`、`duckdb==2.0.1`、`pandas==3.1.2` 等）。
- 执行 `python -m pip_audit --requirement requirements-lock.txt --strict --no-deps --disable-pip`：**No known vulnerabilities found（0 CVEs）**。
- 执行 `python -m pip_audit --local --skip-editable`：**No known vulnerabilities found（0 CVEs）**。

## 3. 残余风险与运营要求

- 实盘上线前务必在 `.env` 中配置 `QUANTFLOW_AUDIT_HMAC_KEY` 与 `QUANTFLOW_STATION_TOKEN`（对外暴露时），严禁将真实 API Key 或 Token 写入仓库 YAML 文件。
- 所有 AI/ML 策略严格受限于结构化 `Signal` 输出，必须经过 L4 `RiskEngine` 与 L5 `PreTradeHardGuard` 确定性门禁，不允许直接调用交易所网关。
