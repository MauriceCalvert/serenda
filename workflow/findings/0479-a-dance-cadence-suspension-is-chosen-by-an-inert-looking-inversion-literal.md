---
id: 479
slug: a-dance-cadence-suspension-is-chosen-by-an-inert-looking-inversion-literal
severity: low
disposition: open
scope: composition_model.periodic, planner.cadence_planner
rules: [L029]
blocked_by: []
---

# A dance's cadential suspension is chosen by an inert-looking inversion literal

## Problem

`PeriodicModel.resolve_knobs` supplies `inversion_distances=[7] * (voice_count - 1)`, `stretto="none"` and
`opening_degree=1` as literals, commented as the inert defaults of a Form with no subject, with no
`# lawcheck: L029` justification (lawcheck reports all three; they pass the commit hook only as
pre-existing). One of them is not inert: `formal_planner` passes `brief.inversion_distances[0]` to
`plan_spine` as `inversion_interval`, and `cadence_planner.suspension_for` picks the cadential suspension
from it -- `"7-6" if inversion_interval == 7 else "4-3"`. So every dance's suspension type is decided by a
literal written for an imitative subject's inversion step, not by the dance or the corpus.

## Repro

Read: `periodic.py` `resolve_knobs` -> `formal_planner.py` (`inversion_interval=brief.inversion_distances[0]`)
-> `periodic.py` `plan_spine` -> `cadence_planner.plan_cadences(inversion_interval=...)` ->
`suspension_for`. Found while justifying the device_schedule Form's truly inert knobs (2026-09-17).

## Fix sketch

Measure which suspension Bach's dance cadences carry (7-6 against 4-3, by dance and metre) and draw it
for the dance's cadence plan from that mine, independent of the subject knobs; then `stretto` and
`opening_degree` can carry the inert L029 justification the other subject-less Forms use.
