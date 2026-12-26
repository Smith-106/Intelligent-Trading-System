# v0.13.1 已知问题

| # | 问题 | 影响 | 缓解 / 处置边界 |
|---|------|------|-----------------|
| 1 | 历史标签 `v0.12.0` 与 `v0.13.0` 无对应 GitHub Release 资产 | 两者因 Linux/Py3.11 CI 环境差异在发布工作流阶段中止，为遵循不强推、不删改已推送历史标签准则而保留原状 | 请使用本绿灯补丁版本 `v0.13.1` 作为最新正式 GitHub Release（含完整 6 项发布资产） |
| 2 | `Gitleaks full history` 定时任务（非 PR 门禁）存在 1 条历史提交告警 | 仅影响每周定时扫描任务，不阻塞 `main` CI 与 `Release` 工作流 | 历史改写属于高危操作，归入 P3 OSS Scheme C 开源可见性人工裁决前统一处理，严禁未经批准强推重写历史 |
| 3 | GitHub Actions 存在 Node.js 20 弃用提示 | 仅输出运行期提醒，不影响构建与发布 | 工作流全部采用安全 SHA-pinned 动作，将在下一轮供应链统一升 pin 时同步切换至 Node 24 动作 SHA |
| 4 | `requirements-lock.txt` 基于 Windows / Python 3.14.11 生成 | 含平台特定锁项 | CI 使用 `pip-audit --requirement requirements-lock.txt --strict --no-deps --disable-pip` 直接审计锁定闭包；Linux / Python 3.11 环境通过 `pip install -e .` 或 `quantflow-0.13.1-py3-none-any.whl` 安装 |
| 5 | 实盘前墙钟项与人工运营项尚未满足（P3） | 旧 `T023/T024` 仍为 4/7；未完成 28 天 `STAGE_2_SHADOW` 浸泡、OKX 沙箱实测联调与季度 KillSwitch 演练（`RehearsalDrillReceipt.passed=False` 诚实展示 `PENDING`） | 不可通过纯代码跳过；进入实盘前必须完成真实墙钟浸泡、沙箱联调、演练签收与双人 HMAC 审批 |
| 6 | OSS Scheme C 开源可见性裁决与 KOL/Discord 真实群接入处于人工待决 / DEFER 状态 | 仓库保持既有可见性；KOL/Discord 保持默认关闭 | 等待人工明确授权后再执行可见性变更或外部通道接入 |
| 7 | 本地 Evolve 知识库收尾队列受上游代理 `drought mode`（HTTP 503）影响 | 仅影响本地会话记忆提取后台任务，不影响 QuantFlow 代码与 CI/Release | 待代理配额恢复后执行 `evolve kb harvest pending` 与 `evolve kb hook-jobs retry` 即可无损清空 |
| 8 | `DataConfig.redis_url` 字段作为向后兼容占位保留 | 无运行时 Redis 连接 | 留待后续大版本（v1.0.0）评估移除 |
