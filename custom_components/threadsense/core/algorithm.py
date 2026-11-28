"""Transparent heuristic RF feature and shadow-occupancy processing."""
from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import datetime
from math import exp, isfinite
from statistics import median
from typing import Iterable

from .samples import LinkState, RoomState, SignalSample

MAD_SCALE = 1.4826
MIN_BASELINE_SAMPLES = 5
DEVIATION_FEATURE_SCALE = 4.0
BASELINE_ADMISSION_DEVIATION = 2.0


def robust_mad(values: Iterable[float]) -> tuple[float | None, float | None]:
    data = [float(x) for x in values if isfinite(float(x))]
    if not data:
        return None, None
    center = median(data)
    return center, median(abs(x - center) for x in data)


@dataclass
class LinkProcessor:
    baseline_window: int = 60
    history_window: int = 12
    minimum_samples: int = MIN_BASELINE_SAMPLES

    def __post_init__(self) -> None:
        if self.baseline_window < self.minimum_samples or self.history_window < 2:
            raise ValueError("baseline_window must cover minimum_samples and history_window >= 2")
        self._baseline: dict[str, deque[float]] = defaultdict(lambda: deque(maxlen=self.baseline_window))
        self._history: dict[str, deque[SignalSample]] = defaultdict(lambda: deque(maxlen=self.history_window))

    def add(self, sample: SignalSample) -> LinkState:
        value = sample.rssi_dbm if sample.rssi_dbm is not None else float(sample.lqi)
        history = self._history[sample.link_id]
        baseline_values = self._baseline[sample.link_id]
        center, raw_mad = robust_mad(baseline_values)
        # Robust standardized residual; an epsilon prevents division by zero.
        deviation = None if center is None or len(baseline_values) < self.minimum_samples else (value - center) / max(MAD_SCALE * (raw_mad or 0.0), 1.0)
        # A sample is admitted to baseline only when it is not a strong outlier.
        if deviation is None or abs(deviation) <= BASELINE_ADMISSION_DEVIATION:
            baseline_values.append(value)
        history.append(sample)
        features = self._features(history, deviation)
        quality = self._sample_quality(history)
        b, mad = robust_mad(baseline_values)
        flags = list(sample.quality_flags)
        if len(baseline_values) < self.minimum_samples:
            flags.append("baseline_learning")
        if quality < 0.5:
            flags.append("low_data_quality")
        return LinkState(sample.link_id, len(history), b, mad, value, deviation, quality,
                         features, sample.timestamp, tuple(dict.fromkeys(flags)))

    @staticmethod
    def _features(history: deque[SignalSample], deviation: float | None = None) -> float | None:
        values = [x.rssi_dbm if x.rssi_dbm is not None else float(x.lqi) for x in history]
        change = None
        if len(values) >= 2:
            _, mad = robust_mad(values)
            if mad is not None:
                # Non-negative bounded signal-change feature (0..1), heuristic only.
                change = min(1.0, mad / 12.0)
        deviation_feature = 0.0 if deviation is None else min(
            1.0, abs(deviation) / DEVIATION_FEATURE_SCALE)
        if change is None and deviation is None:
            return None
        return min(1.0, max(change or 0.0, deviation_feature))

    @staticmethod
    def _sample_quality(history: deque[SignalSample]) -> float:
        if not history:
            return 0.0
        # Simulator provenance is not a data-quality fault; other flags such as
        # stale, malformed or discontinuous are. Real-source collectors may set
        # no flags for clean data.
        invalid_flags = {"stale", "malformed", "discontinuous", "missing"}
        valid = sum(not any(flag in invalid_flags for flag in s.quality_flags) for s in history)
        return valid / len(history)


def aggregate_links(states: Iterable[LinkState], link_rooms: dict[str, str],
                    *, occupied_threshold: float = 0.55) -> dict[str, RoomState]:
    grouped: dict[str, list[LinkState]] = defaultdict(list)
    for state in states:
        room = link_rooms.get(state.link_id)
        if room:
            grouped[room].append(state)
    result: dict[str, RoomState] = {}
    for room, links in grouped.items():
        result[room] = infer_shadow_occupancy(room, links, occupied_threshold=occupied_threshold)
    return result


def infer_shadow_occupancy(room_id: str, links: Iterable[LinkState],
                           *, occupied_threshold: float = 0.55) -> RoomState:
    """Combine link change features as a deliberately simple noisy-OR heuristic."""
    usable = [s for s in links if s.feature is not None and s.quality > 0]
    if not usable:
        return RoomState(room_id, None, "unknown", "unavailable", 0, 0.0, None,
                         ("no_usable_signal_features",))
    evidence = [min(0.95, max(0.01, (s.feature or 0.0) * s.quality)) for s in usable]
    probability = 1.0
    for p in evidence:
        probability *= 1.0 - p
    probability = 1.0 - probability
    quality = sum(s.quality for s in usable) / len(usable)
    threshold = min(0.95, max(0.05, occupied_threshold))
    label = "occupied" if probability >= threshold else "clear"
    confidence = "low" if len(usable) < 2 or quality < 0.6 else "heuristic"
    latest = max((s.updated_at for s in usable if s.updated_at), default=None)
    return RoomState(room_id, round(probability, 4), label, confidence, len(usable),
                     round(quality, 4), latest, ("shadow_occupancy_heuristic",))
