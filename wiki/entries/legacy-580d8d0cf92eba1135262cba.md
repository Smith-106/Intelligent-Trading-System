---
title: No look-ahead in vectorized signal generators — never aggregate over
  entries[bool_mask]
mode: constraint
status: active
scope:
  - project
categories:
  - coding
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/coding-conventions.md#L103
aliases:
  - legacy-c951475e0c280ef3:spec:S-legacy-d41a7358
legacy:
  title: No look-ahead in vectorized signal generators — never aggregate over
    entries[bool_mask]
  category: coding
  related:
    - knowhow-doc-knowledge-hub
  type: spec
  keywords: look-ahead,vectorized,signal-generator,entries-mask,forward-fill
  date: 2026-07-05
  sid: S-legacy-d41a7358
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: series[entries].mean() uses future bar data at the entry bar;
    capture value at entry + forward-fill for position lifetime
keywords:
  - look-ahead
  - vectorized
  - signal-generator
  - entries-mask
  - forward-fill
---

### No look-ahead in vectorized signal generators — never aggregate over entries[bool_mask]

In a vectorized `generate_signals(df)`, any `series[entries].mean()` / aggregation over a boolean entry mask uses **future** bar data at the entry bar — a look-ahead bug. The masked values are computed from the full series, so the entry-bar value already reflects information only known later.

Fix pattern: capture the value at the entry bar and forward-fill it for the position lifetime. Canonical helper: `profit_target_exit_series` in `strategy/templates/_runtime.py` — computes a per-bar `effective_pct_series` (e.g. RSI-adaptive tight/wide multiplier) forward-filled from the entry bar, so each bar during the position sees only the entry-bar decision.

Scan: all `generate_signals` implementations + indicator factories that consume `entries`/`exits` masks. The v0.1.3 perf run introduced 3 CRITICAL look-ahead regressions (trend_following RSI profit-target, momentum_rotation cross-sectional rank, FLAT-as-SELL). Perf optimization without a correctness gate breeds these — any "perf optimize X" change MUST be followed by a look-ahead audit of the vectorized signal path before merge.

Source: odyssey-review deepfix session (Pattern 1, CRITICAL fixes 1-3).
