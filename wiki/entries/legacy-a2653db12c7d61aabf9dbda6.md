---
title: L6 跨层耦合禁用 in-function import 规避审计
mode: constraint
status: active
scope:
  - project
categories:
  - arch
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/architecture-constraints.md#L184
  - main@bb3c6cd
aliases:
  - legacy-c951475e0c280ef3:spec:S-20260724-02ek
legacy:
  title: L6 跨层耦合禁用 in-function import 规避审计
  readMode: required
  priority: high
  category: arch
  keywords: layer-violation,lazy-import,monitoring-coupling,l6,audit-evasion,architecture
  type: other
  date: 2026-07-24
  sid: S-20260724-02ek
  sourceRef: main@bb3c6cd
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: L6 跨层耦合禁用；in-function import 规避静态审计是反模式；guard 须扫两层
keywords:
  - layer-violation
  - lazy-import
  - monitoring-coupling
  - l6
  - audit-evasion
  - architecture
---

### L6 跨层耦合禁用 in-function import 规避审计

低下层（L3 strategy/engine、L4 signal/risk_engine:90、L5 execution/kill_switch+engine、web/session_manager）不得 import monitoring/（L6）具体类——违反事件驱动 L6 契约（L6 应订阅 EventBus，低下层只 publish）。特别禁止用 in-function 延迟 import（risk_engine.py:90 把 monitoring import 放函数体内）来躲过 top-level grep 'import monitoring' 静态扫描——这是 audit-evasion 反模式，lazy import 只可用于打破循环依赖，不可用于规避分层审计。修复：全部 monitoring 调用移到 L6 EventBus subscriber；若必须同步推指标，在 common/ 暴露 thin Protocol 并注入。L6 耦合的静态 guard 必须同时扫 top-level + in-function import。

**arch-013 落地站点（drift-realign 2026-07-28 更新）**: ISS-019/044 落地 4 站点（strategy/engine、risk_engine、execution/engine+kill_switch）；ISS-20260723-011 扩展 2 新站点 — `okx_gateway.py`（record_gateway_connected/disconnect/reconnect 经 `_record_disconnect` helper）+ `order_manager.py`（record_order_timed_out 在 check_timeouts），均经 `common/monitoring_sink.py` Protocol 注入（ctor `monitoring_sink` 参数，默认 NullMonitoringSink），不直接 import `quantflow.monitoring.*`。Protocol 12→16 方法。
