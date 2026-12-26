---
title: fail-silent fallback 不可复用合法结果值
mode: constraint
status: active
scope:
  - project
categories:
  - coding
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/coding-conventions.md#L137
  - main@bb3c6cd
aliases:
  - legacy-c951475e0c280ef3:spec:S-20260724-elsu
legacy:
  title: fail-silent fallback 不可复用合法结果值
  category: coding
  related:
    - knowhow-doc-knowledge-hub
  type: spec
  keywords: fail-silent,fail-open,error-path,sentinel,no-go,fail-closed
  date: 2026-07-24
  sid: S-20260724-elsu
  sourceRef: main@bb3c6cd
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: except 路径不可返回与合法结果不可区分的值；用 NaN+排除 或 fail-closed sentinel
keywords:
  - fail-silent
  - fail-open
  - error-path
  - sentinel
  - no-go
  - fail-closed
---

### fail-silent fallback 不可复用合法结果值

except Exception 路径不可返回与合法结果不可区分的值（0.0/True/neutral/{0.33,0.33,0.34}/365/-10.0）。这种 fail-silent/fail-open 碰撞会：(1) 偏置聚合指标（DSR _expected_max_sharpe 返 0.0 使多重检验惩罚失效；PBO/WFO per-path 返 0.0 低估过拟合；backtest _periods_per_year 返 365 使 intraday 年化低估 ~24x）；(2) 静默禁用安全门（ml_ensemble._apply_meta_filter 返 pd.Series(True) approve-all 使 meta-model 失败时 meta-labeling 风险过滤失效；sentiment.analyze_text 返 neutral 使失败注入中性偏差）。修复模式：错误路径返回值 NO 合法结果会产出——NaN sentinel + 聚合时排除，或 fail-closed sentinel（+inf/False）强制 NO-GO。绝不复用结果值作错误路径返回。
