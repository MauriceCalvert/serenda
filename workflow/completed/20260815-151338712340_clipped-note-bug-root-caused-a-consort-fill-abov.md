## 2026-08-15 (15:13) — Clipped-note bug root-caused: a consort fill above 1 overlapped a repeated pitch

## Report

Operator: "occasionally, a note is clipped or strangely shaped or weird attack/decay.
impossible to say which note at which bar." Suspicion: a note gets shortened too much or
overlaps another note. Asked for asserts that refuse an unlistenable adjustment.

## Root cause

`_apply_played_length` (exordium_perf) sets a consort note's played length to
`fill x (gap to the next onset in its voice)`. Every shipped consort's DUCK sits at
`default_fill: 1.02` (florence 1.15) -- a deliberate 2% overlap, which is how a sustained
library is told to glide into the next note instead of re-attacking. That pass runs on the
KEYBOARD audition path too (operator ruling 2026-07-09: played length is a note-length
change, not a keyswitch), and the harpsichord consort is plucked: it has no glide.

When the next note repeats the SAME pitch, the overlap is destructive. The writer emits
that key's `note_on` before the previous `note_off`, so the sampler's release silences the
note that just started.

## Measurement (output/canon/*.human.mid, pre-fix)

- mechanical `.mid`: 0 same-voice overlaps, always.
- `.human.mid`: 74-94 same-voice overlaps, of which 6-16 land on a repeated pitch.
- each stolen note sounds 2-12 ticks (4-25 ms) instead of its length. That is the click.
- all of them in the DUCKED voice, which is why it moved between voices across genres
  (canon = ch1 throughout; invention = ch0, whose lead role alternates with the entries).

Two false trails, both killed by measurement and recorded so they are not re-walked:
the humanisation articulation gate was NOT the cause (a fresh compose with the gate
changed was byte-identical to the pre-fix render), and reprise expansion was not either
(0 overruns before and after it).

## Fix

1. `exordium_perf._connection_fill`: a fill above 1 connects INTO the next note, so it
   applies only across a pitch CHANGE. A pitch cannot be glided into itself -- one key,
   one string -- so a repeated pitch releases exactly at its re-attack
   (`_REPEAT_MAX_FILL = 1`; the writer orders note_off before note_on at one tick, so
   touching re-articulates cleanly).
2. `humanisation/performable.py` -- the guard the operator asked for, two clauses:
   `assert_no_stolen_note` (a voice may never re-attack a pitch it is still sounding --
   universal, run by the writer on the FINAL event list, after chord roll and played
   length) and `assert_performable` (ANY same-voice overlap, a sub-audible duration, a
   negative onset, two notes of one voice on one tick -- run by the humanisation layer on
   its input and its output). Nothing is repaired; each message names the model to fix.
3. `articulation._available_time`: the gate now multiplies `min(written duration, gap to
   the next attack in the voice)`, not the written duration. The timing models displace
   every onset independently, so the written duration is not the gap; the existing suite
   proved the layer could overrun by 16 ticks at the shipped intensity. A rest after the
   note is still never filled.

## Verification

- compose canon/prelude/invention/minuet, G, seed 101: all four render with
  retrigger = 0 and clipped = 0 (canon was 16). The 74 remaining canon overlaps are all
  ACROSS a pitch change -- the duck's connection fill, working as designed.
- canon `.note` and score `.mid` byte-identical to the pre-fix artefact: the composition
  is untouched, only the performance render moved.
- the guard, pointed at the three PRE-FIX renders in `output/`, fires on every one and is
  silent on every mechanical `.mid` -- teeth on the real artefact, not only on fixtures.
- targeted tests green (80 passed). `tests/import_root_test.py` has one PRE-EXISTING red
  (tools/mine_*.py bootstrap sys.path), untouched by this work.
- lawcheck --new-only clean; validate.py OK.

## Bob / Chaz

Bob has nothing to judge: the `.note` is byte-identical, and the whole change sits past
the engraving boundary where Bob is blind. Chaz: the guard is placed at the two edges that
own the decision (the humanisation layer's own output, and the writer's final event list
after the last pass that moves a note), so neither owner can be bypassed.

## For the operator's ear

The harpsichord consort's duck still overlaps 2% ACROSS pitch changes on a plucked
instrument, which has no legato to trigger -- 74 blurred note-joins per canon render.
That is a data question (`data/consorts/harpsichord*.yaml`, `duck.default_fill: 1.02`),
ear-gated, and deliberately NOT changed here.
