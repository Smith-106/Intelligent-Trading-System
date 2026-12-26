---
title: T-s2-04 新鲜度 gate 双实现同源：TradingSession._meta_data_fresh 与 dq_monitor
  validator 共用 market_meta_fetcher 常量（FUNDING_MAX_AGE_
mode: constraint
status: active
scope:
  - project
categories:
  - arch
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/architecture-constraints.md#L412
  - session:maestro-wave1-precheck-20260803-20260803-075540:KDC-97caee9923769e31
aliases:
  - legacy-c951475e0c280ef3:spec:S-20260803-97caee9923769e31
legacy:
  title: T-s2-04 新鲜度 gate 双实现同源：TradingSession._meta_data_fresh 与 dq_monitor
    validator 共用 market_meta_fetcher 常量（FUNDING_MAX_AGE_
  readMode: required
  priority: high
  category: arch
  keywords: session-knowledge,decision
  type: other
  date: 2026-08-03
  sid: S-20260803-97caee9923769e31
  sourceRef: session:maestro-wave1-precheck-20260803-20260803-075540:KDC-97caee9923769e31
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: Promoted from run:20260803-003-execute, artifact:ART-003-001,
    artifact:ART-003-002
keywords:
  - session-knowledge
  - decision
---

### T-s2-04 新鲜度 gate 双实现同源：TradingSession._meta_data_fresh 与 dq_monitor validator 共用 market_meta_fetcher 常量（FUNDING_MAX_AGE_

T-s2-04 新鲜度 gate 双实现同源：TradingSession._meta_data_fresh 与 dq_monitor validator 共用 market_meta_fetcher 常量（FUNDING_MAX_AGE_FACTOR=2×结算周期运行时判定、OI_MAX_AGE_S=600）
