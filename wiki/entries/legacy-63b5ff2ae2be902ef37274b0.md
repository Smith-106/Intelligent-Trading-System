---
title: Session compact 4ce3d42c-1912-43be-82fb-428731ea0e4d
mode: reference
status: active
scope:
  - project
repositories:
  - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
sources:
  - legacy:legacy-c951475e0c280ef3:.workflow/knowhow/KNW-20260806-145651-session-compact-019fd662-ea0f-7f-4ce3d42c-1912-43.md
aliases:
  - legacy-c951475e0c280ef3:knowhow:KNW-20260806-145651-session-compact-019fd662-ea0f-7f-4ce3d42c-1912-43
legacy:
  title: Session compact 4ce3d42c-1912-43be-82fb-428731ea0e4d
  type: session
  created: 2026-08-06T14:56:51.525Z
  keywords:
    - session
    - compaction
    - checkpoint
    - todo
    - skill
  appliesToRepoIds:
    - 4df0e1f8-a4e6-4872-8eb3-857aef7909ed
  summary: Session compact checkpoint for 019fd662-ea0f-7f7b-801f-4ad3fae9205f
  lifecycleStatus: active
  related:
    - knowhow-doc-knowledge-hub
---

# Session Compact Checkpoint

## Checkpoint Metadata

- Session ID: `019fd662-ea0f-7f7b-801f-4ad3fae9205f`
- Checkpoint ID: `4ce3d42c-1912-43be-82fb-428731ea0e4d`
- Previous Checkpoint: `3755d8ff-ee8b-4577-9fb1-56621c7c42eb`
- Project Root: `C:\Users\niko\Desktop\智能交易系统`
- Compaction Entry: `dcfc986e`
- Tokens Before: 291088

## Session
- Session ID: 019fd662-ea0f-7f7b-801f-4ad3fae9205f
- Project Root: C:\Users\niko\Desktop\智能交易系统
- Current Objective: P2.2 环境准备 — 安装 CPU torch/transformers（后台进行），实现 FinGPT 生成式 LM 分支并验证；finish P2.2 收尾
- Last Action: 正在修复 TestFinGptBackend 测试失败（2 failed, 24 passed）——错误1=`load_model` 分步 import 后旧 mock 兼容问题（`types.SimpleNamespace' object is not callable` 在 `_analyze_generative`，错误2=`test_generative_model_name_selects_causal_lm` KeyError: 'cls'）
- Current Mode: act

## Execution Plan
1. [用户确认顺序：A2（002+003 生产安全）✅ → C1（30 天 paper 回放）✅ → C2（roadmap 规划）✅ → M3-P2.1 schema-only（✅ 全链完成）→ P2.3（✅）→ P2.2 环境准备（当前）]
2. [P2.2 环境：检测硬件（AMD Radeon 780M 核显，无 NVIDIA/CUDA）→ CPU torch 后台安装（bg-1-mshlnb5p）→ sentiment.py 生成式 LM 分支实现（进行中：2 测试待修）→ 真实模型冒烟（GPT-2 小模型）
3. [P2.2 收尾：roadmap/state 更新 + 冒烟结果登记]

## Progress
### Done
- [x] A2（ISS-20260803-002/003 生产接线）— 全量 2038 passed，提交 6257b7c + 9fbd33a
- [x] C1（30 天 paper 回放）— paper_replay.py + replay_paper_30d.py，修复 2 静默断链，全量 2041 passed，提交 7aded16
- [x] C2（roadmap 规划）— M5 登记 + P2.1 细化 + state.json 对齐，提交 a167fe3
- [x] M2 Phase 3 核验 — v0.1.3 Release 6 资产四源 digest 一致，提交后 M2 → completed
- [x] P2.1.1/3/4 — rd_agent.py discover_factors(df, schema: DatasetSchema|None) + CLI train-slice 边界 + schema.json 审计，提交 feat(ai) P2.1
- [x] P2.1.2 — DatasetSchema.splits（SegmentInfo fractional 布局）+ from_dataframe(splits=) + rd_agent 统一 train.n_bars，4 新守卫测试
- [x] P2.3 — sentiment.py reach 元数据 + _weighted_daily_mean 加权聚合，5 新测试；P2.1.2+P2.3 合并提交 feat(ai)（全量 2052 passed）
- [x] P2.2 环境检测：AMD Radeon 780M 核显（无 NVIDIA/CUDA）、无 torch/transformers → blocked-on-environment 登记
- [x] CPU torch 安装启动（bash_bg bg-1-mshlnb5p，pip install torch --index-url cpu，网络慢）
- [x] FinGPT 模型调研：CPU 可跑候选 = `rezacsedu/financial_sentiment_analysis_gpt2_model`（GPT-2 124M 生成式）或 `tsphua/modernbert-fingpt`（encoder）；官方 7B/13B LoRA 需 GPU/量化
- [x] sentiment.py 生成式 LM 分支实现：load_model 按 model_name 关键词（gpt2/gpt/fingpt/llama/qwen/mistral）分派 AutoModelForCausalLM vs AutoModelForSequenceClassification（分步 import 兼容旧 mock）；_analyze_generative 用 prompt + generate + 关键词解析（unparseable → NaN sentinel）
- [x] 新增 TestFinGptBackend 3 项测试（分支分派/标签解析/NaN fallback）— 但 2 项仍失败（见 In Progress）

### In Progress
- [ ] TestFinGptBackend 修复（tests/unit/test_sentiment.py，2 failed / 24 passed）：
  - `test_generative_model_name_selects_causal_lm`：KeyError 'cls' — fake transformers 的 AutoModelForCausalLM 传入 SimpleNamespace 后 `from transformers import AutoModelForCausalLM` 仍应工作？错误提示 `'types.SimpleNamespace' object is not callable` 出现在 `_analyze_generative`（line 144）——实际是 `self._tokenizer(...)` 调用时 tokenizer 是 SimpleNamespace（未实现 __call__）。修复方向：确认 load_model 分支是否真的走了 causal（KeyError 'cls' = loaded["cls"] 未设置 = FakeCausalModel.__init__ 未执行）
  - `test_generative_scoring_parses_label`：result 是 NaN — torch stub（SimpleNamespace(no_grad=...)）已加但 `_analyze_generative` 仍失败，错误 `'types.SimpleNamespace' object is not callable`（tokenizer __call__ 或 torch.no_grad 未正确 stub）。修复方向：确认 `monkeypatch.setitem(sys.modules, "torch", SimpleNamespace(no_grad=contextlib.nullcontext))` 是否在 `_analyze_generative` 执行前生效

### Blocked
- bg-1-mshlnb5p 后台 torch 安装（网络慢，pip install torch --index-url https://download.pytorch.org/whl/cpu，需等待完成）

## Active Skills
- maestro（SKILL.md at C:\Users\niko\.pi\agent\npm\node_modules\pi-maestro-flow\.pi\skills\maestro\SKILL.md）— 已加载；会话 20260806-iss-20260804-003-spot-perp 已 sealed，无活动 Run（知识 stage 需显式请求）
- todo 工具 — 激活中（revision 27）

## Goal State
- Current Goal: P2.2 环境准备（FinGPT 生成式 LM 分支 + CPU 推理验证）
- Status: 进行中（sentiment.py 分支已实现，2 项测试待修，torch 后台安装中）
- Acceptance Criteria (from roadmap): 模型加载路径（生成式 LM 分支）+ 微调脚本骨架（标注需 GPU）+ 自报基准接口；真实推理冒烟（小模型 CPU）
- Verification State: test_sentiment.py 24 passed / 2 failed；全量基线 2052 passed（P2.1.2+P2.3 提交后）

## Plan State
- Mode: act
- Status: empty（todo 驱动）
- Revision: 0
- Handoff: 无
- Reload Path: C:\Users\niko\.pi\workspaces\workspace-8f7ffd47\sessions\019fd662-ea0f-7f7b-801f-4ad3fae9205f-d2db2952\plans\current.md

## Todo State
### In Progress
- [#21] P2.2-环境：torch 安装 + 真实推理冒烟。torch 后台安装（bg-1-mshlnb5p）→ 装 transformers + datasets → 下载 GPT-2 小模型（rezacsedu/financial_sentiment_analysis_gpt2_model 或 distilgpt2）→ SentimentAnalyzer(model_name=小模型).load_model() → analyze_text 真实推理 → 验证生成式分支输出非 NaN 且标签可解析

### Pending
- [#22] P2.2-收尾：环境验证收尾 — roadmap/state 更新（P2.2 推理路径验证状态）；提交冒烟脚本或记录

### Blocked
- 无（torch 安装为后台任务，非阻塞代码测试）

### Recently Completed
- [#0-#20] spot-perp 验证、A2 生产接线、C1 回放、C2 roadmap、M2 核验、P2.1 全链、P2.3（各带测试与提交，见 Done）

## Working Files
- quantflow/strategy/sentiment.py（修改中）：`SentimentAnalyzer` — `__init__` 增 `_generative=False`；`load_model(device)` 分步 import（AutoTokenizer → 按 model_name 关键词分派 AutoModelForCausalLM（生成式）或 AutoModelForSequenceClassification）；`analyze_text(text, reach=None)` 校验 reach 后若 `_generative` 走 `_analyze_generative`；`_analyze_generative(text)` 用 prompt（"Classify the sentiment of this financial news..."）+ `model.generate(max_new_tokens=8, do_sample=False, pad_token_id=50256)` + tokenizer.decode + 关键词 one-hot 解析（positive/negative/neutral），unparseable/异常 → `_ERROR_SENTINEL`（NaN）；`analyze_batch(texts, reaches=None)`（zip strict）；`sentiment_score(text, reach=None)`；`compute_sentiment_factor(news_df)` 支持 reach 列 → `_weighted_daily_mean`；`_weighted_daily_mean(frame, reach_col="reach")`
- tests/unit/test_sentiment.py（修改中）：原 TestSentimentAnalyzer（13 项）+ TestReachPropagationBreadth（5 项，P2.3）+ TestFinGptBackend（3 项新增：test_generative_model_name_selects_causal_lm / test_generative_scoring_parses_label / test_generative_unparseable_output_returns_nan）
- quantflow/common/schema_exposure.py（已完成）：SegmentInfo + DatasetSchema.splits + from_dataframe(splits=) + to_dict 含 splits
- quantflow/strategy/rd_agent.py（已完成）：discover_factors(df, schema: DatasetSchema|None) + _run_rdagent_cli train-slice（用 schema.splits train.n_bars，回退 TRAIN_FRACTION=0.7）+ schema.json 审计
- quantflow/data/schema_exposure.py（已删，重复实现；原实现位于 quantflow/common/schema_exposure.py）
- .workflow/roadmap.md（已完成 P2.1.2/P2.3 → completed、P2.2 → blocked-on-environment 登记；待 P2.2 收尾后更新推理验证状态）
- scripts/replay_paper_30d.py / quantflow/strategy/research/paper_replay.py（C1，已完成）
- quantflow/strategy/engine.py / quantflow/execution/engine.py（A2，已完成）

## Reference Documents
- spec:project:architecture-constraints-009（schema-only 防泄漏 arch 约束，已 load）
- issue-ISS-20260722-003（P2.1 定义：common/schema_exposure.py + rd_agent discover_factors 签名）
- .workflow/roadmap.md（M1-M5 + M3-P2 状态权威源；P2.1.2/P2.3 completed、P2.2 blocked-on-environment、P2.2 FinGPT 目标：rezacsedu GPT-2 小模型 CPU 候选）
- spec:project:learnings-012（scoping 前先 probe 目标状态——教训已验证）
- .workflow/issues/issues.jsonl（ISS-20260803-002/003 resolved；字节级安全更新模式）

## Decisions
- **[P2.2 环境边界]**：本机 AMD 核显（无 NVIDIA/CUDA）→ CUDA 微调不可行；CPU torch/transformers 可装（Python 3.14 + torch 2.13.0）→ 交付生成式 LM 接口分支 + CPU 推理冒烟；微调脚本骨架标注需 GPU
- **[FinGPT 模型选择]**：CPU 可跑 = `rezacsedu/financial_sentiment_analysis_gpt2_model`（GPT-2 124M 生成式）或 `tsphua/modernbert-fingpt`；官方 7B/13B LoRA 需 GPU/量化
- **[生成式评分设计]**：标签 prompt + generate + 关键词 one-hot 解析；unparseable → NaN sentinel（ISS-040 契约，fail-closed）
- **[load_model 分步 import]**：AutoTokenizer 先 import，生成式/分类分支各自 import AutoModelForCausalLM / AutoModelForSequenceClassification——旧 mock（只 mock SequenceClassification）不破坏
- **[P2.1 纠错]**：曾重复实现 data/schema_exposure.py + 覆盖原 test_schema_exposure.py → 已恢复原文件/删除重复（learnings-012 教训）

## Constraints & Preferences
- 不写无法验证的代码（无 GPU/torch 时宁可登记环境阻塞）
- 全量测试覆盖后再提交；mypy/ruff clean 强制
- 提交中文描述；issues.jsonl 不能整文件重编码（字节级安全更新）
- pytest Windows 临时目录：需 `mkdir -p .pytest_tmp` + `PYTEST_DEBUG_TEMPROOT`
- config 优先级：命令行 > 环境变量 > YAML 默认值（C2）
- data/paper_replay/、data/spot_perp_real/、.pytest_tmp/ 已 gitignore
- CLI 集成外部工具前先跑 --help 确认参数（不假设外部契约）

## Dependencies
- Runtime: Python 3.14.6（mise）、pytest 9.0.3
- 外部: OKX ccxt（网络，偶发瞬断）；pytorch CPU wheel（下载慢，SSL 瞬断需重试——bg-1-mshlnb5p 后台安装中）
- 待装: transformers、datasets（torch 完成后续装）
- 库: pandas/numpy/duckdb/ruff/mypy

## Changes Made
- 已提交（本会话）：M2 核验 docs、feat(ai) P2.1 接线、docs(roadmap) P2.1 状态、feat(ai) P2.1.2+P2.3、docs(roadmap) P2.1.2/P2.3 + P2.2 blocked（均在之前）
- 未提交（当前工作区）：quantflow/strategy/sentiment.py（生成式分支）、tests/unit/test_sentiment.py（TestFinGptBackend）— 2 测试待修
- 后台任务：bg-1-mshlnb5p（CPU torch 安装）

## Critical Context
- **TestFinGptBackend 2 项失败根因**（当前阻断点）：
  1. `test_generative_scoring_parses_label`：`_analyze_generative` 内 `self._tokenizer(...)` 调用时 SimpleNamespace 无 `__call__` → TypeError → except → NaN。测试已设 `analyzer._tokenizer = SimpleNamespace(__call__=...)`，但错误在 `torch.no_grad()` 或 tokenizer 调用链——需确认 torch stub（`monkeypatch.setitem(sys.modules, "torch", SimpleNamespace(no_grad=contextlib.nullcontext))`）在 `_analyze_generative` 前生效且 FakeModel.generate 返回 `[np.array([1,2,3,9])]` 可索引
  2. `test_generative_model_name_selects_causal_lm`：`loaded["cls"]` KeyError = FakeCausalModel.__init__ 未执行 = load_model 的因果分支未触发。可能：SimpleNamespace 的 `AutoModelForCausalLM=FakeCausalModel` 传给 `from transformers import AutoModelForCausalLM` 时 import 失败（SimpleNamespace 非模块）？——mock setitem 的是 sys.modules["transformers"]=SimpleNamespace，但代码 `from transformers import AutoModelForCausalLM` 需要真正模块。修复：用 ModuleType 建模块对象（如 test_load_model_success 的做法：`transformers = ModuleType("transformers"); transformers.AutoModelForCausalLM = FakeCausalModel; transformers.AutoTokenizer = ...; monkeypatch.setitem(sys.modules, "transformers", transformers)`）
- **torch 安装后台**：bg-1-mshlnb5p 运行中；完成通知后装 transformers+datasets
- **P2.2 收尾待办**：真实模型冒烟（GPT-2 小模型）→ 结果登记 roadmap/state
- **现有 test_sentiment.py 模式**：test_load_model_success_sets_runtime_objects 用 `ModuleType("transformers")` 建假模块 + monkeypatch.setitem(sys.modules)——新测试应沿用此模式，避免 SimpleNamespace 陷阱

## Pending
1. 修复 TestFinGptBackend 2 项失败（用 ModuleType 建假 transformers 模块，替代 SimpleNamespace；确认 torch stub 生效）
2. 跑 tests/unit/test_sentiment.py 全绿后 ruff/mypy
3. 检查 bg-1-mshlnb5p torch 安装状态（bash_bg action=status jobId=bg-1-mshlnb5p）
4. torch 完成 → pip install transformers datasets → 下载 GPT-2 小模型 → 真实推理冒烟（load_model + analyze_text 非 NaN）
5. 冒烟成功后提交（feat(ai): P2.2 FinGPT 生成式后端 + 环境验证）+ roadmap/state 更新

## Compaction Lineage
- Current Checkpoint: 4ce3d42c-1912-43be-82fb-428731ea0e4d
- Previous Checkpoint: 3755d8ff-ee8b-4577-9fb1-56621c7c42eb
- Inherited References: 全部 Working/Reference 文档（spot-perp 数据、maestro run report、schema_exposure、rd_agent、paper_replay 等）
- Added References: 无新增路径（sentiment.py / test_sentiment.py 已在列表）
- Superseded References: quantflow/data/schema_exposure.py（已删，重复实现——replace 由 quantflow/common/schema_exposure.py 承担）

## Reference Lineage

- `.workflow/roadmap.md` — modified, active, 4ce3d42c-1912-43be-82fb-428731ea0e4d → 4ce3d42c-1912-43be-82fb-428731ea0e4d
- `.workflow/sessions/20260806-iss-20260804-003-spot-perp/runs/20260806-001-implement/report.md` — modified, active, 3755d8ff-ee8b-4577-9fb1-56621c7c42eb → 3755d8ff-ee8b-4577-9fb1-56621c7c42eb
- `C:\Users\niko\Desktop\智能交易系统\.workflow\knowhow\KNW-20260806-114636-session-compact-019fd662-ea0f-7f-3755d8ff-ee8b-45.md` — read, active, 4ce3d42c-1912-43be-82fb-428731ea0e4d → 4ce3d42c-1912-43be-82fb-428731ea0e4d
- `data/spot_perp_real/knowhow-okx-meta-endpoints.md` — modified, active, 3755d8ff-ee8b-4577-9fb1-56621c7c42eb → 3755d8ff-ee8b-4577-9fb1-56621c7c42eb
- `data/spot_perp_real/knowhow-spot-perp-validation.md` — modified, active, 3755d8ff-ee8b-4577-9fb1-56621c7c42eb → 3755d8ff-ee8b-4577-9fb1-56621c7c42eb
- `quantflow/cli/main.py` — read, active, 3755d8ff-ee8b-4577-9fb1-56621c7c42eb → 3755d8ff-ee8b-4577-9fb1-56621c7c42eb
- `quantflow/common/schema_exposure.py` — modified, active, 4ce3d42c-1912-43be-82fb-428731ea0e4d → 4ce3d42c-1912-43be-82fb-428731ea0e4d
- `quantflow/config/strategies/spot_perp_arb.yaml` — read, active, 3755d8ff-ee8b-4577-9fb1-56621c7c42eb → 3755d8ff-ee8b-4577-9fb1-56621c7c42eb
- `quantflow/data/fetcher.py` — read, active, 3755d8ff-ee8b-4577-9fb1-56621c7c42eb → 3755d8ff-ee8b-4577-9fb1-56621c7c42eb
- `quantflow/data/market_meta_fetcher.py` — modified, active, 3755d8ff-ee8b-4577-9fb1-56621c7c42eb → 3755d8ff-ee8b-4577-9fb1-56621c7c42eb
- `quantflow/data/schema_exposure.py` — modified, active, 4ce3d42c-1912-43be-82fb-428731ea0e4d → 4ce3d42c-1912-43be-82fb-428731ea0e4d
- `quantflow/data/store.py` — read, active, 3755d8ff-ee8b-4577-9fb1-56621c7c42eb → 3755d8ff-ee8b-4577-9fb1-56621c7c42eb
- `quantflow/execution/engine.py` — modified, active, 3755d8ff-ee8b-4577-9fb1-56621c7c42eb → 4ce3d42c-1912-43be-82fb-428731ea0e4d
- `quantflow/strategy/engine.py` — modified, active, 3755d8ff-ee8b-4577-9fb1-56621c7c42eb → 4ce3d42c-1912-43be-82fb-428731ea0e4d
- `quantflow/strategy/rd_agent.py` — modified, active, 4ce3d42c-1912-43be-82fb-428731ea0e4d → 4ce3d42c-1912-43be-82fb-428731ea0e4d
- `quantflow/strategy/research/backtest.py` — read, active, 3755d8ff-ee8b-4577-9fb1-56621c7c42eb → 3755d8ff-ee8b-4577-9fb1-56621c7c42eb
- `quantflow/strategy/research/paper_replay.py` — modified, active, 4ce3d42c-1912-43be-82fb-428731ea0e4d → 4ce3d42c-1912-43be-82fb-428731ea0e4d
- `quantflow/strategy/research/spot_perp_sim.py` — modified, active, 3755d8ff-ee8b-4577-9fb1-56621c7c42eb → 3755d8ff-ee8b-4577-9fb1-56621c7c42eb
- `quantflow/strategy/sentiment.py` — modified, active, 4ce3d42c-1912-43be-82fb-428731ea0e4d → 4ce3d42c-1912-43be-82fb-428731ea0e4d
- `quantflow/strategy/templates/spot_perp_arb.py` — read, active, 3755d8ff-ee8b-4577-9fb1-56621c7c42eb → 3755d8ff-ee8b-4577-9fb1-56621c7c42eb
- `quantflow/strategy/validation/cpcv.py` — read, active, 3755d8ff-ee8b-4577-9fb1-56621c7c42eb → 3755d8ff-ee8b-4577-9fb1-56621c7c42eb
- `quantflow/strategy/validation/gate.py` — read, active, 3755d8ff-ee8b-4577-9fb1-56621c7c42eb → 3755d8ff-ee8b-4577-9fb1-56621c7c42eb
- `quantflow/strategy/validation/wfo.py` — read, active, 3755d8ff-ee8b-4577-9fb1-56621c7c42eb → 3755d8ff-ee8b-4577-9fb1-56621c7c42eb
- `scripts/build_spot_perp_dataset.py` — modified, active, 3755d8ff-ee8b-4577-9fb1-56621c7c42eb → 3755d8ff-ee8b-4577-9fb1-56621c7c42eb
- `scripts/download_spot_perp_data.py` — modified, active, 3755d8ff-ee8b-4577-9fb1-56621c7c42eb → 3755d8ff-ee8b-4577-9fb1-56621c7c42eb
- `scripts/replay_paper_30d.py` — modified, active, 4ce3d42c-1912-43be-82fb-428731ea0e4d → 4ce3d42c-1912-43be-82fb-428731ea0e4d
- `scripts/replay_paper_f4f5.py` — modified, active, 4ce3d42c-1912-43be-82fb-428731ea0e4d → 4ce3d42c-1912-43be-82fb-428731ea0e4d
- `scripts/verify_s4_pipeline.py` — read, active, 3755d8ff-ee8b-4577-9fb1-56621c7c42eb → 3755d8ff-ee8b-4577-9fb1-56621c7c42eb
- `scripts/verify_spot_perp_real.py` — modified, active, 3755d8ff-ee8b-4577-9fb1-56621c7c42eb → 3755d8ff-ee8b-4577-9fb1-56621c7c42eb
- `tests/integration/test_meta_backfill.py` — modified, active, 4ce3d42c-1912-43be-82fb-428731ea0e4d → 4ce3d42c-1912-43be-82fb-428731ea0e4d
- `tests/integration/test_reconciliation_wiring.py` — modified, active, 4ce3d42c-1912-43be-82fb-428731ea0e4d → 4ce3d42c-1912-43be-82fb-428731ea0e4d
- `tests/unit/test_exchange_health_wiring.py` — modified, active, 4ce3d42c-1912-43be-82fb-428731ea0e4d → 4ce3d42c-1912-43be-82fb-428731ea0e4d
- `tests/unit/test_execution_engine_extra.py` — modified, active, 4ce3d42c-1912-43be-82fb-428731ea0e4d → 4ce3d42c-1912-43be-82fb-428731ea0e4d
- `tests/unit/test_market_meta_fetcher.py` — modified, active, 3755d8ff-ee8b-4577-9fb1-56621c7c42eb → 3755d8ff-ee8b-4577-9fb1-56621c7c42eb
- `tests/unit/test_paper_replay.py` — modified, active, 4ce3d42c-1912-43be-82fb-428731ea0e4d → 4ce3d42c-1912-43be-82fb-428731ea0e4d
- `tests/unit/test_reconciliation_engine.py` — read, active, 4ce3d42c-1912-43be-82fb-428731ea0e4d → 4ce3d42c-1912-43be-82fb-428731ea0e4d
- `tests/unit/test_schema_exposure.py` — modified, active, 4ce3d42c-1912-43be-82fb-428731ea0e4d → 4ce3d42c-1912-43be-82fb-428731ea0e4d
- `tests/unit/test_spot_perp_arb.py` — read, active, 3755d8ff-ee8b-4577-9fb1-56621c7c42eb → 3755d8ff-ee8b-4577-9fb1-56621c7c42eb
- `tests/unit/test_spot_perp_sim.py` — modified, active, 3755d8ff-ee8b-4577-9fb1-56621c7c42eb → 3755d8ff-ee8b-4577-9fb1-56621c7c42eb
