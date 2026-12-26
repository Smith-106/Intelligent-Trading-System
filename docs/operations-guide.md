# QuantFlow 运营完整性模块 — 用户指南与运维手册

## 概述

本文档覆盖 QuantFlow v0.3 新增的运营完整性基础设施，包括：
- 线程安全订单管理 (G1)
- 对账引擎 (G2)
- 分布式追踪 (G3)
- 数据质量监控 (G4)
- 增强告警分类 (G5)

---

## 1. 线程安全订单管理 (G1)

### 1.1 功能说明

OrderManager 现在使用 `threading.RLock` 保护所有状态变更操作，防止多策略线程并发访问时的竞态条件。

### 1.2 使用方式

**无需修改现有代码** — 所有现有 API 保持完全兼容。线程安全是透明添加的。

新增 API:
```python
# 原子取消订单（线程安全）
success, reason = order_manager.cancel_order(order_id)
if not success:
    logger.warning("Cancel failed: %s", reason)
```

### 1.3 配置

无需额外配置。RLock 在 OrderManager 初始化时自动创建。

### 1.4 运维注意事项

- **性能影响**: <1ms 每次操作（经压力测试验证）
- **死锁预防**: 使用 RLock（可重入锁），同一线程可多次获取
- **异常安全**: 上下文管理器保证锁在异常时释放

---

## 2. 对账引擎 (G2)

### 2.1 功能说明

ReconciliationEngine 实现了 ISS-20260720-004 要求的对账基础设施：
- 后台对账循环（默认每 5 分钟）
- L4 组合 vs 交易所持仓快照比较
- 孤儿订单检测（通过 `query_open_orders()` API）
- 漂移检测（可配置阈值，默认 1%）
- HMAC 签名审计日志

### 2.2 启用方式

在 `quantflow/config/default.yaml` 中添加:
```yaml
reconciliation:
  enabled: true
  interval_minutes: 5
  drift_threshold_bps: 100  # 1% = 100 basis points
  order_staleness_seconds: 300  # 5 minutes
  audit_secret_key: "${QUANTFLOW_AUDIT_HMAC_KEY}"
  audit_log_dir: "logs/audit"
```

### 2.3 使用方式

```python
from quantflow.reconciliation import ReconciliationEngine, AuditLogger

# 初始化
audit = AuditLogger(
    secret_key=os.environ["QUANTFLOW_AUDIT_HMAC_KEY"],
    log_dir="logs/audit",
)
engine = ReconciliationEngine(
    portfolio_manager=portfolio,
    gateway=okx_gateway,
    audit_logger=audit,
    drift_threshold_bps=100,
)

# 一次性对账
report = await engine.run_daily_reconciliation()
print(report.summary())

# 启动后台循环
await engine.start_background_loop(interval_minutes=5)

# 停止后台循环
await engine.stop_background_loop()
```

### 2.4 运维手册

#### 日常检查
1. 查看审计日志: `logs/audit/audit-YYYY-MM-DD.jsonl`
2. 检查对账报告中的 `has_critical_issues` 字段
3. 监控 Prometheus 指标 `reconciliation_drift_bps`

#### 告警响应
- **CRITICAL (severity > 0.8)**: 立即检查持仓差异，可能需要暂停交易
- **WARNING (severity 0.5-0.8)**: 调查原因，可能是网络延迟导致
- **INFO (severity < 0.5)**: 记录并观察趋势

#### 故障排除
| 症状 | 可能原因 | 解决方案 |
|------|---------|---------|
| 对账循环未启动 | `enabled: false` 或配置缺失 | 检查 default.yaml |
| GatewayError 频繁 | 网络不稳定或 API 限流 | 检查连接状态，增加重试间隔 |
| 审计日志写入失败 | 磁盘空间不足或权限问题 | 检查 log_dir 权限和空间 |
| 漂移误报 | 阈值设置过低 | 调整 drift_threshold_bps |

#### 环境变量
| 变量 | 说明 | 默认值 |
|------|------|--------|
| `QUANTFLOW_AUDIT_HMAC_KEY` | HMAC 签名密钥 | 无（必须设置） |

---

## 3. 分布式追踪 (G3)

### 3.1 功能说明

提供关联 ID 传播和 OpenTelemetry 集成：
- ContextVar 基础的关联 ID 自动传播
- `@traced` 装饰器用于异步函数追踪
- Structlog 处理器注入 correlation_id/trace_id/span_id
- 可选 OpenTelemetry 集成（Jaeger/Grafana Tempo）

### 3.2 启用方式

```yaml
tracing:
  enabled: true
  service_name: "quantflow"
  otel_enabled: false  # 设为 true 启用 OpenTelemetry
  otel_jaeger_host: "localhost"
  otel_jaeger_port: 6831
```

### 3.3 使用方式

```python
from quantflow.common.tracing import traced, get_correlation_id, TracingContext

# 装饰器方式（推荐）
@traced("order.submission")
async def submit_order(order: Order):
    logger.info("Submitting", extra={"correlation_id": get_correlation_id()})
    ...

# 上下文管理器方式（批量操作）
async with TracingContext("batch_reconciliation") as ctx:
    await reconcile_positions()
    await reconcile_orders()
    # 所有操作共享同一 correlation_id
```

### 3.4 运维手册

#### 日志查询
所有日志现在包含 `correlation_id` 字段，可用于跨模块追踪：
```bash
# 查询特定请求的完整链路
grep "correlation_id.*abc123" logs/quantflow.log
```

#### OpenTelemetry 部署（可选）
```yaml
# docker-compose.yaml 添加
services:
  jaeger:
    image: jaegertracing/all-in-one:latest
    ports:
      - "16686:16686"  # UI
      - "6831:6831/udp"  # Agent
```

---

## 4. 数据质量监控 (G4)

### 4.1 功能说明

实时验证市场数据质量，防止陈旧/异常数据影响交易决策：
- 新鲜度检查（60 秒过期阈值）
- 价格连续性验证（5% 波动阈值）
- 成交量异常检测（10 倍均值阈值）
- 复合质量评分（0-1 标度）
- Prometheus 指标导出

### 4.2 启用方式

```yaml
dq_monitor:
  enabled: true
  max_staleness_seconds: 60
  price_spike_threshold: 0.05  # 5%
  volume_multiplier: 10.0
  min_quality_score: 0.7  # 70%
```

### 4.3 使用方式

```python
from quantflow.data.dq_monitor import DataQualityMonitor

monitor = DataQualityMonitor()

async def on_bar(bar):
    result = await monitor.validate_bar(bar)
    if result.valid:
        await event_bus.publish(EventType.BAR, bar)
    else:
        logger.warning(
            "Bar rejected: %s (score=%.2f)",
            result.violations,
            result.score.overall_score
        )
```

### 4.4 运维手册

#### Prometheus 指标
| 指标名 | 类型 | 说明 |
|--------|------|------|
| `dq_monitor_violations_total` | Counter | 违规计数（按类型和交易对） |
| `dq_data_staleness_seconds` | Gauge | 数据过期秒数 |
| `dq_quality_score` | Histogram | 质量分数分布 |

#### 告警规则
```yaml
# prometheus/alert_rules.yml
groups:
  - name: data_quality
    rules:
      - alert: DataStaleness
        expr: quantflow_dq_data_staleness_seconds > 60
        for: 2m
        labels:
          severity: warning
        annotations:
          summary: "Data feed stale for {{ $labels.symbol }}"
      
      - alert: DataQualityLow
        expr: quantflow_dq_quality_score < 0.5
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "Data quality below threshold for {{ $labels.symbol }}"
```

---

## 5. 增强告警分类 (G5)

### 5.1 功能说明

扩展告警分类体系，支持智能路由：
- 15 个告警类别（AlertCategory）
- 4 个优先级（AlertPriority: P0-P3）
- 为后续路由矩阵和去重器奠定基础

### 5.2 告警类别

| 类别 | 说明 | 典型优先级 |
|------|------|-----------|
| `EXECUTION_FAILURE` | 订单执行失败 | P0 |
| `RECONCILIATION_DRIFT` | 对账漂移检测 | P0 |
| `ORPHAN_ORDER` | 孤儿订单检测 | P1 |
| `RISK_THRESHOLD` | 风控阈值触发 | P1 |
| `DATA_STALENESS` | 数据过期 | P2 |
| `SYSTEM_HEALTH` | 系统健康检查 | P3 |

### 5.3 使用方式

```python
from quantflow.monitoring.alerts import AlertManager, AlertLevel, AlertCategory, AlertPriority

# 现有 API 保持不变
await alert_manager.send("Position drift detected", level=AlertLevel.CRITICAL)

# 新增分类（用于后续路由）
category = AlertCategory.RECONCILIATION_DRIFT
priority = AlertPriority.P0_EMERGENCY
```

---

## 6. 部署检查清单

### 前置条件
- [ ] Python 3.11+ 已安装
- [ ] 环境变量 `QUANTFLOW_AUDIT_HMAC_KEY` 已设置
- [ ] `pip install -e ".[dev]"` 已执行

### 配置验证
- [ ] `default.yaml` 中 reconciliation/tracing/dq_monitor 配置正确
- [ ] 所有新功能默认 `enabled: false`（逐步启用）
- [ ] Prometheus scrape 配置包含新指标端口

### 功能验证
- [ ] `pytest tests/unit/test_order_manager_thread_safety.py -v` → 5 passed
- [ ] `python -c "from quantflow.reconciliation import ReconciliationEngine"` → OK
- [ ] `python -c "from quantflow.common.tracing import traced"` → OK
- [ ] `python -c "from quantflow.data.dq_monitor import DataQualityMonitor"` → OK

### 生产启用顺序
1. **Week 1**: 启用 G1 (线程安全) — 零配置，自动生效
2. **Week 2**: 启用 G3 (追踪) — 设置 `tracing.enabled: true`
3. **Week 3**: 启用 G4 (DQ Monitor) — 纯进程内校验（不依赖外部 Redis）
4. **Week 4**: 启用 G2 (对账) — 需要 `QUANTFLOW_AUDIT_HMAC_KEY`
5. **Week 5**: 启用 G5 (告警分类) — 配合路由矩阵

---

## 7. 回滚方案

所有新功能通过配置开关控制，回滚只需：
```yaml
reconciliation:
  enabled: false
tracing:
  enabled: false
dq_monitor:
  enabled: false
```

重启服务后所有新功能禁用，系统恢复到 v0.2 行为。

---

*文档版本: v0.3-draft*  
*最后更新: 2026-08-02*  
*维护者: QuantFlow Team*

---

## 10. 组合优化 / Symbol-level Risk Parity (v0.5)

### 10.1 说明

`risk.portfolio_optimization` 默认关闭。开启后：

- `level: strategy`（默认）：按策略收益再平衡（s5 原行为）
- `level: symbol`：共享账本下按标的 close-to-close 波动做周期 risk parity

再平衡周期按**唯一 bar 时间戳**计数；sizing 为 `strategy_weight × symbol_weight`。

### 10.2 研究脚本

```bash
python scripts/multi_symbol_replay.py
python scripts/wfo_shared_rp.py
```

### 10.3 运维注意

- 默认关闭 → 不影响既有单策略回测基线
- silo risk_parity（分仓独立资金）与共享账本 RP **不可直接比较收益**
- 生产启用前须完成 WFO/OOS 与 fee/slip 敏感度报告

---

## 11. 告警 Runbook 索引（Alert Runbook Index）

以下章节与 `docker/alert_rules.yml` 和 `docker/alert_rules_ops.yml` 中全部 14 个 `runbook_url` 锚点一一对应，供值班人员快速处置。

### data-quality

- **触发告警**: `DataQualityCritical`、`DQViolationsSpike`
- **立即止血**: 暂停受影响交易对的新开仓（允许 `reduce_only` 平仓），保留最近原始 K 线样本。
- **排查步骤**: 检查 `quantflow_dq_violations_total` 标签 `violation_type` 与 Station 事件流中的异常 K 线/资金费率字段。
- **恢复条件**: 连续 5 个 bar 的综合质量评分恢复至 `>= 0.7`，且无缺失/跳变告警后恢复交易。

### data-staleness

- **触发告警**: `DataFeedStale`
- **立即止血**: 确认受影响交易对进入软暂停（symbol 作用域暂停，不误伤其他正常交易对）。
- **排查步骤**: 核查 OKX REST/WS 连通性、`quantflow_dq_data_staleness_seconds` 与本地时钟偏移（`check_clock_drift`）。
- **恢复条件**: 新鲜有效 bar 恢复到达且延迟 `< 30s` 持续 2 分钟。

### degradation-tiers

- **触发告警**: `DegradationTierElevated`
- **立即止血**: 确认系统已处于 `TIER_2_CANCEL_ONLY` 或 `TIER_3_HARD_STOP`，禁止手工绕过风控降级。
- **排查步骤**: 在 Station 监控面板检查当前激活的 `DegradationController` 条件列表（时钟漂移、交易所熔断、对账漂移、KillSwitch）。
- **恢复条件**: 所有活跃故障条件清零、完成重连后对账（`reconcile_after_reconnect`）并经值班人复核。

### drawdown-breach

- **触发告警**: `HighDrawdown`
- **立即止血**: 评估当前多策略组合净敞口与袖套风险预算，必要时触发降仓或暂停非核心袖套新开仓。
- **排查步骤**: 查看 Station 执行面板各策略归因、回撤曲线与 `quantflow_portfolio_drawdown` 指标。
- **恢复条件**: 回撤收窄至阈值以内并完成复盘记录；若逼近 10% 立即转入 `#kill-switch` 预案。

### gateway-connectivity

- **触发告警**: `GatewayDisconnected`、`GatewayAvailabilityFastBurn`、`GatewayAvailabilitySlowBurn`
- **立即止血**: 验证交易所健康熔断器已切换至 `TIER_2_CANCEL_ONLY`，阻断新开仓请求。
- **排查步骤**: 检查 OKX API 状态页、本机代理与 TLS 证书、API 限流（429）与半开探针（`probe_half_open`）日志。
- **恢复条件**: 网关恢复连通、完成 `reconcile_after_reconnect()` 确认 WAL 与交易所状态一致后解除降级。

### kill-switch

- **触发告警**: `CriticalDrawdown`、`KillSwitchActivated`
- **立即止血**: 确认全部挂单已撤、交易所端零残留风险敞口，切勿自动重启交易会话。
- **排查步骤**: 导出 `HashChainedAuditSink` 审计链与 WAL 账本，核对 OKX 实盘持仓与成交明细。
- **恢复条件**: 完成事故根因复盘与双人确认，手工重置 KillSwitch 后先以 `paper` 或小仓位恢复。

### order-latency

- **触发告警**: `OrderLatencyHigh`
- **立即止血**: 若 P95 持续超过 5s，切换至 `CANCEL_ONLY` 避免滑点扩大与超时撤单堆积。
- **排查步骤**: 核查 `quantflow_order_latency_seconds_bucket`、网络 RTT 及 OKX 撮合延迟公告。
- **恢复条件**: P95 延迟回落至 `< 2s` 并稳定持续 10 分钟。

### order-timeouts

- **触发告警**: `OrderTimeoutRateHigh`
- **立即止血**: 暂停高频挂单策略，检查未决订单状态防止重复下单。
- **排查步骤**: 检查 `SqliteOrderWal` 中 `PENDING` 意图、tick/lot 精度校验与交易所网关错误日志。
- **恢复条件**: 订单超时率回落至 `< 2%` 且无悬空 `unresolved_intents`。

### orphan-orders

- **触发告警**: `OrphanOrderDetected`
- **立即止血**: 保持新开仓冻结，在 OKX 端与 Station 执行面板比对本地 `OrderManager` 与交易所活动挂单。
- **排查步骤**: 核查 `quantflow_reconciliation_orphan_orders_total` 及最近一次重连/重启前的 WAL 意图记录。
- **恢复条件**: 所有孤儿挂单已撤销或纳入追踪，且再次执行对账返回 0 差异。

### pending-orders

- **触发告警**: `PendingOrdersAccumulating`
- **立即止血**: 检查 `quantflow_session_open_orders` 增长来源，取消陈旧超时挂单。
- **排查步骤**: 排查对应策略的限价单挂单逻辑、撤单回调是否阻塞以及网关限流状态。
- **恢复条件**: 未决订单数回落至正常水位（`< 20`）且无持续积压。

### reconciliation-drift

- **触发告警**: `ReconciliationDriftCritical`
- **立即止血**: 维持 `TIER_2_CANCEL_ONLY`，禁止策略继续按漂移账本开仓。
- **排查步骤**: 对比 `logs/audit/` 中签名对账报告（由 `QUANTFLOW_AUDIT_HMAC_KEY` 验签）与 OKX 实际持仓/成交。
- **恢复条件**: 账本与交易所持仓对齐，重新运行对账确认 `drift_bps <= 100` 且 `unresolved_intents == 0`。

### reconciliation-loop

- **触发告警**: `ReconciliationLoopStopped`
- **立即止血**: 在 Station 检查会话健康状态，避免在无对账守护的情况下长时间运行实盘。
- **排查步骤**: 检查 `TradingSession` 后台对账协程异常日志与 `quantflow_reconciliation_last_run_timestamp_seconds`。
- **恢复条件**: 后台对账循环恢复心跳并成功产出最新一次对账报告。

### risk-events

- **触发告警**: `HighRiskEvents`
- **立即止血**: 查看高频拒单原因（VaR/CVaR 越界、价格领口、覆写率治理 `BLOCK` 或袖套预算耗尽）。
- **排查步骤**: 检索 Station 事件流与 `quantflow_risk_events_total` 分项，确认是否存在策略参数异常或行情极端波动。
- **恢复条件**: 风险事件速率回落至基线水平并确认无系统性风控误配。

### session-health

- **触发告警**: `SessionAvailabilityFastBurn`、`SessionAvailabilitySlowBurn`
- **立即止血**: 核查 `quantflow_session_health_up` 与 24x7 99.99% 错误预算剩余比例（`< 25%` 触发 `ErrorBudgetPolicy.FREEZE` 特性发布冻结）。
- **排查步骤**: 检查进程存活状态、容器健康探针、WAL 数据库一致性及主机 CPU/内存压力。
- **恢复条件**: 会话进程稳定在线、完成 `reconcile_after_reconnect()`，单次消耗预算 `>= 20%` 时须在 48 小时内产出无指责复盘报告。
