"""Tests for the real UrllibTransport against a local 127.0.0.1 HTTP server."""
from __future__ import annotations

import json
import socket
import threading
import time
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

import pytest

from firmable_client import transport
from firmable_client.errors import RedirectBlockedError, TransportError, TransportTimeoutError
from firmable_client.transport import HttpRequest, UrllibTransport


@pytest.fixture
def local_server() -> Iterator[tuple[str, list[dict[str, Any]]]]:
    seen: list[dict[str, Any]] = []

    class Handler(BaseHTTPRequestHandler):
        def _record(self, body: bytes = b"") -> None:
            seen.append(
                {
                    "method": self.command,
                    "path": self.path,
                    "headers": {k.lower(): v for k, v in self.headers.items()},
                    "body": body.decode("utf-8", errors="replace"),
                }
            )

        def _send_json(self, status: int, payload: dict[str, Any], extra_headers: dict[str, str] | None = None) -> None:
            raw = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            for k, v in (extra_headers or {}).items():
                self.send_header(k, v)
            self.end_headers()
            try:
                self.wfile.write(raw)
            except OSError:
                pass

        def do_GET(self) -> None:  # noqa: N802
            self._record()
            if self.path.startswith("/echo"):
                self._send_json(200, {"ok": True, "path": self.path})
            elif self.path.startswith("/missing"):
                self._send_json(404, {"error": {"code": "not_found", "message": "gone"}}, {"Retry-After": "7"})
            elif self.path.startswith("/redirect"):
                self.send_response(302)
                self.send_header("Location", f"http://127.0.0.1:{self.server.server_address[1]}/redirect-target")
                self.end_headers()
            elif self.path.startswith("/redirect-target"):
                self._send_json(200, {"followed": True})
            elif self.path.startswith("/slow"):
                time.sleep(0.6)
                try:
                    self._send_json(200, {"slow": True})
                except OSError:
                    pass
            else:
                self._send_json(404, {"error": "unknown"})

        def do_POST(self) -> None:  # noqa: N802
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(length) if length > 0 else b""
            self._record(body)
            self._send_json(200, {"received": json.loads(body.decode("utf-8")) if body else None})

        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{port}", seen
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2.0)


def _closed_local_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def test_get_sends_query_and_authorization(
    local_server: tuple[str, list[dict[str, Any]]], monkeypatch: pytest.MonkeyPatch
) -> None:
    base_url, seen = local_server
    monkeypatch.setattr(transport, "BASE_URL", base_url)
    t = UrllibTransport()

    resp = t.send(
        HttpRequest(
            method="GET",
            path="/echo",
            query={"fqdn": "acme.example", "country": "AU"},
            headers={"Authorization": "Bearer test-token"},
        )
    )

    assert resp.status == 200
    assert json.loads(resp.text)["ok"] is True
    assert len(seen) == 1
    assert seen[0]["method"] == "GET"
    assert seen[0]["path"] == "/echo?fqdn=acme.example&country=AU"
    assert seen[0]["headers"]["authorization"] == "Bearer test-token"


def test_post_sends_json_body_and_content_type(
    local_server: tuple[str, list[dict[str, Any]]], monkeypatch: pytest.MonkeyPatch
) -> None:
    base_url, seen = local_server
    monkeypatch.setattr(transport, "BASE_URL", base_url)
    t = UrllibTransport()

    resp = t.send(
        HttpRequest(
            method="POST",
            path="/submit",
            json_body={"company": "Acme Example"},
            headers={"Authorization": "Bearer test-token"},
        )
    )

    assert resp.status == 200
    assert json.loads(resp.text) == {"received": {"company": "Acme Example"}}
    assert len(seen) == 1
    assert seen[0]["method"] == "POST"
    assert seen[0]["headers"]["content-type"] == "application/json"
    assert json.loads(seen[0]["body"]) == {"company": "Acme Example"}


def test_404_is_returned_with_lowercased_headers(
    local_server: tuple[str, list[dict[str, Any]]], monkeypatch: pytest.MonkeyPatch
) -> None:
    base_url, _seen = local_server
    monkeypatch.setattr(transport, "BASE_URL", base_url)
    t = UrllibTransport()

    resp = t.send(HttpRequest(method="GET", path="/missing"))

    assert resp.status == 404
    assert resp.headers["retry-after"] == "7"
    assert json.loads(resp.text)["error"]["code"] == "not_found"


def test_302_redirect_is_blocked_without_following(
    local_server: tuple[str, list[dict[str, Any]]], monkeypatch: pytest.MonkeyPatch
) -> None:
    base_url, seen = local_server
    monkeypatch.setattr(transport, "BASE_URL", base_url)
    t = UrllibTransport()

    with pytest.raises(RedirectBlockedError) as exc:
        t.send(HttpRequest(method="GET", path="/redirect", headers={"Authorization": "Bearer test-token"}))

    assert exc.value.status == 302
    assert len(seen) == 1
    assert seen[0]["path"] == "/redirect"


def test_slow_response_raises_transport_timeout_error(
    local_server: tuple[str, list[dict[str, Any]]], monkeypatch: pytest.MonkeyPatch
) -> None:
    base_url, _seen = local_server
    monkeypatch.setattr(transport, "BASE_URL", base_url)
    t = UrllibTransport()

    with pytest.raises(TransportTimeoutError):
        t.send(HttpRequest(method="GET", path="/slow", timeout=0.2))


def test_closed_port_raises_transport_error(monkeypatch: pytest.MonkeyPatch) -> None:
    port = _closed_local_port()
    monkeypatch.setattr(transport, "BASE_URL", f"http://127.0.0.1:{port}")
    t = UrllibTransport()

    with pytest.raises(TransportError) as exc:
        # Windows loopback takes ~2s to return WSAECONNREFUSED; keep timeout above that.
        t.send(HttpRequest(method="GET", path="/echo", timeout=5.0))

    assert not isinstance(exc.value, TransportTimeoutError)
    assert str(exc.value).startswith("Could not reach the API")
