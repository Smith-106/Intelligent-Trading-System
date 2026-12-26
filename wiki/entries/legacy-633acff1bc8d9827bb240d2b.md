---
title: 跨层安全控制提升为 common/ 公共 API + 薄 backcompat wrapper（单一审计面）
mode: constraint
status: active
scope:
  - project
categories:
  - learning
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/learnings.md#L21
  - retrospective
aliases:
  - legacy-c951475e0c280ef3:spec:S-legacy-ccee029c
legacy:
  title: Learnings
  readMode: optional
  priority: medium
  category: learning
  keywords: security,common-layer,single-source-of-truth,g2-standard
  related:
    - knowhow-doc-knowledge-hub
  type: spec
  date: 2026-07-22
  sid: S-legacy-ccee029c
  sourceRef: retrospective
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
keywords:
  - security
  - common-layer
  - single-source-of-truth
  - g2-standard
---

### 跨层安全控制提升为 common/ 公共 API + 薄 backcompat wrapper（单一审计面）

当安全原语（redaction/SSRF guard/symbol validation）被 >1 层引用时，提升到 quantflow/common/ 为公共 API（无下划线），原私有位置留一行委托 wrapper 做 backcompat。给出单一审计面 + 单一扩展点；新集成只需往 tuple 加一个 env 名而非新 scrubber。rejected alternative: private _helper 跨模块 borrow-in（G2 antipattern）。

- **Phase**: 0 (security-hardening-20260722)
- **Lens**: technical
- **Confidence**: high
- **Evidence**: ['quantflow/common/redaction.py:25', 'quantflow/web/session_manager.py:94', 'quantflow/common/url_safety.py:21', '84f1545', '87bfa51']
- **Routed to**: spec (—)
