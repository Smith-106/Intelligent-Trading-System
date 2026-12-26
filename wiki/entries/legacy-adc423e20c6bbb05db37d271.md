---
title: 禁止跨层 getattr 私有属性 + 同域对象单一权威源
mode: constraint
status: active
scope:
  - project
categories:
  - arch
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/architecture-constraints.md#L275
  - harvest:20260723-trade-main-path
aliases:
  - legacy-c951475e0c280ef3:spec:S-20260801-c5d3
legacy:
  title: 禁止跨层 getattr 私有属性 + 同域对象单一权威源
  readMode: required
  priority: high
  category: arch
  keywords: getattr,private,cross-layer,encapsulation,public-accessor,shadow-book,single-source
  type: other
  date: 2026-08-01
  sid: S-20260801-c5d3
  sourceRef: harvest:20260723-trade-main-path
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: 高层禁止 getattr(low_layer, \
keywords:
  - getattr
  - private
  - cross-layer
  - encapsulation
  - public-accessor
  - shadow-book
  - single-source
---

### 禁止跨层 getattr 私有属性

**规则 1**: 高层禁止 `getattr(low_layer, "_private", None)` 绕接口抓私有属性。isinstance 守卫使失败静默——目标属性重命名后观察者静默不挂载（如 `session_manager` 抓 `_event_bus`，重命名后 observe 链断开但无报错）。必须由低层暴露 public accessor。

**规则 2**: 同一域对象（如 positions）禁止 N 个类各自维护独立可变账本（如 PaperGateway / PositionManager / PortfolioManager 三本账，avg-entry 公式逐字重复且分叉）。必须单一权威源，其余层持引用/view。

**检测方法**：
- `grep getattr\(.*,\s*"_` 跨层调用
- `grep self\._<domain> = {}` 看是否多类镜像同域对象

落地：trade-main-path odyssey 根因 D（三本账零对账）+ 根因 generalize 扫描（session_manager getattr `_event_bus` / `last_error`）。
