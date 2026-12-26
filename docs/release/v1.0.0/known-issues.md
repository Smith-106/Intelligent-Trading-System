# v1.0.0 已知问题与运营边界

| # | 问题 / 边界 | 影响 | 缓解 / 处置边界 |
|---|-------------|------|-----------------|
| 1 | 实盘前墙钟项与人工运营项尚未满足（P3 红线） | 旧 `T023/T024` 维持 `4/7`；尚未完成 28 天 `STAGE_2_SHADOW` 模拟浸泡、OKX 沙箱实测联调与季度 KillSwitch 演练（`RehearsalDrillReceipt.passed=False` 诚实展示 `PENDING`） | `v1.0.0` 为软件工程 GA，不通过代码绕过任何安全门禁；实盘上线前须完成真实墙钟浸泡、沙箱联调、演练签收与双人 HMAC 审批 |
| 2 | CLI（`quantflow run --mode live`）与 Station 默认构造的 `BlueGreenHandoverPlan` 带有 `reconciled_before_cutover=(mode != "live")` | 未完成实盘切流前对账并显式提供 `reconciled_before_cutover=True` 前，实盘启动将 fail-closed 抛出 `RuntimeError` | 属于预期准机构安全保护；待沙箱联调与对账切流完成后按规范传入已对账交接计划 |
| 3 | SRE Error Budget 尚无独立实时停机时长采集器 | `StationService` 与 `quantflow status` 诚实按 `downtime_minutes=0.0` 评估并显式标注 `telemetry=unmeasured_downtime`（离散错误事件单独统计） | 避免将日志数误作停机分钟数造成误冻结；待生产 Prometheus 可用性探针接入后再替换实时停机分钟源 |
| 4 | `DataConfig.redis_url` 字段作为向后兼容占位继续保留 | 无运行时 Redis 连接，仅用于兼容既有 YAML 配置 | `v1.0.0` 按用户决策保持非破坏性兼容，留待后续主版本（`v2.0.0`）评估移除 |
| 5 | 独立调用 `PortfolioManager.rekey_pending()` 且未挂载 `reservation_ledger` 时无目标键碰撞检查（`RE-STD-001`） | 仅影响手工实例化 `PortfolioManager(reservation_ledger=None)` 的独立脚本；`TradingSession` 生产路径始终挂载 `PendingReservationLedger`（受碰撞检查保护）不受影响 | 留待 `v1.0.x` 小版本按需统一独立模式碰撞行为 |
| 6 | 历史审查低优先级/权衡项延期记录（`SPEC-002` / `SPEC-003` / `SPEC-006` / `STD-010` 局部） | `check_canary_rollback` 外部 provider 仍为可选注入；`TradingSession.__init__` 维持向后兼容默认回滚策略（CLI/Station 使用规范策略）；`gate.py` 非 `DatetimeIndex` 沿用 `annualize_factor` 推导；`history.py` 保留既有锁与链式追加实现 | 均不构成正确性或安全缺陷，留待后续迭代按需重构 |
| 7 | 历史标签 `v0.12.0` 与 `v0.13.0` 无对应 GitHub Release 资产 | 为遵循不强推、不删改已推送历史标签准则而保留原状 | 请使用绿灯正式 Release `v1.0.0`（或历史绿灯 `v0.13.2` / `v0.13.1`） |
| 8 | `Gitleaks full history` 定时任务（非 PR 门禁）与 GitHub Actions Node.js 20 弃用提示 | 不阻塞 `main` CI 与 `Release` 工作流 | `Gitleaks` 历史提交归入 OSS Scheme C 人工裁决前统一处理；Node 24 动作 SHA 在下一轮供应链统一升 pin 时升级 |
| 9 | OSS Scheme C 开源可见性裁决与 KOL/Discord 真实群接入处于人工待决 / DEFER 状态 | 仓库保持既有配置；KOL/Discord 保持默认关闭 | 等待人工明确授权后再执行相关外部接入或历史治理变更 |
