# Agent documentation

Read root `AGENTS.md` first. These role guides divide tasks while preserving common product and safety rules.

- **Engineering agent:** implementation boundaries, compatibility, tests, migrations and docs updates.
- **Research agent:** evidence quality, hardware/API verification, citations and explicit uncertainty.
- **Evaluation agent:** anonymous ground truth, metrics, held-out data and release gates.

All agents must preserve the anonymous area-presence-only invariant and state what is implemented versus proposed. Do not implement identity, occupant counting or activity classification. Use only diagnostics from the already-existing Thread network; unsupported installations remain unavailable, with no fabricated readings or extra-hardware recommendations.
