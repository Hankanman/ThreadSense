# Thread-only deployment and commissioning checklist

## Product constraint

ThreadSense must use the Thread network and Thread-capable devices already installed. It must not require another sensor, radio, beacon, gateway or dedicated sensing node. A compatible software interface to the existing Thread/Matter controller is still required. If the existing network cannot expose suitable observations, the correct result is `source_unavailable` or `insufficient_thread_diagnostics`; do not suggest that adding hardware is part of this deployment.

This is an experimental presence-sensing path. Thread neighbor diagnostics are not a guaranteed sensing feed and cannot currently support a claim of reliable stationary-presence detection.

## 1. Check existing network capabilities

Inventory the Thread border router and existing Thread nodes. For each accessible Matter endpoint, check whether Thread Network Diagnostics is implemented and whether a neighbor table is readable. For OpenThread-based access, verify the exact documented interface and build options. Record model/firmware, API, fields, units, timestamps, cadence, stable endpoint/link IDs, channel metadata and reconnect behavior. A border router's network role does not imply that it exposes a sensing API. Ordinary HA device availability is not an RF measurement.

The useful candidate is repeated, fresh direct-neighbor RSSI/LQI/error information from the current network. It is coarse and network-maintenance-oriented. Never reinterpret topology, link quality state, or a single stale average as movement. The parser in this repository is not a live Matter/OTBR connection.

## 2. Describe areas and existing devices

Useful area metadata:

- Unique room/area IDs and floor membership, ideally existing HA areas.
- Room adjacency and major openings (doors, halls, stairwells), if known.
- Approximate room dimensions or 2D outlines are optional.
- Associate existing diagnostic-capable Thread devices with Home Assistant areas; review their actual rooms.
- For room-level inference, record approximate device position within the room if known, and which direct neighbor links may span openings or adjacent areas.
- Position, height, orientation and mounting notes are optional metadata when already known. Do not ask users to move or add equipment; absence of coordinates must lower room confidence.

Exact CAD, room height and coordinates are not required for network-level sensing experiments. Area estimates require area mapping and measured links with meaningful area sensitivity; area membership alone does not prove where the RF path travels. If evidence is too ambiguous, provide only network-level diagnostics or `unknown`.

## 3. Observe without changing placement

- Determine which existing nodes actually report diagnostics, whether they are routers or sleepy end devices, and how often measurements refresh.
- Observe the current network over ordinary operation. Do not move nodes for ThreadSense commissioning.
- Check whether the observed links are spatially distinct and associated with the target area. Sparse links or a single observer do not establish room coverage.
- Log route, partition, channel, reboot and firmware changes where available; these can resemble RF motion.
- Repeat observations at different times and environmental conditions. If the network reports only occasional maintenance snapshots, stop sensing and expose the limitation.

These are diagnostics checks, not a placement recipe or a guarantee of sensing coverage.

## 4. Commissioning sequence

1. Confirm privacy choices and that no identity feature is enabled (none is part of the product).
2. Map existing Thread devices to Home Assistant areas; missing area metadata limits output to network-level diagnostics.
3. Observe whether actual diagnostic values refresh, with real timestamps, stable direct-link identities and adequate cadence.
4. Ask the user to mark a target area known-empty for baseline windows. The system cannot establish emptiness from its own uncalibrated output.
5. Run optional anonymous presence checks by area, including present-but-still periods. Labels record only area presence; no identity, count or activity is collected.
6. Include doors, HVAC, fans, pets (if applicable), route/channel changes and source outages as separate conditions.
7. Keep later periods as held-out validation data and compare against manual room labels or already-present independent sensors. These references are optional for operation, required before performance claims.
8. Run in shadow mode; inspect motion latency, false events, unknown coverage and drift.
9. If evidence is sparse or stale, keep the entities unavailable. Do not enable automation based on unvalidated output.

## 5. Calibration input quality gates

A sample is eligible only when the collector reports valid measurement semantics, timestamps are fresh and monotonic enough, cadence/coverage meets source-specific thresholds, the link identity is known, channel/route is stable or separately modeled, and no source reset is active. A baseline update requires a user-declared known-empty commissioning window; normal background adaptation must be limited to clearly stable, high-quality windows that are not plausibly occupied. Since Thread cannot reliably infer still presence from current diagnostics, the learner must not treat a quiet room as independently known empty. Low quality and ambiguity freeze learning and expose a reason.

## 6. Output interpretation

Use `unknown` when there is no source, poor link coverage, stale samples, uncalibrated room mapping or a detected topology shift. `clear` means the model has adequate evidence for the room to be unoccupied; absence of signal or movement is not by itself a clear state. Persistent occupied/clear behavior requires separate validation. Do not substitute an occupancy timeout for that validation.
