# Research notes

Evidence snapshot prepared 2026-11-28. Recheck source/hardware status before implementing a collector; standards and vendor APIs evolve.

## Findings

| Claim | Evidence | Engineering implication | Confidence |
|---|---|---|---|
| WLAN sensing is now standardized at amendment level | IEEE lists active IEEE 802.11bf-2025 and describes WLAN sensing enhancements between 1 GHz–7.125 GHz and above 45 GHz | This is not equivalent to a supported data API in arbitrary consumer APs or HA | High ([IEEE SA](https://standards.ieee.org/ieee/802.11bf/11574/)) |
| WLAN sensing can use bistatic/multistatic procedures | NIST overview describes sensing procedure and bands below 7 GHz | Multi-node topology is relevant, but the exact compatible devices and exposed data path must be verified | High ([NIST](https://www.nist.gov/publications/ieee-80211bf-enabling-widespread-adoption-wi-fi-sensing)) |
| RSSI localization is environmentally fragile | Recent systematic review identifies multipath, device heterogeneity and calibration requirements | Treat RSSI as coarse experimental feature; evaluate per home/layout | High ([Sensors review](https://www.mdpi.com/1424-8220/25/22/6946)) |
| CSI availability is hardware/software dependent in practice | Review describes integration dependencies; individual systems use specific CSI/RTT facilities | Do not promise CSI from generic Thread or Wi-Fi devices; validate chipset/firmware/API first | High ([Sensors review](https://www.mdpi.com/1424-8220/25/22/6946), [TimeSense paper](https://arxiv.org/abs/2409.00030)) |
| OpenThread REST API is optional/build-dependent | Official OpenThread `ot-br-posix` API spec says API is provided when `OTBR_REST=ON` | Confirm exact build and documented fields; use only fields truly exposed | High ([OpenThread API spec](https://github.com/openthread/ot-br-posix/blob/main/src/rest/openapi.yaml)) |
| Thread neighbor diagnostics are direct-link network-health data, not a universal sensing feed | OpenThread CLI documents neighbor RSSI/age/error fields; Matter defines optional Thread Network Diagnostics attributes. Access and cadence depend on the actual node/controller. | Capability-scan existing nodes; require repeated fresh observations; do not add hardware or invent values | High ([OpenThread CLI](https://openthread.io/reference/cli/commands), [Matter 1.3 specification](https://csa-iot.org/wp-content/uploads/2024/05/matter-1-3-core-specification.pdf), [HA Matter integration](https://www.home-assistant.io/integrations/matter/)) |
| Room-level inference needs evidence beyond area membership | Diagnostic records identify network neighbors, not physical room coordinates; multipath/openings can cross areas | Map existing devices to HA areas, then validate link sensitivity anonymously; otherwise use whole-network or unknown state | High (inference from diagnostic semantics; see [Thread-only feasibility](../THREAD_ONLY_FEASIBILITY.md)) |
| Single device Wi-Fi RSSI is accessible in ESPHome but measures that device's link | ESPHome documents a Wi-Fi signal sensor in dB | Useful for diagnostics, not a room-spanning RF matrix or room-motion coverage | High ([ESPHome Wi-Fi signal sensor](https://new.esphome.io/components/sensor/wifi_signal/)) |

## Open questions before collector implementation

1. Which exact source/hardware is available (Thread node telemetry, Wi-Fi CSI platform, standardized WLAN sensing AP, RTT-capable pair, or another modality)?
2. Can it expose stable measurements locally at a useful cadence across multiple links?
3. What exact room-level accuracy and false-positive rate are acceptable for advisory use?
4. What raw data can be discarded immediately, and what retention is required for calibration review?

## Scope reminder

Evidence about device-free occupancy does not establish resident identity, occupant counting, accuracy in a different home, or safety suitability. Product scope remains anonymous area presence only.
