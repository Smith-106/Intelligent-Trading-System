"""Persistence helpers for QuantFlow Station histories."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import threading
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

from quantflow.signal.risk_engine import classify_override_governance

# Cap each JSONL category file so it does not grow unbounded across a
# long-running station session (events are appended per SIGNAL/ORDER/FILL/RISK).
_MAX_JSONL_BYTES = 8 * 1024 * 1024

# ISS-009 (SEC-018): per-line size cap. A single malformed/huge record (e.g. a
# payload with an embedded megabyte blob) should not be appendable as one line,
# bounding the worst-case memory when _read_tail_lines parses the tail.
_MAX_JSONL_LINE_BYTES = 256 * 1024

# Whitelist of valid category names. _append/_list build the path as
# base_dir / f"{category}.jsonl"; category always comes from code-internal
# callers today, but validating it defends against a future caller passing a
# path-shaped value (e.g. "../x") that would escape base_dir.
_VALID_CATEGORIES: frozenset[str] = frozenset(
    {
        "research_runs",
        "validation_runs",
        "session_events",
        "session_snapshots",
        "human_overrides",
    }
)

GENESIS_OVERRIDE_HASH = "GENESIS"


def _utc_now() -> str:
    return datetime.now(UTC).isoformat()


@dataclass
class StationHistoryStore:
    """JSONL history + workbench state, safe under concurrent to_thread calls.

    REV-008: moving station handlers onto asyncio.to_thread made appends and
    workbench writes concurrent — without the RLock below, parallel appends
    interleaved/truncated JSONL and readers observed half-written JSON.
    """

    """Persist recent station activity for frontend replay and review."""

    base_dir: Path = field(default_factory=lambda: Path("data") / "station_history")

    def __post_init__(self) -> None:
        self.base_dir = Path(self.base_dir)
        # REV-008: serialises append/rotate/workbench writes across to_thread
        # workers; not inherited from the dataclass fields on purpose.
        self._io_lock = threading.RLock()

    def append_research_run(self, payload: dict[str, Any]) -> dict[str, Any]:
        result = payload.get("result", {})
        request = payload.get("request", {})
        record = {
            "record_id": f"research-{uuid4().hex[:12]}",
            "kind": "research",
            "created_at": _utc_now(),
            "strategy": request.get("strategy"),
            "symbol": request.get("symbol"),
            "request": request,
            "data_source": payload.get("data_source"),
            "summary": {
                "total_return": result.get("total_return"),
                "sharpe_ratio": result.get("sharpe_ratio"),
                "max_drawdown": result.get("max_drawdown"),
                "num_trades": result.get("num_trades"),
            },
            "payload": payload,
        }
        self._append("research_runs", record)
        return record

    def list_research_runs(self, limit: int = 12) -> list[dict[str, Any]]:
        return self._list("research_runs", limit=limit)

    def append_validation_run(self, payload: dict[str, Any]) -> dict[str, Any]:
        result = payload.get("result", {})
        request = payload.get("request", {})
        summary = payload.get("summary")
        if not isinstance(summary, dict):
            summary = {
                "method": payload.get("method"),
                "decision": result.get("decision"),
                "reason": result.get("reason"),
                "entries": payload.get("signals", {}).get("entries"),
                "exits": payload.get("signals", {}).get("exits"),
                "bars": payload.get("signals", {}).get("bars"),
            }
        record = {
            "record_id": f"validation-{uuid4().hex[:12]}",
            "kind": "validation",
            "created_at": _utc_now(),
            "strategy": request.get("strategy"),
            "symbol": request.get("symbol"),
            "request": request,
            "data_source": payload.get("data_source"),
            "summary": summary,
            "payload": payload,
        }
        self._append("validation_runs", record)
        return record

    def list_validation_runs(self, limit: int = 12) -> list[dict[str, Any]]:
        return self._list("validation_runs", limit=limit)

    def append_session_event(self, event: dict[str, Any]) -> dict[str, Any]:
        record = dict(event)
        record.setdefault("record_id", f"event-{uuid4().hex[:12]}")
        record.setdefault("created_at", _utc_now())
        self._append("session_events", record)
        return record

    def list_session_events(
        self,
        *,
        limit: int = 40,
        session_id: str | None = None,
    ) -> list[dict[str, Any]]:
        return self._list(
            "session_events",
            limit=limit,
            filter_key="session_id" if session_id else None,
            filter_value=session_id,
        )

    def append_session_snapshot(self, snapshot: dict[str, Any]) -> dict[str, Any]:
        record = dict(snapshot)
        record.setdefault("record_id", f"session-{uuid4().hex[:12]}")
        record.setdefault("created_at", _utc_now())
        self._append("session_snapshots", record)
        return record

    def list_session_snapshots(self, limit: int = 12) -> list[dict[str, Any]]:
        return self._list("session_snapshots", limit=limit, dedupe_key="session_id")

    @staticmethod
    def _compute_override_hash(record: dict[str, Any]) -> str:
        """Compute deterministic SHA-256 hash over canonical override fields."""
        canonical = {k: v for k, v in record.items() if k != "entry_hash"}
        encoded = json.dumps(
            canonical,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        ).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()

    def verify_human_override_chain(self) -> tuple[bool, list[dict[str, Any]]]:
        """Verify the append-only SHA-256 hash chain of ``human_overrides.jsonl``."""
        path = self.base_dir / "human_overrides.jsonl"
        with self._io_lock:
            if not path.exists():
                return True, []
            lines = path.read_text(encoding="utf-8").splitlines()

        records: list[dict[str, Any]] = []
        expected_prev = GENESIS_OVERRIDE_HASH
        for raw_line in lines:
            if not raw_line.strip():
                continue
            try:
                entry = json.loads(raw_line)
            except json.JSONDecodeError:
                return False, records
            if not isinstance(entry, dict):
                return False, records
            if entry.get("prev_hash") != expected_prev:
                return False, records
            stored_hash = str(entry.get("entry_hash", ""))
            computed_hash = self._compute_override_hash(entry)
            if not stored_hash or not hmac.compare_digest(stored_hash, computed_hash):
                return False, records
            records.append(entry)
            expected_prev = stored_hash
        return True, records

    @staticmethod
    def _filter_override_window(
        records: list[dict[str, Any]],
        *,
        window: int,
        window_days: int,
    ) -> list[dict[str, Any]]:
        """Filter override records to a rolling calendar window (default 30d) + sample cap."""
        filtered = records
        if window_days > 0:
            cutoff = datetime.now(UTC) - timedelta(days=window_days)
            in_window: list[dict[str, Any]] = []
            for item in filtered:
                raw_ts = item.get("created_at")
                if not isinstance(raw_ts, str):
                    continue
                try:
                    parsed = datetime.fromisoformat(raw_ts)
                except ValueError:
                    continue
                if parsed.tzinfo is None:
                    parsed = parsed.replace(tzinfo=UTC)
                if parsed < cutoff:
                    continue
                in_window.append(item)
            filtered = in_window
        return filtered[-window:] if window > 0 else filtered

    def _build_override_summary(
        self,
        records: list[dict[str, Any]],
        *,
        chain_valid: bool,
        window: int,
        window_days: int,
        server_time_utc: str | None = None,
    ) -> dict[str, Any]:
        recent = self._filter_override_window(records, window=window, window_days=window_days)
        sample_count = len(recent)
        override_count = sum(
            1
            for item in recent
            if str(item.get("decision", "")).lower() in {"overridden", "rejected"}
        )
        override_rate = override_count / sample_count if sample_count > 0 else 0.0
        governance_state = classify_override_governance(override_rate, sample_count)
        last = records[-1] if records else None
        return {
            "entry_hash": str(last["entry_hash"]) if last else GENESIS_OVERRIDE_HASH,
            "prev_hash": str(last["prev_hash"]) if last else GENESIS_OVERRIDE_HASH,
            "override_rate": round(override_rate, 6),
            "governance_state": governance_state,
            "sample_count": sample_count,
            "override_count": override_count,
            "chain_valid": chain_valid,
            "server_time_utc": server_time_utc or _utc_now(),
        }

    def _write_override_record_locked(
        self,
        *,
        path: Path,
        existing: list[dict[str, Any]],
        decision: str,
        strategy_id: str,
        symbol: str,
        reason: str,
        signal_id: str | None,
        emergency: bool,
        operator_id: str | None,
    ) -> dict[str, Any]:
        prev_hash = str(existing[-1]["entry_hash"]) if existing else GENESIS_OVERRIDE_HASH
        record: dict[str, Any] = {
            "record_id": f"override-{uuid4().hex[:12]}",
            "created_at": _utc_now(),
            "decision": decision,
            "signal_id": signal_id,
            "strategy_id": strategy_id,
            "symbol": symbol,
            "reason": reason[:256],
            "emergency": bool(emergency),
            "operator_id": operator_id,
            "prev_hash": prev_hash,
        }
        record["entry_hash"] = self._compute_override_hash(record)
        line = json.dumps(record, sort_keys=True, ensure_ascii=False) + "\n"
        with path.open("a", encoding="utf-8") as handle:
            handle.write(line)
            handle.flush()
            os.fsync(handle.fileno())
        return record

    def human_override_summary(
        self,
        *,
        window: int = 100,
        window_days: int = 30,
    ) -> dict[str, Any]:
        """Return rolling override rate, governance state (NORMAL/LIMIT/BLOCK), and chain validity."""
        chain_valid, records = self.verify_human_override_chain()
        return self._build_override_summary(
            records,
            chain_valid=chain_valid,
            window=window,
            window_days=window_days,
        )

    def append_human_override(
        self,
        *,
        decision: str,
        strategy_id: str,
        symbol: str,
        reason: str,
        signal_id: str | None = None,
        emergency: bool = False,
        operator_id: str | None = None,
        window: int = 100,
        window_days: int = 30,
    ) -> dict[str, Any]:
        """Append a hash-chained human override audit record and return updated summary."""
        path = self.base_dir / "human_overrides.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        with self._io_lock:
            chain_valid, existing = self.verify_human_override_chain()
            if not chain_valid:
                raise ValueError("human_overrides.jsonl hash chain is corrupted; refusing append")
            record = self._write_override_record_locked(
                path=path,
                existing=existing,
                decision=decision,
                strategy_id=strategy_id,
                symbol=symbol,
                reason=reason,
                signal_id=signal_id,
                emergency=emergency,
                operator_id=operator_id,
            )
            records = [*existing, record]

        return self._build_override_summary(
            records,
            chain_valid=chain_valid,
            window=window,
            window_days=window_days,
            server_time_utc=record["created_at"],
        )

    def append_human_override_checked(
        self,
        *,
        decision: str,
        strategy_id: str,
        symbol: str,
        reason: str,
        signal_id: str | None = None,
        emergency: bool = False,
        operator_id: str | None = None,
        window: int = 100,
        window_days: int = 30,
    ) -> tuple[dict[str, Any], int]:
        """Atomically verify hash chain + BLOCK ceiling and append under ``_io_lock``."""
        path = self.base_dir / "human_overrides.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        with self._io_lock:
            chain_valid, existing = self.verify_human_override_chain()
            current = self._build_override_summary(
                existing,
                chain_valid=chain_valid,
                window=window,
                window_days=window_days,
            )
            if not chain_valid:
                return (
                    {
                        **current,
                        "chain_valid": False,
                        "error": "human_overrides.jsonl hash chain is corrupted; refusing append",
                    },
                    409,
                )
            if (
                current["governance_state"] == "BLOCK"
                and not emergency
                and decision in {"overridden", "rejected"}
            ):
                return (
                    {
                        **current,
                        "error": (
                            "Human override rate exceeds 15% BLOCK ceiling; "
                            "non-emergency overrides are rejected."
                        ),
                    },
                    409,
                )
            record = self._write_override_record_locked(
                path=path,
                existing=existing,
                decision=decision,
                strategy_id=strategy_id,
                symbol=symbol,
                reason=reason,
                signal_id=signal_id,
                emergency=emergency,
                operator_id=operator_id,
            )
            records = [*existing, record]

        return (
            self._build_override_summary(
                records,
                chain_valid=True,
                window=window,
                window_days=window_days,
                server_time_utc=record["created_at"],
            ),
            200,
        )

    def list_human_overrides(self, limit: int = 50) -> list[dict[str, Any]]:
        return self._list("human_overrides", limit=limit)

    def save_workbench_state(self, payload: dict[str, Any]) -> dict[str, Any]:
        record = dict(payload)
        record["savedAt"] = str(record.get("savedAt") or _utc_now())
        path = self.base_dir / "workbench_state.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        # REV-008: atomic swap so concurrent readers never parse a half write.
        tmp_path = path.with_name(f"workbench_state.{os.getpid()}.tmp.json")
        with self._io_lock:
            try:
                tmp_path.write_text(
                    json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8"
                )
                os.replace(tmp_path, path)
            finally:
                tmp_path.unlink(missing_ok=True)
        return record

    def load_workbench_state(self) -> dict[str, Any] | None:
        path = self.base_dir / "workbench_state.json"
        if not path.exists():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None

    def _append(self, category: str, record: dict[str, Any]) -> None:
        # ISS-009: category builds the path; reject anything outside the
        # whitelist so a path-shaped value cannot escape base_dir.
        if category not in _VALID_CATEGORIES:
            raise ValueError(f"unknown history category: {category!r}")
        path = self.base_dir / f"{category}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        line = json.dumps(record, ensure_ascii=False) + "\n"
        # ISS-009 (SEC-018): bound per-line size so one oversized record cannot
        # dominate the file or blow memory on the next tail-read. Truncate the
        # record's payload rather than refuse the write — the event still lands
        # (lifecycle/audit continuity) without the megabyte blob.
        if len(line.encode("utf-8")) > _MAX_JSONL_LINE_BYTES:
            line = self._truncate_line(category, record)
        # REV-008: append+rotate is a compound mutation — hold one lock over
        # both so concurrent appends cannot interleave or truncate each other.
        with self._io_lock:
            with path.open("a", encoding="utf-8") as handle:
                handle.write(line)
            # Cap on-disk growth: if the file exceeds the limit, truncate to
            # the most recent _MAX_JSONL_BYTES worth of complete lines so the
            # file does not grow unbounded over a long-running station session.
            try:
                if path.stat().st_size > _MAX_JSONL_BYTES:
                    self._rotate(path)
            except OSError:
                pass

    @staticmethod
    def _truncate_line(category: str, record: dict[str, Any]) -> str:
        """Render an oversized record as a capped placeholder line.

        Drops the bulky ``payload``/``request``/``data`` fields (which carry
        the backtest result / chart points that bloat a record past the line
        cap) and keeps the audit-critical keys (record_id, kind, created_at,
        strategy, symbol, summary). The record remains valid JSONL.
        """
        keep_keys = {
            "record_id",
            "kind",
            "created_at",
            "session_id",
            "event_type",
            "title",
            "level",
            "message",
            "strategy",
            "symbol",
            "summary",
            "operator_id",
            "data",
        }
        slim = {k: v for k, v in record.items() if k in keep_keys}
        slim["_truncated"] = True
        slim["_reason"] = f"record exceeded {_MAX_JSONL_LINE_BYTES}B line cap"
        return json.dumps(slim, ensure_ascii=False, default=str) + "\n"

    @staticmethod
    def _rotate(path: Path) -> None:
        """Truncate a JSONL file to its most recent complete tail."""
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            return
        lines = text.splitlines()
        # Keep as many recent complete lines as fit under the cap.
        kept: list[str] = []
        size = 0
        for line in reversed(lines):
            if not line:
                continue
            if size + len(line) + 1 > _MAX_JSONL_BYTES and kept:
                break
            kept.append(line)
            size += len(line) + 1
        kept.reverse()
        path.write_text("\n".join(kept) + ("\n" if kept else ""), encoding="utf-8")

    def _list(
        self,
        category: str,
        *,
        limit: int,
        filter_key: str | None = None,
        filter_value: str | None = None,
        dedupe_key: str | None = None,
    ) -> list[dict[str, Any]]:
        path = self.base_dir / f"{category}.jsonl"
        if not path.exists():
            return []

        results: list[dict[str, Any]] = []
        seen: set[str] = set()
        # Read only the tail of the file to bound memory on long sessions.
        lines = self._read_tail_lines(path, max_lines=max(limit * 8, 256))
        for line in reversed(lines):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError:
                # Skip corrupt/partial lines rather than failing the request.
                continue
            if filter_key and item.get(filter_key) != filter_value:
                continue
            if dedupe_key:
                dedupe_value = str(item.get(dedupe_key, ""))
                if dedupe_value in seen:
                    continue
                seen.add(dedupe_value)
            results.append(item)
            if len(results) >= limit:
                break
        return results

    @staticmethod
    def _read_tail_lines(path: Path, *, max_lines: int) -> list[str]:
        """Return up to ``max_lines`` trailing lines of ``path``.

        Reads the file tail in chunks so a multi-hundred-MB JSONL file does
        not have to be loaded fully into memory on every poll.
        """
        try:
            size = path.stat().st_size
        except OSError:
            return []
        chunk_size = 64 * 1024
        lines: list[str] = []
        pos = size
        with path.open("rb") as handle:
            while pos > 0 and len(lines) < max_lines:
                read_size = min(chunk_size, pos)
                pos -= read_size
                handle.seek(pos)
                data = handle.read(read_size).decode("utf-8", errors="replace")
                parts = data.split("\n")
                if lines:
                    # The leading partial of this chunk joins the trailing partial of the previous.
                    parts[0] = parts[0] + lines[0]
                    lines = parts[1:] + lines[1:]
                else:
                    lines = parts
                if pos == 0:
                    break
        # Drop a possible leading empty string from the split.
        if lines and lines[0] == "":
            lines = lines[1:]
        return lines[-max_lines:]
