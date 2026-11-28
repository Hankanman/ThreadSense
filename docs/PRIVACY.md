# Privacy and threat model

## Purpose limitation

ThreadSense's purpose is anonymous area occupancy only. The system must not identify which household member is present, count occupants, classify activity, associate MAC/device identities to people, infer named routines, or provide individual trajectories.

## Data classes

- **Configuration:** area names, optional layout approximations and metadata about existing Thread nodes.
- **Live measurements:** Thread neighbor RSSI/LQI and related network diagnostics, potentially revealing household routines.
- **Derived state:** area-level occupancy, quality and calibration aggregates.

## Defaults

- Process locally in Home Assistant or a local companion process.
- Publish area-level states; no person-level entity schema.
- Keep raw observations transient. Persistent raw capture is opt-in, bounded by duration/size, and has a clear deletion action.
- Redact endpoints, credentials and raw measurements from diagnostics unless explicitly requested for a controlled support capture.
- Version and document exports; avoid cloud transfer.

## Threats and controls

| Threat | Control |
|---|---|
| Unintended identification from RF signatures | Do not build identity features or resident profiles; minimize/aggregate measurements |
| Household routine inference from history | Short retention and local recorder controls; document entity history behavior |
| Leaked RF capture or topology export | Explicit opt-in, bounded retention, redaction and user deletion |
| False occupancy estimate drives consequential action | Unknown state, shadow mode, quality entity and no safety-critical claims |
| Poisoned/adversarial samples or device changes | Source validation, provenance, drift detection, learning freeze and rollback |
| Diagnostics expose network details | Redact endpoints/credentials and omit raw samples by default |

Review this document whenever a new collector, persistent data store, recorder entity, export or learning method is introduced.
