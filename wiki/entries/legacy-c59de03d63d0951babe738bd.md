---
title: Cross-cutting security primitives are public API in quantflow/common/,
  never private borrow-ins
mode: constraint
status: active
scope:
  - project
categories:
  - arch
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/architecture-constraints.md#L114
aliases:
  - legacy-c951475e0c280ef3:spec:S-legacy-7b834936
legacy:
  title: Cross-cutting security primitives are public API in quantflow/common/,
    never private borrow-ins
  readMode: required
  priority: high
  category: arch
  keywords: security-primitive,private-helper,common-module,public-api,choke-point
  type: other
  date: 2026-07-05
  sid: S-legacy-7b834936
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: Validation/auth choke points imported across layers must be public,
    not underscored module-private helpers
keywords:
  - security-primitive
  - private-helper
  - common-module
  - public-api
  - choke-point
---

### Cross-cutting security primitives are public API in quantflow/common/, never private borrow-ins

A security choke point (symbol validation, auth/CSRF policy) imported by 2+ modules MUST be a public (no underscore) function in a dedicated `quantflow/common/` (or `quantflow/web/security.py`) module. The underscore signals "module-private implementation detail" — the wrong contract for a security primitive imported across layers.

Anti-pattern: `_validate_symbol` defined private in `data/store.py` and lazy-imported via `from quantflow.data.store import _validate_symbol` inside methods of `data/fetcher.py` + `data/feature_store.py`; auth/CSRF middleware as private functions in the routing module `web/app.py`.

Why: (1) inconsistent audit surface — callers may re-implement instead of importing, bypassing the invariant; (2) the borrowing module's import breaks silently if the underscore form is renamed; (3) security review can't grep for a single public API.

Closing pattern: `quantflow/common/validators.py` exposes public `validate_symbol`/`validate_columns` + `SYMBOL_PATTERN`/`COLUMN_PATTERN`; `quantflow/web/security.py` exposes `same_origin_guard`/`_station_token`/`is_loopback_host`; `quantflow/common/redaction.py` exposes public `redact_secrets` (CWE-532 credential choke-point). Back-compat aliases kept at old sites only when tests import the underscored form.

**Web-layer XSS choke-point (ISS-UX-20260728, commit 4e32c24)**: the same single-audit-face discipline applies to `innerHTML` on the frontend — `quantflow/web/static/app.js` exposes `setHTML(node, html)` as the ONLY sanctioned `innerHTML` sink; `metricCard` string/label branches escape via `escapeHtml` before reaching `setHTML`. Static guard `tests/unit/test_innerhtml_choke_point.py` greps `app.js` source to assert `setHTML` exists + escape wrap (mirrors the `validate_symbol` single-audit-face pattern). Server/user-interpolated text MUST be pre-escaped — `setHTML` does not auto-escape (unlike `textContent`, which is the M4-safe path for non-HTML dynamic text, e.g. the bootstrap overlay retry button).

Source: odyssey-review security-fixes session (REV-005, REV-013).
