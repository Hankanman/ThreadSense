"""Parser for externally supplied Thread neighbor-diagnostics feeds.

The feed contract is deliberately small and transport-agnostic: any JSON
endpoint that exposes the existing Thread/Matter neighbor table fields can
feed ThreadSense. The integration never invents measurements; rows without
real RSSI/LQI values are skipped by ``parse_neighbor_table``.

Accepted payload shapes::

    [ {"ObserverId": "node-1", "NeighborTable": [ {...}, ... ]}, ... ]
    {"nodes": [ ...same... ]}
    {"NeighborTable": [ ... ]}          # single observer, id "observer"

Per node the observer id is read from ``ObserverId``, ``observer_id``,
``id`` or ``name`` (fallback ``observer``). Neighbor rows are read from
``NeighborTable`` or ``neighbors``.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Iterable

from ..core.thread_diagnostics import parse_neighbor_table
from ..core.samples import SignalSample

FEED_SOURCE_ID = "thread_neighbor_feed"


def iter_feed_nodes(payload: Any) -> Iterable[dict[str, Any]]:
    """Yield node dicts from a supported feed payload shape."""
    if isinstance(payload, list):
        nodes = payload
    elif isinstance(payload, dict):
        nodes = payload.get("nodes")
        if nodes is None and ("NeighborTable" in payload or "neighbors" in payload):
            nodes = [payload]
        nodes = nodes or []
    else:
        nodes = []
    for node in nodes:
        if isinstance(node, dict):
            yield node


def feed_observer_id(node: dict[str, Any]) -> str:
    for key in ("ObserverId", "observer_id", "id", "name", "Observer"):
        value = node.get(key)
        if value:
            return str(value)
    return "observer"


def feed_neighbor_rows(node: dict[str, Any]) -> list[dict[str, Any]]:
    rows = node.get("NeighborTable") or node.get("neighbors") or []
    if not isinstance(rows, list):
        return []
    return [row for row in rows if isinstance(row, dict)]


def parse_feed_payload(payload: Any, *, timestamp: datetime | None = None) -> list[SignalSample]:
    """Convert a feed payload into normalized samples; empty when nothing measured."""
    when = timestamp or datetime.now(timezone.utc)
    samples: list[SignalSample] = []
    for node in iter_feed_nodes(payload):
        samples.extend(parse_neighbor_table(
            feed_observer_id(node),
            feed_neighbor_rows(node),
            timestamp=when,
            source_id=FEED_SOURCE_ID,
        ))
    return samples
