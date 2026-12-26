---
title: 每个层边界都校验不可信输入（web edge pydantic + gateway symbol + 持久化 category 白名单）
mode: constraint
status: active
scope:
  - project
categories:
  - learning
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/learnings.md#L51
  - retrospective
aliases:
  - legacy-c951475e0c280ef3:spec:S-legacy-0938a8d1
legacy:
  title: Learnings
  readMode: optional
  priority: medium
  category: learning
  keywords: security,defense-in-depth,layer-choke-point,validation
  related:
    - knowhow-doc-knowledge-hub
  type: spec
  date: 2026-07-22
  sid: S-legacy-0938a8d1
  sourceRef: retrospective
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
keywords:
  - security
  - defense-in-depth
  - layer-choke-point
  - validation
---

### 每个层边界都校验不可信输入（web edge pydantic + gateway symbol + 持久化 category 白名单）

每层用自身关注点重新校验（web: shape/depth/size；execution: symbol 格式在 create_order 前；persistence: category 白名单在 path join 前）。若未来内部 caller 绕过 web edge（CLI/test/event 路径）直达 gateway/store，冗余校验兜底。防御在任一层被削弱后仍存活。

- **Phase**: 0 (security-hardening-20260722)
- **Lens**: technical
- **Confidence**: high
- **Evidence**: ['quantflow/web/service.py:90', 'quantflow/execution/okx_gateway.py:106', 'quantflow/web/history.py:148', 'a3d5513', '6570814', '8d4e609']
- **Routed to**: spec (—)
