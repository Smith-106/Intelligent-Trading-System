# v0.13.2 已知问题

| # | 问题 | 影响 | 缓解 / 处置边界 |
|---|------|------|-----------------|
| 1 | CLI（`quantflow run --mode live`）与 Station 默认构造的 `BlueGreenHandoverPlan` 带有 `reconciled_before_cutover=(mode != "live")` | 自 `v0.13.2` 起实盘启动门禁生效，未完成对账切流并显式提供 `reconciled_before_cutover=True` 前将 fail-closed 抛出 `RuntimeError` | 属于预期准机构安全行为；待 P3 实盘前 28 天影子浸泡与 OKX 沙箱联调对账闭环完成后，按规范传入已对账交接计划 |
| 2 | SRE Error Budget 尚无独立实时停机时长采集器 | `StationService` 与 `quantflow status` 诚实按 `downtime_minutes=0.0` 评估并显式标注 `telemetry=unmeasured_downtime`（离散错误事件单独统计） | 避免将日志数误作停机分钟数造成误冻结；待生产 Prometheus 可用性探针接入后再替换实时停机分钟源 |
| 3 | `run-007` 审查低优先级/权衡项延期记录（`SPEC-002` / `SPEC-003` / `SPEC-006` / `STD-010` 局部） | `check_canary_rollback` 外部 provider 仍为可选注入；`TradingSession.__init__` 维持向后兼容默认回滚策略（CLI/Station 使用规范策略）；`gate.py` 非 `DatetimeIndex` 沿用 `annualize_factor` 推导；`history.py` 保留既有锁与链式追加实现 | 均不构成正确性或安全缺陷，留待后续迭代按需重构 |
| 4 | 历史标签 `v0.12.0` 与 `v0.13.0` 无对应 GitHub Release 资产 | 为遵循不强推、不删改已推送历史标签准则而保留原状 | 请使用绿灯正式 Release `v0.13.2`（或 `v0.13.1`） |
| 5 | `Gitleaks full history` 定时任务（非 PR 门禁）与 GitHub Actions Node.js 20 弃用提示 | 不阻塞 `main` CI 与 `Release` 工作流 | `Gitleaks` 历史提交归入 OSS Scheme C 人工裁决前统一处理；Node 24 动作 SHA 在下一轮供应链统一升 pin 时升级 |
| 6 | 实盘前墙钟项与人工运营项尚未满足（P3） | 旧 `T023/T024` 仍为 4/7；未完成 28 天 `STAGE_2_SHADOW` 浸泡、OKX 沙箱实测联调与季度 KillSwitch 演练（`RehearsalDrillReceipt.passed=False` 诚实展示 `PENDING`） | 不可通过纯代码跳过；进入实盘前必须完成真实墙钟浸泡、沙箱联调、演练签收与双人 HMAC 审批 |
| 7 | OSS Scheme C 开源可见性裁决与 KOL/Discord 真实群接入处于人工待决 / DEFER 状态 | 仓库保持既有可见性；KOL/Discord 保持默认关闭 | 等待人工明确授权后再执行可见性变更或外部通道接入 |
| 8 | 本地 Evolve 知识库收尾队列受上游代理 `drought mode`（HTTP 503）影响 | 仅影响本地会话记忆提取后台任务，不影响 QuantFlow 代码与 CI/Release | 待代理配额恢复后执行 `evolve kb harvest pending` 与 `evolve kb hook-jobs retry` 即可无损清空 |
| 9 | `DataConfig.redis_url` 字段作为向后兼容占位保留 | 无运行时 Redis 连接 | 留待后续大版本（v1.0.0）评估移除 |
