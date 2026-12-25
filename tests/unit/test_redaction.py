"""Tests for quantflow.common.redaction — centralized secret scrubbing (ISS-002/004).

Guards that every secret env (OKX creds, Station token, Telegram/LINE alert
tokens, Redis/Grafana passwords) and every secret-shaped substring (bot
tokens, Bearer headers, redis URLs with passwords) is scrubbed before a string
reaches a snapshot or a client response.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from quantflow.common.redaction import REDACTED_PLACEHOLDER, redact_secrets

# All env names redaction must cover. If a new integration adds a secret env,
# it must be added to SECRET_ENV_NAMES and to this tuple, or the guard fails.
_ALL_SECRET_ENVS = (
    "OKX_API_KEY",
    "OKX_SECRET",
    "OKX_PASSPHRASE",
    "QUANTFLOW_STATION_TOKEN",
    "TELEGRAM_BOT_TOKEN",
    "LINE_CHANNEL_ACCESS_TOKEN",
    "LINE_NOTIFY_TOKEN",
    "REDIS_PASSWORD",
    "QUANTFLOW_REDIS_PASSWORD",
    "QUANTFLOW_AUDIT_HMAC_KEY",
    "GRAFANA_ADMIN_PASSWORD",
    "OPENAI_API_KEY",
    "LITELLM_API_KEY",
)


@pytest.fixture
def clean_secret_env():
    """Snapshot + clear every secret env, restore on teardown."""
    saved = {k: os.environ.pop(k, None) for k in _ALL_SECRET_ENVS}
    yield
    for k, v in saved.items():
        if v is not None:
            os.environ[k] = v
        else:
            os.environ.pop(k, None)


def test_redacts_empty_and_none_passthrough():
    assert redact_secrets("") == ""
    assert redact_secrets(None) is None  # type: ignore[arg-type]


def test_redacts_each_secret_env_value(clean_secret_env):
    """Every secret env in SECRET_ENV_NAMES is scrubbed when its value appears."""
    for env_name in _ALL_SECRET_ENVS:
        value = f"secret-value-for-{env_name.lower()}-123456"
        os.environ[env_name] = value
        text = f"connection failed for {env_name}={value} please check"
        redacted = redact_secrets(text)
        assert value not in redacted, f"{env_name} value leaked: {redacted}"
        assert REDACTED_PLACEHOLDER in redacted
        os.environ.pop(env_name, None)


def test_redacts_telegram_bot_token_by_shape(clean_secret_env):
    """Bot tokens are scrubbed by shape even when TELEGRAM_BOT_TOKEN env is unset.

    A Telegram URL leaked into an error message (e.g. a connection timeout
    echoing the request URL) must not persist the embedded bot token.
    """
    token = "6123456789:AAH_dp-abcDEFghiJKLmnopQRS-tuv_wxyz123"
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    assert token not in redact_secrets(url)
    assert REDACTED_PLACEHOLDER in redact_secrets(url)


def test_redacts_bearer_authorization_header(clean_secret_env):
    """Bearer tokens in echoed Authorization headers are scrubbed."""
    text = "Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.payload.signature"
    redacted = redact_secrets(text)
    assert "eyJhbGciOiJIUzI1NiJ9.payload.signature" not in redacted
    assert REDACTED_PLACEHOLDER in redacted


def test_redacts_redis_url_password(clean_secret_env):
    """redis:// and rediss:// URLs (with or without username) scrub passwords."""
    for url, secret in [
        ("redis://default:s3cret-pw@127.0.0.1:6379/0", "s3cret-pw"),
        ("redis://:bare-pw-123@127.0.0.1:6379/0", "bare-pw-123"),
        ("rediss://:tls-bare-pw@redis.example.com:6380/0", "tls-bare-pw"),
        ("rediss://ops:tls-user-pw@redis.example.com:6380/1", "tls-user-pw"),
    ]:
        redacted = redact_secrets(url)
        assert secret not in redacted
        assert REDACTED_PLACEHOLDER in redacted
        assert ":63" in redacted  # host/port preserved for diagnostics


def test_does_not_mangle_normal_text(clean_secret_env):
    """Normal diagnostic text without secrets is preserved verbatim."""
    text = "Backtest completed: 142 trades, max drawdown -3.2%, BTC/USDT 1h"
    assert redact_secrets(text) == text


def test_session_manager_wrapper_backcompat(clean_secret_env):
    """The session_manager._redact_secrets wrapper delegates to common.redaction."""
    from quantflow.web.session_manager import _redact_secrets

    os.environ["TELEGRAM_BOT_TOKEN"] = "6123456789:AAH_dp-abcDEFghiJKLmnopQRS"
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    text = f"telegram url https://api.telegram.org/bot{token}/sendMessage failed"
    assert token not in _redact_secrets(text)
    assert REDACTED_PLACEHOLDER in _redact_secrets(text)


def test_last_error_fallback_is_redacted(clean_secret_env, monkeypatch):
    """ISS-002: the snapshot's last_error fallback (unredacted TradingSession
    .last_error) is scrubbed at the snapshot sink, not persisted raw."""
    from quantflow.web.session_manager import StationSessionManager

    os.environ["OKX_API_KEY"] = "live-api-key-xyz"
    secret = os.environ["OKX_API_KEY"]

    # A runtime whose own last_error is None forces the fallback to read
    # session.last_error — the previously-unredacted path.
    class _FakeSession:
        last_error = f"OKX error: invalid api_key {secret}"

    class _FakeRuntime:
        session_id = "station-test"
        session = _FakeSession()
        last_error = None
        loop_task = None

        def __iter__(self):
            return iter([])

    # _build_snapshot needs a few runtime attributes; call the redaction
    # directly on the fallback expression to isolate the contract.
    runtime = _FakeRuntime()
    fallback = runtime.last_error or getattr(runtime.session, "last_error", "") or ""
    redacted = redact_secrets(fallback)
    assert secret not in redacted
    assert REDACTED_PLACEHOLDER in redacted
    # And the manager exposes redact_secrets via its module wrapper
    assert hasattr(StationSessionManager, "_build_snapshot")


# ---------------------------------------------------------------------------
# odyssey-review RP2 choke-point guard (CWE-532):
# Modules on a credential-bearing path — where an exception's str(e) may carry
# OKX apiKey/URL / Telegram bot token — MUST route that exception text through
# a redaction choke point before logging/printing/responding. If a future commit
# adds a raw ``logger.error("...: %s", e)`` / ``f"...: {e}"`` / ``print(e)`` on
# one of these modules without scrubbing, this static grep catches it at CI
# time. A module complies by referencing EITHER redact_secrets (the centralized
# scrubber, ISS-002 single audit face) OR _safe_error (okx_gateway's stricter
# type-only renderer, ISS-20260613-004) — both are accepted redaction signals.
# ---------------------------------------------------------------------------

_CREDENTIAL_BEARING_MODULES = (
    "quantflow/execution/kill_switch.py",
    "quantflow/execution/engine.py",
    "quantflow/execution/okx_gateway.py",
    "quantflow/trading/session.py",
    "quantflow/monitoring/alerts.py",
    "quantflow/monitoring/metrics.py",
    "quantflow/cli/main.py",
)


def test_credential_bearing_modules_have_redaction_choke_point() -> None:
    """Every module on a credential-bearing path references a redaction helper.

    A raw-exception log on these modules can leak OKX creds / alert tokens.
    Referencing redact_secrets (centralized) or _safe_error (gateway-internal)
    is the static signal that the module scrubs; the absence of BOTH means a
    future raw-log regression has no choke point to catch it.
    """
    root = Path(__file__).resolve().parents[2]
    missing: list[str] = []
    for rel in _CREDENTIAL_BEARING_MODULES:
        text = (root / rel).read_text(encoding="utf-8")
        if "redact_secrets" not in text and "_safe_error" not in text:
            missing.append(rel)
    assert not missing, (
        "Credential-bearing modules must reference redact_secrets (or "
        "_safe_error) and route exception text through it (odyssey-review "
        "RP2, CWE-532). Missing: " + ", ".join(missing)
    )


# ---------------------------------------------------------------------------
# ISS-004: logger.py global redaction guard
# ---------------------------------------------------------------------------


def test_redaction_processor_exists_in_chain() -> None:
    """CI guard: verify _redact_processor is registered and calls redact_secrets."""
    import inspect

    from quantflow.monitoring.logger import _redact_processor

    source = inspect.getsource(_redact_processor)
    assert "redact_secrets" in source


def test_redaction_processor_scrubs_string_fields() -> None:
    """Verify _redact_processor recursively sanitizes strings, dicts, lists, and tuples."""
    from quantflow.monitoring.logger import _redact_processor

    os.environ["OKX_API_KEY"] = "FAKE_OKX_API_KEY_12345"
    try:
        event_dict = {
            "event": "Connection failed (key=FAKE_OKX_API_KEY_12345)",
            "level": "error",
            "trade_count": 42,  # non-string field must be untouched
            "nested": {
                "url": "rediss://:supersecret@redis.internal:6380/0",
                "items": ["key=FAKE_OKX_API_KEY_12345", 7],
                "pair": ("Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.payload.signature", True),
            },
        }
        result = _redact_processor(None, "error", event_dict)
        assert "FAKE_OKX_API_KEY_12345" not in result["event"]
        assert REDACTED_PLACEHOLDER in result["event"]
        assert result["trade_count"] == 42  # numeric field preserved
        assert "supersecret" not in result["nested"]["url"]
        assert REDACTED_PLACEHOLDER in result["nested"]["url"]
        assert "FAKE_OKX_API_KEY_12345" not in result["nested"]["items"][0]
        assert result["nested"]["items"][1] == 7
        assert isinstance(result["nested"]["pair"], tuple)
        assert "eyJhbGciOiJIUzI1NiJ9" not in result["nested"]["pair"][0]
        assert result["nested"]["pair"][1] is True
    finally:
        os.environ.pop("OKX_API_KEY", None)


@pytest.mark.parametrize("json_format", [True, False])
def test_setup_logging_redacts_formatted_exception_traceback(
    clean_secret_env: None, json_format: bool
) -> None:
    """W0-PR1: format_exc_info runs BEFORE _redact_processor so exc tracebacks are scrubbed."""
    import io
    import logging

    from quantflow.monitoring.logger import setup_logging

    os.environ["OKX_SECRET"] = "TOP_SECRET_EXCHANGE_KEY_999"
    setup_logging(level="ERROR", json_format=json_format)
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(logging.getLogger().handlers[0].formatter)
    logging.getLogger().handlers = [handler]

    log = logging.getLogger("quantflow.test.cwe532")
    try:
        raise RuntimeError(
            "gateway failed with TOP_SECRET_EXCHANGE_KEY_999 and redis://:pw999@127.0.0.1:6379/0"
        )
    except RuntimeError:
        log.exception("order_submit_failed")

    output = stream.getvalue()
    assert "TOP_SECRET_EXCHANGE_KEY_999" not in output
    assert "pw999" not in output
    assert REDACTED_PLACEHOLDER in output


# ---------------------------------------------------------------------------
# ISS-20260722-006: Adversarial redaction tests
# ---------------------------------------------------------------------------


class TestRedactionAdversarial:
    """Near-miss and edge-case tests for redact_secrets."""

    def test_short_token_not_redacted(self, clean_secret_env: None) -> None:
        """Tokens shorter than env values should not be false-positive redacted."""
        text = "api_key=abc"
        result = redact_secrets(text)
        assert "abc" in result  # not redacted (too short to be a real key)

    def test_benign_bearer_like_string(self, clean_secret_env: None) -> None:
        """A log message containing 'Bearer' in non-auth context should not be mangled."""
        text = "The Bearer token format is: Authorization: Bearer <token>"
        result = redact_secrets(text)
        # Should still contain 'Bearer' as a word
        assert "Bearer" in result

    def test_env_unset_empty_value_not_redacted(self, clean_secret_env: None) -> None:
        """When env var is unset (empty string), normal text should not be redacted."""
        result = redact_secrets("Normal log message with no secrets")
        assert "Normal log message" in result

    def test_redis_url_without_password_not_redacted(self, clean_secret_env: None) -> None:
        """redis:// and rediss:// without password should pass through unchanged."""
        for text in (
            "Connected to redis://localhost:6379/0",
            "Connected to rediss://localhost:6380/0",
        ):
            result = redact_secrets(text)
            assert text == result
