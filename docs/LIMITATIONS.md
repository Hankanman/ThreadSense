# Limitations and safe interpretation

## Current implementation status

- The live Thread diagnostics collector is not connected yet. A parser exists for real neighbor diagnostic records; simulator data are synthetic and do not model a real apartment.
- Thread-only availability is conditional: existing endpoints must expose fresh neighbor RSSI/LQI diagnostics at useful cadence. The OTBR adapter remains diagnostic-only; it never fabricates RSSI or CSI.
- HA integration wires one demo link and one demo room, not a configurable house model.
- The current occupancy score is an algorithm prototype and is neither a calibrated probability nor a validated classifier.
- There is no persistence-backed calibration manager, topology editor, adaptive learner or ground-truth evaluation suite yet. Activity classification is out of product scope.
- The HA integration scaffold has not been validated against a live HA installation.

## Sensing constraints

- The product constraint is existing Thread network only: no added sensor, radio, beacon, gateway or dedicated sensing endpoint. Some existing networks will not expose suitable diagnostics and remain unsupported.
- Room mapping is not obtained from height or area metadata alone. It needs repeated existing-link observations with demonstrated area sensitivity; otherwise only network-level motion or unknown is valid.

- Thread devices and Matter entities do not generically expose per-packet CSI or a complete high-rate mesh link matrix to this integration. Some existing devices expose standardized per-neighbor diagnostic values.
- A border router forwards network traffic; availability of a REST interface depends on build/platform options. Network diagnostics, when exposed, are not automatically a suitable sensing stream.
- Ordinary RSSI is affected by multipath, body orientation, device placement, channel, power, doors, furniture, HVAC and other sources. It can indicate a change without identifying its cause.
- CSI and standardized WLAN sensing can provide richer measurements but need compatible radios, firmware and an accessible API. IEEE 802.11bf-2025 does not guarantee that a consumer router exposes data to Home Assistant.
- Room attribution needs several spatially useful links and a known layout. Room height alone cannot provide localization. Exact x/y/z tracking and multiple people separation are not supported goals.
- The only intended output is per-area presence. Person identity, count and activity classes are out of scope.

## Self-calibration risks

An adaptive model can learn the wrong baseline if it treats an occupied room as empty, absorbs a long-lived obstruction, or follows a bad sensor. Learning must be gated by data quality and conservative occupancy evidence, bounded in rate, versioned, reversible, and suspended after radio or geometry changes. Inferred outputs alone cannot validate model quality.

Keep established motion/presence sensors for decisions that affect safety, access or essential services. Use ThreadSense in shadow/evaluation mode until it is validated on the intended home and hardware.

## Privacy invariant

ThreadSense is intended to answer **whether an area is occupied**, never who is there. Do not build resident profiles, associate radio/device identities with people, or retain identity-like signatures. Local aggregate area states are the default. Raw RF traces must be transient unless the user explicitly starts a bounded research capture with a retention policy.
