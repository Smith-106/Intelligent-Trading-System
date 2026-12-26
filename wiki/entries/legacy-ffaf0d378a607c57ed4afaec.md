---
title: 每个 hardening 修复冻结为静态 grep guard 测试（footgun 按名无法静默回归）
mode: constraint
status: active
scope:
  - project
categories:
  - learning
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/learnings.md#L36
  - retrospective
aliases:
  - legacy-c951475e0c280ef3:spec:S-legacy-1c08e576
legacy:
  title: Learnings
  readMode: optional
  priority: medium
  category: learning
  keywords: security,regression-guard,static-test,ci
  related:
    - knowhow-doc-knowledge-hub
  type: spec
  date: 2026-07-22
  sid: S-legacy-1c08e576
  sourceRef: retrospective
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
keywords:
  - security
  - regression-guard
  - static-test
  - ci
---

### 每个 hardening 修复冻结为静态 grep guard 测试（footgun 按名无法静默回归）

关闭安全 issue 后，加一个 grep 相关文件集的 antipattern 签名测试（web 层 resolve_config_path(、compose :latest、workflow 浮动 @vN）。CI 时跑，捕获未来按名重新引入 footgun 的 commit，先于 path-traversal/supply-chain 回归上线。优于会腐烂的 prose review-checklist。

- **Phase**: 0 (security-hardening-20260722)
- **Lens**: technical
- **Confidence**: high
- **Evidence**: ['tests/unit/test_web_config_path_guard.py:29', 'tests/unit/test_deployment_hardening.py:14', 'tests/unit/test_deployment_hardening.py:55', '6570814', '548a229']
- **Routed to**: spec (—)
