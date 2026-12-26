---
title: flush_signals 引用交换是 CPython GIL 级别的原子操作，无需显式锁
mode: constraint
status: active
scope:
  - project
categories:
  - coding
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/coding-conventions.md#L195
  - phase-6-codereview
aliases:
  - legacy-c951475e0c280ef3:spec:S-20260731-c4n5
legacy:
  title: flush_signals 引用交换是 CPython GIL 级别的原子操作，无需显式锁
  category: coding
  related:
    - knowhow-doc-knowledge-hub
  type: spec
  keywords: flush-signals,GIL,原子操作,to-thread,emit-signal,线程安全
  date: 2026-07-31
  sid: S-20260731-c4n5
  sourceRef: phase-6-codereview
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: to_thread 工作线程的 emit_signal 与主协程的 flush_signals 之间依赖 GIL 原子性
keywords:
  - flush-signals
  - gil
  - 原子操作
  - to-thread
  - emit-signal
  - 线程安全
---

### flush_signals 引用交换的 GIL 原子性契约

`StrategyContext.flush_signals()` 使用引用交换模式：`signals, self._signals = self._signals, []`。这是一个单条字节码级别的赋值操作，在 CPython GIL 下是原子的。

**线程安全模型**：`on_bar` 经 `asyncio.to_thread` 在工作线程中执行，调用 `ctx.emit_signal(signal)` 向 `self._signals` 列表追加。主协程在 `to_thread` future 完成后调用 `ctx.flush_signals()` 清空列表。由于：
1. `list.append()` 在 CPython 下是单条字节码操作（GIL 原子）
2. `flush_signals` 的引用交换是单条赋值（GIL 原子）
3. `to_thread` 保证 `flush_signals` 在所有 worker 线程的 `emit_signal` 完成后才执行

因此无需显式锁（`threading.Lock`）。这是 CPython 特有的线程安全保证，不可移植到 PyPy/Jython。

**禁止修改**：不可将 `flush_signals` 改为 copy-then-clear（如 `signals = list(self._signals); self._signals.clear()`），这会丢失原子性（两步操作之间可能被 `emit_signal` 插入）。也不可添加显式锁（增加复杂度且无必要）。

落地：`quantflow/strategy/base.py` `StrategyContext.flush_signals`。测试：`tests/unit/test_m4_killswitch_threadflush.py` `TestFlushSignalsAtomic` + `TestConcurrentEmitSignal`（50 线程并发 emit + 双 context 隔离）。
