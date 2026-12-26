---
title: "cumulative-fill delta 守卫实现模式(ExecutionEngine.submit FILLED/PARTIAL 分支):
  delta_filled = order.filled_quantity - order.applied_filled_qty; if
  delta_filled > POSITION_EPSILON: qty_signed = delta_filled if order.side==BUY
  else -delta_filled; position_mgr.update_position(symbol, qty_signed,
  filled_price, fee=order.fee, strategy_id=...); order.applied_filled_qty =
  order.filled_quantity。FILLED 才 emit EVENT_FILL + record_order_filled; PARTIAL
  保持 non-terminal(OrderManager get_open_orders 含 PARTIAL, _pending 不
  pop)。POSITION_EPSILON 来自 common.validators, 防 delta=0 重复回调误调
  L4。Order.applied_filled_qty 默认 0.0 保后向兼容。"
mode: constraint
status: active
scope:
  - project
categories:
  - coding
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/coding-conventions.md#L163
  - main@06a8d93
aliases:
  - legacy-c951475e0c280ef3:spec:S-20260725-j4x6
legacy:
  title: "cumulative-fill delta 守卫实现模式(ExecutionEngine.submit FILLED/PARTIAL 分支):
    delta_filled = order.filled_quantity - order.applied_filled_qty; if
    delta_filled > POSITION_EPSILON: qty_signed = delta_filled if
    order.side==BUY else -delta_filled; position_mgr.update_position(symbol,
    qty_signed, filled_price, fee=order.fee, strategy_id=...);
    order.applied_filled_qty = order.filled_quantity。FILLED 才 emit EVENT_FILL +
    record_order_filled; PARTIAL 保持 non-terminal(OrderManager get_open_orders 含
    PARTIAL, _pending 不 pop)。POSITION_EPSILON 来自 common.validators, 防 delta=0
    重复回调误调 L4。Order.applied_filled_qty 默认 0.0 保后向兼容。"
  category: coding
  related:
    - knowhow-doc-knowledge-hub
  type: spec
  keywords: cumulative-fill,delta,position-epsilon,partial,applied-filled-qty
  date: 2026-07-25
  sid: S-20260725-j4x6
  sourceRef: main@06a8d93
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: cumulative-fill delta 守卫代码模式 + PARTIAL 状态保留
keywords:
  - cumulative-fill
  - delta
  - position-epsilon
  - partial
  - applied-filled-qty
---

### cumulative-fill delta 守卫实现模式(ExecutionEngine.submit FILLED/PARTIAL 分支): delta_filled = order.filled_quantity - order.applied_filled_qty; if delta_filled > POSITION_EPSILON: qty_signed = delta_filled if order.side==BUY else -delta_filled; position_mgr.update_position(symbol, qty_signed, filled_price, fee=order.fee, strategy_id=...); order.applied_filled_qty = order.filled_quantity。FILLED 才 emit EVENT_FILL + record_order_filled; PARTIAL 保持 non-terminal(OrderManager get_open_orders 含 PARTIAL, _pending 不 pop)。POSITION_EPSILON 来自 common.validators, 防 delta=0 重复回调误调 L4。Order.applied_filled_qty 默认 0.0 保后向兼容。
