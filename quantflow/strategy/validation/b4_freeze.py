"""Materialize B4 adjudication freeze from a baseline4 run package (W26a / W0-PR5).

Loads the freeze template via ``importlib.resources`` from
``quantflow.config.research`` so wheel installs work without repo docs.
Never upgrades to GO; never writes under ``baseline3/``.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from importlib import resources
from pathlib import Path
from typing import Any

TEMPLATE_RESOURCE = "baseline4-adjudication-freeze-template.json"


def load_freeze_template() -> dict[str, Any]:
    """Read the packaged B4 adjudication freeze template via importlib.resources."""
    raw = (
        resources.files("quantflow.config.research")
        .joinpath(TEMPLATE_RESOURCE)
        .read_text(encoding="utf-8")
    )
    data: dict[str, Any] = json.loads(raw)
    return data


def refuse_baseline3(path: Path) -> None:
    """Refuse any path containing a ``baseline3`` segment."""
    resolved = path.resolve()
    if "baseline3" in resolved.parts:
        raise ValueError(f"[b4-freeze] REFUSED baseline3 path: {resolved}")


_refuse_b3 = refuse_baseline3


def freeze(run_dir: Path) -> Path:
    """Materialize ``adjudication_frozen.json`` under ``run_dir``."""
    refuse_baseline3(run_dir)
    if not run_dir.is_dir():
        raise ValueError(f"[b4-freeze] missing run dir: {run_dir}")

    tmpl = load_freeze_template()
    meta_path = run_dir / "run_meta.json"
    adj_path = run_dir / "adjudication.json"
    meta: dict[str, Any] = (
        json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.is_file() else {}
    )
    adj: dict[str, Any] = (
        json.loads(adj_path.read_text(encoding="utf-8")) if adj_path.is_file() else {}
    )

    out = dict(tmpl)
    out["status"] = "FROZEN"
    if meta.get("contract_id"):
        out["contract_id"] = meta.get("contract_id")
    elif adj.get("contract_id"):
        out["contract_id"] = adj.get("contract_id")
    out["frozen_at"] = datetime.now(UTC).isoformat()
    out["source_run"] = str(run_dir).replace("\\", "/")
    out["verdict"] = adj.get("promotion") or adj.get("verdict") or "KEEP_BASELINE_0"
    out["upgrade"] = False
    out["keep_baseline0"] = True
    out["data_status"] = adj.get("status") or meta.get("mode") or "UNKNOWN"
    results = meta.get("results") or {}
    ch = results.get("funding_rate_b4") or {}
    cl = results.get("classic") or {}
    out["challenger"] = {
        "label": "funding_rate_b4",
        "full_orders": ch.get("n_fills"),
        "full_return_pct": ch.get("total_return_pct"),
        "full_sharpe": ch.get("sharpe_annualized"),
        "notes": adj.get("notes") or meta.get("notes") or [],
    }
    out["classic_control"] = {
        "full_return_pct": cl.get("total_return_pct"),
        "full_sharpe": cl.get("sharpe_annualized"),
        "full_orders": cl.get("n_fills"),
    }
    if meta.get("params"):
        out["b4_params"] = meta["params"]
    dest = run_dir / "adjudication_frozen.json"
    dest.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return dest


def run_freeze_b4(run_dir: str | Path) -> int:
    """Typed programmatic entry point returning shell exit code."""
    target = Path(run_dir)
    try:
        dest = freeze(target)
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 2
    print(json.dumps({"ok": True, "frozen": str(dest).replace("\\", "/")}))
    return 0


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for thin script wrappers."""
    ap = argparse.ArgumentParser(
        description="Materialize B4 adjudication freeze from a baseline4 run package."
    )
    ap.add_argument("--run-dir", required=True, help="baseline4/<run_id> directory")
    args = ap.parse_args(argv)
    return run_freeze_b4(args.run_dir)
