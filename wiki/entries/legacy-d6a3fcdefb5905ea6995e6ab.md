---
title: pragma 仅用于真正不可达/外部 IO 路径（__main__ 守卫、合成数据恒正、循环不变式），禁止掩盖可测分支
mode: constraint
status: needs_review
scope:
  - project
categories:
  - arch
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/architecture-constraints.md#L1627
  - session:20260816-maestro-coverage-100-20260816-082359:KDC-3536926f3f8e2b91
aliases:
  - legacy-c951475e0c280ef3:spec:S-20260817-3536926f3f8e2b91
legacy:
  title: pragma 仅用于真正不可达/外部 IO 路径（__main__ 守卫、合成数据恒正、循环不变式），禁止掩盖可测分支
  readMode: required
  priority: high
  category: arch
  keywords: session-knowledge,constraint
  type: other
  date: 2026-08-17
  sid: S-20260817-3536926f3f8e2b91
  sourceRef: session:20260816-maestro-coverage-100-20260816-082359:KDC-3536926f3f8e2b91
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: Promoted from run:20260816-002-execute, artifact:ART-002-001,
    artifact:ART-002-002, artifact:ART-002-003, artifact:ART-002-004,
    report.md#constraint:C-002
  supersedes: S-20260817-11a5f3e22ac8480a,S-20260816-95df5f3284575cbd
migration_issues:
  - Unresolved earlier entry
keywords:
  - session-knowledge
  - constraint
---

### pragma 仅用于真正不可达/外部 IO 路径（__main__ 守卫、合成数据恒正、循环不变式），禁止掩盖可测分支

pragma 仅用于真正不可达/外部 IO 路径（__main__ 守卫、合成数据恒正、循环不变式），禁止掩盖可测分支
