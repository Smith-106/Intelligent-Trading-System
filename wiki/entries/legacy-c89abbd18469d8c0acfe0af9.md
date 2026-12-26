---
title: 跨层 issue 按 layer 拆分而非按 issue 整体
mode: constraint
status: active
scope:
  - project
categories:
  - learning
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/learnings.md#L156
  - retrospective
aliases:
  - legacy-c951475e0c280ef3:spec:S-legacy-3f4894c3
legacy:
  title: Learnings
  readMode: optional
  priority: medium
  category: learning
  keywords: wave-planning,scope-decomposition,cross-layer
  related:
    - knowhow-doc-knowledge-hub
  type: spec
  date: 2026-07-22
  sid: S-legacy-3f4894c3
  sourceRef: retrospective
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
keywords:
  - wave-planning
  - scope-decomposition
  - cross-layer
---

### 跨层 issue 按 layer 拆分而非按 issue 整体

ISS-009 跨 data-layer(JSONL) + infra-layer(Docker/CI)，被迫 mid-pass 拆 batch F/G。单 issue 触多层时，pre-decompose 成对齐 wave plan 的 per-layer sub-task，而非执行中发现拆分。避免 mid-wave re-scope 和残留 surface 风险。

- **Phase**: 0 (security-hardening-20260722)
- **Lens**: process
- **Confidence**: medium
- **Evidence**: ['8d4e609', '548a229']
- **Routed to**: spec (—)
