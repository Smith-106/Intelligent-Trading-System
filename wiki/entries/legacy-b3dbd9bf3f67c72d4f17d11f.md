---
title: backtest 不在 parity 范围 — parity 仅约束 paper/live 路径
mode: constraint
status: active
scope:
  - project
categories:
  - arch
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/architecture-constraints.md#L169
  - harvest:deepresearch-20260718
aliases:
  - legacy-c951475e0c280ef3:spec:S-20260722-pd2y
legacy:
  title: backtest 不在 parity 范围 — parity 仅约束 paper/live 路径
  readMode: required
  priority: high
  category: arch
  keywords: parity,backtest,BacktestEngine,paper,live,独立引擎
  type: other
  date: 2026-07-22
  sid: S-20260722-pd2y
  sourceRef: harvest:deepresearch-20260718
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: parity spec 称 backtest/paper/live 共享语义，但 backtest 走独立
    BacktestEngine，parity 仅 paper/live 成立；不可宣称三方一致
keywords:
  - parity
  - backtest
  - backtestengine
  - paper
  - live
  - 独立引擎
---

### backtest 不在 parity 范围 — parity 仅约束 paper/live 路径

「策略 backtest/paper/live 三模式语义一致」的 parity 声称 MUST 精确界定范围：paper 与 live 共享  +  + 同一  抽象，parity 严格成立；但 **backtest 走独立 （纯 pandas/numpy 向量化，不经 ExecutionEngine/PositionManager 的 cash/position book）**，三方不共享同一执行路径，因此 parity 不覆盖 backtest。

架构含义：
1. 不可基于「三模式一致」的前提在 backtest 中复用 paper/live 的 PortfolioManager/PositionManager book 假设——backtest 的 cash/position 由 BacktestEngine 自治。
2. 评估 parity regression（如 ISS-20260720-004 多 book reconcile）时，修复范围限定 paper↔live 两个 L4/L5 book，backtest 的独立 book 不在 reconcile 范围。
3. 新增影响执行路径的特性时，若声称「backtest 也能验证」，必须显式说明该特性在 BacktestEngine 中是否有等价实现，不可默认继承。

发现来源：deep-research-20260718 insight F7（grill 矛盾经源码核实成立）——backtest.py:1-4 注释 + engine.py:46 vs research session 独立路径。本次 harvest 收割为 arch constraint。
