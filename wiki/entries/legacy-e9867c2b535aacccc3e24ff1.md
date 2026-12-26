---
title: "翻仓 realized PnL 归因与 cash 解耦(保守路径): PortfolioManager.update_position 在
  cash mutation 后, 当 existing.quantity * quantity_delta < 0(方向反转/部分平仓) 时, 用
  closing_qty = min(|delta|, |existing.qty|), sign = sign(existing.quantity),
  realized = (price - entry) * closing_qty * sign 累计到 _realized_pnl。cash
  mutation 保留原 notional 语义(cash 总变动 = delta*price + fee), realized 仅作归因累计不重算
  cash。0 数值回归(现有 cash 断言全保持), realized 可观测(snapshot 暴露 realized_pnl)。比重算 cash
  方案更稳, 避免新 leg qty 代数推导风险。"
mode: constraint
status: active
scope:
  - project
categories:
  - arch
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/architecture-constraints.md#L202
  - main@06a8d93
aliases:
  - legacy-c951475e0c280ef3:spec:S-20260725-nxzl
legacy:
  title: "翻仓 realized PnL 归因与 cash 解耦(保守路径): PortfolioManager.update_position 在
    cash mutation 后, 当 existing.quantity * quantity_delta < 0(方向反转/部分平仓) 时, 用
    closing_qty = min(|delta|, |existing.qty|), sign = sign(existing.quantity),
    realized = (price - entry) * closing_qty * sign 累计到 _realized_pnl。cash
    mutation 保留原 notional 语义(cash 总变动 = delta*price + fee), realized 仅作归因累计不重算
    cash。0 数值回归(现有 cash 断言全保持), realized 可观测(snapshot 暴露 realized_pnl)。比重算 cash
    方案更稳, 避免新 leg qty 代数推导风险。"
  readMode: required
  priority: high
  category: arch
  keywords: 翻仓,realized-pnl,归因,cash-解耦,closing-qty
  type: other
  date: 2026-07-25
  sid: S-20260725-nxzl
  sourceRef: main@06a8d93
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: "翻仓 realized 归因: closing_qty*sign 累计, cash 保留原 notional 语义"
keywords:
  - 翻仓
  - realized-pnl
  - 归因
  - cash-解耦
  - closing-qty
---

### 翻仓 realized PnL 归因与 cash 解耦(保守路径): PortfolioManager.update_position 在 cash mutation 后, 当 existing.quantity * quantity_delta < 0(方向反转/部分平仓) 时, 用 closing_qty = min(|delta|, |existing.qty|), sign = sign(existing.quantity), realized = (price - entry) * closing_qty * sign 累计到 _realized_pnl。cash mutation 保留原 notional 语义(cash 总变动 = delta*price + fee), realized 仅作归因累计不重算 cash。0 数值回归(现有 cash 断言全保持), realized 可观测(snapshot 暴露 realized_pnl)。比重算 cash 方案更稳, 避免新 leg qty 代数推导风险。
