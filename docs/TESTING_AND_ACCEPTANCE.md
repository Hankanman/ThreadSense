# Testing and acceptance

## Software tests

- Unit: sample validation, feature windows, robust baselines, time gaps, channel changes, room aggregation, calibration gates and rollback.
- Integration: config/options flows, area mapping, diagnostics redaction, entity availability and HA startup/unload.
- Simulation: reproducible empty, present-but-still, movement, interference, drift, outage, route/channel change and multi-room overlap fixtures. Mark every synthetic record.
- Regression: store representative anonymized fixtures with source/model metadata; never label synthetic success as field accuracy.

## Field evaluation

Use independently labeled and held-out intervals. Split by day and ideally by area/layout. Report area-level metrics and sample counts:

- Occupancy precision, recall, F1 and confusion matrix
- False occupancy/hour and missed occupancy/hour
- Unknown coverage and data-quality availability
- Area transition latency
- Calibration error/Brier score only if output is claimed as probability
- Drift and recovery after channel, firmware, furniture or device changes

Use manual room labels or independent sensors already present in the home as references. They are evaluation tools, not ThreadSense deployment requirements. Report confidence intervals and failure scenarios, not a single headline score. Test sparse/unsupported Thread networks and verify they remain unavailable rather than reporting clear.

## Release gate template

Before a release is called ready, product owners must fill in compatible existing Thread device/firmware/controller combinations, supported HA versions, room-level thresholds, minimum diagnostic cadence/coverage, acceptable false-positive rate, validation cohort/layouts, retention defaults, rollback procedure and known failure cases. No additional sensing hardware may be a prerequisite. Keep the integration in shadow mode until those targets pass on held-out data.

No output is approved for fire/security/medical/access control or other safety-critical use based on this project.
