"""Single-DAG CanonicalFeaturePipeline (SEAM-01).

Layer: L2 (``quantflow.indicators``) — depends only on L0 + L2 indicators.

Unifies all feature generation paths across offline training, FeatureStore,
RD-Agent factor materialization, ML ensemble, AI factor strategy, and online
serving into ONE causal DAG:
- Zero ``eval`` / ``exec``: custom formulas are evaluated by an AST-allowlisted
  interpreter that statically forbids negative ``shift()`` lookahead.
- Deterministic ``pipeline_dag_hash`` (SHA-256) fingerprints the ordered DAG.
- ``compute_bar()`` runs the exact same DAG on the causal prefix so offline
  vs online feature drift is identically ``0.0`` (``< 1e-9``).
"""

from __future__ import annotations

import ast
import hashlib
import json
import logging
from collections.abc import Sequence
from typing import Any

import numpy as np
import pandas as pd

from quantflow.common.cvd import cvd_from_trades, cvd_proxy
from quantflow.common.feature_protocol import FeatureFrame, FeatureSpec
from quantflow.indicators import momentum, trend, volatility, volume
from quantflow.indicators.engine import CLASSICAL_CORE_NAMES, IndicatorEngine
from quantflow.indicators.meta_features import (
    FUNDING_FEATURE_COLUMNS,
    OI_FEATURE_COLUMNS,
    MetaFeatureEngine,
    timestamp_series_to_ms,
)

logger = logging.getLogger(__name__)

PIPELINE_SCHEMA_VERSION = "1.0"

_ALLOWED_SERIES_METHODS = frozenset(
    {
        "pct_change",
        "diff",
        "shift",
        "abs",
        "clip",
        "fillna",
        "rolling",
        "ewm",
        "expanding",
        "rank",
    }
)
_ALLOWED_WINDOW_METHODS = frozenset({"mean", "std", "min", "max", "sum", "median", "skew", "var"})
_ALLOWED_FUNCTIONS = frozenset({"sma", "ema", "rsi", "atr", "macd_histogram", "log", "abs"})

#: Canonical ML ensemble preset (replaces hand-rolled ml_ensemble._extract_features).
ML_ENSEMBLE_SPECS: tuple[FeatureSpec, ...] = (
    FeatureSpec("roc_5", source="formula", formula="close.pct_change(5)", warmup_bars=5),
    FeatureSpec("roc_10", source="formula", formula="close.pct_change(10)", warmup_bars=10),
    FeatureSpec("roc_20", source="formula", formula="close.pct_change(20)", warmup_bars=20),
    FeatureSpec("atr_14", source="indicator", warmup_bars=14),
    FeatureSpec(
        "volatility_10",
        source="formula",
        formula="close.pct_change().rolling(10).std()",
        warmup_bars=11,
    ),
    FeatureSpec(
        "volatility_20",
        source="formula",
        formula="close.pct_change().rolling(20).std()",
        warmup_bars=21,
    ),
    FeatureSpec("volume_ratio", source="indicator", warmup_bars=20),
    FeatureSpec("ma_ratio_10", source="formula", formula="close / sma(close, 10)", warmup_bars=10),
    FeatureSpec("ma_ratio_20", source="formula", formula="close / sma(close, 20)", warmup_bars=20),
    FeatureSpec("ma_ratio_50", source="formula", formula="close / sma(close, 50)", warmup_bars=50),
    FeatureSpec("rsi_14", source="indicator", warmup_bars=14),
    FeatureSpec(
        "macd_hist",
        source="formula",
        formula="macd_histogram(close, 12, 26, 9)",
        warmup_bars=26,
    ),
    FeatureSpec(
        "bb_position",
        source="formula",
        formula="(close - bb_middle) / (bb_upper - bb_lower)",
        warmup_bars=20,
    ),
)

#: Canonical AI factor preset (replaces hand-rolled ai_factor_strategy._feature_matrix).
AI_FACTOR_SPECS: tuple[FeatureSpec, ...] = (
    FeatureSpec("ret_1", source="formula", formula="close.pct_change(1)", warmup_bars=1),
    FeatureSpec("ret_5", source="formula", formula="close.pct_change(5)", warmup_bars=5),
    FeatureSpec(
        "vol_20",
        source="formula",
        formula="close.pct_change().rolling(20).std()",
        warmup_bars=21,
    ),
    FeatureSpec("mom_10", source="formula", formula="close.pct_change(10)", warmup_bars=10),
)

#: Canonical RD-Agent baseline preset (replaces duplicate pandas dicts in rd_agent.py).
RD_AGENT_BASELINE_SPECS: tuple[FeatureSpec, ...] = (
    FeatureSpec("momentum_5", source="formula", formula="close.pct_change(5)", warmup_bars=5),
    FeatureSpec("momentum_20", source="formula", formula="close.pct_change(20)", warmup_bars=20),
    FeatureSpec(
        "volatility_20",
        source="formula",
        formula="close.pct_change().rolling(20).std()",
        warmup_bars=21,
    ),
    FeatureSpec(
        "range_20",
        source="formula",
        formula="(close.rolling(20).max() - close.rolling(20).min()) / close.rolling(20).mean()",
        warmup_bars=20,
    ),
    FeatureSpec(
        "return_skew_20",
        source="formula",
        formula="close.pct_change().rolling(20).skew()",
        warmup_bars=21,
    ),
)

PRESET_REGISTRY: dict[str, tuple[FeatureSpec, ...]] = {
    "ml_ensemble": ML_ENSEMBLE_SPECS,
    "ai_factor": AI_FACTOR_SPECS,
    "rd_agent_baseline": RD_AGENT_BASELINE_SPECS,
}


def _safe_div(left: Any, right: Any) -> Any:
    """Division guarding exact zeros into NaN (never silently produces inf)."""
    if isinstance(right, pd.Series):
        denom = right.replace(0, np.nan)
        return left / denom
    if isinstance(right, (int, float)) and right == 0:
        raise ValueError("Division by zero in feature formula")
    return left / right


def _eval_ast_node(node: ast.AST, env: dict[str, pd.Series], df: pd.DataFrame) -> Any:
    """Evaluate a restricted AST expression over pandas Series without eval/exec."""
    if isinstance(node, ast.Expression):
        return _eval_ast_node(node.body, env, df)

    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float, bool)):
            return node.value
        raise ValueError(f"Unsupported literal in feature formula: {node.value!r}")

    if isinstance(node, ast.Name):
        if node.id not in env:
            raise ValueError(f"Unknown identifier in feature formula: {node.id!r}")
        return env[node.id]

    if isinstance(node, ast.UnaryOp):
        operand = _eval_ast_node(node.operand, env, df)
        if isinstance(node.op, ast.UAdd):
            return +operand
        if isinstance(node.op, ast.USub):
            return -operand
        raise ValueError(f"Unsupported unary operator: {type(node.op).__name__}")

    if isinstance(node, ast.BinOp):
        left = _eval_ast_node(node.left, env, df)
        right = _eval_ast_node(node.right, env, df)
        if isinstance(node.op, ast.Add):
            return left + right
        if isinstance(node.op, ast.Sub):
            return left - right
        if isinstance(node.op, ast.Mult):
            return left * right
        if isinstance(node.op, ast.Div):
            return _safe_div(left, right)
        if isinstance(node.op, ast.Pow):
            return left**right
        raise ValueError(f"Unsupported binary operator: {type(node.op).__name__}")

    if isinstance(node, ast.Call):
        return _eval_ast_call(node, env, df)

    raise ValueError(f"Disallowed AST node in feature formula: {type(node).__name__}")


def _eval_ast_call(node: ast.Call, env: dict[str, pd.Series], df: pd.DataFrame) -> Any:
    """Evaluate an allowlisted function or pandas Series/Window method call."""
    args = [_eval_ast_node(arg, env, df) for arg in node.args]
    kwargs = {kw.arg: _eval_ast_node(kw.value, env, df) for kw in node.keywords if kw.arg}

    if isinstance(node.func, ast.Name):
        fn = node.func.id
        if fn not in _ALLOWED_FUNCTIONS:
            raise ValueError(f"Function {fn!r} is not in feature formula allowlist")
        return _dispatch_function(fn, args, kwargs)

    if isinstance(node.func, ast.Attribute):
        method = node.func.attr
        if method.startswith("_"):
            raise ValueError(f"Private/dunder attribute {method!r} is forbidden")
        target = _eval_ast_node(node.func.value, env, df)
        if isinstance(target, pd.Series):
            if method not in _ALLOWED_SERIES_METHODS:
                raise ValueError(f"Series method {method!r} is not allowed")
            _guard_causal_method_args(method, args, kwargs)
            return getattr(target, method)(*args, **kwargs)
        if isinstance(
            target,
            (
                pd.core.window.rolling.Rolling,
                pd.core.window.ewm.ExponentialMovingWindow,
                pd.core.window.expanding.Expanding,
            ),
        ):
            if method not in _ALLOWED_WINDOW_METHODS:
                raise ValueError(f"Window method {method!r} is not allowed")
            return getattr(target, method)(*args, **kwargs)
        raise ValueError(f"Method call on disallowed target type: {type(target).__name__}")

    raise ValueError("Unsupported call target in feature formula")


def _guard_causal_method_args(method: str, args: list[Any], kwargs: dict[str, Any]) -> None:
    """Block lookahead arguments (negative shift/pct_change/diff, centered windows)."""
    if method == "shift":
        periods = args[0] if args else kwargs.get("periods", 1)
        if int(periods) < 0:
            raise ValueError(f"Negative shift({periods}) forbidden (lookahead)")
    elif method in {"pct_change", "diff"}:
        periods = args[0] if args else kwargs.get("periods", 1)
        if int(periods) < 1:
            raise ValueError(f"Non-positive {method}({periods}) forbidden (lookahead)")
    elif method == "rolling" and kwargs.get("center"):
        raise ValueError("Centered rolling window forbidden (lookahead)")


def _dispatch_function(fn: str, args: list[Any], kwargs: dict[str, Any]) -> pd.Series:
    if fn == "sma":
        return trend.sma(*args, **kwargs)
    if fn == "ema":
        return trend.ema(*args, **kwargs)
    if fn == "rsi":
        return momentum.rsi(*args, **kwargs)
    if fn == "atr":
        return volatility.atr(*args, **kwargs)
    if fn == "macd_histogram":
        return trend.macd(*args, **kwargs)["macd_histogram"]
    if fn == "log":
        series = args[0]
        clipped = series.where(series > 0)
        return pd.Series(np.log(clipped), index=series.index)
    # fn == "abs"
    return args[0].abs()


def evaluate_safe_formula(formula: str, df: pd.DataFrame) -> pd.Series:
    """Safely evaluate a causal feature formula via AST allowlist (no eval/exec)."""
    expr = formula.strip()
    if not expr:
        raise ValueError("Empty feature formula")
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError as exc:
        raise ValueError(f"Invalid feature formula syntax: {formula!r}") from exc

    env: dict[str, pd.Series] = {}
    for col in df.columns:
        env[str(col)] = df[col]
    if "close" in env:
        env.setdefault("high", env["close"])
        env.setdefault("low", env["close"])
        env.setdefault("open", env["close"])
        env.setdefault("volume", pd.Series(1.0, index=df.index))
        if "bb_middle" not in env or "bb_upper" not in env or "bb_lower" not in env:
            bb = volatility.bollinger_bands(env["close"], 20, 2.0)
            env.setdefault("bb_upper", bb["bb_upper"])
            env.setdefault("bb_middle", bb["bb_middle"])
            env.setdefault("bb_lower", bb["bb_lower"])

    result = _eval_ast_node(tree, env, df)
    if isinstance(result, pd.Series):
        return result.reindex(df.index)
    return pd.Series(float(result), index=df.index)


def _truncate_pit(df: pd.DataFrame | None, as_of_ms: int | None) -> pd.DataFrame | None:
    """Filter ``df`` to rows with ``timestamp <= as_of_ms`` (PIT fail-closed)."""
    if df is None or df.empty or as_of_ms is None or "timestamp" not in df.columns:
        return df
    ts = timestamp_series_to_ms(df["timestamp"])
    return df.loc[ts <= int(as_of_ms)].copy()


def _max_ts(df: pd.DataFrame | None) -> int | None:
    if df is None or df.empty or "timestamp" not in df.columns:
        return None
    ts = timestamp_series_to_ms(df["timestamp"]).dropna()
    if ts.empty:
        return None
    return int(ts.max())


class DefaultCanonicalFeaturePipeline:
    """Single-DAG implementation of :class:`CanonicalFeaturePipeline` & ``IndicatorComputer``."""

    def __init__(
        self,
        *,
        indicator_engine: IndicatorEngine | None = None,
        meta_engine: MetaFeatureEngine | None = None,
    ) -> None:
        self._indicators = indicator_engine or IndicatorEngine()
        self._meta = meta_engine or MetaFeatureEngine()

    def dag_hash(
        self,
        specs: Sequence[FeatureSpec] | None = None,
        *,
        timeframe: str | None = None,
        preset: str | None = None,
    ) -> str:
        """Deterministic SHA-256 hash over ordered feature DAG specification."""
        resolved_specs = self._resolve_specs(specs, preset=preset)
        payload = {
            "version": PIPELINE_SCHEMA_VERSION,
            "timeframe": timeframe,
            "preset": preset,
            "specs": [spec.to_dict() for spec in resolved_specs],
        }
        canonical_json = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(canonical_json.encode("utf-8")).hexdigest()

    def _resolve_specs(
        self,
        specs: Sequence[FeatureSpec] | None,
        *,
        preset: str | None = None,
    ) -> tuple[FeatureSpec, ...]:
        if preset is not None:
            if preset not in PRESET_REGISTRY:
                raise ValueError(
                    f"Unknown feature preset {preset!r}. Valid: {sorted(PRESET_REGISTRY)}"
                )
            return PRESET_REGISTRY[preset]
        if specs is not None:
            return tuple(specs)
        return tuple(FeatureSpec(name=n, source="indicator") for n in CLASSICAL_CORE_NAMES)

    def compute(
        self,
        ohlcv: pd.DataFrame,
        *,
        specs: Sequence[FeatureSpec] | None = None,
        funding: pd.DataFrame | None = None,
        open_interest: pd.DataFrame | None = None,
        trades: pd.DataFrame | None = None,
        timeframe: str | None = None,
        as_of_ms: int | None = None,
    ) -> FeatureFrame:
        """Compute canonical features in one causal pass up to ``as_of_ms``."""
        resolved_specs = self._resolve_specs(specs)
        return self._run_dag(
            ohlcv,
            resolved_specs,
            funding=funding,
            open_interest=open_interest,
            trades=trades,
            timeframe=timeframe,
            as_of_ms=as_of_ms,
            preset=None,
            only_feature_columns=False,
        )

    def compute_preset(
        self,
        ohlcv: pd.DataFrame,
        preset: str,
        *,
        timeframe: str | None = None,
        as_of_ms: int | None = None,
    ) -> FeatureFrame:
        """Compute a named canonical preset, returning only preset feature columns."""
        resolved_specs = self._resolve_specs(None, preset=preset)
        return self._run_dag(
            ohlcv,
            resolved_specs,
            funding=None,
            open_interest=None,
            trades=None,
            timeframe=timeframe,
            as_of_ms=as_of_ms,
            preset=preset,
            only_feature_columns=True,
        )

    def compute_bar(
        self,
        ohlcv_history: pd.DataFrame,
        *,
        specs: Sequence[FeatureSpec] | None = None,
        preset: str | None = None,
        funding: pd.DataFrame | None = None,
        open_interest: pd.DataFrame | None = None,
        trades: pd.DataFrame | None = None,
        timeframe: str | None = None,
        as_of_ms: int | None = None,
    ) -> pd.Series:
        """Online single-bar serving view over the exact same canonical DAG."""
        if preset is not None:
            frame = self.compute_preset(
                ohlcv_history,
                preset,
                timeframe=timeframe,
                as_of_ms=as_of_ms,
            )
        else:
            frame = self.compute(
                ohlcv_history,
                specs=specs,
                funding=funding,
                open_interest=open_interest,
                trades=trades,
                timeframe=timeframe,
                as_of_ms=as_of_ms,
            )
        if frame.df.empty:
            return pd.Series(dtype=float)
        return frame.df.iloc[-1]

    def compute_all(
        self, df: pd.DataFrame, indicator_names: list[str] | None = None
    ) -> pd.DataFrame:
        """IndicatorComputer Protocol adapter — routes FeatureStore through the canonical DAG."""
        if not indicator_names:
            return self._indicators.batch_calculate(df)
        specs = [FeatureSpec(name=name, source="indicator") for name in indicator_names]
        return self.compute(df, specs=specs).df

    def _run_dag(
        self,
        ohlcv: pd.DataFrame,
        specs: tuple[FeatureSpec, ...],
        *,
        funding: pd.DataFrame | None,
        open_interest: pd.DataFrame | None,
        trades: pd.DataFrame | None,
        timeframe: str | None,
        as_of_ms: int | None,
        preset: str | None,
        only_feature_columns: bool,
    ) -> FeatureFrame:
        dag_digest = self.dag_hash(specs, timeframe=timeframe, preset=preset)
        raw = _truncate_pit(ohlcv, as_of_ms)
        if raw is None or raw.empty:
            return FeatureFrame(
                df=pd.DataFrame(columns=[s.name for s in specs])
                if only_feature_columns
                else pd.DataFrame(),
                pipeline_dag_hash=dag_digest,
                max_source_ts_ms=None,
                warmup_mask=pd.Series(dtype=bool),
                feature_columns=tuple(s.name for s in specs),
                timeframe=timeframe,
            )

        funding_pit = _truncate_pit(funding, as_of_ms)
        oi_pit = _truncate_pit(open_interest, as_of_ms)
        trades_pit = _truncate_pit(trades, as_of_ms)

        work = raw.copy()
        indicator_names = [s.name for s in specs if s.source == "indicator"]
        if indicator_names:
            work = self._indicators.compute_all(work, indicator_names)

        needs_meta = (
            any(s.source == "meta" for s in specs)
            or (funding_pit is not None and not funding_pit.empty)
            or (oi_pit is not None and not oi_pit.empty)
        )
        if needs_meta:
            work = self._meta.compute_meta_features(
                work,
                funding_pit if funding_pit is not None else pd.DataFrame(),
                oi_pit if oi_pit is not None else pd.DataFrame(),
            )

        needs_cvd = any(s.source == "cvd" for s in specs) or (
            trades_pit is not None and not trades_pit.empty
        )
        if needs_cvd:
            work = self._append_cvd(work, trades_pit)

        for spec in specs:
            if spec.source == "formula":
                work[spec.name] = evaluate_safe_formula(spec.formula, work)

        feature_cols: list[str] = [s.name for s in specs if s.name in work.columns]
        if not only_feature_columns:
            for meta_col in (*FUNDING_FEATURE_COLUMNS, *OI_FEATURE_COLUMNS):
                if meta_col in work.columns and meta_col not in feature_cols:
                    feature_cols.append(meta_col)
            if "cvd" in work.columns and "cvd" not in feature_cols:
                feature_cols.append("cvd")

        out_df = work[feature_cols].copy() if only_feature_columns else work
        if feature_cols:
            warmup_mask = work[feature_cols].isna().any(axis=1)
        else:
            warmup_mask = pd.Series(False, index=work.index, dtype=bool)

        meta_max_funding_ts: int | None = None
        if "meta_max_funding_ts" in work.columns:
            vals = work["meta_max_funding_ts"].dropna()
            if not vals.empty:
                meta_max_funding_ts = int(vals.astype("int64").max())

        meta_max_oi_ts: int | None = None
        if "meta_max_oi_ts" in work.columns:
            vals = work["meta_max_oi_ts"].dropna()
            if not vals.empty:
                meta_max_oi_ts = int(vals.astype("int64").max())

        source_maxes = [
            ts
            for ts in (
                _max_ts(raw),
                _max_ts(funding_pit),
                _max_ts(oi_pit),
                _max_ts(trades_pit),
            )
            if ts is not None
        ]
        max_source_ts = max(source_maxes) if source_maxes else None

        return FeatureFrame(
            df=out_df,
            pipeline_dag_hash=dag_digest,
            max_source_ts_ms=max_source_ts,
            warmup_mask=warmup_mask,
            feature_columns=tuple(feature_cols),
            timeframe=timeframe,
            meta_max_funding_ts=meta_max_funding_ts,
            meta_max_oi_ts=meta_max_oi_ts,
        )

    @staticmethod
    def _append_cvd(work: pd.DataFrame, trades: pd.DataFrame | None) -> pd.DataFrame:
        out = work.copy()
        has_trades = (
            trades is not None
            and not trades.empty
            and "timestamp" in out.columns
            and all(c in trades.columns for c in ("timestamp", "price", "amount", "side"))
        )
        if has_trades and trades is not None:
            sorted_trades = trades.sort_values("timestamp")
            cvd_line = cvd_from_trades(
                sorted_trades["price"], sorted_trades["amount"], sorted_trades["side"]
            )
            bar_ts = timestamp_series_to_ms(out["timestamp"]).astype("int64").to_numpy()
            trade_ts = timestamp_series_to_ms(sorted_trades["timestamp"]).astype("int64").to_numpy()
            cvd_vals = cvd_line.to_numpy()
            aligned: list[float] = []
            idx = -1
            n_trades = len(trade_ts)
            for bt in bar_ts:
                while idx + 1 < n_trades and trade_ts[idx + 1] <= bt:
                    idx += 1
                aligned.append(float(cvd_vals[idx]) if idx >= 0 else 0.0)
            out["cvd"] = aligned
            out["cvd_source"] = "trades"
        elif "close" in out.columns and "volume" in out.columns:
            out["cvd"] = cvd_proxy(out["close"], out["volume"])
            out["cvd_source"] = "proxy"
        else:
            out["cvd"] = float("nan")
            out["cvd_source"] = "empty"
        return out


# Re-export volume helper reference for discoverability in canonical pipeline tests
_VOLUME_RATIO_REF = volume.volume_ratio
