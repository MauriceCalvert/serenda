---
id: 0205
slug: dramaturgic-arc-planned-but-inaudible
severity: high
disposition: open
scope: src/planner, src/composition_model, common/domain_plan
rules: [E007, D002]
blocked_by: []
---

# `DramaturgicArc` is planned in the trace but never realised in the notes

## Repro

Compose any piece and read its trace beside its `.note`:

```bash
python compose.py --genre wtc_prelude --seed 1007 --bars 30
```

The trace carries `climax_bar`, `tension_curve` and `register_apex_upper/lower`.
Nothing downstream consumes them: no span's realisation is driven toward its
point on the curve, and no pass measures the realised curve back off the emitted
notes. Two renders whose `climax_bar` differs by eight bars produce the same
tension shape, because the curve never reaches the surface.

## Why this is a defect, not a missing feature

`axes.md` §4 makes tension **mandatory** and the project's central unsolved
problem — pieces are audibly flat, and the operator's standing complaint
("boring") is this. The arc is the one axis that is *modelled, checkable, and
inert*: it validates (a curve exists, a climax bar is in range) while being
inaudible, which is the falsifiable-but-inaudible trap E007 exists to catch. A
checker that passes on a piece with no audible arc proves nothing.

This was carried as a loose bullet in `axes.md` §9 ("a build gap, not a doc
gap"). D014 forbids parking an unresolved problem in prose with no escalation
reference, so it becomes a finding.

## Fix (the design axes.md §4 already states)

A loop, not a knob:

1. place the climax (`climax_bar`) and define `tension_curve` (rise → release);
2. push each span's point-on-the-curve **down** as a local target (D002:
   constraints propagate upward, targets propagate down);
3. drive the **carriers** to hit it, coordinated to crest together — registral
   ascent, dissonance accumulation (suspension chains), rising density,
   harmonic-rhythm acceleration, harmonic distance, dominant-pedal preparation.
   Every carrier is an existing axis (density, harmonic-rhythm,
   modulation-plan) plus register (`vocabulary.md` §6); flatness is what they
   produce uncoordinated;
4. **measure the realised curve off the rendered notes and correct** — the step
   that makes the whole thing falsifiable.

## Acceptance

Step 4 is the gate: a `measure_tension(notes) -> curve` reader, plus a reject
fixture — a deliberately flat piece whose measured curve must NOT match its
planned one. Without that fixture this finding's fix is unfalsifiable in exactly
the way the current state is. Musical acceptance stays the operator's ear
(E003).
