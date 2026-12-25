"""Auth + CSRF policy for the QuantFlow Station web app.

Centralizes the security controls that gate mutation endpoints (the live-
trading controls) so they can be audited and unit-tested in isolation, and
reused by any future Station entry point — not buried inside the routing
module (REV-013).

Threat model (single operator, local-first):
- Network exposure is governed by a shared-secret Bearer token
  (``QUANTFLOW_STATION_TOKEN``). Binding to a non-loopback host without a
  token is refused at launch (see ``app.run_station``).
- Browser-driven CSRF is governed by the Origin header: a cross-site POST
  sends an Origin that will not match Host, and browsers cannot forge Host.
- Non-browser clients (curl, the TestClient) omit Origin; such clients
  already have local access, so absent Origin is allowed.
"""

from __future__ import annotations

import hmac
import os
from collections.abc import Awaitable, Callable
from ipaddress import ip_address
from urllib.parse import urlparse

from aiohttp import web

# Local-only station: mutation endpoints must come from the same origin to
# prevent browser-driven CSRF (a random web page posting to
# /api/session/kill-switch on localhost). Read-only GETs are exempt.
_MUTATION_METHODS = {"POST", "PUT", "PATCH", "DELETE"}

# Shared-secret token guarding mutation endpoints. Read per-request from the
# env (not cached at module import) so token rotation takes effect without a
# process restart. If unset, the station runs token-less (only safe on loopback).
STATION_TOKEN_ENV = "QUANTFLOW_STATION_TOKEN"


def _station_token() -> str | None:
    """The shared secret required for mutation endpoints, if configured.

    Read from QUANTFLOW_STATION_TOKEN on each mutation request (per-request,
    not cached) so rotating the token — e.g. after a suspected leak — takes
    effect without restarting the Station. When unset, the station allows
    unauthenticated mutations ONLY on loopback binds (the default single-
    operator mode). Binding to a non-loopback host without a token is refused
    in run_station to prevent silently exposing live-trading controls.
    """
    token = os.environ.get(STATION_TOKEN_ENV, "").strip()
    return token or None


def _is_loopback_host(host: str) -> bool:
    """True if ``host`` resolves to a loopback address (127.0.0.0/8 or ::1).

    REV-025: accepts a full Host header ("127.0.0.1:8099") — the port is
    stripped before the address check.
    """
    if not host:
        return False
    # Host may be "0.0.0.0", "127.0.0.1", "localhost", "[::1]" (+ optional
    # ":port" suffix).
    cleaned = host.strip()
    # "[::1]:80" — bracketed IPv6 with port: strip the port suffix first.
    if cleaned.startswith("[") and "]:" in cleaned:
        cleaned = cleaned.rsplit("]:", 1)[0]
    cleaned = cleaned.strip("[]")
    # Bare "host:port" (single colon, not IPv6) — drop the port.
    if cleaned.count(":") == 1:
        cleaned = cleaned.rsplit(":", 1)[0]
    if cleaned == "localhost":
        return True
    if cleaned in ("0.0.0.0", "::"):
        # 0.0.0.0 / :: bind to all interfaces — NOT loopback-only exposure.
        return False
    try:
        return ip_address(cleaned).is_loopback
    except ValueError:
        return False


# Placeholder substituted per-request on HTML responses in quantflow/web/app.py
# so strict nonce CSP protects both <script> and Radix UI <style> injections
# without ever enabling 'unsafe-inline'.
CSP_NONCE_PLACEHOLDER = "__QUANTFLOW_CSP_NONCE__"


def build_csp_header(nonce: str | None = None) -> str:
    """Return a strict zero-unsafe-inline Content-Security-Policy header."""
    if nonce:
        return (
            f"default-src 'self'; "
            f"script-src 'self' 'nonce-{nonce}'; "
            f"style-src 'self' 'nonce-{nonce}'; "
            f"font-src 'self'; object-src 'none'; img-src 'self' data:; "
            f"connect-src 'self'; frame-ancestors 'none'; "
            f"base-uri 'self'; form-action 'self'"
        )
    return (
        "default-src 'self'; script-src 'self'; style-src 'self'; "
        "font-src 'self'; object-src 'none'; img-src 'self' data:; "
        "connect-src 'self'; frame-ancestors 'none'; "
        "base-uri 'self'; form-action 'self'"
    )


# SEC-REV010-4: hardening response headers. Absent before the audit:
# clickjacking (frame-ancestors), MIME-sniffing (nosniff), referrer leakage,
# and any CSP to bound same-origin XSS blast radius.
_SECURITY_HEADERS: dict[str, str] = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    # SEC-RV19-007 + W3-PR3: zero 'unsafe-inline', explicit font-src 'self'.
    "Content-Security-Policy": build_csp_header(),
    "Permissions-Policy": "geolocation=(), microphone=(), camera=()",
    "Referrer-Policy": "no-referrer",
}


@web.middleware
async def security_headers_guard(
    request: web.Request,
    handler: Callable[[web.Request], Awaitable[web.StreamResponse]],
) -> web.StreamResponse:
    """Apply hardening headers to every response (setdefault keeps any
    intentionally-set header the app later provides)."""
    resp = await handler(request)
    for key, value in _SECURITY_HEADERS.items():
        resp.headers.setdefault(key, value)
    return resp


@web.middleware
async def same_origin_guard(
    request: web.Request,
    handler: Callable[[web.Request], Awaitable[web.StreamResponse]],
) -> web.StreamResponse:
    """Reject unauthenticated API calls and cross-origin mutations.

    Two layered controls (defends SEC-002 no-auth, SEC-004 Origin-bypass, and
    W3-PR4 full-endpoint GET+mutation Bearer parity):

    1. Shared-secret auth: if QUANTFLOW_STATION_TOKEN is set, EVERY ``/api/*``
       request (both GET and mutations) as well as any non-GET mutation requires
       ``Authorization: Bearer <token>`` (constant-time ``hmac.compare_digest``).
       SPA shell routes (``/``, ``/static/*``) remain accessible so the browser
       can load the UI and prompt for the Bearer token via ``AuthTokenDialog``.
       A valid token does NOT skip CSRF — the controls are orthogonal.

    2. CSRF: a browser-driven cross-site POST sends an ``Origin`` header
       that will not match the local ``Host`` (browsers cannot forge Host).
       When ``Origin`` is present and mismatches ``Host`` → 403. When
       ``Origin`` is absent (non-browser clients like the TestClient or
       curl) → allowed on loopback or when authenticated by Bearer token.
    """
    is_mutation = request.method in _MUTATION_METHODS
    is_api_route = str(getattr(request, "path", "")).startswith("/api/")

    # 1. Shared-secret auth (when configured): covers ALL /api/* endpoints
    #    (GET + mutations) and any mutation route. Does NOT short-circuit CSRF.
    token = _station_token()
    if token and (is_api_route or is_mutation):
        auth = request.headers.get("Authorization", "")
        expected = f"Bearer {token}"
        # Constant-time comparison to avoid token leakage via timing.
        if not auth or not hmac.compare_digest(auth, expected):
            return web.json_response(
                {"error": "unauthorized"},
                status=401,
                headers={"WWW-Authenticate": 'Bearer realm="QuantFlow Station"'},
            )

    if is_mutation:
        # 2. CSRF: reject when Origin is present and does not match Host —
        #    ALWAYS, token or not (the controls are orthogonal: auth=who,
        #    CSRF=browser intent; a stolen token must not also grant
        #    cross-origin browser intent).
        origin = request.headers.get("Origin")
        if origin:
            host = request.headers.get("Host", "")
            try:
                origin_host = urlparse(origin).netloc
            except ValueError:
                origin_host = ""
            same_origin = bool(origin_host) and bool(host) and origin_host == host
            if not same_origin:
                return web.json_response(
                    {"error": "cross-origin mutations are not permitted"},
                    status=403,
                )
        elif not token:
            # SEC-RV19-002/003: Origin ABSENT without a bearer token. Browsers
            # always send Origin on cross-site POSTs, so a missing Origin means
            # either a local script or something stripping headers behind a
            # proxy. Allow it only from loopback (single-operator model);
            # network-exposed unauthenticated mutations with no Origin are a
            # proxy-strip/SSRF signature -> deny.
            host = request.headers.get("Host", "")
            # REV-025: reuse the shared helper — it covers all of 127.0.0.0/8
            # via ip_address().is_loopback, not just four hardcoded names.
            is_loopback = _is_loopback_host(host)
            if not is_loopback:
                return web.json_response(
                    {"error": "origin header required for mutation requests"},
                    status=403,
                )
    return await handler(request)
