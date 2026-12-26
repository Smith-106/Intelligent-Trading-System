---
title: scoping fix batch 前先 probe 目标状态
mode: constraint
status: active
scope:
  - project
categories:
  - learning
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/learnings.md#L186
  - retrospective
aliases:
  - legacy-c951475e0c280ef3:spec:S-legacy-5e75b195
legacy:
  title: Learnings
  readMode: optional
  priority: medium
  category: learning
  keywords: rework-prevention,pre-batch-probe,scope-verification
  related:
    - knowhow-doc-knowledge-hub
  type: spec
  date: 2026-07-22
  sid: S-legacy-5e75b195
  sourceRef: retrospective
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
keywords:
  - rework-prevention
  - pre-batch-probe
  - scope-verification
---

### scoping fix batch 前先 probe 目标状态

Batch F 发现 feature_store SQL 已参数化并 pivot 到 JSONL——happy outcome，但发现在执行而非规划时。2 分钟 pre-batch probe（grep target SQL surface 的 f-string/format）会在任何工作开始前 re-scope batch F。不专注的执行可能产出重复参数化。把 pre-batch 目标态验证作为规划步骤而非执行时发现。

- **Phase**: 0 (security-hardening-20260722)
- **Lens**: process
- **Confidence**: medium
- **Evidence**: ['quantflow/data/feature_store.py:96', '8d4e609']
- **Routed to**: note (—)
