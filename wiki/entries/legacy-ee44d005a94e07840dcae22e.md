---
title: Compound strategy_id 精确查找静默失效
mode: constraint
status: active
scope:
  - project
categories:
  - coding
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/coding-conventions.md#L129
  - main@428002d
aliases:
  - legacy-c951475e0c280ef3:spec:S-20260720-98vs
legacy:
  title: Compound strategy_id 精确查找静默失效
  category: coding
  related:
    - knowhow-doc-knowledge-hub
  type: spec
  keywords: compound,strategy_id,allocation,consolidated-signal,exact-lookup,silent-drop
  date: 2026-07-20
  sid: S-20260720-98vs
  sourceRef: main@428002d
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: compound strategy_id 精确查找静默失效范式——consolidated signal 的 joined key
    永远 miss，返回 0.0 致信号丢弃/预算 bypass
keywords:
  - compound
  - strategy_id
  - allocation
  - consolidated-signal
  - exact-lookup
  - silent-drop
---

### Compound strategy_id 精确查找静默失效

consolidated signal 携带逗号拼接的 compound strategy_id（如 "momentum_rotation,trend_following"）。任何以 strategy_id 为 key 的 dict.get(exact_key, default) / exact-match 查找（allocation、win_rate、hit_rate、risk_budget、order 查询）对 compound key 永远 miss，静默返回 default（通常 0.0）——信号被 size*0 丢弃在 engine.py:313，或 risk budget 被静默 bypass。修复模板：(1) 用 strategy_id_constituents(id) 展开为 constituents list；(2) 对每个 constituent 查找并求和/聚合（allocation 求和、win_rate 加权平均、risk budget 逐 constituent 强制）；(3) 非 compound 时回退原始 raw id 查找。所有消费 compound-key signal 的 dict 必须用此展开。已知修复点：portfolio.get_strategy_allocation (CORR-H1, ISS-20260720 odyssey)、risk_engine._check_strategy_budget (ISS-20260613-006 family)、position_sizer.size win-rate blending。守卫：新写任何 dict[str,X] keyed by strategy_id 的消费者前，grep 确认是否处理 compound。
