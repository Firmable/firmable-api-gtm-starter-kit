from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

import pytest

from firmable_client import CreditBudget, FirmableClient, transport
from firmable_client.errors import TransportError
from firmable_client.testing import TEST_KEY


@pytest.mark.parametrize("status", [200, 500])
def test_short_response_releases_reservation(monkeypatch, status):
    class ShortResponse(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", "100")
            self.end_headers()
            self.wfile.write(b'{"id":')

    monkeypatch.setenv("no_proxy", "127.0.0.1")
    with HTTPServer(("127.0.0.1", 0), ShortResponse) as server:
        server.timeout = 5
        monkeypatch.setattr(transport, "BASE_URL", f"http://127.0.0.1:{server.server_port}")
        client = FirmableClient(TEST_KEY, budget=CreditBudget(5), min_interval=0, timeout=5)
        thread = Thread(target=server.handle_request, daemon=True)
        thread.start()
        try:
            with pytest.raises(TransportError, match="^Could not read the response"):
                client.get_company(fqdn="acme.example")
        finally:
            thread.join(timeout=5)

    assert [entry["outcome"] for entry in client.ledger.entries] == ["error"]
    assert client.budget.reserved == 0
