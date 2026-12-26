---
title: "构造顺序循环懒绑定: ExecutionEngine 在 PortfolioManager 之前构造(TradingSession line
  130 前注入 gateway), 产生 L4 引用循环。解法: ExecutionEngine.__init__ 接受 portfolio=None,
  PositionManager 默认自建私有 PortfolioManager(standalone/test 可用);
  set_portfolio(portfolio) 在 PortfolioManager 构造后注入共享 L4, 内部调
  position_mgr.bind_portfolio(portfolio) 重绑委托目标。Idempotent。PositionManager 默认自建
  L4 保证 submit() 在 standalone/test 不崩。"
mode: constraint
status: active
scope:
  - project
categories:
  - arch
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/architecture-constraints.md#L218
  - main@06a8d93
aliases:
  - legacy-c951475e0c280ef3:spec:S-20260725-0du3
legacy:
  title: "构造顺序循环懒绑定: ExecutionEngine 在 PortfolioManager 之前构造(TradingSession line
    130 前注入 gateway), 产生 L4 引用循环。解法: ExecutionEngine.__init__ 接受 portfolio=None,
    PositionManager 默认自建私有 PortfolioManager(standalone/test 可用);
    set_portfolio(portfolio) 在 PortfolioManager 构造后注入共享 L4, 内部调
    position_mgr.bind_portfolio(portfolio) 重绑委托目标。Idempotent。PositionManager
    默认自建 L4 保证 submit() 在 standalone/test 不崩。"
  readMode: required
  priority: high
  category: arch
  keywords: 构造顺序,懒绑定,set-portfolio,循环依赖,l4-l5
  type: other
  date: 2026-07-25
  sid: S-20260725-0du3
  sourceRef: main@06a8d93
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: "构造顺序循环: set_portfolio 懒绑定重绑共享 L4"
keywords:
  - 构造顺序
  - 懒绑定
  - set-portfolio
  - 循环依赖
  - l4-l5
---

### 构造顺序循环懒绑定: ExecutionEngine 在 PortfolioManager 之前构造(TradingSession line 130 前注入 gateway), 产生 L4 引用循环。解法: ExecutionEngine.__init__ 接受 portfolio=None, PositionManager 默认自建私有 PortfolioManager(standalone/test 可用); set_portfolio(portfolio) 在 PortfolioManager 构造后注入共享 L4, 内部调 position_mgr.bind_portfolio(portfolio) 重绑委托目标。Idempotent。PositionManager 默认自建 L4 保证 submit() 在 standalone/test 不崩。

**arch-017 同构站点（drift-realign 2026-07-28）**: ISS-20260723-003 (commit c51d571) 的 `OrderRouter.set_gateway` 采用同一 lazy-binding 模式 — router 构造时 `gateway=None`（因 ExecutionEngine.start() 后才建 gateway），start() 调 `router.set_gateway(self._gateway)` 重绑。route() 在未绑定时 raise "Gateway not initialized — call start() first"，与 set_portfolio 未注入时 PositionManager 默认自建 L4 不崩的兜底语义对称。arch-017 = 构造序在前的组件接受 None + 后置 set_* 重绑共享引用。
