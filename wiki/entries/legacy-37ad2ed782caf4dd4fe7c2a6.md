---
title: async 测试方法必须添加 @pytest.mark.asyncio 装饰器
mode: constraint
status: active
scope:
  - project
categories:
  - test
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/test-conventions.md#L63
  - phase-6-codereview
aliases:
  - legacy-c951475e0c280ef3:spec:S-20260731-a7k2
legacy:
  title: async 测试方法必须添加 @pytest.mark.asyncio 装饰器
  readMode: required
  priority: high
  category: test
  keywords: asyncio,装饰器,async,pytest-asyncio,false-negative
  related:
    - knowhow-doc-knowledge-hub
  type: spec
  date: 2026-07-31
  sid: S-20260731-a7k2
  sourceRef: phase-6-codereview
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: 类中 async def test_* 缺少装饰器会被跳过导致 false negative
keywords:
  - asyncio
  - 装饰器
  - async
  - pytest-asyncio
  - false-negative
---

### async 测试方法必须添加 @pytest.mark.asyncio 装饰器

所有定义在 class 中的 `async def test_*` 方法必须显式添加 `@pytest.mark.asyncio` 装饰器。缺少装饰器时 pytest-asyncio 会跳过该测试（或将其当作同步函数执行而不 await），导致测试显示 passed 但实际未执行——这是 false negative，比显式失败更危险。

**注意**: `pyproject.toml` 的 `asyncio_mode = "auto"` 仅对**模块级** async 函数自动生效。类方法中的 `async def` 仍需显式装饰器。Phase 6 CodeReview (Ryan) 在 `test_m4_killswitch_threadflush.py` 中发现 3 个缺失装饰器的 Critical Issue，已修复。

**守卫**: ruff 规则 `RUF100` + 手动 grep `async def test_` 后检查上方是否有 `@pytest.mark.asyncio`。新增 async 测试时立即添加装饰器。
