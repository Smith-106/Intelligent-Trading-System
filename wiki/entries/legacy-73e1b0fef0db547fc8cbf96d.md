---
title: Maestro plan artifact _meta allows only kind/schema/role/alias
mode: reference
status: active
scope:
  - project
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/knowhow/TIP-20260812-e50fecece36d4d41.md
aliases:
  - legacy-c951475e0c280ef3:knowhow:TIP-20260812-e50fecece36d4d41
legacy:
  title: Maestro plan artifact _meta allows only kind/schema/role/alias
  type: tip
  explicitId: tip-20260812-e50fecece36d4d41
  created: 2026-08-12T12:16:36.285Z
  keywords:
    - manual
    - promoted
  appliesToRepoIds:
    - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  summary: Promoted from run:20260812-002-plan
  lifecycleStatus: active
  related:
    - knowhow-doc-knowledge-hub
---

When producing Maestro plan/plan-check JSON under a Run outputs/ directory, `_meta` may only contain kind, schema, and optionally role/alias.

Unrecognized keys (timestamp, source, planning_mode, plan_type, session_id, run_id, checker, round, plan_run, sources, etc.) cause `maestro run check` to reject the artifact as invalid _meta and block required gates (e.g. Produce plan / Validate plan schema) even if the file exists on disk.

Put provenance/extra fields outside `_meta` (body-level keys such as check_meta or design_decisions). Canonical examples: findings use `{kind,schema,role}`; plan uses `{kind,schema,role,alias}`.

Symptom: warnings "Expected outputs/plan.json was not produced" despite the file existing, plus errors listing Unrecognized keys under _meta.
