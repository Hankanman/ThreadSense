# Technical review: Thread-only area presence sensing

**Review date:** 2026-11-28  
**Target:** Anonymous area-level presence only. No identity, person count, activity classification or resident tracking.

## Product behavior

The desired output is whether an area is occupied. Movement may provide evidence, but it is not the product output: lack of detected motion cannot automatically mean that an area is empty. Stationary-presence sensing is the harder requirement and must be independently validated.

## Technical feasibility

### General RF sensing (outside the product constraint)

A system can estimate motion from changes in radio propagation if it can collect repeated measurements from stable, spatially useful links. Useful measurements may be RSSI, CSI/subcarrier values or standardized sensing reports. This document records general engineering context only. ThreadSense is constrained to the existing Thread network and must not require a dedicated sensing system, additional endpoints or new gateway hardware.

### Not currently supported: generic Thread/Matter mesh as a sensor feed

Thread and Matter do not by themselves expose a synchronized, high-rate RF matrix to Home Assistant. OTBR may expose network diagnostics depending on its build, but that is not the same as a stable human-motion sensing feed. RSSI from a normal device entity is commonly a connectivity reading for that device/link, not a view of multiple crossing paths. A real implementation must verify exact hardware, firmware, API, fields, cadence and license first.

### Other radio modalities (out of scope)

CSI/subcarrier or standardized WLAN sensing may offer richer measurements, but it is out of scope because it would require a separate radio source and is not part of the existing Thread network.

## Starting deployment envelope

The values below are commissioning hypotheses, not universal guarantees:

| Requirement | Starting design | Validation needed |
|---|---|---|
| Existing diagnostics | Repeated fresh direct-neighbor values from already-installed nodes | Some existing networks expose too few or too-sparse observations and must remain unsupported |
| Existing links | Spatially useful paths observed as currently deployed; no relocation | Test area sensitivity and leakage; do not presume the link crosses a given room |
| Height | Optional metadata only | Height alone provides no sensing or localization evidence |
| Room plan | HA area assignment, adjacency and openings if available | CAD and exact dimensions are optional; room map alone does not establish coverage |
| Baseline | Multiple user-declared known-empty windows | Baseline must not be self-labeled from detector output |
| Area checks | Anonymous empty / presence / movement checks by area | Held-out periods and independent reference required |
| Sensitivity | Per-room threshold or model parameter with live test view | Measure false triggers, missed movement and adjacent-room leakage |
| Output | Area presence `occupied` / `clear` / `unknown` | Never equate movement evidence or timeout with stationary occupancy |

## Self-calibration design

1. **Source validation:** confirm measurement values, link IDs, freshness, cadence, channel and stable operation.
2. **Empty-room baseline:** learn robust distribution and noise for each stable link from explicitly known-empty periods.
3. **Room commissioning:** anonymous area checks establish whether observed features distinguish rooms and detect adjacent-area leakage.
4. **Shadow operation:** expose motion predictions and quality but do not turn lights or safety systems on automatically during validation.
5. **Bounded adaptation:** adapt only in high-quality, stable, independently eligible windows; never fold inferred occupancy into the empty baseline.
6. **Drift/rollback:** pause learning on source, channel, route, firmware or placement changes; retain previous model and explain why calibration is paused.

Self-calibration can reduce manual threshold tuning. It cannot prove its own accuracy, identify the correct room without spatial evidence, or learn an empty baseline safely from its own predictions.

## Weaknesses in the current prototype

| Severity | Weakness | Consequence | Improvement |
|---|---|---|---|
| Blocker | Simulator-only input; OTBR does not collect RF measurements | No real occupancy is detected | Keep output visibly `simulated`/`source unavailable`; implement a verified collector before product claims |
| Blocker | One synthetic link and one hard-coded room | No spatial localization | Versioned topology for floors, rooms, radios and links |
| Blocker | Coordinator polls one synthetic point per 5 seconds | Not a high-rate radio time series; poor motion features | Collector buffers source-timestamped observations and delivers windowed streams |
| Blocker | Simulator reseeds values per coordinator tick | Apparent changes can be random rather than a coherent scenario | Use stateful deterministic simulation with continuous scenario time |
| Blocker | Rolling MAD/noisy-OR called occupancy probability | Uncalibrated score can look authoritative | Window-level model, shadow metrics, call it score until calibrated |
| High | No calibration flow, persisted model or rollback | Cannot commission or recover safely | Add calibration state machine, model versioning and reset/export/rollback |
| High | `occupied`, `clear`, `unknown` semantics are mixed with motion events | Wrong automation semantics and false clears | Keep presence as the only product output; stale/low coverage means unknown |
| High | No map of adjacent rooms, doorways or RF leakage | Neighbor movement can trigger target room | Room-link sensitivity map and adjacent-room test suite |
| High | No latency, false-state or missed-presence evaluation | No evidence it behaves like a usable presence sensor | Measure false events/hour, recall, transition latency, unknown coverage and adjacent-area leakage |
| High | Free-form OTBR URL gives impression of a working collector | User may configure unsupported source; endpoint risks | Remove URL unless a verified, authenticated API client uses it |
| Medium | No source cadence, stale-data or channel/route-change gates | Bad/stale sample stream may continue to drive state | Quality gate, freshness timer and drift pause |
| Medium | No commissioning feedback or sensitivity control | Hard to debug area coverage | Provide live link health, anonymous area-check view and adjustable sensitivity |
| Medium | No declared HA/Python compatibility or HA lifecycle test | Setup and entity behavior may break | Pin supported versions and test config flow, unload/reload and diagnostics |

## Recommended engineering sequence

### Phase 1: make the prototype honest and testable

- Do not create a functioning-looking motion entity from simulator data without a `simulated` label and source state.
- Remove the unused OTBR URL or make it optional diagnostic text with explicit non-collection semantics.
- Fix simulator continuity and add scenarios for present-but-still, movement, pet-sized disturbance, doorway transit, adjacent-room leakage, HVAC/fan changes, channel switch, outage and drift.
- Rename uncalibrated `occupancy_probability` to a score, or keep entities unavailable until a real source exists.

### Phase 2: prove area-presence inference with existing nodes

- Find an existing Thread installation whose nodes already expose repeated, fresh diagnostics from multiple spatially relevant links. Do not add or relocate endpoints.
- Build a read-only collector contract with capability detection and conservative rate limits; do not claim packet-level telemetry.
- Pilot one room only if the existing network provides adequate diagnostic coverage. Do not assert a minimum device count without field evidence.
- Record multiple empty periods, anonymous area-presence checks and independent reference labels.
- Run shadow mode and publish quality/coverage before automations.

### Phase 3: room mapping and adaptive release

- Add room/floor topology, endpoint placement and link sensitivity measurements.
- Validate adjacent rooms, open plan layouts, doors, pets and floor changes.
- Add guarded baseline adaptation and rollback only after held-out accuracy and drift targets are met.
- Publish per-area occupancy only after held-out validation; maintain an explicit unknown state when the sensing evidence expires or degrades.

## Evidence required before claiming area-presence detection

- Exact supported hardware, firmware and local measurement API.
- Per-area presence precision/recall and false-state events/hour on held-out days.
- Detection latency and clear latency.
- Adjacent-room leakage, pets and stationary-person behavior.
- Quality behavior through missing samples, channel changes and endpoint power loss.
- Measured calibration time and recovery after furniture/device changes.

Until those tests pass, this project is an RF sensing research scaffold, not a validated presence detector. The Thread-only compatibility constraint means some networks will remain unsupported; the remedy is an honest unavailable state, not additional hardware.
