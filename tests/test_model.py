"""Tests for the per-room presence model."""
from custom_components.threadsense.core.model import (
    MODEL_VERSION,
    RoomPresenceModel,
)


def _feed(model, values, eligible=True):
    return [model.update(v, eligible=eligible) for v in values]


def test_model_stays_unknown_until_baseline_ready():
    m = RoomPresenceModel(room_id="r", min_baseline=5)
    out = _feed(m, [0.05] * 4)
    assert all(o["label"] == "unknown" for o in out)
    assert out[-1]["model_state"] == "learning"
    out = m.update(0.05, eligible=True)
    assert out["model_state"] == "ready"
    assert out["label"] in {"clear", "occupied"}
    assert out["model_version"] == MODEL_VERSION


def test_capture_window_marks_baseline_and_scores_deviations():
    m = RoomPresenceModel(room_id="r", min_baseline=5, threshold=0.55)
    m.request_capture()
    assert m.state == "capturing"
    for _ in range(5):
        m.update(0.02, eligible=True)
    assert m.state == "ready"
    # A large sustained deviation must score as occupied.
    out = m.update(0.9, eligible=True)
    assert out["label"] == "occupied"
    assert out["probability"] > 0.8
    # Back at baseline -> clear.
    out = m.update(0.02, eligible=True)
    assert out["label"] == "clear"


def test_ineligible_samples_freeze_learning_and_eventually_stale():
    m = RoomPresenceModel(room_id="r", min_baseline=3, stale_after=4)
    for _ in range(3):
        m.update(0.05, eligible=True)
    assert m.state == "ready"
    for _ in range(4):
        out = m.update(None, eligible=False)
    assert m.state == "stale"
    assert out["label"] == "unknown"
    # Recovery on the next eligible sample.
    out = m.update(0.05, eligible=True)
    assert m.state == "ready"
    assert out["model_state"] == "ready"


def test_drift_track_never_learns_anomalous_values():
    m = RoomPresenceModel(room_id="r", min_baseline=5)
    for _ in range(5):
        m.update(0.02, eligible=True)
    before = list(m._baseline)
    # Occupied-like values must not enter the baseline.
    for _ in range(10):
        m.update(0.95, eligible=True)
    assert list(m._baseline) == before


def test_reset_returns_to_learning():
    m = RoomPresenceModel(room_id="r", min_baseline=3)
    for _ in range(3):
        m.update(0.05, eligible=True)
    m.reset()
    assert m.state == "learning"
    assert len(m._baseline) == 0


def test_serialization_roundtrip():
    m = RoomPresenceModel(room_id="r", min_baseline=5, threshold=0.6)
    m.request_capture()
    for _ in range(5):
        m.update(0.03, eligible=True)
    m2 = RoomPresenceModel.from_dict(m.to_dict())
    assert m2.room_id == "r"
    assert m2.state == "ready"
    assert len(m2._baseline) == len(m._baseline)
    assert m2.threshold == 0.6
    out = m2.update(0.9, eligible=True)
    assert out["label"] == "occupied"
