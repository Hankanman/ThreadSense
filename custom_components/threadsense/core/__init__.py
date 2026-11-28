"""Home-Assistant-free ThreadSense core (models, algorithm, simulator, rooms)."""
from .algorithm import LinkProcessor, aggregate_links, infer_shadow_occupancy, robust_mad
from .rooms import entity_rooms, normalize_room_id, parse_link_room_map
from .samples import LinkState, RoomState, SignalSample
from .simulator import generate_scenario
from .thread_diagnostics import diagnostic_capability_summary, parse_neighbor_table

__all__ = [
    "LinkProcessor", "LinkState", "RoomState", "SignalSample",
    "aggregate_links", "diagnostic_capability_summary", "entity_rooms",
    "generate_scenario", "infer_shadow_occupancy", "normalize_room_id",
    "parse_link_room_map", "parse_neighbor_table", "robust_mad",
]
