"""Per-room presence model: adaptive baseline + robust deviation scoring.

Heuristic, versioned and Home-Assistant-free. The model learns a baseline
distribution of the room aggregate score only from *eligible* samples
(explicit baseline capture or conservative sub-median drift tracking) and
scores occupancy as a robust z-deviation mapped through a logistic squash.
It never learns from its own label and never fabricates data: without enough
baseline it reports ``learning``/``unknown``.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
import math

MODEL_VERSION = "room-presence-v1"
DEFAULT_BASELINE_WINDOW = 120
DEFAULT_MIN_BASELINE = 30
DEFAULT_QUALITY_GATE = 0.5
DEFAULT_STALE_AFTER = 10


def _median(values) -> float | None:
    data = sorted(values)
    if not data:
        return None
    n = len(data)
    mid = n // 2
    if n % 2:
        return data[mid]
    return (data[mid - 1] + data[mid]) / 2.0


def _robust_stats(values) -> tuple[float | None, float | None]:
    med = _median(values)
    if med is None:
        return None, None
    mad = _median([abs(v - med) for v in values])
    return med, mad


@dataclass
class RoomPresenceModel:
    """One adaptive baseline per room.

    States: ``learning`` (too few baseline samples), ``capturing`` (user
    declared the room empty; collecting baseline now), ``ready`` and
    ``stale`` (no eligible samples for a while).
    """

    room_id: str
    baseline_window: int = DEFAULT_BASELINE_WINDOW
    min_baseline: int = DEFAULT_MIN_BASELINE
    quality_gate: float = DEFAULT_QUALITY_GATE
    threshold: float = 0.55
    stale_after: int = DEFAULT_STALE_AFTER
    state: str = "learning"
    last_reason: str = "init"
    _baseline: deque = field(default_factory=deque, repr=False)
    _capture_remaining: int = 0
    _ineligible_streak: int = 0

    def __post_init__(self) -> None:
        if self._baseline.maxlen != self.baseline_window:
            self._baseline = deque(self._baseline, maxlen=self.baseline_window)

    # -- baseline control -------------------------------------------------

    def request_capture(self) -> None:
        """Start a user-declared known-empty baseline window."""
        self.state = "capturing"
        self._capture_remaining = self.min_baseline
        self.last_reason = "capture_requested"

    def reset(self) -> None:
        self._baseline.clear()
        self._capture_remaining = 0
        self._ineligible_streak = 0
        self.state = "learning"
        self.last_reason = "reset"

    # -- scoring ------------------------------------------------------------

    def update(self, value: float | None, *, eligible: bool) -> dict:
        """Fold one room score sample in and return the model output.

        ``value`` is the room aggregate probability (0..1) or ``None`` when
        no usable link features exist. ``eligible`` marks fresh,
        sufficiently high-quality measured input.
        """
        if value is None or not eligible:
            self._ineligible_streak += 1
            if self.state == "ready" and self._ineligible_streak >= self.stale_after:
                self.state = "stale"
                self.last_reason = "stale_no_eligible_samples"
            return self._result(None, "unknown", "unavailable",
                                self._public_state(), ("no_eligible_sample",))

        self._ineligible_streak = 0
        if self.state == "stale":
            self.state = "ready"
            self.last_reason = "recovered_eligible_samples"
        capturing = self.state == "capturing"
        if capturing or len(self._baseline) < self.min_baseline:
            self._learn(value, finalize=capturing)
        elif self.state == "ready":
            self._drift_track(value)

        if self.state in ("learning", "capturing") or len(self._baseline) < self.min_baseline:
            return self._result(None, "unknown", "unavailable",
                                self._public_state(), ("baseline_incomplete",))
        if self.state == "stale":
            return self._result(None, "unknown", "unavailable", "stale",
                                ("stale_no_eligible_samples",))

        med, mad = _robust_stats(self._baseline)
        if med is None:
            return self._result(None, "unknown", "unavailable", self._public_state(),
                                ("baseline_empty",))
        z = (value - med) / max(1.4826 * (mad or 0.0), 0.02)
        probability = 1.0 / (1.0 + math.exp(-(z - 1.0)))
        probability = round(min(0.99, max(0.01, probability)), 4)
        label = "occupied" if probability >= self.threshold else "clear"
        return self._result(probability, label, "model_v1_heuristic", "ready",
                            ("room_presence_model", MODEL_VERSION))

    def _learn(self, value: float, *, finalize: bool) -> None:
        self._baseline.append(value)
        if finalize:
            self._capture_remaining -= 1
            if self._capture_remaining <= 0:
                self.state = "ready"
                self.last_reason = "baseline_capture_complete"
        elif len(self._baseline) >= self.min_baseline and self.state != "capturing":
            self.state = "ready"
            self.last_reason = "baseline_ready"

    def _drift_track(self, value: float) -> None:
        """Only clearly sub-median samples may update a ready baseline.

        This is deliberately conservative: values near or above the baseline
        median are never learned, so occupied periods cannot become baseline.
        """
        med, mad = _robust_stats(self._baseline)
        if med is None:
            return
        z = (value - med) / max(1.4826 * (mad or 0.0), 0.02)
        if z <= 0.5:
            self._baseline.append(value)

    def _public_state(self) -> str:
        return self.state

    @staticmethod
    def _result(probability, label, confidence, model_state, evidence) -> dict:
        return {"probability": probability, "label": label, "confidence": confidence,
                "model_state": model_state, "model_version": MODEL_VERSION,
                "evidence": evidence}

    # -- persistence ---------------------------------------------------------

    def to_dict(self) -> dict:
        return {"version": MODEL_VERSION, "room_id": self.room_id, "state": self.state,
                "baseline": list(self._baseline), "capture_remaining": self._capture_remaining,
                "baseline_window": self.baseline_window, "min_baseline": self.min_baseline,
                "quality_gate": self.quality_gate, "threshold": self.threshold,
                "stale_after": self.stale_after, "last_reason": self.last_reason}

    @classmethod
    def from_dict(cls, data: dict) -> "RoomPresenceModel":
        baseline = [float(v) for v in data.get("baseline", []) if isinstance(v, (int, float))]
        model = cls(
            room_id=str(data.get("room_id", "room")),
            baseline_window=int(data.get("baseline_window", DEFAULT_BASELINE_WINDOW)),
            min_baseline=int(data.get("min_baseline", DEFAULT_MIN_BASELINE)),
            quality_gate=float(data.get("quality_gate", DEFAULT_QUALITY_GATE)),
            threshold=float(data.get("threshold", 0.55)),
            stale_after=int(data.get("stale_after", DEFAULT_STALE_AFTER)),
            state=str(data.get("state", "learning")),
        )
        model._baseline = deque(baseline[-model.baseline_window:], maxlen=model.baseline_window)
        model._capture_remaining = int(data.get("capture_remaining", 0))
        model.last_reason = str(data.get("last_reason", "restored"))
        return model
