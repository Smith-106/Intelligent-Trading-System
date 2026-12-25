"""Tests for alert delivery paths."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, cast

import pytest

from quantflow.monitoring.alerts import AlertLevel, AlertManager


class _FakeResponse:
    def __init__(self, status: int):
        self.status = status

    async def __aenter__(self) -> _FakeResponse:
        return self

    async def __aexit__(self, exc_type, exc, tb) -> bool:
        return False


class _FakeSession:
    def __init__(self, status: int):
        self.status = status
        self.calls: list[dict[str, object]] = []

    async def __aenter__(self) -> _FakeSession:
        return self

    async def __aexit__(self, exc_type, exc, tb) -> bool:
        return False

    def post(self, url: str, **kwargs: object) -> _FakeResponse:
        self.calls.append({"url": url, **kwargs})
        return _FakeResponse(self.status)


class _FailingSession:
    async def __aenter__(self) -> _FailingSession:
        return self

    async def __aexit__(self, exc_type, exc, tb) -> bool:
        return False

    def post(self, url: str, **kwargs: object) -> _FakeResponse:
        raise RuntimeError("network down")


@pytest.mark.asyncio
async def test_send_dispatches_to_configured_channels(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = AlertManager(
        telegram_token="tg-token",
        telegram_chat_id="chat-id",
        line_token="line-token",
        line_user_id="user-id",
        webhook_url="https://example.com/hook",
    )

    async def fake_telegram(
        message: str, level: AlertLevel, extra: dict[str, object] | None
    ) -> bool:
        assert message == "hello"
        assert level is AlertLevel.CRITICAL
        assert extra == {"k": "v"}
        return True

    async def fake_line(message: str, level: AlertLevel) -> bool:
        assert message == "hello"
        assert level is AlertLevel.CRITICAL
        return False

    async def fake_webhook(
        message: str, level: AlertLevel, extra: dict[str, object] | None
    ) -> bool:
        assert message == "hello"
        assert level is AlertLevel.CRITICAL
        assert extra == {"k": "v"}
        return True

    monkeypatch.setattr(manager, "_send_telegram", fake_telegram)
    monkeypatch.setattr(manager, "_send_line", fake_line)
    monkeypatch.setattr(manager, "_send_webhook", fake_webhook)

    result = await manager.send("hello", AlertLevel.CRITICAL, extra={"k": "v"})

    assert result == {"telegram": True, "line": False, "webhook": True}


@pytest.mark.asyncio
async def test_send_telegram_success_builds_payload(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = AlertManager(telegram_token="tg-token", telegram_chat_id="chat-id")
    session = _FakeSession(status=200)
    monkeypatch.setattr("quantflow.monitoring.alerts.aiohttp.ClientSession", lambda: session)

    ok = await manager._send_telegram("hello", AlertLevel.WARNING, {"symbol": "BTC/USDT"})

    assert ok is True
    call = cast(dict[str, Any], session.calls[0])
    payload = cast(dict[str, Any], call["json"])
    assert call["url"] == "https://api.telegram.org/bottg-token/sendMessage"
    assert payload["chat_id"] == "chat-id"
    assert "[WARNING] hello" in payload["text"]
    assert '"symbol": "BTC/USDT"' in payload["text"]


@pytest.mark.asyncio
async def test_send_telegram_escapes_html_special_chars(monkeypatch: pytest.MonkeyPatch) -> None:
    """W0-PR1: Telegram parse_mode=HTML must escape <, >, & in message and extra."""
    manager = AlertManager(telegram_token="tg-token", telegram_chat_id="chat-id")
    session = _FakeSession(status=200)
    monkeypatch.setattr("quantflow.monitoring.alerts.aiohttp.ClientSession", lambda: session)

    ok = await manager._send_telegram(
        "dd < -5% & <b>alert</b>",
        AlertLevel.CRITICAL,
        {"detail": "a < b & c > d"},
    )

    assert ok is True
    call = cast(dict[str, Any], session.calls[0])
    payload = cast(dict[str, Any], call["json"])
    assert "<b>alert</b>" not in payload["text"]
    assert "&lt;b&gt;alert&lt;/b&gt;" in payload["text"]
    assert "dd &lt; -5% &amp;" in payload["text"]
    assert "a &lt; b &amp; c &gt; d" in payload["text"]


@pytest.mark.asyncio
async def test_send_line_success_builds_headers(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = AlertManager(line_token="line-token", line_user_id="user-id")
    session = _FakeSession(status=200)
    monkeypatch.setattr("quantflow.monitoring.alerts.aiohttp.ClientSession", lambda: session)

    ok = await manager._send_line("line-message", AlertLevel.INFO)

    assert ok is True
    call = cast(dict[str, Any], session.calls[0])
    headers = cast(dict[str, Any], call["headers"])
    payload = cast(dict[str, Any], call["json"])
    messages = cast(list[dict[str, Any]], payload["messages"])
    assert headers["Authorization"] == "Bearer line-token"
    assert payload["to"] == "user-id"
    assert messages[0]["text"] == "[INFO] line-message"


@pytest.mark.asyncio
async def test_send_webhook_accepts_any_2xx_or_3xx(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = AlertManager(webhook_url="https://example.com/hook")
    session = _FakeSession(status=302)
    monkeypatch.setattr("quantflow.monitoring.alerts.aiohttp.ClientSession", lambda: session)

    ok = await manager._send_webhook("hook-message", AlertLevel.CRITICAL, {"code": 7})

    assert ok is True
    call = cast(dict[str, Any], session.calls[0])
    assert call["url"] == "https://example.com/hook"
    assert call["json"] == {
        "level": "critical",
        "message": "hook-message",
        "code": 7,
    }


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "bad_url",
    [
        "http://example.com/hook",  # non-https
        "https://127.0.0.1/hook",  # loopback IP
        "https://localhost/hook",  # loopback name
        "https://10.0.0.5/hook",  # private
        "https://192.168.1.1/hook",  # private
        "https://169.254.169.254/latest/meta-data/",  # link-local metadata
        "https://user:pass@example.com/hook",  # embedded creds
        "",
    ],
)
async def test_send_webhook_rejects_ssrf_targets(
    monkeypatch: pytest.MonkeyPatch, bad_url: str
) -> None:
    """ISS-003: the SSRF guard rejects non-https / loopback / private /
    link-local / userinfo URLs before any HTTP call is made."""
    manager = AlertManager(webhook_url=bad_url or "https://example.com/hook")
    manager.webhook_url = bad_url
    # The fake session records calls; if the guard works, no call is made.
    session = _FakeSession(status=200)
    monkeypatch.setattr("quantflow.monitoring.alerts.aiohttp.ClientSession", lambda: session)

    ok = await manager._send_webhook("m", AlertLevel.WARNING, None)

    assert ok is False
    assert session.calls == []  # SSRF rejection happened before HTTP


@pytest.mark.asyncio
async def test_send_webhook_allows_public_https(monkeypatch: pytest.MonkeyPatch) -> None:
    """A public https hostname passes the SSRF guard and is POSTed."""
    manager = AlertManager(webhook_url="https://alerts.example.com/inbox")
    session = _FakeSession(status=200)
    monkeypatch.setattr("quantflow.monitoring.alerts.aiohttp.ClientSession", lambda: session)

    ok = await manager._send_webhook("m", AlertLevel.INFO, None)

    assert ok is True
    assert session.calls[0]["url"] == "https://alerts.example.com/inbox"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("sender_name", "args"),
    [
        ("_send_telegram", ("hello", AlertLevel.INFO, None)),
        ("_send_line", ("hello", AlertLevel.INFO)),
        ("_send_webhook", ("hello", AlertLevel.INFO, None)),
    ],
)
async def test_alert_senders_return_false_on_exceptions(
    monkeypatch: pytest.MonkeyPatch,
    sender_name: str,
    args: tuple[object, ...],
) -> None:
    manager = AlertManager(
        telegram_token="tg-token",
        telegram_chat_id="chat-id",
        line_token="line-token",
        line_user_id="user-id",
        webhook_url="https://example.com/hook",
    )
    monkeypatch.setattr(
        "quantflow.monitoring.alerts.aiohttp.ClientSession", lambda: _FailingSession()
    )

    sender: Callable[..., object] = getattr(manager, sender_name)
    result = await sender(*args)

    assert result is False


@pytest.mark.asyncio
async def test_send_and_send_routed_channel_branch_coverage(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Cover unconfigured channels, explicit level override, and line/webhook routing."""
    from quantflow.monitoring.alerts import AlertCategory, AlertPriority

    empty_mgr = AlertManager()
    assert await empty_mgr.send("noop", AlertLevel.INFO) == {}
    assert (
        await empty_mgr.send_routed(
            "noop",
            category=AlertCategory.DRAWDOWN_BREACH,
            priority=AlertPriority.P0_EMERGENCY,
            level=AlertLevel.WARNING,
        )
        == {}
    )

    full_mgr = AlertManager(
        telegram_token="tg",
        telegram_chat_id="c",
        line_token="ln",
        line_user_id="u",
        webhook_url="https://example.com/hook",
    )
    session = _FakeSession(status=200)
    monkeypatch.setattr("quantflow.monitoring.alerts.aiohttp.ClientSession", lambda: session)
    res = await full_mgr.send_routed(
        "breach",
        category=AlertCategory.DRAWDOWN_BREACH,
        priority=AlertPriority.P0_EMERGENCY,
        symbol="BTC/USDT",
        level=AlertLevel.CRITICAL,
    )
    assert res == {"telegram": True, "line": True, "webhook": True}
