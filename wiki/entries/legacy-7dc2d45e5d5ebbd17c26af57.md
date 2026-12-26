---
title: 标题/正文字号比须对齐模数字阶（禁止跳阶）
mode: constraint
status: active
scope:
  - project
categories:
  - ui
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/ui-conventions.md#L137
  - harvest:team-ui-polish-r2
aliases:
  - legacy-c951475e0c280ef3:spec:S-20260802-ui06
legacy:
  title: UI Conventions
  readMode: optional
  priority: medium
  category: ui
  keywords: typography,modular-scale,major-third,heading-body-ratio,text-sm
  related:
    - knowhow-doc-knowledge-hub
  type: spec
  date: 2026-08-02
  sid: S-20260802-ui06
  sourceRef: harvest:team-ui-polish-r2
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
keywords:
  - typography
  - modular-scale
  - major-third
  - heading-body-ratio
  - text-sm
---

### 标题/正文字号比须对齐模数字阶（禁止跳阶）

标题与相邻正文/副标题的字号比应对齐项目模数字阶（1.25 Major Third），禁止跳过中间字阶造成视觉分离过弱：

```tsx
// 反例：18px 标题直接配 12px 副标题（跳过 14px 阶）
<p className="text-xs text-muted-foreground">  // 18:12 = 1.5，偏离字阶
// 正例：取字阶下一步 14px
<p className="text-sm text-muted-foreground">  // 18:14 ≈ 1.29，贴合 1.25 Major Third
```

- 项目字阶定义于 `globals.css`（1.25 Major Third：12/15/19/24/30...）
- 标题 `text-lg`(18px) 的副标题应取 `text-sm`(14px) 而非 `text-xs`(12px)
- 例外：紧凑品牌标签（sidebar brand tag）可有意用 `text-xs`，语义不同
- 来源：team-ui-polish R2 topbar.tsx P2 修复
