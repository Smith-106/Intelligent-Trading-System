"""Assert Elliott cost-grid package structure (W25b / W0-PR5 wheel-safe).

Checks structure only:
  - execution_path + data_fingerprint (W14)
  - fee_slip_grid (zero + production cells)
  - funding_tca present

Does **not** register, promote, or flip decision to GO.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path
from typing import Any

from quantflow.strategy.validation.cost_fidelity import (
    CostFidelityError,
    assert_promotion_cost_ready,
    require_cost_grid,
    require_funding_tca,
)
from quantflow.strategy.validation.promotion_path import (
    PromotionPathError,
    assert_promotion_path_ready,
    check_promotion_path,
)

DEFAULT_OUTPUT_DIR = Path("data") / "paper_replay" / "elliott_assert_tmp"


def load_package_report(path: Path) -> dict[str, Any]:
    """Load cost_report.json or build a minimal report from run_meta.json."""
    cost = path / "cost_report.json"
    meta = path / "run_meta.json"
    if cost.is_file():
        loaded: dict[str, Any] = json.loads(cost.read_text(encoding="utf-8"))
        return loaded
    if meta.is_file():
        meta_obj: dict[str, Any] = json.loads(meta.read_text(encoding="utf-8"))
        return {
            "execution_path": meta_obj.get("execution_path", "paper_replay"),
            "data_fingerprint": meta_obj.get("data_fingerprint"),
            "run_meta": meta_obj,
            "fee_slip_grid": meta_obj.get("fee_slip_grid"),
            "funding_tca": meta_obj.get("funding_tca"),
            "decision": meta_obj.get("decision", "NO_GO"),
        }
    raise FileNotFoundError(f"no cost_report.json or run_meta.json under {path}")


_load_report = load_package_report


def assert_package_report(report: dict[str, Any]) -> dict[str, Any]:
    """Return structured check result for an Elliott cost-grid package report."""
    path_soft = check_promotion_path(report, require_fingerprint=True)
    cost_ok = True
    reasons: list[str] = []
    try:
        require_cost_grid(report)
    except CostFidelityError as e:
        cost_ok = False
        reasons.append(str(e))
    try:
        require_funding_tca(report)
    except CostFidelityError as e:
        cost_ok = False
        reasons.append(str(e))

    full_ok = True
    full_err: str | None = None
    try:
        assert_promotion_path_ready(report, require_fingerprint=True)
        assert_promotion_cost_ready(
            report,
            require_funding=True,
            require_execution_path=True,
            require_fingerprint=True,
        )
    except (PromotionPathError, CostFidelityError, ValueError) as e:
        full_ok = False
        full_err = str(e)

    return {
        "path_check": path_soft,
        "cost_structure_ok": cost_ok,
        "cost_reasons": reasons,
        "full_register_structure_ok": full_ok,
        "full_error": full_err,
        "promotion_eligible_claim": report.get("promotion_eligible"),
        "decision": report.get("decision"),
        "note": "Structure pass ≠ GO. Human adjudication + streak still required.",
    }


def run_assert_elliott(
    dir_path: str | Path | None = None,
    *,
    build: bool = False,
    n_bars: int = 80,
    reseat: bool = True,
    require_full: bool = True,
) -> int:
    """Typed programmatic entry point (no sys.argv mutation)."""
    report: dict[str, Any]
    if build:
        from quantflow.trading.elliott_cost_grid_contract import (
            build_elliott_cost_grid_package,
        )

        out = Path(dir_path) if dir_path else DEFAULT_OUTPUT_DIR
        pkg = asyncio.run(
            build_elliott_cost_grid_package(
                n_bars=n_bars,
                reseat=bool(reseat),
                output_dir=out,
            )
        )
        report = pkg.report
        print(f"[assert] built package under {out}", file=sys.stderr)
    else:
        if not dir_path:
            print("--dir required unless --build", file=sys.stderr)
            return 2
        report = load_package_report(Path(dir_path))

    result = assert_package_report(report)
    print(json.dumps(result, indent=2, ensure_ascii=False, default=str))
    if require_full and not result["full_register_structure_ok"]:
        return 1
    if not result["path_check"].get("passed") or not result["cost_structure_ok"]:
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for thin script wrappers."""
    ap = argparse.ArgumentParser(
        description="Assert Elliott cost-grid package structure (not auto-GO)."
    )
    ap.add_argument("--dir", type=str, default=None, help="Package directory")
    ap.add_argument("--build", action="store_true", help="Build synthetic package first")
    ap.add_argument("--n-bars", type=int, default=80)
    ap.add_argument("--reseat", action=argparse.BooleanOptionalAction, default=True)
    ap.add_argument(
        "--require-full",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Exit 1 if full register structure fails",
    )
    args = ap.parse_args(argv)
    return run_assert_elliott(
        args.dir,
        build=bool(args.build),
        n_bars=int(args.n_bars),
        reseat=bool(args.reseat),
        require_full=bool(args.require_full),
    )
