# Thread-only sensing feasibility

**Constraint:** no added radio, beacon, sensor or gateway hardware. Use only the Thread network and Thread-capable devices already present.

## Verdict

**A best-effort anonymous presence detector may be possible on some existing networks. It cannot be guaranteed to work on every Thread network.** The software can inspect existing Thread neighbor diagnostics where devices expose them, then look for time-varying direct-link changes. This is a lower-level data source than ordinary Home Assistant device state, but it is not available uniformly and was designed primarily for network troubleshooting.

No hardware setup change is required, but deployment may still require a software update or access to the existing Matter/OTBR controller. That is not a new sensor, though it is an operational prerequisite.

## What Thread already exposes

### OpenThread neighbor data

OpenThread's CLI documents `neighbor table` and `neighbor linkquality`, including direct-neighbor average/last RSSI, link age and frame/message error rates. The CLI documentation explicitly says `neighbor linkquality` has no associated API; commands/fields depend on the compiled stack options. A border router's neighbor table only describes neighbors of that border router, not every radio path across the home.

### Matter Thread Network Diagnostics cluster

The Matter Thread Network Diagnostics cluster (ID `0x0035`) defines per-node diagnostics including neighbor tables, route tables, LQI (0–255, implementation-specific scale), average RSSI, last RSSI, age and error-rate fields. Average RSSI may cover frames since the observing node rebooted, while LastRssi is the most recently received frame. These values exist only when the endpoint implements/exposes the cluster and the controller can read it. The values describe direct network neighbors, not a room, human body or arbitrary link through a room.

Thread 1.4 adds richer network diagnostics and topology visibility, including mesh-extender neighbor information; it does not turn every existing Thread device into a sensing endpoint. Home Assistant's Matter diagnostics can include cluster and network data, but normal entities do not automatically expose this data as high-rate sensors.

## Can existing data support presence inference?

Potentially, but only as one evidence source. If an existing observer records repeated direct-link RSSI/LQI/error changes over time, movement may perturb the radio channel. Those changes might support anonymous area-presence inference after validation; they do not directly measure occupancy. Sleepy end devices may report slowly, and many Matter/Thread products do not expose the diagnostics cluster.

This does **not** provide CSI. RSSI/LQI/error counters are coarse link-health summaries. They can change because of packet traffic, retransmissions, route churn, radio interference, doors, appliance noise, battery/sleep behavior, reboots, channel changes or firmware, not only human movement. Link-metric reporting may itself be sparse; Matter reads may require polling and incur latency. A pure Thread approach therefore needs field evidence before it can promise a useful response time or accuracy.

## Device information: what matters

The integration needs actual diagnostics capability, not a particular room height or a particular number of devices. For each existing node it should discover whether the Thread Network Diagnostics attributes are exposed, the source/controller identity, whether the node reports a neighbor table, which RSSI/LQI/error fields are truly present, timestamps/age, update cadence, stable neighbor relationship, and any available route/channel/reboot indicators. It also needs the HA area assigned to a node before it can attempt area-labeled output. No coordinates or height can replace missing measurements.

Room localization additionally needs repeated observations showing that links respond differently when motion occurs in different areas. A user-reviewed area map and optional approximate device placement can help interpret these results. An exact floor plan is optional; empirically supported room sensitivity is not. If the existing network only gives one sparse border-router view, it may support neither timely motion detection nor room localization.

## Hardware-free coverage gate

At setup, discover capability rather than assuming it:

1. Identify which existing devices are Matter-over-Thread and which Thread network they use.
2. Check each Matter endpoint for Thread Network Diagnostics support and whether `NeighborTable` is readable.
3. Inventory fresh direct links with real RSSI/LQI, ages and counters. Keep unavailable/unsupported distinct from a measured zero.
4. Measure actual independent observers/direct links and reporting activity over time. Do not use a fixed node-count threshold until field data validates one. The parser summary reports raw observed coverage, not presence-sensing readiness.
5. If coverage is insufficient, report `source_unavailable` or `insufficient_thread_diagnostics`; do not invent values or fall back to synthetic readings.

Thread devices using non-Matter application protocols may not be accessible through Home Assistant's Matter controller. Devices that don't implement the diagnostics cluster cannot be queried this way. Border-router-only diagnostics may see too few paths to localize a room.

## Area assignment without new hardware

Radio diagnostics do not contain physical coordinates. To label output by area without installing hardware, let the user associate existing Thread nodes/devices with Home Assistant areas and optionally review the existing device placement. If HA area metadata is missing, the system can offer only network-level diagnostics, not per-area occupancy. If the same radio links span adjacent rooms, area boundaries remain ambiguous.

## Self-calibration under this constraint

- Calibration can learn quiet-link baselines and response thresholds from the existing network.
- The system still needs an initial known-empty period. It cannot reliably determine “empty” from its own uncalibrated RF output.
- A user can start an anonymous commissioning window and leave the target room empty; later walk-through checks help map a room. No person identity is collected.
- Adapt only on fresh, stable, high-quality links; pause after route/channel/partition/reboot changes.
- Presence cannot safely be derived from a motion event plus hold timeout. A quiet, stationary occupant may become indistinguishable from an empty area. **Reliable continuous presence sensing cannot be claimed from this Thread-only signal path until validated.**

## Main weaknesses and mitigations

| Weakness | Why it matters | Mitigation |
|---|---|---|
| Diagnostics cluster absent or unreadable | Coverage is device-specific | Capability scan and explicit readiness state |
| Neighbor data is local to each reporting node | Sparse or incomplete mesh view | Collect from all accessible nodes; show measured topology coverage |
| RSSI summaries are low-rate/coarse | Motion may be missed or delayed | Measure reporting cadence and latency during commissioning; reject unsuitable network |
| Thread routing adapts | Link changes can resemble motion or erase a sensing path | Track partition, route, channel, age and error counters; suspend on topology changes |
| No physical node coordinates in diagnostics | Cannot infer room from RSSI alone | Map existing devices to HA areas; only publish room outputs with sufficient assigned links |
| Sleepy endpoints report infrequently | Poor time resolution | Prefer existing always-listening router-capable nodes; if none, mark unsupported |
| Quiet person causes no changes | Motion sensing is not still-presence sensing | Separate motion from occupancy timeout and state the limitation |
| Matter/OTBR internals vary by version | API breakage | Use versioned adapter, compatibility checks and read-only operations |
| Address metadata can be sensitive | Network identifiers may leak | Hash stable endpoint identifiers in internal link keys; redact raw tables/addresses in diagnostics |

## Implementation plan

1. Implement a read-only Matter diagnostics adapter using Home Assistant's already configured Matter controller, with feature detection and no new credentials.
2. Subscribe to or rate-limit reads of Thread Network Diagnostics only on capable endpoints; do not continuously poll all nodes at an aggressive rate.
3. Normalize each reported neighbor row into a timestamped direct-link sample, retaining RSSI/LQI/age/error semantics and a pseudonymous link ID.
4. Add capability and cadence checks. Do not create a motion entity that appears usable when the source has insufficient coverage.
5. Build windowed multi-link change detection; exclude route/channel/reboot/partition transitions.
6. Add commissioning and self-calibration state with empty baseline, walk-test, shadow evaluation and rollback.
7. Validate on multiple homes and Thread stacks. Report false presence events/hour, missed presence, transition latency, unknown coverage and adjacent-area leakage.

## Acceptance statement

The product may say “uses existing Thread diagnostics; compatible network required” only after the collector and field tests work. It must not claim universal no-setup compatibility or validated stationary presence. If a home has no accessible diagnostic links, ThreadSense should explain why it cannot determine presence rather than suggest buying new hardware against the user's requirement.

## Sources

- [OpenThread CLI: neighbor and link-quality diagnostics](https://openthread.io/reference/cli/commands) — lists direct neighbor tables and reported Avg/Last RSSI, frame/message errors and age; notes some commands have no associated API.
- [Matter 1.3 Core Specification, Thread Network Diagnostics cluster](https://csa-iot.org/wp-content/uploads/2024/05/matter-1-3-core-specification.pdf) — defines NeighborTable, AverageRssi, LastRssi, LQI and error fields.
- [Thread 1.4 feature white paper](https://www.threadgroup.org/Portals/0/Documents/Thread_1.4_Features_White_Paper_September_2024.pdf) — describes enhanced topology/network diagnostics and device applicability.
- [Home Assistant Matter integration](https://www.home-assistant.io/integrations/matter/) — Matter Server is a separate process; HA diagnostics include cluster/network information; Thread topology is not automatically a motion entity.
- [Matter Server WebSocket API](https://github.com/matter-js/python-matter-server/blob/main/docs/websockets_api.md) — documents `read_attribute` and listening commands; server/client version compatibility still needs verification.
