# v0.12.0 已知问题

| # | 问题 | 影响 | 缓解 |
|---|------|------|------|
| 1 | `requirements-lock.txt` 基于 Windows / Python 3.14.11 生成 | 包含 `winloop` 且 `numpy`/`scipy`/`scikit-learn` 为 Python 3.12+ 发行版 | CI 审计使用 `pip-audit --requirement requirements-lock.txt --strict --no-deps --disable-pip` 直接审计锁定表面；在 Python 3.11 / Linux 上安装请优先 `pip install -e .` 或 `pip install quantflow-0.12.0-py3-none-any.whl` |
| 2 | `mypy` 在 `tests.*` 范围保留必要测试桩放行 | `quantflow/` 维持 100% `strict = true` 无放宽；`tests.*` 允许测试桩 `SimpleNamespace`/`FakeStore` 及跨 mypy 版本（2.1.0 / 2.4.0）兼容 | 生产包 `quantflow/` 始终零豁免；CI 与本地均执行 `mypy quantflow tests` 零报错门禁 |
| 3 | 本地实盘 / OKX 沙箱未在本机离线环境执行端到端联调 | 仅通过离线单测、混沌单测与模拟盘回放验证 | 进入实盘前须按 `PromotionGateFSM` 在 OKX 沙箱与 `STAGE_2_SHADOW` 完成 4–8 周浸泡验证 |
| 4 | `multi_tf` 本地缺 5m 基础网格时返回 `insufficient_data` | 部分派生周期图表不可用 | 先执行 `quantflow download --timeframe 5m` 补齐基础网格 |
| 5 | `DataConfig.redis_url` 字段仍作为向后兼容占位保留 | 仅避免旧用户 YAML 在 `extra="forbid"` 下报错，无运行时 Redis 连接 | 后续大版本（v1.0.0）视兼容窗口决定是否彻底移除 |
| 6 | OKX 公共域名在部分网络环境受限 | 实盘/下载可能需配置代理 | Binance 公共归档（`download-binance`）与 Bybit V5（`download-bybit`）可作为研究回补备选数据源 |
