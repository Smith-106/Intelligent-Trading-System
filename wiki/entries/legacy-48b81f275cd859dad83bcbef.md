---
title: Credential redaction choke-point + fail-closed re-raise ordering (REG-1)
mode: constraint
status: active
scope:
  - project
categories:
  - coding
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/coding-conventions.md#L187
  - main@f6021c0
aliases:
  - legacy-c951475e0c280ef3:spec:S-20260728-q1ha
legacy:
  title: Credential redaction choke-point + fail-closed re-raise ordering (REG-1)
  category: coding
  related:
    - knowhow-doc-knowledge-hub
  type: spec
  keywords: credential-redaction,cwe-532,redact-secrets,fail-closed,typer-badparameter,reg-1,cli,choke-point
  date: 2026-07-28
  sid: S-20260728-q1ha
  sourceRef: main@f6021c0
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: redact_secrets 公开 choke-point + typer.BadParameter 在 except Exception 前 raise
keywords:
  - credential-redaction
  - cwe-532
  - redact-secrets
  - fail-closed
  - typer-badparameter
  - reg-1
  - cli
  - choke-point
---

### Credential redaction choke-point + fail-closed re-raise ordering (REG-1)

所有面向用户/日志/快照的异常字符串经 common/redaction.py redact_secrets() 脱敏（CWE-532）；redact_secrets 是公开 API（非 _redact），对齐 arch security-primitive 公开契约。CLI except Exception 路径必经 redact_secrets(str(e)) 再输出。FAIL-CLOSED 例外：配置校验类错误（typer.BadParameter / 缺 env vars / click.ClickException）须在通用 except Exception 前 except: raise 传播到框架 exit handler（非零 exit + usage message），不可被 redact 吞成 exit 0。这是 fail-silent antipattern（S-20260724-elsu）的 CLI analog — exit 0 是合法 success 值，不可复用为错误路径返回。范本：cli/main.py run _run_session（H3 模块级 import redact_secrets + REG-1 加 except typer.BadParameter: raise 在 except Exception 前，commit 4e32c24+74b83d1）。
