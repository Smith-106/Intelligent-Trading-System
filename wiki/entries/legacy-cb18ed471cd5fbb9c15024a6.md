---
title: 六层架构单向依赖：RiskEngine 对 exchange_health 用 object duck-type（只依赖
  circuit_open() 形状），dq_monitor/strategy 对 L6 用 common/monito
mode: constraint
status: active
scope:
  - project
categories:
  - arch
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/architecture-constraints.md#L580
  - session:maestro-wave1-precheck-20260803-20260803-075540:KDC-8b9b705c3c8f0f9a
aliases:
  - legacy-c951475e0c280ef3:spec:S-20260803-8b9b705c3c8f0f9a
legacy:
  title: 六层架构单向依赖：RiskEngine 对 exchange_health 用 object duck-type（只依赖
    circuit_open() 形状），dq_monitor/strategy 对 L6 用 common/monito
  readMode: required
  priority: high
  category: arch
  keywords: session-knowledge,constraint
  type: other
  date: 2026-08-03
  sid: S-20260803-8b9b705c3c8f0f9a
  sourceRef: session:maestro-wave1-precheck-20260803-20260803-075540:KDC-8b9b705c3c8f0f9a
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: Promoted from run:20260803-003-execute, artifact:ART-003-001,
    artifact:ART-003-002
keywords:
  - session-knowledge
  - constraint
---

### 六层架构单向依赖：RiskEngine 对 exchange_health 用 object duck-type（只依赖 circuit_open() 形状），dq_monitor/strategy 对 L6 用 common/monito

六层架构单向依赖：RiskEngine 对 exchange_health 用 object duck-type（只依赖 circuit_open() 形状），dq_monitor/strategy 对 L6 用 common/monitoring_sink Protocol，无新增跨层 import
