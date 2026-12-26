---
title: 仓位绑定规则取三者下界 + ES_97.5 主风险指标 + fat-tail 警示
mode: constraint
status: active
scope:
  - project
categories:
  - review
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/review-standards.md#L36
  - harvest:deep-research-20260718
aliases:
  - legacy-c951475e0c280ef3:spec:S-20260718-c3vv
legacy:
  title: 仓位绑定规则取三者下界 + ES_97.5 主风险指标 + fat-tail 警示
  readMode: required
  priority: medium
  category: review
  keywords: 仓位绑定,vol-target,es_97.5,fat-tail,半kelly
  related:
    - knowhow-doc-knowledge-hub
  type: spec
  date: 2026-07-18
  sid: S-20260718-c3vv
  sourceRef: harvest:deep-research-20260718
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: 仓位取 min(half-Kelly,vol-target,单名上限);ES_97.5 主指标,parametric VaR 降级
keywords:
  - 仓位绑定
  - vol-target
  - es_97.5
  - fat-tail
  - 半kelly
---

### 仓位绑定规则取三者下界 + ES_97.5 主风险指标 + fat-tail 警示

风控叠加层绑定规则应为仓位 = min(half-Kelly, vol-target, 单名上限):纯 Kelly 几乎总是过度加仓,半 Kelly 是默认,但缺 vol-target 会在低波动期过度加仓,必须补 vol-targeting 第三件套。VaR 不应用 parametric-normal(Gaussian)——crypto 收益尖峰厚尾会系统性低估肥尾,应将 ES_97.5(Expected Shortfall, FRTB 自 2019 起替代 99% VaR 的相干风险度量)提升为主指标,parametric VaR 降级为辅助,并保留 fat-tail 警示。这是 Hull/McNeil-Frey-Embrechts/Basel FRTB 一致结论。注: 来源推荐的具体阈值(10%单名/40% top-3/3x杠杆)已被 deep-research 0-3 否决(来源自相矛盾+非权威),不可作为硬规则,仅 vol-target/ES 机制本身成立。来源: deep-research-20260718 F3/F4 (3-0 verified)。
