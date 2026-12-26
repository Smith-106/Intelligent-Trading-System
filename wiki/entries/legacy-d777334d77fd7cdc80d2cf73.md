---
title: WCAG 关键 4 项最小实现
mode: constraint
status: active
scope:
  - project
categories:
  - ui
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/ui-conventions.md#L64
  - ui-odyssey
aliases:
  - legacy-c951475e0c280ef3:spec:S-20260722-ui03
legacy:
  title: UI Conventions
  readMode: optional
  priority: medium
  category: ui
  keywords: accessibility,wcag,focus-visible,skip-link,reduced-motion,aria-current
  related:
    - knowhow-doc-knowledge-hub
  type: spec
  date: 2026-07-22
  sid: S-20260722-ui03
  sourceRef: ui-odyssey
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
keywords:
  - accessibility
  - wcag
  - focus-visible
  - skip-link
  - reduced-motion
  - aria-current
---

### WCAG 关键 4 项最小实现

前端必须满足这 4 项无障碍基线：

1. **Bypass Blocks (2.4.1)**: body 首元素 `<a class="skip-link" href="#main-content">` + `main#main-content`，`.skip-link:focus` 滑入可视
2. **Focus Visible (2.4.7)**: 全局 `.nav-btn:focus-visible, .button:focus-visible, input:focus-visible, [tabindex]:focus-visible { outline: 2px solid var(--accent-2); outline-offset: 2px }`
3. **Reduced Motion (2.3.3)**: `@media (prefers-reduced-motion: reduce) { *,*::before,*::after { animation/transition-duration: .01ms !important } }`
4. **Current page (9.2)**: nav-btn `aria-current="page"`，JS 面板切换时 `setAttribute/removeAttribute` 同步

待补：segment-btn 选中态 `aria-pressed`（见 ISS-20260722-009）。
