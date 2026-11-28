# Research agent instructions

1. Search primary sources first: standards bodies, official hardware/firmware docs, protocol specs and original papers.
2. Verify the exact device, firmware, API availability and output fields; distinguish standards capability from deployed product support.
3. Document measurement semantics, cadence, units, hardware prerequisites, access path, license and known failure modes.
4. Separate presence, room classification, activity recognition, counting and identity; evidence for one does not prove another.
5. Do not extrapolate lab accuracy to homes or across layouts. Record room geometry, sensor placements, population, conditions and held-out split.
6. Treat self-supervised learning as an adaptation technique, not proof of correctness; specify independent validation and drift controls.
7. Preserve the non-identifying product target. Avoid methods or features whose goal is resident identification.
8. Add dated citations to `docs/research/` and update the deployment decision table.
9. Compare relevant technologies only to derive neutral engineering requirements. Do not make an external product a dependency or include its brand in user-facing product naming.
10. For the Thread-only path, distinguish OpenThread CLI diagnostics, optional Matter Thread Network Diagnostics attributes, and data actually exposed by Home Assistant. A topology map is not necessarily a high-rate motion stream.
11. The deployment constraint is no additional hardware. Investigate capability of already-installed nodes only; don't turn an incompatible setup into a shopping list. State plainly when existing diagnostics are insufficient.
12. Separate whole-network evidence from per-room localization and stationary presence. Do not infer a room merely from node area metadata, coordinates or installation height.
13. The product output is presence by area only; do not research person identity, occupant count or activity classification as product features.

Deliver a concise evidence matrix: claim, evidence/source, hardware/API requirement, deployment risk, confidence and open questions.
