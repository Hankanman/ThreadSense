# Roadmap

## Phase 0 — scaffold (current)

- [x] Anonymous room-state concept and explicit limitations
- [x] Normalized sample, link and room models
- [x] Median/MAD baseline and heuristic fusion prototype
- [x] Simulator scenarios and fixtures
- [x] HA config flow, coordinator, entities and diagnostics scaffold
- [x] OTBR diagnostic-only adapter

## Phase 1 — professional foundation

- [ ] Define supported HA versions and add CI matrix, lint, typing and integration tests
- [ ] Replace demo room/link with validated versioned topology schema
- [ ] Add config/options flow for rooms, floors, nodes, link mapping and cadence
- [ ] Add capability discovery for existing Thread nodes and collector contract; keep source unavailable distinct from empty room
- [ ] Add calibration state machine, persistent model version and reset/rollback/export controls
- [ ] Add occupancy state with unknown coverage and per-room data quality
- [ ] Keep output limited to anonymous per-area presence; do not add activity classes

## Phase 1a — area-level Thread presence

- [x] Add parser for documented Thread neighbor diagnostics (RSSI/LQI/age/error fields)
- [ ] Connect to existing HA Matter controller diagnostics with version/capability detection; no extra hardware
- [ ] Read only Thread diagnostics exposed by existing devices; add freshness/cadence coverage gate
- [ ] Keep endpoint IDs pseudonymous in internal link keys and redact raw neighbor tables
- [ ] Add per-area output only where existing Thread diagnostics and anonymous commissioning demonstrate area sensitivity; otherwise expose network-level evidence or unknown
- [ ] Keep presence output separate from diagnostic features and preserve unknown for stale/insufficient evidence
- [ ] Document existing-node compatibility, area mapping and calibration prerequisites without requiring new hardware or relocation
- [ ] Add a guided commissioning wizard and live room test view for the RF source

## Phase 2 — source and commissioning

- [ ] Identify compatible combinations among existing Thread devices, controller software and firmware after reproducible API verification
- [ ] Validate any OpenThread/OTBR diagnostics against the exact existing build; use only fields actually exposed
- [ ] Do not add CSI/WLAN or other radio collectors; outside the Thread-only product constraint
- [ ] Prototype area presence only where the existing installation already has adequate independent diagnostics; do not assert a minimum node count without data
- [ ] Evaluate existing Thread router-capable devices and their optional diagnostics; no added or relocated nodes
- [ ] Map existing nodes to areas; create empty-baseline and anonymous present/movement-check sessions
- [ ] Add import/export of bounded, anonymized experiment datasets

## Phase 3 — evaluation before automation

- [ ] Build a multi-room, multi-day labeled dataset with independent ground truth and household consent
- [ ] Report precision, recall, false occupancy/hour, unknown coverage, transition latency and drift separately
- [ ] Use held-out days and areas; compare against manual area labels or independent sensors already present
- [ ] Keep shadow mode until acceptance thresholds are agreed and met
- [ ] Test false positives from HVAC, doors, pets, fans, furniture and radio/channel changes

## Phase 4 — adaptive release

- [ ] Enable bounded self-calibration only after validated gates
- [ ] Exclude transitions, low-quality samples and ambiguous occupancy from baseline updates
- [ ] Detect distribution drift and suspend adaptation when topology/source changes
- [ ] Preserve rollback checkpoints and display exactly when/how model updates occur
- [ ] Publish a stable release only after compatibility, privacy and field validation gates

## Explicitly out of scope

- Identifying or tracking a household member
- Person counts, activity classes or trajectories as product outputs
- Treating Thread mesh RSSI or ordinary Wi-Fi RSSI as accurate room localization
- Allowing unvalidated estimates to control locks, alarms or essential safety equipment
