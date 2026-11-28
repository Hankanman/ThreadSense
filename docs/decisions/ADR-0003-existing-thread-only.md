# ADR-0003: Existing Thread network is the only sensing infrastructure

- **Status:** accepted
- **Date:** 2026-11-28
- **Decision owners:** ThreadSense project

## Context

The product must infer anonymous per-area presence using only an already-installed Thread network. It must not require the user to buy, add, or relocate a sensing device. Existing Thread neighbor diagnostics may be available on some Matter/Thread endpoints, but are optional, direct-neighbor network-health summaries and may be stale or low cadence. They do not provide universal CSI, coordinates, or a room-wide sensing matrix.

## Decision

1. Read-only diagnostics from existing Thread-capable devices are the sole sensing source for this product direction.
2. The integration must perform capability discovery and verify actual field semantics, freshness, cadence and usable coverage before creating a sensing result.
3. A network with insufficient diagnostics is unsupported for sensing. It must expose a clear unavailable reason; no fake data, silent simulator fallback, or recommendation to add hardware is allowed.
4. Network-level evidence and per-area localization are separate capabilities. Area outputs require existing devices mapped to areas and empirical evidence that observed links distinguish the areas.
5. Anonymous per-area presence (`occupied`, `clear`, `unknown`) is the only product target. Stationary presence must be validated; do not infer it from silence or a timeout. Person counting and activity classes are out of scope.
6. Self-calibration begins with user-declared empty windows and is bounded, quality-gated, versioned and reversible. Independent held-out labels are required for performance claims, but not as installed deployment hardware.

## Consequences

- Compatibility will be limited and must be reported honestly.
- We may need to expose only network-level diagnostics, or no sensing result, for many installations.
- No minimum endpoint count is asserted until measured evidence establishes one.
- Product tests must include sparse and unsupported networks and verify unknown/unavailable behavior.
- User guidance focuses on discovering and mapping existing endpoints, not purchasing or moving equipment.

## Evidence

See [Thread-only feasibility](../THREAD_ONLY_FEASIBILITY.md) and [research evidence](../research/README.md), including the official OpenThread CLI and Matter Thread Network Diagnostics references.
