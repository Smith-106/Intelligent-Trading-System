---
title: AIFactorStrategy 模型实例化白名单安全设计：仅允许 RF/LogReg/GBM
mode: constraint
status: active
scope:
  - project
categories:
  - arch
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/architecture-constraints.md#L640
aliases:
  - legacy-c951475e0c280ef3:spec:S-20260804-w3s4-ai-allowlist
legacy:
  title: AIFactorStrategy 模型实例化白名单安全设计：仅允许 RF/LogReg/GBM
  readMode: required
  priority: high
  category: arch
  keywords: ai,model,allowlist,security
  type: other
  date: 2026-08-04
  sid: S-20260804-w3s4-ai-allowlist
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
keywords:
  - ai
  - model
  - allowlist
  - security
---

=entry threshold 做多 / <=exit threshold 退出）。" source="harvest:maestro-wave3-s4-20260804-20260804-054608">

### AIFactorStrategy 模型实例化白名单安全设计

- 白名单：仅允许 RF/LogReg/GBM，禁止 eval 执行
- 未知类 → 返回 None + warning
- P(up) gates momentum 阈值做多/退出
- 能力退化：空 registry / corrupt JSON / 未知 id / predict 失败 → momentum 降级，永不 raise
