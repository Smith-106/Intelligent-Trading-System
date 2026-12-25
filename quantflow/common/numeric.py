"""JSON-safe numeric coercion (single source of truth).

``_safe_number`` converts non-finite numeric values to ``None`` for JSON-safe
payloads. Two web modules (``web/service.py`` and ``web/session_manager.py``)
previously maintained divergent copies — service.py handled ``np.floating`` /
``np.integer`` while session_manager.py did not, letting a ``np.float64`` NaN
fall through to ``json.dumps`` and emit a bare ``NaN`` token into the
persisted JSONL audit trail (odyssey-review ARCH+SEC finding).

Centralizing here gives the NaN/inf policy a single owner so the two coercers
cannot drift again. numpy is imported lazily inside the function body so this
module stays import-light for callers that never coerce numpy scalars.
"""

from __future__ import annotations

import math
from decimal import ROUND_DOWN, ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Any

DecimalInput = Decimal | int | float | str


def to_decimal(value: DecimalInput) -> Decimal:
    """Convert a finite numeric/string value to ``Decimal`` without float noise."""
    if isinstance(value, bool):
        raise ValueError(f"Boolean is not a valid decimal value: {value!r}")
    if isinstance(value, Decimal):
        result = value
    elif isinstance(value, int):
        result = Decimal(value)
    elif isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(f"Non-finite float cannot convert to Decimal: {value!r}")
        result = Decimal(str(value))
    else:
        try:
            result = Decimal(str(value).strip())
        except InvalidOperation as exc:
            raise ValueError(f"Invalid decimal value: {value!r}") from exc
    if not result.is_finite():
        raise ValueError(f"Non-finite Decimal value: {value!r}")
    return result


def quantize_price(
    price: DecimalInput,
    tick_size: DecimalInput = Decimal("0.01"),
) -> Decimal:
    """Quantize a price to the nearest ``tick_size`` using ``ROUND_HALF_UP``."""
    price_dec = to_decimal(price)
    tick_dec = to_decimal(tick_size)
    if tick_dec <= 0:
        raise ValueError(f"tick_size must be positive: {tick_size!r}")
    ticks = (price_dec / tick_dec).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    return ticks * tick_dec


def quantize_quantity(
    quantity: DecimalInput,
    lot_size: DecimalInput = Decimal("0.000001"),
) -> Decimal:
    """Quantize a quantity toward zero to ``lot_size`` (``ROUND_DOWN``)."""
    qty_dec = to_decimal(quantity)
    lot_dec = to_decimal(lot_size)
    if lot_dec <= 0:
        raise ValueError(f"lot_size must be positive: {lot_size!r}")
    lots = (qty_dec / lot_dec).quantize(Decimal("1"), rounding=ROUND_DOWN)
    return lots * lot_dec


def quantize_money(
    amount: DecimalInput,
    precision: DecimalInput = Decimal("0.00000001"),
) -> Decimal:
    """Quantize a cash/PnL amount using banker's rounding (``ROUND_HALF_EVEN``)."""
    amount_dec = to_decimal(amount)
    prec_dec = to_decimal(precision)
    if prec_dec <= 0:
        raise ValueError(f"precision must be positive: {precision!r}")
    return amount_dec.quantize(prec_dec, rounding=ROUND_HALF_EVEN)


def decimal_notional(price: DecimalInput, quantity: DecimalInput) -> Decimal:
    """Exact ``price * quantity`` in ``Decimal``."""
    return to_decimal(price) * to_decimal(quantity)


def decimal_fee(
    price: DecimalInput,
    quantity: DecimalInput,
    fee_rate: DecimalInput,
) -> Decimal:
    """Exact non-negative trading fee ``abs(price * quantity) * fee_rate``."""
    rate = to_decimal(fee_rate)
    if rate < 0:
        raise ValueError(f"fee_rate must be non-negative: {fee_rate!r}")
    return abs(decimal_notional(price, quantity)) * rate


def decimal_realized_pnl(
    entry_price: DecimalInput,
    exit_price: DecimalInput,
    closing_qty: DecimalInput,
    sign: int | float,
) -> Decimal:
    """Exact realized PnL ``(exit_price - entry_price) * closing_qty * sign``."""
    return (
        (to_decimal(exit_price) - to_decimal(entry_price))
        * to_decimal(closing_qty)
        * to_decimal(sign)
    )


def safe_number(value: Any) -> Any:
    """Convert a numeric value to a JSON-safe form, dropping non-finite floats.

    - ``bool`` / ``int`` → returned unchanged (bool before int so True≠1).
    - ``Decimal`` → ``float`` if finite, else ``None``.
    - ``float`` → ``None`` if NaN/±inf, else the float.
    - ``np.floating`` → coerced to native ``float``, then ``None`` if non-finite.
    - ``np.integer`` → coerced to native ``int``.
    - anything else → returned unchanged (caller's fallback handles it).
    """
    if isinstance(value, bool):
        return value
    if isinstance(value, int):
        return value
    if isinstance(value, Decimal):
        return float(value) if value.is_finite() else None
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    # numpy scalars (imported lazily so this module has no hard numpy dep).
    try:
        import numpy as np
    except ImportError:  # pragma: no cover - numpy is a core dep
        return value
    if isinstance(value, np.floating):
        cast = float(value)
        return cast if math.isfinite(cast) else None
    if isinstance(value, np.integer):
        return int(value)
    return value
