# ADR-0002: Collector capability contracts

- Status: accepted
- Date: 2026-11-28

## Context

Protocols and devices expose different diagnostic and sensing measurements. A network controller does not necessarily expose physical-layer data required for occupancy inference.

## Decision

Each collector declares exact capabilities and measurement semantics. Pipeline features may consume only declared and validated fields. OTBR diagnostic-only status is not an occupancy collector. No undocumented endpoint, RSSI, CSI or cadence may be assumed.

## Consequences

Source validation can fail without creating occupancy samples. New collectors need hardware/firmware/API evidence, fixtures, error-state behavior and capability tests before integration with room inference.
