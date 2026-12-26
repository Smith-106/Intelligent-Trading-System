"""Multi-source pause reasons (OSS learning: binance-deribit-btc pause set).

Subsystems add/remove independent reasons; trading is paused while the set
is non-empty. Avoids single-bool flags overwriting each other.

Not a product change to cross-venue arb — only the control pattern.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Any


@dataclass
class PauseReasonSet:
    """Set-driven pause controller.

    Example::

        pauses = PauseReasonSet()
        pauses.add("data_stale")
        pauses.add("kill_switch")
        assert pauses.is_paused
        pauses.remove("data_stale")
        assert pauses.is_paused  # kill_switch still active
        pauses.remove("kill_switch")
        assert not pauses.is_paused
    """

    _reasons: set[str] = field(default_factory=set)
    _scoped_reasons: dict[str, set[str]] = field(default_factory=dict)
    _manual: bool = False

    def add(self, reason: str, *, scope: str | None = None) -> None:
        text = str(reason or "").strip()
        if not text:
            return
        norm_scope = str(scope or "").strip()
        if norm_scope:
            self._scoped_reasons.setdefault(norm_scope, set()).add(text)
        else:
            self._reasons.add(text)

    def remove(self, reason: str, *, scope: str | None = None) -> None:
        text = str(reason or "").strip()
        norm_scope = str(scope or "").strip()
        if norm_scope:
            bucket = self._scoped_reasons.get(norm_scope)
            if bucket is not None:
                bucket.discard(text)
                if not bucket:
                    self._scoped_reasons.pop(norm_scope, None)
        else:
            self._reasons.discard(text)

    def clear(self) -> None:
        self._reasons.clear()
        self._scoped_reasons.clear()
        self._manual = False

    def set_manual_stop(self, active: bool = True) -> None:
        """Operator stop; only cleared by set_manual_stop(False)."""
        self._manual = bool(active)

    @property
    def is_paused(self) -> bool:
        return self._manual or bool(self._reasons) or bool(self._scoped_reasons)

    @property
    def reasons(self) -> frozenset[str]:
        out = set(self._reasons)
        for bucket in self._scoped_reasons.values():
            out.update(bucket)
        if self._manual:
            out.add("manual_stop")
        return frozenset(out)

    def reasons_for(
        self,
        *,
        symbol: str | None = None,
        sleeve: str | None = None,
    ) -> frozenset[str]:
        """Return active pause reasons scoped to a given symbol/sleeve plus global pauses."""
        out = set(self._reasons)
        if self._manual:
            out.add("manual_stop")
        if symbol:
            out.update(self._scoped_reasons.get(f"symbol:{symbol}", set()))
        if sleeve:
            out.update(self._scoped_reasons.get(f"sleeve:{sleeve}", set()))
        return frozenset(out)

    def is_paused_for(
        self,
        *,
        symbol: str | None = None,
        sleeve: str | None = None,
    ) -> bool:
        """Return True iff global pauses or pauses targeting ``symbol``/``sleeve`` are active."""
        return bool(self.reasons_for(symbol=symbol, sleeve=sleeve))

    def snapshot(self) -> dict[str, Any]:
        snap: dict[str, Any] = {
            "paused": self.is_paused,
            "reasons": sorted(self.reasons),
            "manual_stop": self._manual,
        }
        if self._scoped_reasons:
            snap["scoped"] = {k: sorted(v) for k, v in sorted(self._scoped_reasons.items())}
        return snap

    def replace(self, reasons: Iterable[str]) -> None:
        self._reasons = {str(r).strip() for r in reasons if str(r).strip()}
        self._scoped_reasons.clear()
