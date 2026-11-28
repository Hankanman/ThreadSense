# ADR-0001: Anonymous room presence, not identity

- Status: accepted
- Date: 2026-11-28

## Context

The user wants to know only whether anyone is present in an area. They explicitly do not want identity, occupant count or activity classification.

## Decision

Model area occupancy anonymously. Do not implement person identity, household-member association, named profiles, biometric embeddings, per-person trajectories, occupant count or activity classes.

## Consequences

Evaluation labels are area-presence labels. The data model and HA entities contain no person identifiers. Identity, counting and activity classification are out of scope and require a new product decision to change.
