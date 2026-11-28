"""Deterministic synthetic source for development and demonstrations."""
from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone
from models.samples import SignalSample


def generate_scenario(name: str, *, count: int = 40, seed: int = 7,
                      start: datetime | None = None, step_seconds: float = 1.0) -> list[SignalSample]:
    if name not in {"empty", "static_presence", "movement", "interference", "drift"}:
        raise ValueError(f"unknown scenario: {name}")
    rng = random.Random(seed)
    now = start or datetime(2025, 1, 1, tzinfo=timezone.utc)
    out = []
    for i in range(count):
        base = -62.0
        phase = i / max(count, 1)
        if name == "static_presence":
            # Entry transient followed by a stable, occupied-like offset.
            delta = (5.0 * (i + 1) / max(count // 8, 1)) if i < count // 8 else 5.0
        elif name == "movement":
            # Smooth repeatable motion modulation rather than unrelated random phases.
            import math
            delta = 5.0 * math.sin(phase * 8.0 * math.pi)
        elif name == "interference":
            delta = 18.0 if i in {count // 2, count // 2 + 1} else 0.0
        elif name == "drift":
            delta = i * 0.12
        else:
            delta = 0.0
        out.append(SignalSample(source_id="simulator", link_id="sim-link-1",
                                timestamp=now + timedelta(seconds=i * step_seconds),
                                rssi_dbm=base + delta + rng.gauss(0, 0.35),
                                channel=15,
                                quality_flags=("simulated",),
                                metadata={"scenario": name, "simulated": True}))
    return out
