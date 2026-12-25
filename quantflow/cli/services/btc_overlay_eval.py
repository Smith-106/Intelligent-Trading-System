"""BTC beta+overlay vs BTC HODL product evaluation service (W0-PR5).

Migrated from ``scripts/run_btc_beta_overlay_eval.py`` so CLI and wheel
installs never import from ``scripts.*`` or mutate ``sys.argv``.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import pandas as pd

from quantflow.data.store import DataStore
from quantflow.signal.book_risk_budget import default_highflyer_style_budget
from quantflow.strategy.research.benchmark_excess import (
    buy_hold_equity_from_close,
    equity_stats,
    excess_vs_benchmark,
    gate_beats_benchmark,
)
from quantflow.strategy.research.beta_overlay import simulate_beta_overlay
from quantflow.strategy.research.contract_pin import parse_window_ms

DEFAULT_START = "2021-01-01"
DEFAULT_END = "2026-08-04"
DEFAULT_B0 = Path("data") / "paper_replay" / "baseline0" / "multi_symbol_replay.json"
DEFAULT_OUT = Path("data") / "paper_replay" / "beta_overlay" / "eval.json"


def load_btc_1h(start: str, end: str) -> pd.DataFrame:
    """Load BTC/USDT 1h bars from the local parquet DataStore."""
    start_ms, end_ms = parse_window_ms(start, end)
    store = DataStore("data/parquet", ":memory:")
    try:
        df = store.query("BTC/USDT", start=start_ms, end=end_ms, timeframe="1h")
    finally:
        store.close()
    if df is None or df.empty:
        raise ValueError("no BTC/USDT 1h bars in window")
    return df.sort_values("timestamp").reset_index(drop=True)


def b0_proxy_from_artifact(path: Path) -> dict[str, Any] | None:
    """Extract Baseline-0 shared_risk_parity summary if artifact exists."""
    if not path.is_file():
        return None
    data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    srp = data.get("shared_risk_parity") or {}
    return {
        "source": str(path),
        "return_pct": srp.get("return_pct"),
        "max_drawdown_pct": srp.get("max_drawdown_pct"),
        "sharpe_annualized": srp.get("sharpe_annualized"),
        "orders": srp.get("orders"),
        "window": data.get("window"),
    }


def run_btc_overlay_eval(
    *,
    start: str = DEFAULT_START,
    end: str = DEFAULT_END,
    overlay_weight: float = 0.30,
    fee: float = 0.001,
    slip: float = 0.001,
    fast: int = 96,
    slow: int = 400,
    mode: str = "reduce_off",
    sweep: bool = False,
    b0_artifact: str | Path = DEFAULT_B0,
    out: str | Path = DEFAULT_OUT,
    json_stdout: bool = False,
) -> int:
    """Run BTC beta+overlay vs HODL evaluation and write JSON report."""
    b0_path = Path(b0_artifact)
    out_path = Path(out)

    df = load_btc_1h(start, end)
    close = df["close"].astype(float)
    btc_eq = buy_hold_equity_from_close(close)
    btc_stats = equity_stats(btc_eq)

    sweep_rows: list[dict[str, Any]] = []
    if sweep:
        seen: set[tuple[Any, ...]] = set()
        for w in (0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35):
            for sweep_mode in ("add_on", "reduce_off"):
                for f_i, s_i in ((fast, slow), (48, 200), (96, 400)):
                    key = (sweep_mode, w, f_i, s_i)
                    if key in seen:
                        continue
                    seen.add(key)
                    eq_i, meta_i = simulate_beta_overlay(
                        close,
                        overlay_weight=w,
                        fee=fee,
                        slip=slip,
                        fast=f_i,
                        slow=s_i,
                        mode=sweep_mode,
                    )
                    vs_i = excess_vs_benchmark(
                        eq_i,
                        btc_eq,
                        label=f"{sweep_mode}_w{w}_f{f_i}s{s_i}",
                        benchmark_label="BTC_HODL",
                    )
                    sweep_rows.append(
                        {
                            "mode": sweep_mode,
                            "overlay_weight": w,
                            "fast": f_i,
                            "slow": s_i,
                            "return_pct": vs_i.strategy_return_pct,
                            "excess_return_pct": vs_i.excess_return_pct,
                            "max_dd_pct": vs_i.strategy_max_dd_pct,
                            "beats_benchmark": vs_i.beats_benchmark,
                            "mean_exposure": meta_i["mean_exposure"],
                            "turnover": meta_i["overlay_turnover_units"],
                        }
                    )
        sweep_rows.sort(key=lambda r: r["excess_return_pct"], reverse=True)
        best = sweep_rows[0]
        overlay_weight = float(best["overlay_weight"])
        mode = str(best["mode"])
        fast = int(best["fast"])
        slow = int(best["slow"])

    overlay_eq, overlay_meta = simulate_beta_overlay(
        close,
        overlay_weight=overlay_weight,
        fee=fee,
        slip=slip,
        fast=fast,
        slow=slow,
        mode=mode,
    )
    overlay_vs = excess_vs_benchmark(
        overlay_eq,
        btc_eq,
        label="BETA_OVERLAY",
        benchmark_label="BTC_HODL",
        cost_drag_note=f"fee+slip={fee + slip} on overlay rebalances only; mode={mode}",
    )
    overlay_gate = gate_beats_benchmark(overlay_vs)

    budget = default_highflyer_style_budget(overlay_sleeve=overlay_weight)
    budget_demo = budget.check(
        equity=100_000.0,
        current_gross=100_000.0 * (1.0 - overlay_weight),
        current_net=100_000.0 * (1.0 - overlay_weight),
        proposed_notional_delta=100_000.0 * overlay_weight,
        sleeve="overlay",
        sleeve_current_notional=0.0,
        current_drawdown=0.0,
    )

    b0 = b0_proxy_from_artifact(b0_path)
    b0_excess: dict[str, Any] | None = None
    if b0 and b0.get("return_pct") is not None:
        b0_excess = {
            "strategy_return_pct": b0["return_pct"],
            "benchmark_return_pct": btc_stats["return_pct"],
            "excess_return_pct": round(float(b0["return_pct"]) - float(btc_stats["return_pct"]), 6),
            "beats_benchmark": float(b0["return_pct"]) > float(btc_stats["return_pct"]),
            "note": "scalar full-window compare; B0 is multi-symbol shared RP not pure BTC",
        }

    cycle: dict[str, Any] | None = None
    try:
        c_start, c_end = parse_window_ms("2022-11-01", end)
        mask = (df["timestamp"] >= c_start) & (df["timestamp"] <= c_end)
        c_close = df.loc[mask, "close"].astype(float).reset_index(drop=True)
        if len(c_close) > slow + 5:
            c_btc = buy_hold_equity_from_close(c_close)
            c_ov, _ = simulate_beta_overlay(
                c_close,
                overlay_weight=overlay_weight,
                fee=fee,
                slip=slip,
                fast=fast,
                slow=slow,
                mode=mode,
            )
            cycle = excess_vs_benchmark(
                c_ov, c_btc, label="BETA_OVERLAY_POST_2022_LOW", benchmark_label="BTC_HODL"
            ).to_dict()
    except Exception as exc:
        cycle = {"error": str(exc)}

    cost_matrix: list[dict[str, Any]] = []
    for c_fee, c_slip, tag in (
        (0.0, 0.0, "zero"),
        (0.0002, 0.0002, "maker_like"),
        (0.001, 0.001, "taker"),
    ):
        eq_c, meta_c = simulate_beta_overlay(
            close,
            overlay_weight=overlay_weight,
            fee=c_fee,
            slip=c_slip,
            fast=fast,
            slow=slow,
            mode=mode,
        )
        vs_c = excess_vs_benchmark(
            eq_c, btc_eq, label=f"BETA_OVERLAY_{tag}", benchmark_label="BTC_HODL"
        )
        g_c = gate_beats_benchmark(vs_c)
        cost_matrix.append(
            {
                "tag": tag,
                "fee": c_fee,
                "slip": c_slip,
                "excess_return_pct": vs_c.excess_return_pct,
                "return_pct": vs_c.strategy_return_pct,
                "max_dd_pct": vs_c.strategy_max_dd_pct,
                "gate": g_c["decision"],
                "meta": meta_c,
            }
        )

    report: dict[str, Any] = {
        "contract": "HF-BETA-OVERLAY-EVAL-20260810",
        "north_star_note": (
            "Product success = beat or not-lose BTC HODL after costs; "
            "research PAPER-GO alone is insufficient."
        ),
        "window": {"start": start, "end": end, "bars": len(df)},
        "btc_hodl": btc_stats,
        "beta_overlay": {
            "meta": overlay_meta,
            "stats": equity_stats(overlay_eq),
            "vs_btc": overlay_vs.to_dict(),
            "product_gate": overlay_gate,
        },
        "sweep": sweep_rows,
        "b0_shared_rp_artifact": b0,
        "b0_vs_btc_scalar": b0_excess,
        "cycle_slice_post_2022_low": cycle,
        "book_risk_budget": {
            "config": budget.to_dict(),
            "demo_overlay_allocate": budget_demo,
        },
        "ranking_by_return": sorted(
            [
                {"name": "BTC_HODL", "return_pct": btc_stats["return_pct"]},
                {"name": "BETA_OVERLAY", "return_pct": overlay_vs.strategy_return_pct},
                {"name": "B0_SHARED_RP", "return_pct": (b0 or {}).get("return_pct")},
            ],
            key=lambda x: (x["return_pct"] is not None, x["return_pct"] or -1e99),
            reverse=True,
        ),
        "cost_matrix": cost_matrix,
        "product_summary": {
            "b0_beats_btc": bool(b0_excess and b0_excess["beats_benchmark"]),
            "overlay_beats_btc_taker": any(
                r["tag"] == "taker" and r["gate"] == "PASS" for r in cost_matrix
            ),
            "overlay_beats_btc_maker_like": any(
                r["tag"] == "maker_like" and r["gate"] == "PASS" for r in cost_matrix
            ),
            "gap_closed_vs_b0": (
                overlay_vs.strategy_return_pct - float((b0 or {}).get("return_pct") or 0.0)
            ),
            "highflyer_principle": (
                "beta sleeve + capped overlay + book risk budget; "
                "not 万卡 copy — production organization"
            ),
        },
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("=== BTC beta+overlay vs HODL ===")
    print(f"window {start} → {end} bars={len(df)}")
    print(
        f"BTC_HODL     ret={btc_stats['return_pct']:+.2f}% "
        f"maxDD={btc_stats['max_dd_pct']:.2f}% sh={btc_stats['sharpe']:.3f}"
    )
    print(
        f"BETA_OVERLAY ret={overlay_vs.strategy_return_pct:+.2f}% "
        f"excess={overlay_vs.excess_return_pct:+.2f}pp "
        f"maxDD={overlay_vs.strategy_max_dd_pct:.2f}% "
        f"gate={overlay_gate['decision']}"
    )
    if b0_excess:
        print(
            f"B0_SHARED_RP ret={b0_excess['strategy_return_pct']:+.2f}% "
            f"excess={b0_excess['excess_return_pct']:+.2f}pp "
            f"beats={b0_excess['beats_benchmark']}"
        )
    print("cost_matrix:")
    for row in cost_matrix:
        print(f"  {row['tag']:12} excess={row['excess_return_pct']:+.2f}pp gate={row['gate']}")
    print(f"written {out_path}")
    if json_stdout:
        print(json.dumps(report, ensure_ascii=False))
    return 0


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for thin script wrappers."""
    ap = argparse.ArgumentParser(description="Evaluate BTC beta+overlay vs BTC HODL.")
    ap.add_argument("--start", default=DEFAULT_START)
    ap.add_argument("--end", default=DEFAULT_END)
    ap.add_argument("--overlay-weight", type=float, default=0.30)
    ap.add_argument("--fee", type=float, default=0.001)
    ap.add_argument("--slip", type=float, default=0.001)
    ap.add_argument("--fast", type=int, default=96)
    ap.add_argument("--slow", type=int, default=400)
    ap.add_argument("--mode", choices=("add_on", "reduce_off"), default="reduce_off")
    ap.add_argument("--sweep", action="store_true")
    ap.add_argument("--b0-artifact", type=Path, default=DEFAULT_B0)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--json-stdout", action="store_true")
    args = ap.parse_args(argv)
    return run_btc_overlay_eval(
        start=args.start,
        end=args.end,
        overlay_weight=args.overlay_weight,
        fee=args.fee,
        slip=args.slip,
        fast=args.fast,
        slow=args.slow,
        mode=args.mode,
        sweep=bool(args.sweep),
        b0_artifact=args.b0_artifact,
        out=args.out,
        json_stdout=bool(args.json_stdout),
    )
