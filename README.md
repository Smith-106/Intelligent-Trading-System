# QuantFlow

> 当前版本 **v1.0.0**（QuantFlow v1.0.0 GA · 前端 Station v1.0.0）— 详见 [docs/release/v1.0.0/release-notes.md](docs/release/v1.0.0/release-notes.md)

个人 Crypto 量化交易系统 — 从策略研究到实盘交易的完整闭环。

> 🏆 **覆盖率 100/100**：`quantflow/**` 行覆盖 100% + 分支覆盖 100%（25,597 stmts / 7,238 branches 全 0 缺失），3,761 tests passed，`branch = true` + `fail_under = 100` 双门禁生效

## 产品定位（先读）

**个人 / 小团队 Crypto 中低频 · paper-first · 验证门驱动的研究 OS（OKX）。**

| 是 | 不是 |
|----|------|
| 防过拟合研究 → GO/NO-GO → paper 日课 | 机构 OEMS / 多所 HFT 平台 |
| 成本保真（fee×slip 网格强制） | SaaS 跟单 / 手机托管 bot |
| 共享账本 multi-symbol + 可选 symbol-level RP | 以 GitHub stars 定义成功 |
| paper↔live 路径语义一致 | 回测与 paper 字节级等价承诺 |

**明确非目标**：Rust 执行内核重写、做市、机构级 OMS、默认开启组合优化（`default.yaml` 中 `portfolio_optimization.enabled=false`）。

**路径 A / B（勿混比）**

| 路径 | 命令 | nested 方向门 | 用途 |
|------|------|---------------|------|
| A 日常 paper | `quantflow run --mode paper …` | 否 | 日课观察 |
| B 研究 GO | `python scripts/research/run_baseline0.py` | 是 | 与 `gate.json` 对齐 |

无密钥可复现入口：[docs/demo/](docs/demo/) · `python scripts/demo_public_pack.py --check`  
独立公开文档仓（Apache-2.0）：[Smith-106/quantflow-docs-demo](https://github.com/Smith-106/quantflow-docs-demo) · 本地 Maestro wiki health **100/100**（0 broken / 0 orphans）

## 特性

- **全链路覆盖**：数据获取 → 指标计算 → 策略回测 → 防过拟合验证 → 模拟盘 → 实盘
- **防过拟合**：CPCV 组合交叉验证 + DSR 稳定性 + PBO 过拟合概率 + WFO 滚动前进 + GO/NO-GO 门
- **风控完备**：半 Kelly 仓位 + VaR/CVaR + 回撤熔断 + 不可绕过 L5 `PreTradeHardGuard` 网关硬风控 + 四级优雅降级（`DegradationTier`）+ 可重试状态机 Kill Switch（实盘模式强制启用）
- **确定性内核 & WAL OMS**：`Clock` / 确定性重放 + SQLite WAL 预写订单日志 + 9 字段 SHA-256 哈希链审计 + 断线对账保护
- **事件驱动 & 零 Shim 六层架构**：自建 `TradingSession`（`quantflow/trading/session.py`），严格 AST `LAYER_RANK` 单向依赖门禁
- **单一特征管道 & PIT 契约**：`CanonicalFeaturePipeline` 单 DAG + 21 经典核心与扩展指标 + 6 个 Elliott Wave 注册名 + 因果滚动 MAD 清洗 + 规范 `OpenInterestRecord`
- **防过拟合与诚实统计门**：哈希链 SQLite `TrialLedger`（零抽屉效应）+ 逐期 DSR / MinTRL / CSCV-PBO / Purged-WFO + `Model-5` 净超额 + 4 分量 Implementation Shortfall + 4-Stage `PromotionGateFSM`
- **AI 增强与漂移自愈**：Meta-Labeling + FinBERT 情绪分析 + 签名 `ModelArtifact`（SHA-256 + DAG 哈希）+ 差异化 `DriftMonitor`（PSI/KS/Wasserstein/Label-Shift/Concept-Drift 自动降仓/回退确定性基线）+ Google ML Test Score 28 项门禁（7.0/7.0）
- **QuantFlow Station v1.0.0**：React 19 + Vite + TypeScript 现代前端 + aiohttp 业务后端，25 个 REST/SSE API 端点，OpenAPI→TS 单源契约（73 schemas），零 `unsafe-inline` 严格 CSP + WCAG 28/28 对比度门 + What-If 试算 + 滚动 30 日人机 Override Rate 与 SRE Error Budget / RTS 6 治理快照
- **对账引擎**：持仓漂移检测 + 孤儿订单发现 + 哈希链审计日志 + 会话崩溃恢复（Checkpoint v2 + WAL）
- **数据质量**：实时数据流健康监控 + 进程内 TTLCache 与 SQLite WAL 轻量持久化（已于 v0.12.0 退役未使用的 Redis 容器税）
- **交易所健康**：单交易所滞回熔断器（`min_samples` 保护 + `CANCEL_ONLY` / `HALF_OPEN` 探活恢复）
- **多源数据**：OKX + Binance Archive + Bybit V5 三所接入；Funding Rate / Open Interest 元数据采集（自限频 + 指数退避）；交易所后缀分区隔离（`BTC_USDT-OKX` / `-BINANCE` / `-BYBIT`）+ 读侧解析层自动优先干净源
- **智能告警**：ISA-18.2 理性化告警路由（15 类别 × 4 优先级 + 滑动窗口去重 + 24×7 99.99% 多窗烧蚀率 SLO + 本地环回 Alertmanager）
- **配置驱动**：策略参数、风控规则、交易对全部 YAML 管理，`ConfigDict(extra="forbid")` 严格配置校验
- **多 Symbol 组合**：共享账本 multi-symbol 回放 + **symbol-level 周期再平衡 Risk Parity**（WFO OOS 验证）
- **覆盖率 100/100（v1.0.0）**：`quantflow/**` 行+分支双 100%（25,597 stmts / 7,238 branches），`branch = true` + `fail_under = 100` 门禁，3,761 tests，`mypy quantflow tests` 496 文件零报错

## 架构

```
┌──────────────────────────────────────────────────────────┐
│  L6 监控运维  Grafana / Prometheus / Alertmanager / TG   │
├──────────────────────────────────────────────────────────┤
│  L5 交易执行  OKX / Paper / PreTradeHardGuard / WAL / KS │
├──────────────────────────────────────────────────────────┤
│  L4 信号风控  信号生成 / 风控引擎 / 仓位与组合预算       │
├──────────────────────────────────────────────────────────┤
│  L3 策略研发  回测(MtM/IS) / 优化 / TrialLedger / 漂移   │
├──────────────────────────────────────────────────────────┤
│  L2 指标因子  CanonicalFeaturePipeline / 经典+扩展 / 波浪 │
├──────────────────────────────────────────────────────────┤
│  L1 数据层    CCXT / DuckDB 2.0 + Parquet / PIT 清洗     │
└──────────────────────────────────────────────────────────┘

横切层：common（公共模型/时钟/事件总线/严格配置/脱敏/审计契约）
组合根：trading（TradingSession / PaperReplay）
表现层：cli（Typer CLI）· web（QuantFlow Station）
```

> 层间单向依赖（低层不依赖高层）。`TradingSession` 与 `web/`、`cli/` 是合法的编排/集成边界，跨层组合各层。

## 快速开始

### 环境要求

- Python 3.11+（已验证兼容 Python 3.14 / DuckDB 2.0 / Pandas 3.1）
- DuckDB（本地分析存储，随依赖安装）
- Node.js 22+（仅从源码构建前端 Station 时需要）

### 安装

```bash
# 克隆仓库
git clone <repo-url> && cd 智能交易系统

# 创建虚拟环境
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

# 安装依赖
pip install -e ".[dev]"
```

### 配置

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env，填入：
# - OKX_API_KEY / OKX_SECRET / OKX_PASSPHRASE（实盘必需）
# - QUANTFLOW_AUDIT_HMAC_KEY（对账审计哈希链签名密钥）
# - TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID（告警通知，可选）
# - GRAFANA_ADMIN_PASSWORD（使用 Docker Compose 监控栈时必需）
```

### Docker 部署

> ⚠️ **compose 必填变量**：`GRAFANA_ADMIN_PASSWORD` 缺失或为空时 `docker compose up` 直接拒绝启动——
> 请先在 `.env` 中填入（`.env.example` 已列出全部变量；原未使用的 Redis 容器已于 v0.12.0 退役，不再需要 `QUANTFLOW_REDIS_PASSWORD`）。

```bash
cd docker
docker compose up -d    # 启动 paper 交易会话 + metrics + Prometheus/Alertmanager/Grafana 栈
```

#### 端口一览（v0.12.0）

| 端口 | 服务 | 说明 |
|------|------|------|
| 127.0.0.1:18000 → 容器 8000 | **Prometheus /metrics** | 交易会话指标抓取口，浏览器打开是文本不是管理台 |
| **8088** | **QuantFlow Station 业务前端** | 不在 compose 内——另行本机运行 `quantflow station` |
| 127.0.0.1:9090 | Prometheus UI | 监控栈（含 1:1 指标与 ISA-18.2 告警规则） |
| 127.0.0.1:9093 | Alertmanager | 仅环回绑定，ISA-18.2 告警路由与抑制 |
| 127.0.0.1:3000 | Grafana | 监控栈（`GF_USERS_ALLOW_SIGN_UP=false`） |

## 使用

```bash
# 下载数据（OKX，默认写入 -OKX 后缀分区实现来源隔离）
quantflow download --symbol BTC/USDT --start 2024-01-01

# OKX 多标的批量（串行共享单实例，失败隔离）
quantflow download --symbols BTC/USDT,ETH/USDT,SOL/USDT --timeframe 1h --start 2019-01-01

# 可选并发（默认 1；>1 前先跑 scripts/verify_okx_throttler.py 确认零 429）
# quantflow download --symbols ... --concurrency 4

# Binance 公共归档（免费无鉴权，月度 CSV → -BINANCE 分区）
quantflow download-binance --symbol BTC/USDT --timeframe 1d --start 2019-01 --end 2026-07

# Bybit V5 K 线（CCXT，spot/linear/inverse，交割合约用 BTC/USDT:USDT-260904 形式）
quantflow download-bybit --symbol BTC/USDT --timeframe 1d --start 2020-01-01

# Bybit 资金费率 / 持仓量历史（含 mark-price 折算 USD 列）
quantflow download-bybit-funding --symbol BTC/USDT --days 365
quantflow download-bybit-oi --symbol BTC/USDT --period 1D --days 365

# OKX 元数据（funding ~90 天窗口滚动回补；OI 1H/1D）
quantflow download-funding --symbol BTC/USDT --days 90
quantflow download-oi --symbol BTC/USDT --days 180 --period 1H

# 策略回测
quantflow research --strategy trend_following --symbol BTC/USDT

# 参数优化
quantflow optimize --strategy trend_following --method bayesian

# 防过拟合验证
quantflow validate --strategy trend_following --method gate

# 模拟盘运行（默认单币）
quantflow run --mode paper --strategy trend_following

# Baseline-0 日常 paper（三币共享账本 + symbol RP；验收口径 paper-first）
python scripts/preflight_baseline0_paper.py
quantflow run --mode paper --strategy trend_following \
  --symbols BTC/USDT,ETH/USDT,SOL/USDT --timeframe 1h --interval 60 \
  --capital 100000 --config quantflow/config/paper_baseline0_overlay.yaml
# 清单: docs/research/baseline0-paper-run-checklist.md

# 实盘运行（实盘模式强制启用 Kill Switch，不可关闭；非 Baseline-0 验收路径）
quantflow run --mode live --strategy trend_following

# 指定交易对、周期与轮询间隔
quantflow run --mode paper --strategy trend_following --symbol BTC/USDT --timeframe 1h --interval 60

# 跨层性能基线（数据/指标/研究/验证/运行时/执行路径，带阈值门）
quantflow benchmark

# AI 因子挖掘（Qlib RD-Agent 骨架；qlib 未安装时打印安装提示）
quantflow ai rdagent --symbol BTC/USDT

# 新策略脚手架（StrategyBase 模块 + YAML + 验收清单）
quantflow new-strategy --strategy-id my_alpha --description "..." 

# AI 层工作流（rdagent 因子挖掘 / train / register fail-closed；bypass 永不实盘）
quantflow ai rdagent --symbol BTC/USDT

# Discord KOL 消息摄取与共识构建（仅建议，不自动交易）
quantflow kol-ingest export --path kol_export.json

# 研究档案工具（Elliott 成本包校验 / B4 裁决冻结 / BTC overlay 评估）
quantflow assert-elliott --dir docs/research/
quantflow freeze-b4 --run-dir <baseline4_run_dir>
quantflow eval-btc-overlay --start 2024-01-01

# 查看状态
quantflow status

# 启动业务前端
quantflow station --host 127.0.0.1 --port 8088

# 环境自检
python scripts/check_env.py
```

## 项目结构

```
quantflow/
├── data/               # L1 数据层
│   ├── fetcher.py      #   CCXT 数据获取（K线/Ticker/Trade，async）
│   ├── cleaner.py      #   因果滚动 MAD 清洗 + 防未来泄漏校验
│   ├── store.py        #   DuckDB 2.0 + Parquet 存储（Hive 分区 symbol/year/month）
│   ├── feature_store.py#   时间点安全特征工程（按 symbol/timeframe/feature_group 分区）
│   ├── mtf_aligner.py  #   多时间框架对齐
│   ├── dq_monitor.py   #   数据质量实时监控（经 MonitoringSink 上报）
│   └── market_meta_fetcher.py # 市场元数据（资金费率/规范 OpenInterestRecord）
├── indicators/         # L2 指标因子层（经典+扩展；wave 走 registry）
│   ├── base.py         #   FactorBase + FactorRegistry 注册表
│   ├── canonical_pipeline.py # 单 DAG 统一特征管线（离线/在线同构 + DAG 哈希）
│   ├── engine.py       #   因子计算引擎（batch_calculate/compute_all）
│   ├── trend.py        #   趋势（SMA/EMA/MACD/Supertrend/ADX/DEMA）
│   ├── momentum.py     #   动量（RSI/StochRSI/Stochastic/Williams%R）
│   ├── volatility.py   #   波动（ATR/BB/Keltner/Donchian）
│   ├── volume.py       #   成交量（OBV/VWAP/session_vwap/OBV slope/CVD proxy）
│   ├── regime.py       #   市场状态检测（策略门控）
│   └── zigzag/wave_*   #   Elliott Wave 子系统（共识 pivot / 铁律 / Fib）
├── strategy/           # L3 策略研发层
│   ├── base.py         #   StrategyBase 双模式接口
│   ├── catalog.py      #   策略注册表（7 策略 + 工厂 + 参数空间）
│   ├── ai_factors.py   #   AI 因子（Meta-Labeling）
│   ├── drift_monitor.py#   差异化漂移监控（PSI/KS/Wasserstein/Concept Drift）
│   ├── model_artifact.py # 签名模型包加载与 SHA-256/DAG 校验
│   ├── rd_agent.py     #   Qlib RD-Agent 因子挖掘骨架（可选 qlib）
│   ├── sentiment.py    #   情绪分析（FinBERT + RSS，因果时间对齐）
│   ├── elliott_wave_strategy.py # 波浪理论策略
│   ├── research/       #   回测 + 优化 + TCA
│   │   ├── backtest.py #     BacktestEngine（逐根 MtM + 资金费 + 滑点）
│   │   ├── tca_is.py   #     Perold 4 分量 Implementation Shortfall
│   │   └── optimizer.py#     Optuna 超参优化（接入 TrialLedger）
│   ├── validation/     #   防过拟合验证与晋级门
│   │   ├── trial_ledger_sqlite.py # 哈希链 SQLite WAL 全量试验账本
│   │   ├── promotion_fsm.py # 4-Stage 晋级门状态机
│   │   └── gate.py     #     逐期 DSR / MinTRL / CSCV-PBO / Purged-WFO / Model-5
│   └── templates/      #   策略模板（7 个）
│       ├── trend_following.py
│       ├── mean_reversion.py
│       ├── volatility_breakout.py
│       ├── funding_rate.py
│       ├── momentum_rotation.py
│       ├── ml_ensemble.py
│       └── elliott_wave.py
├── signal/             # L4 信号风控层
│   ├── generator.py    #   信号生成与聚合
│   ├── risk_engine.py  #   风控引擎（短路流水线，fail-closed）
│   ├── risk_metrics.py #   VaR/CVaR/Sharpe/Sortino/Calmar
│   ├── position_sizer.py#  仓位管理（半 Kelly）
│   ├── scaling_position_sizer.py # 分阶段建仓（试仓/加仓/追仓）
│   └── portfolio.py    #   组合管理
├── execution/          # L5 交易执行层
│   ├── gateway_base.py #   GatewayBase 抽象接口
│   ├── okx_gateway.py  #   OKX 实盘网关（CCXT async）
│   ├── paper_gateway.py#   模拟盘网关（保守撮合/部分成交/reduceOnly）
│   ├── pretrade_guard.py # 不可绕过 L5 网关级硬风控
│   ├── wal.py          #   SQLite WAL 预写订单日志与成交去重
│   ├── degradation.py  #   4 级优雅降级控制器（CANCEL_ONLY/HALF_OPEN）
│   ├── engine.py       #   执行引擎
│   ├── order_manager.py#   订单管理
│   ├── position_manager.py# 持仓管理
│   ├── exchange_health.py# 交易所健康监控（滞回熔断器 + 半开探活）
│   ├── kill_switch.py  #   抗崩溃可重试状态机紧急熔断
│   └── state_store.py  #   Checkpoint v2 fsync 状态存储（崩溃恢复）
├── monitoring/         # L6 监控运维层
│   ├── metrics.py      #   Prometheus 指标（与告警/面板 1:1 对齐）
│   ├── alerts.py       #   ISA-18.2 告警路由与去重（Telegram/LINE）
│   └── logger.py       #   全链路 CWE-532 脱敏结构化日志（structlog）
├── reconciliation/     # 对账层（持仓漂移/孤儿订单/9 字段哈希链审计）
├── trading/            # 应用组合根（TradingSession / PaperReplay）
├── common/             # L0 公共原语
│   ├── models.py       #   数据模型（Bar/Signal/Order/Position + 6 事件类型）
│   ├── clock.py        #   SystemClock / ReplayClock / NTP 漂移监控
│   ├── event_bus.py    #   确定性事件总线（sync + async）
│   ├── config.py       #   严格配置加载（CLI > env > YAML，extra="forbid"）
│   ├── redaction.py    #   统一 CWE-532 凭证脱敏原语
│   ├── tracing.py      #   分布式追踪支持
│   ├── validators.py   #   安全校验（symbol/column/finite，防注入/遍历）
│   └── exceptions.py   #   自定义异常
├── cli/                # CLI 入口
│   └── main.py         #   Typer + Rich（20 命令，零 scripts.* 运行时耦合）
├── web/                # QuantFlow Station 业务后端
│   ├── app.py          #   aiohttp 应用（25 个 REST/SSE 端点）
│   ├── schemas.py      #   Pydantic 单源 API 契约（同步导出 OpenAPI/TS）
│   ├── security.py     #   零 unsafe-inline CSP + CSRF + 全端点 Bearer 认证
│   ├── service.py      #   应用服务层
│   ├── session_manager.py # 会话生命周期管理（含 whatIf / Override / SSE）
│   └── history.py      #   历史记录与 Override 哈希链持久化
└── config/             #   配置文件
    ├── default.yaml    #   全局默认配置
    └── strategies/     #   策略专用配置（7 个）
```

> 前端应用位于 `frontend/` 目录，使用 React + Vite + TypeScript 构建。
> **构建产物**：`cd frontend && npm run build` 生成 `quantflow/web/static/dist/`（被 `.gitignore` 忽略——Station 运行与 `test_station_root_and_strategy_api` 依赖其 `index.html` SPA fallback，勿删除）。

## 核心接口

### StrategyBase

双模式 API：向量化研究 + 增量实盘，两种模式必须保证信号 parity。

```python
class StrategyBase(ABC):
    def on_init(self, ctx: StrategyContext) -> None: ...
    def on_bar(self, ctx: StrategyContext, bar: Bar) -> None: ...   # 增量 live/paper
    def on_tick(self, ctx: StrategyContext, tick: Tick) -> None: ...
    @abstractmethod
    def generate_signals(self, df: pd.DataFrame) -> tuple[pd.Series, pd.Series]: ...
    # → (entries, exits) boolean Series，向量化研究/回测
```

### GatewayBase

```python
class GatewayBase(ABC):
    async def connect(self, config: dict) -> None: ...             # 连接交易所
    async def send_order(self, order: Order) -> str: ...           # 下单 → 订单 ID
    async def cancel_order(self, order_id: str, symbol: str) -> bool: ...
    async def query_positions(self) -> list[Position]: ...
```

### FactorBase

```python
class FactorBase(ABC):
    def compute(self, df: pd.DataFrame, **params) -> pd.Series: ...  # 计算因子值
```

### EventBus

6 种核心事件类型：`bar` / `tick` / `signal` / `order` / `fill` / `risk`。

```python
bus = EventBus()
bus.subscribe(EVENT_BAR, handler)        # sync 或 async handler
await bus.publish_async(Event(type=EVENT_BAR, data=...))  # 异步发布
```

## 防过拟合验证管道

```
策略优化结果
    │
    ▼
┌─────────┐    ┌─────────┐    ┌─────────┐    ┌──────────┐
│  CPCV   │───▶│  DSR    │───▶│  PBO    │───▶│  WFO     │
│ 组合交叉 │    │ 稳定性  │    │ 过拟合  │    │ 滚动前进 │
│ 验证    │    │ 检测    │    │ 概率    │    │ 验证     │
└─────────┘    └─────────┘    └─────────┘    └──────────┘
                                                  │
                                                  ▼
                                           ┌──────────┐
                                           │ GO/NO-GO │
                                           │  门控    │
                                           └──────────┘
```

- **CPCV**：N 组合 K 折交叉验证，避免单次划分偏差
- **DSR**：策略在多时段的稳定性排名
- **PBO**：过拟合概率 < 0.5 才通过
- **WFO**：滚动窗口前向验证，模拟真实交易序列
- **GO/NO-GO**：综合评分，只有通过才允许进入模拟盘

## 风控体系

RiskEngine 7 检查短路流水线（任一失败即拒绝）：仓位限制 → 组合限制 → 策略预算 → 日亏损 → 周亏损 → 回撤 → VaR。

| 层级 | 机制 | 触发条件 |
|------|------|----------|
| 仓位 | 半 Kelly 公式 | 根据 signal.strength 缩放，受 max_position_pct 钳制 |
| 组合 | VaR / CVaR | 单日最大损失 2% / 5% |
| 回撤 | 熔断 | 最大回撤超过阈值 → 暂停交易 |
| 紧急 | Kill Switch | 手动/自动触发 → 撤单 + 全部市价平仓 |

> **安全约束**：实盘模式（`mode=live`）强制启用 Kill Switch，无法通过配置关闭。`ScalingPositionSizer` 输出 `PositionRequest`，由 RiskEngine 做最终权限控制（可拒绝或缩减）。

## 开发

```bash
# 安装开发依赖
pip install -e ".[dev]"

# 验证可打包
python -m build

# 代码格式化 + Lint
ruff check --fix .
ruff format .

# 类型检查（与 CI 同步）
mypy quantflow tests

# 运行测试与行+分支双 100% 覆盖率门禁
pytest tests --cov=quantflow --cov-branch --cov-report=term-missing
```

## 配置说明

策略和风控参数通过 YAML 文件管理，位于 `quantflow/config/`：

- `default.yaml`：全局默认配置（数据源、风控硬限额、WAL/审计、对账、监控等）
- `strategies/trend_following.yaml`：趋势跟踪策略参数
- 新策略只需在 `strategies/` 下添加对应 YAML 文件

关键配置项参见 `.env.example`。

## 许可

私有项目，仅供个人/小团队使用。


## 多 Symbol 研究（归档脚本）

```bash
# 共享账本 equal / shared_cap / shared_risk_parity / silo RP 全窗对比
python scripts/archive/multi_symbol_replay.py

# Walk-forward OOS：equal vs shared symbol RP
python scripts/archive/wfo_shared_rp.py
```

启用引擎内 symbol RP（YAML / `RiskConfig`）：

```yaml
risk:
  portfolio_optimization:
    enabled: true
    method: risk_parity
    level: symbol          # strategy | symbol
    rebalance_every_n_bars: 48
    min_samples: 30
```

发布说明：[docs/release/v1.0.0/release-notes.md](docs/release/v1.0.0/release-notes.md) · 运维手册：[docs/operations-guide.md](docs/operations-guide.md) · 告警/会话健康：[docs/ops/alert-taxonomy-session-health.md](docs/ops/alert-taxonomy-session-health.md)

