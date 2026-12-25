"""W3-PR3 regression tests for strict zero-unsafe-inline nonce CSP & WCAG 0-exemption."""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path

import pytest
from aiohttp.test_utils import TestClient, TestServer

from quantflow.web.app import create_app
from quantflow.web.security import (
    _SECURITY_HEADERS,
    CSP_NONCE_PLACEHOLDER,
    build_csp_header,
)


def test_build_csp_header_has_zero_unsafe_inline_and_explicit_font_src() -> None:
    """Both default and nonce CSP headers strictly forbid unsafe-inline/unsafe-eval."""
    default_csp = build_csp_header()
    assert "'unsafe-inline'" not in default_csp
    assert "'unsafe-eval'" not in default_csp
    assert "font-src 'self'" in default_csp
    assert "script-src 'self'" in default_csp
    assert "style-src 'self'" in default_csp
    assert "frame-ancestors 'none'" in default_csp
    assert _SECURITY_HEADERS["Content-Security-Policy"] == default_csp

    nonce_csp = build_csp_header("abc123XYZ")
    assert "'unsafe-inline'" not in nonce_csp
    assert "'unsafe-eval'" not in nonce_csp
    assert "script-src 'self' 'nonce-abc123XYZ'" in nonce_csp
    assert "style-src 'self' 'nonce-abc123XYZ'" in nonce_csp
    assert "font-src 'self'" in nonce_csp


@pytest.mark.asyncio
async def test_index_and_spa_fallback_emit_fresh_per_request_nonce_csp() -> None:
    """GET / and SPA fallback routes substitute fresh unique nonces per request."""
    app = create_app()
    async with TestClient(TestServer(app)) as client:
        resp1 = await client.get("/")
        assert resp1.status == 200
        body1 = await resp1.text()
        csp1 = resp1.headers["Content-Security-Policy"]
        assert resp1.headers.get("Cache-Control") == "no-store"

        resp2 = await client.get("/execution")
        assert resp2.status == 200
        body2 = await resp2.text()
        csp2 = resp2.headers["Content-Security-Policy"]
        assert resp2.headers.get("Cache-Control") == "no-store"

    for body, csp in ((body1, csp1), (body2, csp2)):
        assert "'unsafe-inline'" not in csp
        assert "'unsafe-eval'" not in csp
        assert "font-src 'self'" in csp
        assert CSP_NONCE_PLACEHOLDER not in body
        meta_match = re.search(r'<meta\s+name="csp-nonce"\s+content="([^"]+)"', body)
        assert meta_match is not None
        nonce = meta_match.group(1)
        assert f"script-src 'self' 'nonce-{nonce}'" in csp
        assert f"style-src 'self' 'nonce-{nonce}'" in csp
        # Built index.html must contain zero inline <script> bodies.
        for script_tag in re.finditer(r"<script([^>]*)>(.*?)</script>", body, re.DOTALL):
            attrs, inline_body = script_tag.group(1), script_tag.group(2).strip()
            assert "src=" in attrs, f"Inline script found in served HTML: {script_tag.group(0)}"
            assert inline_body == ""

    meta1 = re.search(r'<meta\s+name="csp-nonce"\s+content="([^"]+)"', body1)
    meta2 = re.search(r'<meta\s+name="csp-nonce"\s+content="([^"]+)"', body2)
    assert meta1 is not None and meta2 is not None
    assert meta1.group(1) != meta2.group(1)


@pytest.mark.asyncio
async def test_api_responses_receive_strict_default_csp() -> None:
    """Non-HTML API responses carry nonce-free strict CSP with zero unsafe-inline."""
    app = create_app()
    async with TestClient(TestServer(app)) as client:
        resp = await client.get("/api/strategies")
        assert resp.status == 200
        csp = resp.headers["Content-Security-Policy"]
        assert csp == build_csp_header()
        assert "'unsafe-inline'" not in csp
        assert "font-src 'self'" in csp


def test_wcag_audit_zero_exemptions_and_all_pairs_pass() -> None:
    """WCAG audit script must enforce 0 exemptions and pass all 28 light+dark pairs."""
    repo_root = Path(__file__).resolve().parents[2]
    script_path = repo_root / "scripts" / "wcag_audit.py"
    css_path = repo_root / "frontend" / "src" / "styles" / "globals.css"

    spec = importlib.util.spec_from_file_location("wcag_audit_mod", script_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    assert len(mod.KNOWN_WARNING_PAIRS) == 0
    report = mod.audit(css_path)
    assert report["all_pass"] is True
    assert report["total_pairs"] == 28
    assert report["pass_count"] == 28
    assert report["fail_count"] == 0
    assert report["error_failures"] == []
    assert report["warning_failures"] == []
