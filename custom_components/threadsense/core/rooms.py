"""Room/link mapping helpers for area-level (never person-level) outputs."""
from __future__ import annotations

import re

# Room IDs become part of entity unique IDs, so keep them conservative.
_ROOM_ID_RE = re.compile(r"[^a-z0-9]+")


def parse_link_room_map(text: str | None) -> dict[str, str]:
    """Parse ``link_id = room_id`` lines into a mapping.

    Blank lines and ``#`` comments are ignored. The room id is normalized to
    lowercase with runs of non-alphanumerics collapsed to single underscores.
    Duplicate link ids keep the last assignment; malformed lines are skipped.
    """
    mapping: dict[str, str] = {}
    if not text:
        return mapping
    for raw_line in text.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line:
            continue
        if "=" in line:
            link_id, room_id = line.split("=", 1)
        elif ":" in line:
            link_id, room_id = line.split(":", 1)
        else:
            continue
        link_id = link_id.strip()
        room_id = room_id.strip()
        if link_id and room_id:
            mapping[link_id] = normalize_room_id(room_id)
    return mapping


def normalize_room_id(room_id: str) -> str:
    """Return a stable, entity-safe room identifier."""
    slug = _ROOM_ID_RE.sub("_", room_id.strip().lower()).strip("_")
    return slug or "room"


def entity_rooms(entry) -> list[str]:
    """Ordered room ids that should get entities for a config entry.

    With no mapping configured the legacy single ``demo_room`` is kept so
    existing entries keep working. With a mapping, every configured room plus
    ``unassigned`` (for links without a room) gets entities.
    """
    mapping = parse_link_room_map(
        entry.options.get("link_rooms") or entry.data.get("link_rooms"))
    if not mapping:
        return ["demo_room"]
    rooms = sorted(set(mapping.values()))
    return rooms + ["unassigned"]
