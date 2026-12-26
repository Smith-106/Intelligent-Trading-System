---
title: 残余风险路径需 pinned 测试，不能只 docstring 让步
mode: constraint
status: active
scope:
  - project
categories:
  - learning
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/learnings.md#L126
  - retrospective
aliases:
  - legacy-c951475e0c280ef3:spec:S-legacy-e090b85f
legacy:
  title: Learnings
  readMode: optional
  priority: medium
  category: test
  keywords: test-coverage,security,residual-risk,static-guard
  related:
    - knowhow-doc-knowledge-hub
  type: spec
  date: 2026-07-22
  sid: S-legacy-e090b85f
  sourceRef: retrospective
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
keywords:
  - test-coverage
  - security
  - residual-risk
  - static-guard
---

### 残余风险路径需 pinned 测试，不能只 docstring 让步

当 guard 显式 scope out 一个风险（XFF trust、DNS rebinding、static-guard 自校验）且 docstring 让步时，缺一个编码该残余的测试 = 该 gap 对未来 reviewer 不可见且静默扩大。为每个让步残余 pin 一个 negative test 或 known-gap marker test。

- **Phase**: 0 (security-hardening-20260722)
- **Lens**: quality
- **Confidence**: high
- **Evidence**: ['quantflow/web/rate_limit.py:_client_key', 'quantflow/common/url_safety.py:70', 'tests/unit/test_web_config_path_guard.py', 'tests/unit/test_deployment_hardening.py']
- **Routed to**: issue (—)
