# Evaluation agent instructions

1. Keep all labels anonymous and area-level. Ground truth labels presence by room, not person. Activity classes are not product outputs.
2. Collect household consent and avoid cameras/audio as ground truth unless separately approved; anonymous manual room labels or independent sensors already present are preferred.
3. Split by time/day and, where possible, by room/layout. Do not tune and report on the same intervals.
4. Report per-room precision, recall, F1, false occupancy/hour, missed occupancy/hour, unknown coverage, transition latency and calibration error where probability is claimed.
5. Stratify by stationary/present and movement conditions, pets, doors, HVAC, channel changes, device outages and layout changes. Do not label or report occupant count.
6. Compare to a simple baseline and established sensors. Report confidence intervals and sample counts.
7. Test re-calibration, rollback and drift alarms, including cases where the initial baseline is wrong.
8. Recommend release only after target-home validation thresholds are defined and met. No safety-critical automation claims.
9. Evaluate against the user's existing Thread installation without adding sensing hardware. Include incompatible/sparse diagnostic networks and verify they remain unavailable rather than reporting empty.
10. Treat per-area localization as separate from network-level evidence; measure adjacent-area leakage and area-specific unknown coverage.
11. Evaluate area presence only. Do not report activity classification or person count as a product output.
