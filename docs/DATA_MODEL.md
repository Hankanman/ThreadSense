# Data model

The schema is area-centric and anonymous. It intentionally contains no person identifier, device-owner mapping, occupant count or activity classification.

## House and room

`House`: stable installation ID, schema version, created/updated timestamps, units and optional timezone.

`Room`: stable `room_id`, display name, optional floor ID, adjacency list and user-selected HA area ID. Optional geometry describes inference zones, not exact human positions.

## Radio nodes and links

`RadioNode`: pseudonymous `node_id`, source ID, device/model/firmware when available, optional Home Assistant area ID and optional notes about the existing placement. Coordinates, height and orientation are not requirements; do not ask users to relocate nodes.

`RadioLink`: stable `link_id`, endpoint node IDs, direction, radio technology, band/channel, measurement modality, measurement schema/version, expected cadence and commissioning status. Link coverage across rooms is a learned or commissioned mapping with provenance and uncertainty, not a boolean assertion that a beam is physically confined to one room.

## SignalSample

One observation with `source_id`, `link_id`, timezone-aware timestamp, modality and modality-specific measured values. RSSI in dBm and LQI are supported by the initial neutral core. A future CSI adapter must preserve subcarrier indices, amplitude/phase provenance, packet metadata and preprocessing version. Samples also carry channel, packet count, quality flags, source firmware and a `simulated` provenance marker when applicable. Missing values stay absent; samples without a real measured value are rejected.

Raw CSI may be high-volume and sensitive. It should be processed locally and transiently by default; persistent raw capture must be an explicit research option with a retention limit.

## LinkFeatures

Derived, windowed values: robust baseline center/spread, deviation, temporal variance, signal-change energy, sampling coverage, link stability, channel/route-change markers, feature version and window bounds. Features include quality and calibration eligibility. Baseline estimates are separate from transient change features.

## CalibrationState

Per installation and model version: lifecycle stage, empty-baseline readiness per link, learned room coverage weights, anonymous validation metrics, last accepted update, update reason, drift state and rollback checkpoint. It stores aggregate parameters, not individual training trajectories. A reset drops learned parameters; export is versioned and portable.

## RoomState

`room_id`, occupancy state (`occupied`, `clear`, `unknown`), score and calibration label, independent link coverage, data quality, evidence age, calibration lifecycle and evidence categories. Do not add person identity, count or activity fields. Scores must be named `score` until statistically calibrated; don't expose them as probability without calibration evidence.

## Privacy and provenance

- No person IDs, biometric profiles or resident-specific model labels.
- Store anonymous room-level aggregates only by default.
- Keep raw traces ephemeral unless the user explicitly starts a bounded experiment.
- Carry source, device/firmware, algorithm and model versions through every derived state.
- Record data gaps and configuration changes so stale models cannot appear healthy.
