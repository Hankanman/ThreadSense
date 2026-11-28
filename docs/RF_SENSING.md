# RF sensing foundations and source choices

## Measurement methods

### RSSI / LQI

Low-cost scalar diagnostics, often available per received frame or link on specialized stacks. RSSI is affected by multipath, body orientation, transmit power, channel, antenna placement, doors, furniture and interference. It may detect a change, but typically does not provide enough independent spatial detail by itself for reliable room localization. LQI is vendor/stack dependent and should not be treated as a universal physical unit.

### Wi-Fi CSI / standardized WLAN sensing

CSI can expose per-subcarrier channel information and therefore richer temporal/spatial variation than one RSSI scalar. Practical access depends on chipset, firmware, driver, protocol role, API and data format. IEEE 802.11bf-2025 is an active published amendment for WLAN sensing, but deployment still requires compatible participating equipment and an accessible implementation. The standard does not guarantee that a retail router exposes CSI or sensing reports to Home Assistant.

### RTT / ranging

Wi-Fi fine timing/ranging can provide distance-related observations when both ends support the relevant procedure. It is a different modality from CSI/RSSI and must be modeled separately. Obstructions, multipath, device support and geometry still constrain room-level or device-free use.

### Thread / OTBR

Thread forms an IPv6 low-power mesh. OTBR has a documented REST API in builds where the REST option is enabled; that API may provide network management/diagnostic information. It is not inherently a CSI feed or a dense, synchronized channel measurement matrix for room sensing. Inspect exact API version/build and fields. The current project adapter stays diagnostic-only.

## Room sensing geometry

The useful input is a collection of stable, spatially diverse links with known endpoints and repeated observations. For each room, links can cross it, border it, or mostly miss it. Open plan layouts, corridors and doors cause overlap. Approximate room boundaries, adjacency and node placement help reason about this; CAD and height alone do not solve it. Height and antenna orientation should be recorded for repeatability, with no universal optimal placement asserted.

## Self-calibration

Learn normal empty-room variation separately from motion/change features and room coverage. Require known-empty commissioning periods and independent evaluation. Freeze or roll back after channel, firmware, route or placement changes. A model cannot validate itself from its own predictions. See `CALIBRATION.md`.

## Sources

- [IEEE SA: IEEE 802.11bf-2025](https://standards.ieee.org/ieee/802.11bf/11574/) — current standard listing and scope.
- [NIST: IEEE 802.11bf WLAN Sensing Procedure](https://www.nist.gov/publications/ieee-80211bf-enabling-widespread-adoption-wi-fi-sensing) — sensing concepts and multistatic/bistatic context.
- [OpenThread OTBR REST API specification](https://github.com/openthread/ot-br-posix/blob/main/src/rest/openapi.yaml) — notes REST is available when built with the REST option.
- [Systematic review of Wi-Fi/BLE indoor positioning](https://www.mdpi.com/1424-8220/25/22/6946) — heterogeneity, multipath and calibration challenges.
- [TimeSense device-free multi-person localization via RTT](https://arxiv.org/abs/2409.00030) — research example; not a guarantee of commodity deployment performance.
- [ESPHome Wi-Fi signal sensor](https://new.esphome.io/components/sensor/wifi_signal/) — a device's Wi-Fi RSSI diagnostic sensor, not ambient CSI.
