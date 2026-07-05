---
id: 124
slug: preludes-bypass-compose-no-perf-no-engraving
severity: medium
scope: src/figuration/fortspinnung/ (audition scaffold), src/composition_model, src/driver
rules: [A006, S001]
blocked_by: []
disposition: wontfix
---

# Preludes bypass compose(): no humanisation, no .note, no engraving

The Fortspinnung planner path is auditioned through
`tools/prelude_audition.py`, which serialises raw MIDI directly
(`audition.events_to_midi_bytes`): flat velocity, mechanical timing, no
`.note`, no piece_checker, no notation. Every capability the corpus pipeline
already has -- the ear-approved humanisation/perf-render stack, the
two-render X.mid/X.human.mid convention, MusicXML/LilyPond engraving --
stops at the audition scaffold's edge. An external examiner review of the
raw MIDI (2026-07-03) mis-read the flat robot render as compositional
monotony ("one affect"), and could not be handed a score at all.

## Repro

`python tools/prelude_audition.py --mode full --home C --out X.mid`: one
flat-velocity MIDI; no X.human.mid, no .note, no PDF. Meanwhile
`driver.compose` (figuration model) produces all of these -- for the OLD
prelude machinery, not the planner.

## What the wiring needs (scoped, in order)

1. **Note conversion**: PeriodEvent(onset, duration, midi, voice) ->
   the pipeline's Note (with degrees/track metadata the .note writer and
   notation expect). Deterministic mapping; the engraved surface is the
   planner's own (S001).
2. **A HarmonicGrid for a MODULATING piece**: the piece_checker's
   chromatic-warrant laws (L007/L010) are stated against home-key grids;
   the planner's journey tonicises Am/Dm/G for whole legs. Either the grid
   vocabulary grows a per-span key (the honest fix -- the plan KNOWS each
   step's key/mode, so the grid can be compiled from the PlanSteps), or
   the checker flags every modulated leg as unwarranted_chromatic. This is
   the real design work and the reason the wiring was deferred.
3. **composition_model registration**: swap the figuration model's
   generator to `compose_full_prelude` behind the registry (A003: subclass
   + registry entry + YAML; no orchestrator edits), keeping the old path
   reachable until the byte-identity guard question is settled (the
   figuration goldens pin the OLD machinery).
4. Then the operator gets, for free: X.human.mid (the perf render the
   external review was missing), the engraved PDF, and the checker's fault
   list on every prelude.

## Falsifiable (E004, when built)

A composed prelude produces .note + X.mid + X.human.mid + a PDF via
SERENDA_NOTATION=1, byte-reproducible per seed (A005/S001); the checker
reports zero unwarranted_chromatic on a modulating journey (the grid knows
the keys); reject fixture = the home-key-grid checker run, which must flag
the modulated legs.

## Disposition: wontfix (operator, 2026-07-05)

Deferred, not scheduled. The prelude planner path stays audition-only (raw MIDI
via tools/prelude_audition.py); it will not be wired through compose() for now.
The blocking design work is deliverable 2 above -- a per-span-key HarmonicGrid so
the piece_checker's home-key chromatic-warrant laws (L007/L010) accept a
modulating journey. Reopen if/when the prelude path is promoted to a first-class
composition_model.
