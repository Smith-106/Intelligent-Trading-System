"""Risk engine — multi-layer risk checks before order submission."""

from __future__ import annotations

import logging
import math
from collections import deque
from collections.abc import Callable

import numpy as np

from quantflow.common.config import DynamicBudgetConfig, RiskConfig
from quantflow.common.models import (
    Direction,
    Portfolio,
    RiskDecision,
    Signal,
    strategy_id_constituents,
)
from quantflow.common.monitoring_sink import MonitoringSink, NullMonitoringSink
from quantflow.common.portfolio_governance import (
    CVaRConstraintRepairer,
    CVaRRepairResult,
    PendingReservationLedger,
    SleeveRegistry,
)
from quantflow.signal.book_risk_budget import BookRiskBudget
from quantflow.signal.portfolio import PendingView

logger = logging.getLogger(__name__)


def _all_finite(*values: float) -> bool:
    """Return True iff every value is finite (rejects NaN and ±inf)."""
    return all(math.isfinite(v) for v in values)


OVERRIDE_RATE_MIN_SAMPLES = 20
OVERRIDE_RATE_LIMIT_THRESHOLD = 0.08
OVERRIDE_RATE_BLOCK_THRESHOLD = 0.15


def classify_override_governance(override_rate: float, sample_count: int) -> str:
    """Classify rolling human override rate into NORMAL / LIMIT / BLOCK (W3-PR5).

    Thresholds are enforced once ``sample_count >= 20`` to avoid noisy trips
    during cold start:
    - ``<= 8%`` -> ``NORMAL``
    - ``(8%, 15%]`` -> ``LIMIT``
    - ``> 15%`` -> ``BLOCK``
    """
    if sample_count < OVERRIDE_RATE_MIN_SAMPLES:
        return "NORMAL"
    if override_rate > OVERRIDE_RATE_BLOCK_THRESHOLD:
        return "BLOCK"
    if override_rate > OVERRIDE_RATE_LIMIT_THRESHOLD:
        return "LIMIT"
    return "NORMAL"


class RiskEngine:
    """Multi-layer risk check pipeline.

    Checks are run in order; the first failure short-circuits.
    """

    def __init__(
        self,
        config: RiskConfig,
        strategy_risk_budgets: dict[str, float] | None = None,
        monitoring_sink: MonitoringSink | None = None,
        exchange_health: object | None = None,
        exchange_exposure_limit_pct: float | None = None,
        dynamic_budget: DynamicBudgetConfig | None = None,
        book_risk_budget: BookRiskBudget | None = None,
        override_rate_provider: Callable[[], tuple[float, int]] | None = None,
        sleeve_registry: SleeveRegistry | None = None,
        reservation_ledger: PendingReservationLedger | None = None,
        cvar_repairer: CVaRConstraintRepairer | None = None,
    ) -> None:
        self._config = config
        self._strategy_risk_budgets = strategy_risk_budgets or {}
        # s4 (T-s4-01): volatility-scaled dynamic budget. None = dynamic
        # scaling disabled = existing static-budget behavior unchanged.
        self._dynamic_budget = dynamic_budget or config.dynamic_budget
        # T-s1-04: duck-typed exchange health monitor (L5 ExchangeHealthMonitor).
        # L4 must not import L5 concrete classes (six-layer one-way dependency),
        # so the seam is ``object | None`` and only ``circuit_open()`` is used.
        # Default None = no breaker = existing behavior unchanged.
        self._exchange_health = exchange_health
        # T-s1-04: single-exchange total-exposure cap (positions notional +
        # pending) as a fraction of total value. None = no cap (default keeps
        # existing tests/backtests byte-for-byte; default.yaml sets 0.8).
        self._exchange_exposure_limit_pct = exchange_exposure_limit_pct
        # Optional highflyer-style hierarchical book budget (default None =
        # legacy behavior byte-for-byte). When set, runs after exchange checks.
        self._book_risk_budget = book_risk_budget
        # QI-W2: typed SleeveRegistry, cross-sleeve reservation ledger, CVaR repairer.
        self._sleeve_registry: SleeveRegistry = sleeve_registry or SleeveRegistry()
        self._reservation_ledger: PendingReservationLedger | None = reservation_ledger
        self._cvar_repairer: CVaRConstraintRepairer | None = cvar_repairer
        # W3-PR5: optional provider returning (override_rate, sample_count) for
        # 8% LIMIT / 15% BLOCK human-override governance.
        self._override_rate_provider = override_rate_provider
        # L4→L6 seam (ISS-20260724-044): RiskEngine depends on the MonitoringSink
        # Protocol only. The concrete sink (DefaultMonitoringSink from L6) is
        # injected by TradingSession; defaulting to Null keeps tests/backtest
        # zero-observability — and removes the in-function `RISK_EVENTS` import
        # that hid the L6 coupling from top-level grep (audit-evasion).
        self._sink: MonitoringSink = monitoring_sink or NullMonitoringSink()
        self._weekly_pnl_pct: float = 0.0
        # deque(maxlen=500) makes add_return O(1) with automatic eviction,
        # replacing the list + [-500:] slice (O(n) copy each overflow).
        # (odyssey-improve PERF-L5)
        self._returns_history: deque[float] = deque(maxlen=500)
        # Cache of the last-computed VaR/CVaR percentiles. _check_var runs once
        # per signal; recomputing np.percentile over the full history on every
        # signal is wasteful when the history has not changed since the last
        # bar. Invalidated by add_return (new bar) and reset() (new session).
        self._var_cache_len: int = -1
        self._var_cache_var: float = 0.0
        self._var_cache_cvar: float = 0.0
        # Build the check tuple once (odyssey-improve PERF-L1): previously
        # check() allocated a fresh 7-element list of bound methods per signal.
        # A tuple built in __init__ is iterated with zero per-call allocation.
        self._checks: tuple[
            Callable[[Signal, Portfolio, PendingView | None], RiskDecision], ...
        ] = (
            # T-s1-04: exchange-level isolation short-circuits FIRST (plan
            # locked): a tripped breaker rejects everything; the exposure cap
            # rejects new entries when the single-exchange book is over cap.
            self._check_exchange_circuit,
            self._check_human_override_rate,
            self._check_exchange_exposure,
            self._check_book_risk_budget,
            self._check_position_limit,
            self._check_portfolio_limit,
            # W0-PR3: run _check_var BEFORE _check_strategy_budget so the
            # CVaR cache is populated before dynamic budget scaling reads it.
            self._check_var,
            self._check_strategy_budget,
            self._check_daily_loss,
            self._check_weekly_loss,
            self._check_drawdown,
        )

    def resolve_sleeve(self, strategy_id: str) -> str | None:
        """Resolve typed sleeve_id for ``strategy_id`` via ``SleeveRegistry``."""
        policy = self._sleeve_registry.resolve(strategy_id)
        return policy.sleeve_id if policy is not None else None

    @property
    def current_cvar_95(self) -> float | None:
        """Return cached historical CVaR (negative loss fraction) when available."""
        return self._var_cache_cvar if self._var_cache_len >= 0 else None

    def repair_notional_for_cvar(
        self,
        *,
        proposed_notional_usd: float,
        current_cvar_95: float,
        cvar_limit_95: float,
    ) -> CVaRRepairResult:
        """Project a proposed notional onto the CVaR-feasible set when a repairer is bound."""
        if self._cvar_repairer is None:
            return CVaRRepairResult(
                approved=True,
                original_notional_usd=proposed_notional_usd,
                repaired_notional_usd=proposed_notional_usd,
                projected_cvar_95=current_cvar_95,
                reason="no_repairer_configured",
            )
        return self._cvar_repairer.repair(
            proposed_notional_usd=proposed_notional_usd,
            current_cvar_95=current_cvar_95,
            cvar_limit_95=cvar_limit_95,
        )

    def set_weekly_pnl(self, pnl_pct: float) -> None:
        """Update weekly PnL percentage (called by portfolio manager)."""
        self._weekly_pnl_pct = pnl_pct

    def add_return(self, ret: float) -> None:
        """Add a return to history for VaR calculation."""
        self._returns_history.append(ret)  # deque(maxlen=500) evicts automatically
        # History changed — invalidate the percentile cache (PERF-M3).
        self._var_cache_len = -1

    def reset(self) -> None:
        """Reset per-session state so a fresh session does not inherit the
        previous session's returns / weekly-PnL history.

        TradingSession reuses a single RiskEngine instance across runs; without
        a reset, a restarted session would gate on stale returns from the prior
        run (CORR-M2), biasing VaR and weekly-loss checks. Call at session
        start (or wherever a clean run begins).
        """
        self._returns_history.clear()
        self._weekly_pnl_pct = 0.0
        self._var_cache_len = -1

    def check(
        self, signal: Signal, portfolio: Portfolio, pending: PendingView | None = None
    ) -> RiskDecision:
        """Run all risk checks on a signal.

        M4-5.4: ``pending`` carries the current pending exposure snapshot so
        position_limit / portfolio_limit / strategy_budget checks include
        in-flight (reserved but unfilled) notional. Defaults to None (no
        pending) for backward compatibility with existing callers/tests.
        """
        if not _all_finite(signal.price, signal.strength):
            result = RiskDecision(
                passed=False,
                reason="non_finite_signal",
                details={"price": signal.price, "strength": signal.strength},
            )
            logger.warning(
                "Risk check failed: %s details=%s symbol=%s",
                result.reason,
                result.details,
                signal.symbol,
            )
            self._record_risk_event(result.reason, "warn")
            return result
        for check_fn in self._checks:
            result = check_fn(signal, portfolio, pending)
            if not result.passed:
                # ISS-20260723-011 (OBS-M #5): include the structured details
                # (pct/limit/exposure/budget) in the rejection log so operators
                # see WHY a check tripped, not just the reason label. ``details``
                # is redaction-safe (numeric limits/pcts, no credentials).
                details = result.details if result.details else {}
                logger.warning(
                    "Risk check failed: %s details=%s symbol=%s",
                    result.reason,
                    details,
                    signal.symbol,
                )
                self._record_risk_event(result.reason, "warn")
                return result
        return RiskDecision(passed=True)

    def dry_run_check(
        self, signal: Signal, portfolio: Portfolio, pending: PendingView | None = None
    ) -> RiskDecision:
        """Pure side-effect-free risk evaluation for pre-flight ``what-if`` previews (W3-PR5).

        Executes the identical check pipeline as :meth:`check`, while:
        - emitting ZERO monitoring/Prometheus counters or warning logs;
        - snapshotting and restoring internal VaR cache fields so ``self``
          is strictly unmutated after the call returns.
        """
        saved_cache = (self._var_cache_len, self._var_cache_var, self._var_cache_cvar)
        try:
            if not _all_finite(signal.price, signal.strength):
                return RiskDecision(
                    passed=False,
                    reason="non_finite_signal",
                    details={"price": signal.price, "strength": signal.strength},
                )
            for check_fn in self._checks:
                result = check_fn(signal, portfolio, pending)
                if not result.passed:
                    return result
            return RiskDecision(passed=True)
        finally:
            self._var_cache_len, self._var_cache_var, self._var_cache_cvar = saved_cache

    def _check_human_override_rate(
        self, signal: Signal, portfolio: Portfolio, pending: PendingView | None = None
    ) -> RiskDecision:
        """W3-PR5: block new risk-opening entries when human override rate > 15% (BLOCK)."""
        if self._override_rate_provider is None:
            return RiskDecision(passed=True)
        rate, sample_count = self._override_rate_provider()
        if not math.isfinite(rate) or sample_count < 0:
            return RiskDecision(
                passed=False,
                reason="override_rate_non_finite",
                details={"override_rate": rate, "sample_count": sample_count},
            )
        state = classify_override_governance(rate, sample_count)
        if state == "BLOCK" and signal.direction != Direction.FLAT:
            return RiskDecision(
                passed=False,
                reason="human_override_rate_blocked",
                details={
                    "override_rate": rate,
                    "sample_count": sample_count,
                    "governance_state": state,
                    "limit": OVERRIDE_RATE_BLOCK_THRESHOLD,
                },
            )
        return RiskDecision(passed=True)

    def _record_risk_event(self, event_type: str, severity: str) -> None:
        """Record risk event via the injected sink (ISS-20260724-044).

        Previously an in-function ``from quantflow.monitoring.metrics import
        RISK_EVENTS`` — an audit-evasion lazy-import that hid the L4→L6
        coupling from top-level grep. Now routes through the MonitoringSink
        Protocol (default Null = no-op).
        """
        self._sink.record_risk_event(event_type, severity)

    def _check_exchange_circuit(
        self, signal: Signal, portfolio: Portfolio, pending: PendingView | None = None
    ) -> RiskDecision:
        """T-s1-04: exchange circuit breaker gate (fail-closed, all signals).

        The single interception point for exchange-health failures is here in
        RiskEngine.check (the signal single entry), NOT ExecutionEngine.submit
        — one blocking place, no dual-interception semantic drift. When no
        monitor is injected (default) this is a no-op.
        """
        if self._exchange_health is None:
            return RiskDecision(passed=True)
        circuit_open = getattr(self._exchange_health, "circuit_open", None)
        if circuit_open is None or not circuit_open():
            return RiskDecision(passed=True)
        return RiskDecision(
            passed=False,
            reason="exchange_circuit_open",
            details={"circuit_open": True},
        )

    def _check_exchange_exposure(
        self, signal: Signal, portfolio: Portfolio, pending: PendingView | None = None
    ) -> RiskDecision:
        """T-s1-04 / W0-PR3: single-exchange total-exposure cap.

        Exposure = sum(abs(qty) * price) over all positions + pending notional.
        Breach blocks ALL risk-opening entries (LONG and SHORT) — FLAT/exit
        signals still pass so an over-cap book can unwind. Any non-finite
        quantity, price, pending notional, or equity fails closed.
        """
        limit = self._exchange_exposure_limit_pct
        if limit is None:
            return RiskDecision(passed=True)
        total = portfolio.total_value
        if not math.isfinite(total):
            return RiskDecision(passed=False, reason="non_finite_portfolio")
        if total <= 0:
            return RiskDecision(passed=True)
        exposure = 0.0
        for pos in portfolio.positions.values():
            if not _all_finite(pos.quantity, pos.current_price):
                return RiskDecision(
                    passed=False,
                    reason="non_finite_position",
                    details={"symbol": pos.symbol},
                )
            if pos.current_price > 0:
                exposure += abs(pos.quantity) * pos.current_price
        if pending:
            if not all(math.isfinite(v) for v in pending.by_symbol.values()):
                return RiskDecision(passed=False, reason="non_finite_pending")
            exposure += sum(v for v in pending.by_symbol.values() if v > 0)
        exposure_pct = exposure / total
        if exposure_pct > limit and signal.direction != Direction.FLAT:
            return RiskDecision(
                passed=False,
                reason="exchange_exposure_exceeded",
                details={"exposure_pct": exposure_pct, "limit": limit},
            )
        return RiskDecision(passed=True)

    def _check_book_risk_budget(
        self, signal: Signal, portfolio: Portfolio, pending: PendingView | None = None
    ) -> RiskDecision:
        """Optional hierarchical book budget (beta/overlay sleeves + DD kill).

        Default ``book_risk_budget is None`` → no-op (legacy tests unchanged).
        Both LONG and SHORT risk-increasing entries are gated (W0-PR3);
        FLAT/exits always pass. Strategy and sleeve notionals aggregate real
        held positions plus pending exposure.
        """
        budget = self._book_risk_budget
        if budget is None:
            return RiskDecision(passed=True)
        if signal.direction == Direction.FLAT:
            return RiskDecision(passed=True)

        equity = float(portfolio.total_value)
        current_dd = float(getattr(portfolio, "current_drawdown", 0.0) or 0.0)
        raw_strength = float(getattr(signal, "strength", 1.0) or 1.0)
        if not _all_finite(equity, current_dd, raw_strength):
            return RiskDecision(
                passed=False,
                reason="book_risk_budget:non_finite",
                details={"reason": "non_finite"},
            )
        if equity <= 0:
            return RiskDecision(passed=True)

        sid = str(getattr(signal, "strategy_id", "") or "")
        sid_constituents = set(strategy_id_constituents(sid) or ([sid] if sid else []))
        sleeve = self.resolve_sleeve(sid)
        delta_sign = 1.0 if signal.direction == Direction.LONG else -1.0

        gross = 0.0
        net = 0.0
        strategy_abs = 0.0
        sleeve_abs = 0.0
        for pos in portfolio.positions.values():
            if not _all_finite(pos.quantity, pos.current_price):
                return RiskDecision(
                    passed=False,
                    reason="book_risk_budget:non_finite",
                    details={"symbol": pos.symbol, "reason": "non_finite"},
                )
            if pos.current_price <= 0:
                continue
            notion = float(pos.quantity) * float(pos.current_price)
            abs_notion = abs(notion)
            gross += abs_notion
            net += notion
            pos_constituents = strategy_id_constituents(pos.strategy_id) or (
                [pos.strategy_id] if pos.strategy_id else []
            )
            if sid_constituents and any(c in sid_constituents for c in pos_constituents):
                strategy_abs += abs_notion
            if sleeve is not None and any(
                self.resolve_sleeve(c) == sleeve for c in pos_constituents
            ):
                sleeve_abs += abs_notion
        seen_order_ids: frozenset[str] = frozenset()
        if pending:
            if not all(math.isfinite(v) for v in pending.by_symbol.values()) or not all(
                math.isfinite(v) for v in pending.by_strategy.values()
            ):
                return RiskDecision(
                    passed=False,
                    reason="book_risk_budget:non_finite",
                    details={"reason": "non_finite_pending"},
                )
            pend_sum = float(sum(v for v in pending.by_symbol.values() if v > 0))
            gross += pend_sum
            net += (
                float(pending.signed_total)
                if pending.signed_total is not None
                else delta_sign * pend_sum
            )
            seen_order_ids = pending.order_ids
            for p_sid, p_val in pending.by_strategy.items():
                if p_val <= 0:
                    continue
                p_constituents = strategy_id_constituents(p_sid) or [p_sid]
                if sid_constituents and any(c in sid_constituents for c in p_constituents):
                    strategy_abs += float(p_val)
                if sleeve is not None and any(
                    self.resolve_sleeve(c) == sleeve for c in p_constituents
                ):
                    sleeve_abs += float(p_val)
        if self._reservation_ledger is not None:
            for entry in self._reservation_ledger.entries():
                if entry.order_id in seen_order_ids:
                    continue
                gross += entry.notional_usd
                net += entry.direction * entry.notional_usd
                e_constituents = strategy_id_constituents(entry.strategy_id) or (
                    [entry.strategy_id] if entry.strategy_id else []
                )
                if sid_constituents and any(c in sid_constituents for c in e_constituents):
                    strategy_abs += entry.notional_usd
                if sleeve is not None and (
                    entry.sleeve_id == sleeve
                    or any(self.resolve_sleeve(c) == sleeve for c in e_constituents)
                ):
                    sleeve_abs += entry.notional_usd

        # Proposed add: use strength as fraction of equity when size unknown.
        strength = min(max(raw_strength, 0.0), 1.0)
        proposed = delta_sign * equity * strength

        result = budget.check(
            equity=equity,
            current_gross=gross,
            current_net=net,
            proposed_notional_delta=proposed,
            strategy_id=sid or None,
            strategy_current_notional=delta_sign * strategy_abs,
            sleeve=sleeve,
            sleeve_current_notional=delta_sign * sleeve_abs,
            current_drawdown=current_dd,
            risk_increasing=True,
        )
        if result.get("allowed", True):
            return RiskDecision(passed=True)
        return RiskDecision(
            passed=False,
            reason=f"book_risk_budget:{result.get('reason', 'rejected')}",
            details={"layers": result.get("layers", []), "reason": result.get("reason")},
        )

    def _check_position_limit(
        self, signal: Signal, portfolio: Portfolio, pending: PendingView | None = None
    ) -> RiskDecision:
        symbol = signal.symbol
        total = portfolio.total_value
        if not math.isfinite(total):
            return RiskDecision(passed=False, reason="non_finite_portfolio")
        if symbol in portfolio.positions:
            pos = portfolio.positions[symbol]
            if not _all_finite(pos.quantity, pos.current_price):
                return RiskDecision(
                    passed=False,
                    reason="non_finite_position",
                    details={"symbol": symbol},
                )
            pos_value = abs(pos.quantity) * pos.current_price if pos.current_price > 0 else 0.0
            # M4-5.5: include pending exposure for this symbol.
            if pending:
                pend_val = pending.by_symbol.get(symbol, 0.0)
                if not math.isfinite(pend_val):
                    return RiskDecision(passed=False, reason="non_finite_pending")
                pos_value += pend_val
            pos_pct = pos_value / total if total > 0 else 0.0
            if pos_pct >= self._config.position_limit_pct:
                return RiskDecision(
                    passed=False,
                    reason="position_limit",
                    details={"pct": pos_pct, "limit": self._config.position_limit_pct},
                )
        elif pending:
            pend_val = pending.by_symbol.get(symbol, 0.0)
            if not math.isfinite(pend_val):
                return RiskDecision(passed=False, reason="non_finite_pending")
            if pend_val > 0:
                # No existing position but pending exposure for this symbol.
                pos_pct = pend_val / total if total > 0 else 0.0
                if pos_pct >= self._config.position_limit_pct:
                    return RiskDecision(
                        passed=False,
                        reason="position_limit",
                        details={"pct": pos_pct, "limit": self._config.position_limit_pct},
                    )
        return RiskDecision(passed=True)

    def _check_portfolio_limit(
        self, signal: Signal, portfolio: Portfolio, pending: PendingView | None = None
    ) -> RiskDecision:
        # M4-5.5: count pending symbols that would open NEW positions.
        effective_count = len(portfolio.positions)
        if pending:
            for sym in pending.by_symbol:
                if sym not in portfolio.positions:
                    effective_count += 1
        if effective_count >= self._config.max_positions:
            if signal.symbol not in portfolio.positions:
                return RiskDecision(
                    passed=False,
                    reason="max_positions",
                    details={
                        "count": effective_count,
                        "limit": self._config.max_positions,
                    },
                )
        return RiskDecision(passed=True)

    def _check_strategy_budget(
        self, signal: Signal, portfolio: Portfolio, pending: PendingView | None = None
    ) -> RiskDecision:
        """Check per-strategy risk budget allocation.

        A consolidated signal carries a compound ``strategy_id`` (e.g.
        ``"momentum_rotation,trend_following"``). Expand it and enforce each
        constituent's budget; otherwise the joined key never matches a
        single-strategy budget and the check is silently bypassed.
        """
        if not self._strategy_risk_budgets:
            return RiskDecision(passed=True)

        constituents = strategy_id_constituents(signal.strategy_id)
        # Fall back to the raw id when it isn't compound (covers single-strategy
        # signals and any non-joinable custom ids).
        budget_keys = constituents or [signal.strategy_id]
        budgeted = [k for k in budget_keys if k in self._strategy_risk_budgets]
        if not budgeted:
            return RiskDecision(passed=True)

        total_value = portfolio.total_value
        if not math.isfinite(total_value):
            return RiskDecision(passed=False, reason="non_finite_portfolio")
        if total_value <= 0:
            return RiskDecision(passed=True)

        # Single-pass exposure attribution: each position's constituents are
        # computed once (strategy_id_constituents is a string split), then
        # exposure is accumulated per constituent.
        budgeted_set = set(budgeted)
        exposure_by_key: dict[str, float] = {key: 0.0 for key in budgeted}
        for pos in portfolio.positions.values():
            if not _all_finite(pos.quantity, pos.current_price):
                return RiskDecision(
                    passed=False,
                    reason="non_finite_position",
                    details={"symbol": pos.symbol},
                )
            if pos.current_price <= 0:
                continue
            pos_constituents = strategy_id_constituents(pos.strategy_id) or [pos.strategy_id]
            if not any(c in budgeted_set for c in pos_constituents):
                continue
            pos_value = abs(pos.quantity) * pos.current_price
            for c in pos_constituents:
                if c in budgeted_set:
                    exposure_by_key[c] += pos_value

        # W0-PR3: include in-flight pending exposure per strategy.
        if pending:
            for p_sid, p_val in pending.by_strategy.items():
                if not math.isfinite(p_val):
                    return RiskDecision(passed=False, reason="non_finite_pending")
                if p_val <= 0:
                    continue
                p_constituents = strategy_id_constituents(p_sid) or [p_sid]
                for c in p_constituents:
                    if c in budgeted_set:
                        exposure_by_key[c] += float(p_val)

        for key in budgeted:
            budget_pct = self._strategy_risk_budgets[key]
            budget_pct = self._scale_budget_pct(key, budget_pct)
            strategy_exposure = exposure_by_key[key]
            budget_limit = total_value * budget_pct
            if strategy_exposure >= budget_limit:
                return RiskDecision(
                    passed=False,
                    reason="strategy_budget",
                    details={
                        "strategy_id": key,
                        "exposure": strategy_exposure,
                        "budget": budget_limit,
                        "budget_pct": budget_pct,
                    },
                )
        return RiskDecision(passed=True)

    def _scale_budget_pct(self, strategy_id: str, budget_pct: float) -> float:
        """s4 (T-s4-01): apply volatility scaling to a strategy's budget.

        Disabled by default (``dynamic_budget.enabled=False``) — the static
        budget is returned unchanged. When enabled, the budget is scaled by
        ``max(1, realized_vol / target_vol)`` (EWMA of recent portfolio
        returns): rising volatility shrinks the budget (fail-closed). An
        empty/insufficient return history falls back to the static budget
        (fail-safe), so a brand-new session never over-restricts.
        """
        cfg = self._dynamic_budget
        if not cfg.enabled:
            return budget_pct
        if len(self._returns_history) < cfg.min_samples:
            return budget_pct
        returns = np.array(self._returns_history, dtype=float)
        if not np.all(np.isfinite(returns)):
            return float(budget_pct) / float(cfg.max_scale)
        if returns.std(ddof=1) <= 0:
            return budget_pct
        # EWMA volatility (pandas ewm is not imported at module level to keep
        # the L4 signal layer dependency-light; a small manual recursion is
        # O(n) and avoids the pandas import entirely).
        alpha = 2.0 / (cfg.vol_ewma_span + 1.0)
        ewma_var = 0.0
        for r in returns:
            ewma_var = alpha * (r * r) + (1.0 - alpha) * ewma_var
        realized_vol = float(np.sqrt(ewma_var)) * np.sqrt(cfg.vol_annualization)
        scale = max(1.0, realized_vol / cfg.target_vol_pct)
        scale = min(max(scale, cfg.min_scale), cfg.max_scale)
        # s5 (T-s5-02): optional CVaR overlay — when historical CVaR is
        # worse than the configured limit, shrink the budget further by
        # max(1, |CVaR| / |cvar_limit|). Uses the cached CVaR percentile
        # (computed by _check_var on the same returns history); a stale or
        # empty cache falls back to no extra scaling (fail-safe).
        if cfg.var_scaling and self._var_cache_len >= 0:
            cvar = self._var_cache_cvar
            limit = self._config.cvar_limit
            if cvar < 0 and limit < 0:
                cvar_scale = max(1.0, abs(cvar) / abs(limit))
                scale = scale * cvar_scale
        return float(budget_pct) / float(scale)

    def _check_daily_loss(
        self, signal: Signal, portfolio: Portfolio, pending: PendingView | None = None
    ) -> RiskDecision:
        # ISS-20260720-004 Wave 3: daily_loss now measures total equity vs the
        # day's opening baseline (anchored by TradingSession.on_bar at the first
        # bar of each calendar day). This includes realized PnL (cash reflects
        # closed-leg attribution from Wave 1) and resets on day rollover — the
        # prior sum(unrealized_pnl)/total gate omitted realized PnL and never
        # reset, so a flip that realized a loss could pass while unrealized was
        # flat. baseline <= 0 means "not yet anchored" (warmup / first bar) —
        # skip to avoid blocking on the session's first signal of the day.
        baseline = portfolio.daily_baseline
        total = portfolio.total_value
        if not math.isfinite(total):
            return RiskDecision(passed=False, reason="daily_loss_non_finite")
        if math.isnan(baseline):
            return RiskDecision(passed=True)
        if not math.isfinite(baseline):
            return RiskDecision(passed=False, reason="daily_loss_non_finite")
        if baseline <= 0:
            return RiskDecision(passed=True)
        pnl_pct = (total - baseline) / baseline
        if pnl_pct < self._config.daily_loss_limit:
            return RiskDecision(
                passed=False,
                reason="daily_loss_limit",
                details={"pnl_pct": pnl_pct, "limit": self._config.daily_loss_limit},
            )
        return RiskDecision(passed=True)

    def _check_weekly_loss(
        self, signal: Signal, portfolio: Portfolio, pending: PendingView | None = None
    ) -> RiskDecision:
        if not math.isfinite(self._weekly_pnl_pct):
            return RiskDecision(passed=False, reason="weekly_loss_non_finite")
        if self._weekly_pnl_pct < self._config.weekly_loss_limit:
            return RiskDecision(
                passed=False,
                reason="weekly_loss_limit",
                details={"pnl_pct": self._weekly_pnl_pct, "limit": self._config.weekly_loss_limit},
            )
        return RiskDecision(passed=True)

    def _check_drawdown(
        self, signal: Signal, portfolio: Portfolio, pending: PendingView | None = None
    ) -> RiskDecision:
        dd = portfolio.current_drawdown
        if not math.isfinite(dd):
            return RiskDecision(passed=False, reason="drawdown_non_finite")
        if dd < self._config.max_drawdown:
            return RiskDecision(
                passed=False,
                reason="max_drawdown",
                details={"drawdown": dd, "limit": self._config.max_drawdown},
            )
        return RiskDecision(passed=True)

    def _check_var(
        self, signal: Signal, portfolio: Portfolio, pending: PendingView | None = None
    ) -> RiskDecision:
        """Check VaR (Value at Risk) limit.

        The returns history is portfolio-level (fed by TradingSession.on_bar's
        mark-to-market of total equity), so this gate — and the per-strategy
        _check_strategy_budget — operate at different granularities by design
        (ARCH-L2): a signal on symbol A may be blocked by portfolio VaR driven
        primarily by symbol B's losses. This is intentional (portfolio VaR
        should gate all signals); per-strategy isolation is _check_strategy_budget's
        job, not this gate's.
        """
        if len(self._returns_history) < 30:
            return RiskDecision(passed=True)

        # Percentile recompute is O(n log n); cache it keyed on history length
        # so multiple signals within the same bar share one computation (PERF-M3).
        # add_return invalidates the cache when a new bar arrives.
        if len(self._returns_history) != self._var_cache_len:
            returns = np.array(self._returns_history, dtype=float)
            if not np.all(np.isfinite(returns)):
                return RiskDecision(
                    passed=False,
                    reason="var_non_finite",
                    details={"reason": "non_finite_returns"},
                )
            var_pct = (1 - self._config.var_confidence) * 100
            var_95 = np.percentile(returns, var_pct)
            tail = returns[returns <= var_95]
            cvar_95 = float(tail.mean()) if len(tail) > 0 else float(var_95)
            self._var_cache_len = len(self._returns_history)
            self._var_cache_var = float(var_95)
            self._var_cache_cvar = cvar_95
        else:
            cvar_95 = self._var_cache_cvar

        # If CVaR exceeds the configured loss threshold, block the signal.
        if cvar_95 < self._config.cvar_limit:
            return RiskDecision(
                passed=False,
                reason="var_breach",
                details={"var_95": self._var_cache_var, "cvar_95": cvar_95},
            )
        return RiskDecision(passed=True)

    def calculate_var(self, confidence: float | None = None) -> float:
        """Calculate historical VaR at the configured (or override) confidence."""
        if len(self._returns_history) < 30:
            return 0.0
        c = self._config.var_confidence if confidence is None else confidence
        returns = np.array(self._returns_history)
        return float(np.percentile(returns, (1 - c) * 100))

    def calculate_cvar(self, confidence: float | None = None) -> float:
        """Calculate CVaR (Expected Shortfall) at the configured (or override) confidence."""
        if len(self._returns_history) < 30:
            return 0.0
        c = self._config.var_confidence if confidence is None else confidence
        returns = np.array(self._returns_history)
        var = np.percentile(returns, (1 - c) * 100)
        tail = returns[returns <= var]
        return float(tail.mean()) if len(tail) > 0 else float(var)
