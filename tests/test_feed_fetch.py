"""Neighbor-feed HTTP fetch: size cap and error handling. No real network."""
import json
from types import SimpleNamespace

from homeassistant.core import HomeAssistant

from custom_components.threadsense import coordinator as coordinator_module
from custom_components.threadsense.coordinator import MAX_FEED_BYTES, ThreadSenseCoordinator

FEED = [{"ObserverId": "node-1", "NeighborTable": [
    {"ExtAddress": "aa", "LastRssi": -60, "AverageRssi": -61, "LQI": 3, "Age": 2}]}]


class _FakeContent:
    def __init__(self, body: bytes):
        self._body = body
        self.requested = None

    async def read(self, n=-1):
        self.requested = n
        return self._body if n < 0 else self._body[:n]


class _FakeResponse:
    def __init__(self, body: bytes):
        self.content = _FakeContent(body)

    def raise_for_status(self):
        return None

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False


def _feed_coordinator(tmp_path, monkeypatch, body: bytes):
    response = _FakeResponse(body)
    session = SimpleNamespace(get=lambda url, timeout=None: response)
    monkeypatch.setattr(coordinator_module, "async_get_clientsession", lambda hass: session)
    entry = SimpleNamespace(entry_id="entry1", title="ThreadSense",
                            data={"source": "thread_neighbor_feed",
                                  "diagnostics_url": "http://feed.local/feed.json",
                                  "scan_interval": 5, "occupied_threshold": 0.55},
                            options={}, async_on_unload=lambda _cb: None)
    coordinator = ThreadSenseCoordinator(HomeAssistant(str(tmp_path)), entry)
    coordinator._models_loaded = True
    return coordinator, response


async def test_normal_feed_is_parsed(tmp_path, monkeypatch):
    coordinator, response = _feed_coordinator(tmp_path, monkeypatch, json.dumps(FEED).encode())
    data = await coordinator._async_update_data()
    assert data["status"] == "measured"
    assert response.content.requested == MAX_FEED_BYTES + 1


async def test_oversized_feed_is_rejected_without_parsing(tmp_path, monkeypatch):
    body = b" " * (MAX_FEED_BYTES + 10)
    coordinator, _ = _feed_coordinator(tmp_path, monkeypatch, body)
    data = await coordinator._async_update_data()
    assert data["status"] == "source_unavailable"
    assert "exceeds" in data["diagnostic"]
    assert data["rooms"] == {}


async def test_invalid_json_and_bad_encoding_report_unavailable(tmp_path, monkeypatch):
    for body in (b"not json", b"\xff\xfe\x00garbage"):
        coordinator, _ = _feed_coordinator(tmp_path, monkeypatch, body)
        data = await coordinator._async_update_data()
        assert data["status"] == "source_unavailable", body
