---
title: 新增策略实施顺序
mode: constraint
status: active
scope:
  - project
categories:
  - arch
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/architecture-constraints.md#L63
aliases:
  - legacy-c951475e0c280ef3:spec:S-legacy-7e5a7b8e
legacy:
  title: 新增策略实施顺序
  readMode: required
  priority: high
  category: arch
  keywords: 策略顺序,波动率突破,资金费率,动量轮动,ML集成,实施优先级
  type: other
  date: 2026-06-13
  sid: S-legacy-7e5a7b8e
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: 从 brainstorm 收敛的四策略优先级
keywords:
  - 策略顺序
  - 波动率突破
  - 资金费率
  - 动量轮动
  - ml集成
  - 实施优先级
---

### 新增策略实施顺序

新增策略按优先级排序：P1 波动率突破（复杂度低、互补性强）→ P2 资金费率（Crypto 特有、简单有效）→ P3 动量因子轮动（需多品种支持）→ P4 ML 集成（高工作量）。跨交易所套利因架构改动大优先级最低。

**来源**: brainstorm-strategies (brainstorm-output.md)
**理由**: P1/P2 复杂度低且互补性强，可并行实现
