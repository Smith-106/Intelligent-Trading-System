---
title: Launch-time safety guards live at the bind boundary, documented in the
  constructor docstring
mode: constraint
status: active
scope:
  - project
categories:
  - arch
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/architecture-constraints.md#L130
aliases:
  - legacy-c951475e0c280ef3:spec:S-legacy-62fb9b81
legacy:
  title: Launch-time safety guards live at the bind boundary, documented in the
    constructor docstring
  readMode: required
  priority: high
  category: arch
  keywords: launch-guard,bind-boundary,create-app,run-station,fail-closed
  type: other
  date: 2026-07-05
  sid: S-legacy-62fb9b81
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: When a fail-closed guard depends on a bind-time param, keep it at
    the launcher; document the contract in the app-constructor docstring
keywords:
  - launch-guard
  - bind-boundary
  - create-app
  - run-station
  - fail-closed
---

### Launch-time safety guards live at the bind boundary, documented in the constructor docstring

When a fail-closed launch guard (e.g. "non-loopback bind requires an auth token") depends on a parameter the app constructor does NOT receive (the bind `host`), keep the guard at the bind boundary (`run_station`) — the only entry point that knows the host. Do NOT force the parameter into the constructor to "share" the guard: that breaks the test harness, which calls `create_app()` directly and assumes a loopback-equivalent threat model.

Contract: the app-constructor docstring MUST state that the guard is enforced at the bind boundary and why (host is not a constructor param). The guard logic itself should be a reusable helper (e.g. `is_loopback_host(host)` + `_station_token()`) callable from the launcher, not inlined.

Closing pattern: `web/app.py` `run_station` enforces `if not is_loopback_host(host) and not _station_token(): raise RuntimeError(...)`; `create_app` docstring documents the contract. Tests construct `create_app()` directly (host-agnostic).

Source: odyssey-review security-fixes session (REV-006).
