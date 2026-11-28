# Engineering agent instructions

1. Read root `AGENTS.md`, this guide, architecture, data model and the relevant ADR before editing.
2. Keep domain models and algorithms independent of Home Assistant.
3. Treat collector capabilities as declared contracts. No capability may be inferred from the transport name; discover per-node diagnostics and verify fields/cadence.
4. Represent gaps, stale input, calibration-in-progress, low quality and unknown state explicitly; never coerce them to clear.
5. Changes to persisted calibration or topology require schema versioning, migration behavior, export and rollback/reset paths.
6. Self-learning updates must be bounded, quality-gated and auditable. Never learn a room-empty baseline from a prediction alone.
7. Add tests covering the failure path and the user-visible state. Keep fixtures synthetic and marked.
8. Update user documentation, agent docs, config translations and changelog when behavior or configuration changes.
   Changelog entries go in a `changelog.d/` fragment, never directly in `CHANGELOG.md` (see `changelog.d/README.md`).
9. Do not add identity/individual tracking or cloud raw-data collection.
10. Respect the hardware invariant: use only the already-existing Thread network and nodes. Never require extra sensors, beacons, radios, gateways or node relocation. Unsupported networks stay unavailable; do not synthesize measurements.
11. Room mapping must be backed by measured room sensitivity. HA areas and height/coordinates are metadata, not proof that a link senses that room.
12. Do not hard-code a minimum Thread endpoint/link count as readiness unless field evidence supports it. Report capability and measured coverage separately from validated sensing readiness.
13. Keep product outputs to area presence only. Do not add person counts, identity or activity classes.

Before merge, report test results, supported HA/Python versions, migration implications and limitations.
