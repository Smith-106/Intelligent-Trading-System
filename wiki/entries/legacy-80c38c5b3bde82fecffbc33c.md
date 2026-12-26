---
title: "E712 on pandas/numpy bools: use bool(x), never accept the `is True` autofix"
mode: constraint
status: active
scope:
  - project
categories:
  - debug
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/debug-notes.md#L30
aliases:
  - legacy-c951475e0c280ef3:spec:S-legacy-c8490c16
legacy:
  title: "E712 on pandas/numpy bools: use bool(x), never accept the `is True` autofix"
  readMode: optional
  priority: medium
  category: debug
  keywords: e712,ruff,autofix,pandas,numpy,bool
  related:
    - knowhow-doc-knowledge-hub
  type: spec
  date: 2026-07-05
  sid: S-legacy-c8490c16
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: ruff E712 unsafe autofix rewrites ==True to is True, which is False
    for np.bool_ — silently weakens assertions
keywords:
  - e712
  - ruff
  - autofix
  - pandas
  - numpy
  - bool
---

### E712 on pandas/numpy bools: use bool(x), never accept the `is True` autofix

ruff E712 flags `x == True`. Its **unsafe** autofix rewrites to `x is True`. For `numpy.bool_` / pandas scalars, `np.bool_(True) is True` evaluates to `False` (identity comparison against the singleton `True`), so the autofix **silently weakens the assertion** — the test starts passing for the wrong reason, or passes when it should fail.

Fix: for each E712 hit on a pandas/numpy scalar, replace `assert x == True` with `assert bool(x)` (and `== False` → `assert not bool(x)`). Never accept the `is True` / `is False` autofix on data-adjacent code without a manual check.

Why the obvious fix fails: `is True` is the lint-tool's suggested rewrite and looks correct, but identity comparison against the singleton `True` is `False` for numpy bools — a subtle semantic break that tests won't catch (they pass either way).

Detection: review every E712 hit in `tests/unit/test_*.py` that touches pandas DataFrames / numpy arrays / `.iloc` / `.loc` before accepting autofix.

Source: odyssey-debug ci-ruff-breakage session (P2, manual fix in test_runtime_extra.py).
