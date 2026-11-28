# Architecture

## Product invariant

ThreadSense answers only **whether an area is occupied**. It does not identify, count or track people and does not classify activity. No identity labels, face/voice data, device-owner association or person profiles belong in the model.

## Data path

```text
verified RF collector ─┐
                       ├─> normalized observations ─> quality gate ─> per-link features
HA context sensors ────┘                                              │
area assignments + observed link sensitivity ─────────────────────────┤
                                                                      v
                 area presence <─ calibration state <─ safe learner
                         │
                         └─> HA room entities + quality + diagnostics
```

The `models` and `processing` packages remain independent of Home Assistant. Collectors declare provenance and capabilities. Thread neighbor diagnostics may enter the experimental change-detection pipeline only when real RSSI/LQI values, fresh timestamps and enough direct links are available. Topology-only or connectivity-health records cannot be treated as motion inputs. Every observation is validated for timestamp, pseudonymous link identity, expected cadence, channel and quality flags.

## Information required

### Areas and layout

- Areas as stable IDs with display names, optional floor membership and adjacency.
- Home Assistant area assignment for each existing diagnostic-capable Thread device; missing assignments limit output to network-level diagnostics.
- Room adjacency, doors and large openings as optional context for likely cross-area leakage.
- Approximate positions, height and orientation only when already known. Do not ask the user to add or move hardware; no single height guarantees coverage.
- Link-to-area sensitivity established from repeated observations and anonymous commissioning, never from geometry or area membership alone.

Exact architectural CAD, coordinates and ceiling height are not required for network-level experiments. Area localization requires observed links that distinguish areas; a map is context, not a substitute for radio evidence.

### Radio observations

- A stable source, radio and link identifier for both endpoints.
- Measurement semantics: RSSI/LQI versus CSI (subcarrier amplitudes/phases), RTT or another modality; never combine unlike values without explicit feature adapters.
- Timestamp, cadence, missing-sample indication, channel/band, link direction and radio/firmware version.
- For CSI: subcarrier count/index, phase/amplitude preprocessing and packet metadata where exposed.
- Operational metadata for channel changes, route changes, transmit-power changes and source restarts.

For the Thread-only path, candidate data are direct-neighbor RSSI/LQI, age, error rates and counters from existing nodes. These are network diagnostics, not CSI. They are useful only if existing nodes report them with sufficient freshness and coverage; a topology map or generic device availability is not a presence measurement.

RSSI is suitable for connectivity diagnostics and coarse change experiments, but it is a weak basis for precise localization. CSI or standardized sensing measurements can contain richer structure, but need compatible radios and a supported collection interface. IEEE 802.11bf-2025 defines WLAN sensing protocol enhancements; adoption in that standard does not itself provide an API from arbitrary consumer APs to HA.

### Calibration and validation

- Empty-room periods with ordinary environmental variation.
- Anonymous area commissioning sessions with coarse labels (empty/present or movement checks), when feasible across multiple days.
- Independent held-out ground truth from voluntary manual room labels or sensors already present. This is needed before performance claims, not as an additional deployment device requirement.
- A minimum signal-quality and coverage check before publishing an estimate.
- A safe model version, persistence format, reset/export path and last-training metadata.

Self-learning must not use its own inferred output as unquestioned truth. Updates require high data quality and stable state, exclude transitions and likely occupied periods when learning an empty baseline, have bounded update rates, preserve a previous model, and support rollback. Adaptation should be paused after topology, radio, channel or firmware changes until re-commissioned.

## Calibration lifecycle

1. **Unconfigured:** no topology/source; entities remain unknown.
2. **Source validation:** check measurement availability, timestamps, cadence, stable links and data quality.
3. **Area mapping:** map existing diagnostic-capable Thread nodes to HA areas; placement metadata is optional and never substitutes for link evidence.
4. **Empty-baseline learning:** collect multiple high-quality empty intervals; don't call a room empty based only on a low RF score.
5. **Anonymous commissioning:** gather optional area-presence or movement-check labels for coverage evaluation. Do not attach identities or activity classes.
6. **Shadow evaluation:** estimate states without controlling automations; compare to independent labels and report metrics.
7. **Adaptive operation:** allow bounded baseline updates only in qualified windows, with drift/change alarms and rollback.

The integration must expose lifecycle state (for example `source_unavailable`, `needs_layout`, `learning_baseline`, `needs_validation`, `shadow`, `ready`, `drift_detected`) rather than pretending calibration is complete.

## Outputs

Per area, the product output is occupied/clear/unknown presence, with data quality, evidence age, calibration lifecycle and evidence summary. Movement-related RF change may be used internally as experimental evidence but does not prove continuing occupancy; silence is not proof that an area is empty. Do not label a heuristic score as calibrated probability until measured calibration supports it. Do not publish identity, occupant count or activity classification.

## Home Assistant integration boundary

HA supplies areas/floors and user-facing controls where suitable. ThreadSense owns its topology metadata and model state. Manual labels or independent sensors already present may be optional evaluation references, never silently treated as sensing inputs or required hardware. Diagnostics redact credentials, endpoint secrets and raw RF traces by default.
