---
title: Redis 依赖必须有 in-memory fallback 降级路径
mode: constraint
status: active
scope:
  - project
categories:
  - arch
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/specs/architecture-constraints.md#L290
  - harvest:ralph-v2-20260802-220000
aliases:
  - legacy-c951475e0c280ef3:spec:S-20260802-redis-fallback
legacy:
  title: Redis 依赖必须有 in-memory fallback 降级路径
  readMode: required
  priority: high
  category: arch
  keywords: redis,fallback,degraded-mode,in-memory,graceful-degradation,state-store,dq-monitor
  type: other
  date: 2026-08-02
  sid: S-20260802-redis-fallback
  sourceRef: harvest:ralph-v2-20260802-220000
  appliesToRepoIds: 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  description: 任何依赖 Redis 的运行时组件必须实现透明降级到进程内存储，确保 Redis 不可用时核心功能不中断
keywords:
  - redis
  - fallback
  - degraded-mode
  - in-memory
  - graceful-degradation
  - state-store
  - dq-monitor
---

### Redis 依赖必须有 in-memory fallback 降级路径

**规则**: 任何依赖 Redis 的运行时组件（DQ Monitor、Feature Store 等）必须实现透明降级到进程内存储（InMemoryStateStore 模式），确保 Redis 不可用时核心功能不中断。

**实现模式**:
1. `_state_get(key)` / `_state_set(key, value)` 封装所有 Redis 操作
2. Redis 异常时调用 `_enter_degraded_mode(reason)` 切换标志（仅日志一次）
3. `is_degraded` 属性暴露当前状态供监控查询
4. 降级后状态为进程本地，不保证跨进程一致性（已知限制，需文档声明）

**约束**:
- 降级切换 MUST 为单向（不自动恢复，避免 flapping）
- 降级事件 MUST 记录 WARNING 日志（仅一次）
- 配置 `use_in_memory_fallback=True`（默认）启用；`=False` 时 Redis 失败返回 None

落地：`quantflow/data/dq_monitor.py` InMemoryStateStore + _state_get/_state_set。测试：`tests/unit/test_dq_monitor_fallback.py` 14 测试。
