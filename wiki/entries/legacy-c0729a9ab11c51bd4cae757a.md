---
title: "ExecutionEngine god-object 退役: OrderRouter 抽取 gateway dispatch + Order
  构造, engine 保留 submit 编排 + gateway 生命周期 (ISS-20260723-003)"
mode: constraint
status: active
scope:
  - project
categories:
  - arch
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/architecture-constraints.md#L236
  - main@c51d571
aliases:
  - legacy-c951475e0c280ef3:spec:S-20260727-or3r
legacy:
  title: "ExecutionEngine god-object 退役: OrderRouter 抽取 gateway dispatch + Order
    构造, engine 保留 submit 编排 + gateway 生命周期 (ISS-20260723-003)"
  readMode: required
  priority: high
  category: arch
  keywords: execution-engine,srp,god-object,order-router,route,build-order,close-position,arch-017
  type: other
  date: 2026-07-27
  sid: S-20260727-or3r
  sourceRef: main@c51d571
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: ExecutionEngine 原 7 职责 god-object; ISS-003 抽 OrderRouter 拿 routing
    + Order shaping + close_request, engine 降级为编排 facade
keywords:
  - execution-engine
  - srp
  - god-object
  - order-router
  - route
  - build-order
  - close-position
  - arch-017
---

### ExecutionEngine god-object 退役 — OrderRouter 抽取 (ISS-20260723-003, commit c51d571)

ExecutionEngine 原持有 7 职责 (routing / order state / event publish / metric / Order construction / close_position / sync) 形成 god-object。ISS-003 将两个纯 order-construction 职责移入 `quantflow/execution/order_router.py` `OrderRouter`:
- `route(order) -> str` — gateway `send_order` dispatch（routing concern）
- `build_order(request) -> Order` — OrderRequest → Order 构造（params 副本，下游不 mutate caller request）
- `build_close_request(position) -> OrderRequest` — 对向平仓请求（reduceOnly=True，SEC-H2 防 flip）
- `is_closeable(position) -> bool` staticmethod — POSITION_EPSILON 守卫，单一"可平仓"定义
- `set_gateway(gateway)` — arch-017 lazy binding（构造 unbound，start() 后重绑）

ExecutionEngine 保留: gateway 生命周期 (start/stop/connect/disconnect) + submit 编排 (kill_switch gate → router.route → track → metric → event → `_handle_fill`)。close_position 用 `router.is_closeable` + `build_close_request` + `submit_order`。新增 `router` property。hot-path 控制流不变，无回归。

**验收**: tests/unit/test_order_router.py 9 测试（route dispatch / no-gateway raise / error propagation / set_gateway rebind / build_order copy / close_request long+short reduceOnly / is_closeable None+epsilon+nontrivial）。全量 1559 passed。
