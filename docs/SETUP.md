# ThreadSense setup guide

Complete walkthrough from zero to room-wise sensing.
For update/rollback/uninstall see [MAINTENANCE.md](MAINTENANCE.md).

## 1. Install the files

1. Stop or note that Home Assistant will be restarted.
2. Copy the **entire** folder `custom_components/threadsense` from this repository into `<ha_config>/custom_components/threadsense`.
   The folder must contain `manifest.json`, `config_flow.py`, `__init__.py`, `const.py`, `coordinator.py`, `sensor.py`, `binary_sensor.py`, `diagnostics.py`, `areas.py`, `strings.json`, `translations/`, `core/` and `collectors/`.
   Do not copy only single files — a partial copy causes `Invalid handler specified` or HTTP 500 errors.
3. Delete any `__pycache__` folders inside it.
4. Restart Home Assistant completely (not only "Reload custom integrations").

Verify: **Settings → Devices & services** shows *ThreadSense RF Shadow Sensing* version **0.5.0**.

## 2. Add the integration

If an OTBR feed exporter is running on your network it is discovered automatically via mDNS and the form is prefilled with the feed source and URL — you only confirm.
Otherwise **Settings → Devices & services → Add integration → ThreadSense**.
The form offers:

| Field | Meaning |
| --- | --- |
| Name | Display name of the config entry |
| Data source | `simulator` (synthetic), `matter_thread_diagnostics` (Thread neighbor diagnostics from HA's Matter integration, see §3a), `thread_neighbor_feed` (real Thread diagnostics via JSON endpoint), `thread_diagnostic_preview` (diagnostics only, reports `source_unavailable`) |
| Simulator scenario | Only for `simulator`: `empty`, `static_presence`, `movement`, `interference`, `drift` |
| Diagnostics feed URL | Required for `thread_neighbor_feed` (http(s)://…) |
| Link to room mapping | Optional, one assignment per line (see §4) |
| Rooms (HA areas) | Multi-select of Home Assistant areas that become sensing rooms |
| Scan interval | Polling period in seconds (2–3600, default 5) |
| Occupied threshold | Detection sensitivity 0.3–0.9 (default 0.55); lower = more sensitive |
| Auto baseline capture | Options only: commissioning shortcut that starts baseline capture automatically (default off) |

All fields can be changed later via the entry's **Configure** options page; changes reload the entry automatically.

## 3a. Matter source (`matter_thread_diagnostics`)

Requires the Home Assistant **Matter** integration with your Matter-over-Thread devices already commissioned.
No URL, bridge or extra hardware is needed.

- Matter devices may implement the optional **Thread Network Diagnostics** cluster (0x0035).
  Its `NeighborTable` attribute (0x0007) on endpoint 0 lists each direct Thread neighbor with `AverageRssi`, `LastRssi`, `LQI`, `Age` and frame counters.
- Home Assistant's Matter integration keeps every node's attributes cached from the Matter Server subscription.
  ThreadSense reads that cache on each scan; it sends no Matter reads of its own and adds no radio traffic.
- A cached row only becomes a new sample when its RSSI, LQI, age or frame counters change.
  Re-reading an unchanged cache is not a measurement.
  Between reports, the last room states are held; a link whose row has not changed for 10 minutes ages out.
  Offline nodes are ignored.
- Each node is an observer named `matter-<node_id>`, so links look like `matter-5:<hash>`.
  Map observers to rooms, e.g. `matter-5 = kitchen`.
  **Download diagnostics** on the ThreadSense entry: `matter.observers` lists each observer's HA device name, area and whether it exposes a neighbor table, and `matter.link_freshness` shows how often each row actually changes.
- No node with a neighbor table → `insufficient_thread_diagnostics`; Matter integration not loaded → `source_unavailable`.
- Unvalidated: many devices do not implement the cluster, and the report cadence depends on the device and Matter Server subscription.
  Check `link_freshness` before trusting any room output.

## 3. Feed contract for real Thread data

`thread_neighbor_feed` polls the configured URL and expects JSON in one of these shapes:

```json
[
  {
    "ObserverId": "thread-node-1",
    "NeighborTable": [
      {"ExtAddress": "0011223344556677", "LastRssi": -64, "AverageRssi": -70,
       "LQI": 180, "Age": 3, "FrameErrorRate": 0.02}
    ]
  }
]
```

- `{"nodes": [...]}` wrapper and `neighbors` as alias for `NeighborTable` are also accepted.
- Observer id falls back through `ObserverId` → `observer_id` → `id` → `name` → `observer`.
- Rows are the Matter Thread Network Diagnostics neighbor fields; rows without measured RSSI/LQI are skipped, rows older than ~120 s get a `stale` flag.
  Optional `LinkQualityIn`/`LinkQualityOut`/`PathCost` fields (as produced by the OTBR exporter) are carried into sample metadata for diagnostics.
- Link ids are derived as `<observer>:<sha256(ExtAddress)[:12]>` — opaque, stable, privacy-preserving.
- No measurements → `insufficient_thread_diagnostics`; endpoint down/invalid → `source_unavailable`.
  Nothing is ever synthesized.

The feed must be produced by your existing Thread stack (OTBR, Matter controller diagnostics export, or a small bridge you operate).
The feed source itself does not open OTBR or Matter connections; use the Matter source (§3a) to read Matter diagnostics directly.

**Ready-made producer for OTBR/OpenThread hosts:** `tools/otbr_neighbor_feed.py` runs `ot-ctl neighbor table` on the Thread host, pseudonymizes the neighbor addresses and serves the payload over HTTP:

```bash
# on the OTBR/Thread-router host (or via docker exec into the OTBR container)
python3 otbr_neighbor_feed.py --observer-id buero-node --serve 8080
# ThreadSense diagnostics_url: http://<that-host>:8080/feed.json
```

Run one exporter per Thread observer you want to sense with; the `--observer-id` becomes the left side of every link id for that node.
The tool only sees the neighbor table of the node it runs on — a single border router gives one observer view, not per-room coverage by itself.
For a Raspberry Pi OTBR setup (native or Docker, systemd) see [OTBR_RPI.md](OTBR_RPI.md).

## 4. Room-wise setup with your devices

The sensing "devices" are the Thread nodes that appear as feed observers.
To use the devices you already placed in each room:

1. Create the rooms in Home Assistant (**Settings → Areas**), e.g. `living_room`, `kitchen`.
2. In your feed, set each node's `ObserverId` to a stable, recognizable name — ideally the same name as the HA device (e.g. `buero-node`, `flur-node`).
   Observer ids become the left side of link ids (`<observer>:<hash>`).
3. In the link mapping assign **observer names** to rooms — no hashes needed:

   ```
   buero-node = office
   flur-node = hallway
   ```

   - A bare observer name covers **all links that node reports** (this is the normal case: the devices in a room sense that room).
   - A full link id (`observer:hash`) assigns a single link; an `observer:` prefix assigns a subset.
   - Exact link ids win over observer/prefix matches.
4. If a `room_id` equals an HA area name or area id, the generated entities are placed into that area automatically.
5. Each room gets three entities: `<room> score` (0–100 %), `<room> state` (`unknown` / `clear` / `occupied`) and `<room> experimental motion`.
   Unmapped links report under `unassigned`; configured rooms without links stay `unknown` — never faked `clear`.
6. Tune detection with *Occupied threshold*: after the room model is calibrated, the room is `occupied` when its presence score exceeds it.
   Lower values detect subtler changes but raise false positives; the score is still an unvalidated heuristic.

## 5. Per-room virtual sensors: devices and calibration

Every room behaves like its own configurable presence sensor:

- **Rooms** come from selected HA areas, the link mapping, and per-room configs created in the options flow.
- **Configure → Room setup** (second options step) shows one section per room: a multi-select of the observer/node names and link ids discovered so far (free text allowed for nodes not yet seen) plus an optional per-room *occupied threshold* override.
  This decides **which devices feed each room's model**.
- Per room there are three buttons: **Capture empty baseline** (room empty), **Capture occupied baseline** (someone present) and **Reset model**.
  Two-point calibration gives the model both reference distributions; with only the empty baseline it falls back to deviation scoring.
- A room stays `unknown` until an empty baseline is captured, either explicitly with the button or through *Auto baseline capture* (options).
  Auto capture is only a commissioning shortcut: enable it while the room is actually empty, because the first eligible samples become the baseline.
- Occupied calibration is optional but recommended: declare the room occupied for ~30 eligible samples.
  It never replaces the empty baseline and is stored separately (`occupied_reference` in diagnostics).
  Re-running **Capture empty baseline** replaces the old empty reference.
- Model state is visible in entity attributes (`model_state`: `learning` / `capturing` / `ready` / `stale`) and diagnostics (`room_models`, `model_version` = `room-presence-v3`).
- **Eligibility gates:** only fresh, sufficiently high-quality samples train or score the model; stale/low-quality input freezes learning and eventually marks the room `stale` (honest `unknown`, recovers automatically).
  Links missing from consecutive feed polls are dropped after a short grace period instead of contributing stale evidence.
- Baseline drift tracking is deliberately conservative: only values within a narrow band around the baseline median (|z| ≤ 0.5) may update a ready baseline, so occupied periods cannot become the baseline.
  The model never trains from its own label.

## 6. Verify

- Entities exist per room and show attributes `room`, `label`, `confidence`, `basis: unvalidated heuristic`, `simulated`, `source_status`.
- `<room> state` reads `unknown` until links are assigned **and** an empty baseline exists; `clear`/`occupied` follow the configured threshold.
  `<room> experimental motion` stays unavailable while the room state is `unknown` — that is the designed honest state, not `off`.
- Simulator mode: values move with the chosen scenario and carry `simulated: true`.
- Feed mode with a reachable endpoint: `source_status: measured`; without data the entities stay `unknown`/`unavailable` — that is the designed honest state.
- **Download diagnostics** on the entry returns a redacted payload (no signal values, no URLs with credentials).

## 7. Troubleshooting

| Symptom | Cause / fix |
| --- | --- |
| `Invalid handler specified` or HTTP 500 on the config flow | Incomplete/stale copy in `custom_components/threadsense` or old `__pycache__`. Re-copy the whole folder, delete `__pycache__`, full restart. Check version shows 0.5.0. |
| Entities `unavailable` | Expected for `thread_diagnostic_preview` (`source_unavailable`) and rooms without links. |
| Feed entities `unknown` | Feed reachable but no measured rows → `insufficient_thread_diagnostics`; check the URL payload shape. |
| Room entities not in an HA area | Room id must match the area name (normalized) or area id exactly; assignment is best-effort. |
| Options changes seem ignored | Options reload the entry automatically; check **Settings → Devices & services → ThreadSense** for a reload error. |

If the config flow still fails after a clean reinstall, copy the traceback from **Settings → System → Logs**.
