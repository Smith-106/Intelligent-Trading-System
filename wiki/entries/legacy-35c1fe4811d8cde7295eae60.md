---
title: pending_observed is not auto-promote queue
mode: reference
status: active
scope:
  - project
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/knowhow/TIP-20260811-f1a9176159e67f41.md
aliases:
  - legacy-c951475e0c280ef3:knowhow:TIP-20260811-f1a9176159e67f41
legacy:
  title: pending_observed is not auto-promote queue
  type: tip
  explicitId: tip-20260811-f1a9176159e67f41
  created: 2026-08-11T10:58:20.491Z
  keywords:
    - manual
    - promoted
  appliesToRepoIds:
    - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  summary: Promoted from session:20260811-kb-maint-20260811-105226,
    docs/research/knowledge-maintenance-20260811.md:1,
    .workflow/knowhow/TIP-20260811-knowledge-pending-observed-not-auto-promote.md:1
  lifecycleStatus: active
  related:
    - knowhow-doc-knowledge-hub
---

---
title: "Pipeline pending_observed is not auto-promote queue"
type: document
tags: [knowledge, promote, wiki, tip]
status: active
related:
  - knowhow-doc-knowledge-hub
  - knowhow-tip-20260810-wiki-kg-false-positive-broken-links
---

# Pipeline pending_observed is not auto-promote queue

## Symptom

`maestro knowledge audit` may report large `pipeline.pending_observed` (hundreds) while recent sealed sessions show **all candidates promoted** via `maestro knowledge review <session>`.

## Cause

- Session ledgers retain historical `status=pending` rows, including duplicates and session-local decisions that never received promote receipts.
- Audit `pending_corroborated` can be **0** while `pending_observed` is large — only corroborated / reviewed items are safe to promote.
- Soft-prune plan may be empty when there is nothing **safe** to auto-apply (`--prune` yields no plan).

## Policy

1. For each **recent sealed** session: `maestro knowledge review <id>` → promote only `pending` with unique durable intent via `promote --resolve --as unique`.
2. Do **not** mass-promote old sessions’ pending blobs without human adjudication.
3. Prefer staging new durable knowhow/spec over replaying uncorroborated historical KDC rows.
4. Wiki `brokenLinks` for `..` / `\"overview\"` remain known false positives (do not rewrite sealed session JSON).

## Commands

```bash
maestro knowledge audit --scope all --json
maestro knowledge review <session-id> --json
maestro knowledge promote <session-id> --resolve <KDC-...> --as unique --reason "..."
maestro wiki health
maestro kg sync --json
maestro kg health --json
```
