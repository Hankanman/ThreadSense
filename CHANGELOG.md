# Changelog

## Unreleased

- Constrained the product architecture to diagnostics from the existing Thread network; no added or relocated sensing hardware.
- Reworked deployment and calibration guidance for capability discovery, area mapping, user-declared empty baselines, and explicit unsupported states.
- Added ADR-0003 to record the Thread-only sensing constraint and consequences.
- Removed an unvalidated fixed device/link-count rule from the diagnostics parser; raw coverage no longer claims motion readiness.
- Clarified that per-room inference requires observed room sensitivity and that motion does not establish stationary occupancy.
