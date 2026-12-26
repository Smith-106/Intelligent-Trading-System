---
title: 跨交易所套利策略候选（P5，未实现）——brainstorm 20260602 收敛的 5
  候选中唯一未落地项。核心逻辑：同一交易对在不同交易所的价差 → 统计套利。指标：价差 Z-Score、Half-Life、Hedge
  Ratio（OLS/Kalman）。互补性：市场中性，不依赖方向，与所有方向性策略负相关。复杂度：高（需多交易所数据源 +
  低延迟执行）。适用：全状态。学术依据：Avellaneda & Lee (2010) 统计套利。优先级最低因架构改动大（需多 Gateway 数据源 +
  低延迟执行路径），暂未实现。设计依据详见 knowhow
  DOC-strategy-matrix-complementarity-and-rationale。
mode: constraint
status: active
scope:
  - project
categories:
  - arch
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/architecture-constraints.md#L161
  - main@805e5b7
aliases:
  - legacy-c951475e0c280ef3:spec:S-20260720-5v13
legacy:
  title: 跨交易所套利策略候选（P5，未实现）——brainstorm 20260602 收敛的 5
    候选中唯一未落地项。核心逻辑：同一交易对在不同交易所的价差 → 统计套利。指标：价差 Z-Score、Half-Life、Hedge
    Ratio（OLS/Kalman）。互补性：市场中性，不依赖方向，与所有方向性策略负相关。复杂度：高（需多交易所数据源 +
    低延迟执行）。适用：全状态。学术依据：Avellaneda & Lee (2010) 统计套利。优先级最低因架构改动大（需多 Gateway 数据源 +
    低延迟执行路径），暂未实现。设计依据详见 knowhow
    DOC-strategy-matrix-complementarity-and-rationale。
  readMode: required
  priority: high
  category: arch
  keywords: 跨交易所套利,统计套利,价差z-score,half-life,市场中性
  type: other
  date: 2026-07-20
  sid: S-20260720-5v13
  sourceRef: main@805e5b7
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: brainstorm 5 候选中唯一未落地项——市场中性统计套利
keywords:
  - 跨交易所套利
  - 统计套利
  - 价差z-score
  - half-life
  - 市场中性
---

### 跨交易所套利策略候选（P5，未实现）——brainstorm 20260602 收敛的 5 候选中唯一未落地项。核心逻辑：同一交易对在不同交易所的价差 → 统计套利。指标：价差 Z-Score、Half-Life、Hedge Ratio（OLS/Kalman）。互补性：市场中性，不依赖方向，与所有方向性策略负相关。复杂度：高（需多交易所数据源 + 低延迟执行）。适用：全状态。学术依据：Avellaneda & Lee (2010) 统计套利。优先级最低因架构改动大（需多 Gateway 数据源 + 低延迟执行路径），暂未实现。设计依据详见 knowhow DOC-strategy-matrix-complementarity-and-rationale。
