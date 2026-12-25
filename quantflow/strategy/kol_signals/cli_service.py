"""KOL Discord ingest + advisory consensus CLI service (W0-PR5).

Migrated from ``scripts/kol_discord_ingest.py`` so wheel installs and
``quantflow kol-ingest`` never import from ``scripts.*`` or mutate ``sys.argv``.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from quantflow.common.redaction import redact_secrets
from quantflow.strategy.kol_signals.aggregator import aggregate_consensus
from quantflow.strategy.kol_signals.discord_ingest import (
    ingest_channel_poll,
    ingest_export_file,
)
from quantflow.strategy.kol_signals.reference_weight import (
    ReferenceWeightConfig,
    build_reference_snapshot,
    load_consensus_reports,
    market_assessment,
)
from quantflow.strategy.kol_signals.registry import load_kol_registry
from quantflow.strategy.kol_signals.store import KolSignalStore

DEFAULT_REGISTRY = "quantflow/config/kol_registry.yaml"
DEFAULT_DATA_DIR = "data/kol_signals"
DEFAULT_CONSENSUS_OUT = "data/kol_signals/latest_consensus.json"
DEFAULT_REFERENCE_OUT = "data/kol_signals/latest_reference.json"


def run_kol_export(
    path: str,
    *,
    registry: str = DEFAULT_REGISTRY,
    data_dir: str = DEFAULT_DATA_DIR,
    images: bool = False,
    ocr: str = "none",
) -> int:
    """Ingest a DiscordChatExporter JSON file into the local KOL store."""
    store = KolSignalStore(data_dir)
    result = ingest_export_file(
        path,
        registry_path=registry,
        store=store,
        process_images=images,
        ocr_backend=ocr,
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


def run_kol_poll(
    *,
    channel: str = "",
    limit: int = 50,
    images: bool = True,
    ocr: str = "auto",
    registry: str = DEFAULT_REGISTRY,
    data_dir: str = DEFAULT_DATA_DIR,
) -> int:
    """Poll Discord channels from arguments or the KOL registry."""
    sources = load_kol_registry(registry)
    channels: list[str] = []
    if channel:
        channels = [channel]
    else:
        for src in sources:
            if src.enabled and src.platform == "discord":
                channels.extend(src.channel_ids)
    if not channels:
        print(
            "No channels: pass --channel ID or enable sources with channel_ids "
            "in quantflow/config/kol_registry.yaml",
            file=sys.stderr,
        )
        return 2
    store = KolSignalStore(data_dir)
    results: list[dict[str, Any]] = []
    for ch in channels:
        try:
            r = ingest_channel_poll(
                ch,
                registry_path=registry,
                store=store,
                limit=limit,
                process_images=images,
                ocr_backend=ocr,
            )
            results.append(r)
            print(f"[poll] channel={ch} ingested={r['ingested']} skipped={r['skipped']}")
        except Exception as exc:
            safe_err = redact_secrets(str(exc))
            print(f"[poll] channel={ch} ERROR {safe_err}", file=sys.stderr)
            results.append({"channel_id": ch, "error": safe_err})
    print(json.dumps({"results": results}, indent=2, ensure_ascii=False))
    return 0


def run_kol_consensus(
    *,
    window_hours: float = 6.0,
    min_sources: int = 2,
    min_score: float = 0.35,
    min_confidence: float = 0.35,
    out: str = DEFAULT_CONSENSUS_OUT,
    data_dir: str = DEFAULT_DATA_DIR,
) -> int:
    """Aggregate stored KOL signals into advisory consensus JSON."""
    store = KolSignalStore(data_dir)
    signals = store.load_signals()
    window_ms = int(window_hours * 3600 * 1000)
    reports = aggregate_consensus(
        signals,
        window_ms=window_ms,
        min_sources=min_sources,
        min_score=min_score,
        min_confidence=min_confidence,
    )
    payload = [r.to_dict() for r in reports]
    store.append_consensus(payload)
    out_obj = {
        "n_signals": len(signals),
        "n_reports": len(reports),
        "actionable": [r for r in payload if r.get("actionable")],
        "all": payload,
    }
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(
            json.dumps(out_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        print(f"written {out}")
    print(json.dumps(out_obj, indent=2, ensure_ascii=False)[:4000])
    return 0


def run_kol_reference(
    *,
    consensus: str = DEFAULT_CONSENSUS_OUT,
    symbols: str = "",
    system_side: str = "",
    window_hours: float = 6.0,
    min_sources: int = 2,
    min_score: float = 0.35,
    min_confidence: float = 0.35,
    max_boost: float = 0.15,
    max_cut: float = 0.25,
    allow_non_actionable: bool = False,
    out: str = DEFAULT_REFERENCE_OUT,
    data_dir: str = DEFAULT_DATA_DIR,
) -> int:
    """Show market assessment and per-symbol advisory size multipliers."""
    reports = load_consensus_reports(consensus)
    if not reports:
        store = KolSignalStore(data_dir)
        reports = aggregate_consensus(
            store.load_signals(),
            window_ms=int(window_hours * 3600 * 1000),
            min_sources=min_sources,
            min_score=min_score,
            min_confidence=min_confidence,
        )
    sym_list = [s.strip() for s in symbols.split(",") if s.strip()]
    if not sym_list:
        sym_list = sorted({r.symbol for r in reports if r.symbol})
    dirs: dict[str, str] = {}
    if system_side:
        for part in system_side.split(","):
            if "=" in part:
                k, v = part.split("=", 1)
                dirs[k.strip()] = v.strip()
    cfg = ReferenceWeightConfig(
        enabled=True,
        max_boost=max_boost,
        max_cut=max_cut,
        min_abs_score=min_score,
        require_actionable=not allow_non_actionable,
    )
    snap = build_reference_snapshot(
        sym_list,
        system_directions=dirs,
        reports=reports,
        config=cfg,
    )
    if not sym_list:
        snap["market_assessment"] = market_assessment(reports).to_dict()
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(
            json.dumps(snap, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        print(f"written {out}")
    print(json.dumps(snap, indent=2, ensure_ascii=False)[:5000])
    return 0


def run_kol_ingest(
    action: str,
    *,
    path: str = "",
    channel: str = "",
    limit: int = 50,
    images: bool = False,
    ocr: str = "none",
    registry: str = DEFAULT_REGISTRY,
    data_dir: str = DEFAULT_DATA_DIR,
    window_hours: float = 6.0,
    min_sources: int = 2,
) -> int:
    """Unified programmatic entrypoint for ``quantflow kol-ingest`` (no sys.argv mutation)."""
    if action == "export":
        return run_kol_export(path, registry=registry, data_dir=data_dir, images=images, ocr=ocr)
    if action == "poll":
        return run_kol_poll(
            channel=channel,
            limit=limit,
            images=images,
            ocr=ocr if ocr != "none" else "auto",
            registry=registry,
            data_dir=data_dir,
        )
    if action == "consensus":
        return run_kol_consensus(
            window_hours=window_hours,
            min_sources=min_sources,
            data_dir=data_dir,
        )
    raise ValueError(f"Unsupported kol-ingest action: {action!r}")


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for thin script wrappers."""
    ap = argparse.ArgumentParser(description="KOL Discord ingest + advisory consensus CLI.")
    ap.add_argument("--registry", default=DEFAULT_REGISTRY, help="KOL registry YAML")
    ap.add_argument("--data-dir", default=DEFAULT_DATA_DIR, help="JSONL store directory")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_exp = sub.add_parser("export", help="Ingest Discord export JSON")
    p_exp.add_argument("path", help="Export JSON path")
    p_exp.add_argument("--images", action="store_true")
    p_exp.add_argument(
        "--ocr", default="none", choices=["none", "auto", "tesseract", "vision_stub"]
    )

    p_poll = sub.add_parser("poll", help="Poll Discord channels (bot token)")
    p_poll.add_argument("--channel", default="")
    p_poll.add_argument("--limit", type=int, default=50)
    p_poll.add_argument("--images", action="store_true", default=True)
    p_poll.add_argument("--no-images", action="store_false", dest="images")
    p_poll.add_argument(
        "--ocr", default="auto", choices=["none", "auto", "tesseract", "vision_stub"]
    )

    p_con = sub.add_parser("consensus", help="Aggregate stored signals")
    p_con.add_argument("--window-hours", type=float, default=6.0)
    p_con.add_argument("--min-sources", type=int, default=2)
    p_con.add_argument("--min-score", type=float, default=0.35)
    p_con.add_argument("--min-confidence", type=float, default=0.35)
    p_con.add_argument("--out", default=DEFAULT_CONSENSUS_OUT)

    p_ref = sub.add_parser("reference", help="Market assessment + size multipliers")
    p_ref.add_argument("--consensus", default=DEFAULT_CONSENSUS_OUT)
    p_ref.add_argument("--symbols", default="")
    p_ref.add_argument("--system-side", default="")
    p_ref.add_argument("--window-hours", type=float, default=6.0)
    p_ref.add_argument("--min-sources", type=int, default=2)
    p_ref.add_argument("--min-score", type=float, default=0.35)
    p_ref.add_argument("--min-confidence", type=float, default=0.35)
    p_ref.add_argument("--max-boost", type=float, default=0.15)
    p_ref.add_argument("--max-cut", type=float, default=0.25)
    p_ref.add_argument("--allow-non-actionable", action="store_true")
    p_ref.add_argument("--out", default=DEFAULT_REFERENCE_OUT)

    args = ap.parse_args(argv)
    if args.cmd == "export":
        return run_kol_export(
            args.path,
            registry=args.registry,
            data_dir=args.data_dir,
            images=bool(args.images),
            ocr=args.ocr,
        )
    if args.cmd == "poll":
        return run_kol_poll(
            channel=args.channel,
            limit=int(args.limit),
            images=bool(args.images),
            ocr=args.ocr,
            registry=args.registry,
            data_dir=args.data_dir,
        )
    if args.cmd == "consensus":
        return run_kol_consensus(
            window_hours=float(args.window_hours),
            min_sources=int(args.min_sources),
            min_score=float(args.min_score),
            min_confidence=float(args.min_confidence),
            out=args.out,
            data_dir=args.data_dir,
        )
    return run_kol_reference(
        consensus=args.consensus,
        symbols=args.symbols,
        system_side=args.system_side,
        window_hours=float(args.window_hours),
        min_sources=int(args.min_sources),
        min_score=float(args.min_score),
        min_confidence=float(args.min_confidence),
        max_boost=float(args.max_boost),
        max_cut=float(args.max_cut),
        allow_non_actionable=bool(args.allow_non_actionable),
        out=args.out,
        data_dir=args.data_dir,
    )
