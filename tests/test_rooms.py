"""Tests for room/link mapping helpers used by the HA integration."""
from types import SimpleNamespace

from custom_components.threadsense.core.rooms import (
    entity_rooms,
    normalize_room_id,
    parse_link_room_map,
)


def test_parse_link_room_map_accepts_equals_and_colon_and_comments():
    text = """
    # living area links
    sim-link-1 = Living Room
    sim-link-2: kitchen   # second link

    malformed line without separator
    = missing-link
    sim-link-3 =
    """
    mapping = parse_link_room_map(text)
    assert mapping == {"sim-link-1": "living_room", "sim-link-2": "kitchen"}


def test_parse_link_room_map_empty_and_none():
    assert parse_link_room_map(None) == {}
    assert parse_link_room_map("") == {}
    assert parse_link_room_map("# only comments\n\n") == {}


def test_parse_link_room_map_last_duplicate_wins():
    assert parse_link_room_map("a = one\na = two") == {"a": "two"}


def test_normalize_room_id_is_entity_safe():
    assert normalize_room_id("  Living Room!! ") == "living_room"
    assert normalize_room_id("---") == "room"
    assert normalize_room_id("büro") == "b_ro"


def test_entity_rooms_defaults_to_demo_room_without_mapping():
    entry = SimpleNamespace(options={}, data={})
    assert entity_rooms(entry) == ["demo_room"]


def test_entity_rooms_lists_configured_rooms_plus_unassigned():
    entry = SimpleNamespace(options={"link_rooms": "l1 = b\nl2 = a"}, data={})
    assert entity_rooms(entry) == ["a", "b", "unassigned"]


def test_entity_rooms_options_override_data():
    entry = SimpleNamespace(options={"link_rooms": "l1 = new"},
                            data={"link_rooms": "l1 = old"})
    assert entity_rooms(entry) == ["new", "unassigned"]
