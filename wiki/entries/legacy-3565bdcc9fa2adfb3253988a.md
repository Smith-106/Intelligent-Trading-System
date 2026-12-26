---
title: 波浪理论集成到 QuantFlow 六层架构
mode: constraint
status: active
scope:
  - project
categories:
  - arch
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/architecture-constraints.md#L102
aliases:
  - legacy-c951475e0c280ef3:spec:S-legacy-3f2bf039
legacy:
  title: 波浪理论集成到 QuantFlow 六层架构
  readMode: required
  priority: high
  category: arch
  keywords: 波浪理论,六层架构,规则引擎,集成方式
  type: other
  date: 2026-06-13
  sid: S-legacy-3f2bf039
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: 波浪理论系统设计决策
keywords:
  - 波浪理论
  - 六层架构
  - 规则引擎
  - 集成方式
---

### 波浪理论集成到 QuantFlow 六层架构，纯规则引擎

- 集成方式：集成到 QuantFlow 六层架构（非独立系统），复用现有基础设施
- 量化方式：纯规则引擎（非 ML 混合），可回测可验证，解决"千人千浪"
- 浪型表示：枚举状态机，与三大铁律规则逻辑一致
- 多时间框架：复用现有 fetcher + MTF 对齐逻辑

**来源**: brainstorm-elliott-wave D1/D2/D3 决策
**理由**: 复用六层架构降低实现成本；规则引擎确保可验证性；状态机与铁律逻辑一致
