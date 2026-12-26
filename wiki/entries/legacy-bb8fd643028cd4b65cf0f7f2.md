---
title: 第三方镜像钉主版本 tag + GitHub Actions 钉 SHA@comment，禁用 :latest / 浮动 @vN
mode: constraint
status: active
scope:
  - project
categories:
  - learning
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/learnings.md#L66
  - retrospective
aliases:
  - legacy-c951475e0c280ef3:spec:S-legacy-181eaf79
legacy:
  title: Learnings
  readMode: optional
  priority: medium
  category: learning
  keywords: security,supply-chain,docker,ci,sha-pin
  related:
    - knowhow-doc-knowledge-hub
  type: spec
  date: 2026-07-22
  sid: S-legacy-181eaf79
  sourceRef: retrospective
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
keywords:
  - security
  - supply-chain
  - docker
  - ci
  - sha-pin
---

### 第三方镜像钉主版本 tag + GitHub Actions 钉 SHA@comment，禁用 :latest / 浮动 @vN

浮动 tag 让上游 supply-chain push 静默改变生产运行物。镜像钉具体版本（redis:7-alpine, grafana/grafana:11.5.2），actions 钉 name@<40-hex-sha> # vN。加静态 guard 让未来 :latest / 浮动 @vN 在 CI 被拒。

- **Phase**: 0 (security-hardening-20260722)
- **Lens**: technical
- **Confidence**: high
- **Evidence**: ['docker/docker-compose.yaml:55', '.github/workflows/ci.yml:23', 'tests/unit/test_deployment_hardening.py:55', '548a229']
- **Routed to**: spec (—)
