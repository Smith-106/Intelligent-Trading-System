---
title: 告警路由矩阵 + 滑动窗口去重必须成对使用
mode: constraint
status: active
scope:
  - project
categories:
  - arch
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/architecture-constraints.md#L310
  - harvest:ralph-v2-20260802-220000
aliases:
  - legacy-c951475e0c280ef3:spec:S-20260802-alert-dedup
legacy:
  title: 告警路由矩阵 + 滑动窗口去重必须成对使用
  readMode: required
  priority: high
  category: arch
  keywords: alert,deduplication,sliding-window,routing-matrix,alert-fatigue,notification
  type: other
  date: 2026-08-02
  sid: S-20260802-alert-dedup
  sourceRef: harvest:ralph-v2-20260802-220000
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: AlertManager.send_routed() 必须同时应用 ALERT_ROUTING 路由和
    AlertDeduplicator 去重，防止告警疲劳
keywords:
  - alert
  - deduplication
  - sliding-window
  - routing-matrix
  - alert-fatigue
  - notification
---

### 告警路由矩阵 + 滑动窗口去重必须成对使用

**规则**: 所有生产告警 MUST 通过 `AlertManager.send_routed()` 发送（而非原始 `send()`），确保：
1. ALERT_ROUTING 矩阵决定目标通道（category × priority → channels）
2. AlertDeduplicator 滑动窗口去重（默认 5 分钟）防止重复轰炸

**ALERT_ROUTING 结构**: `dict[tuple[AlertCategory, AlertPriority], list[str]]`
- P0_EMERGENCY → ["telegram", "webhook"]（全通道即时）
- P1_HIGH → ["telegram"]（5 分钟内通知）
- P2_MEDIUM → ["telegram"]（30 分钟内）
- P3_LOW → ["webhook"]（批量/下一工作日）
- 未映射组合 → DEFAULT_ALERT_CHANNELS ["telegram"]

**去重约束**:
- 去重键 = `f"{category.value}:{symbol}"`
- 窗口内重复 → 返回空 dict（抑制），不发送
- `suppressed_count` 属性供监控查询抑制数量

落地：`quantflow/monitoring/alerts.py` ALERT_ROUTING + AlertDeduplicator + send_routed()。测试：`tests/unit/test_alert_routing.py` 18 测试。
