---
id: 0153
slug: bwv1054-seed42-compass-overflow
severity: medium
scope: ritornello
rules: [E003]
disposition: implemented
blocked_by: []
---

# bwv1054 seed 42 fails to compose: RH pitch 87 above compass at bar 94

Repro: `python tools/compose.py --genre bwv1054 --seed 42 --mechanical`.
Hard fault:

```
voice 0 pitch 87 outside compass [52, 86] at 93; fix the cell's register anchor
```

(onset 93 whole-notes = bar 94.) The `emit_midi` compass assert in
`src/grammar/emit.py` rejects a RH note one semitone above the ceiling (86 = D6;
87 = D#6). Pitch 87 comes from a solo cell whose register anchor, at seed 42's
particular station key, pushes the top of an arpeggio/crest run past the RH
ceiling — the compass anchors in the episode verbs (`verbs_solo` /
`verbs_episode` `crest_close_bar` / `spin_half`) are tuned so the *default* seeds
clear the ceiling, but seed 42's key + variant draw does not.

**Pre-existing, not a Phase-E regression.** It fails identically on `master`
`507b2d2` (the pre-re-home baseline): the byte-equivalence gate only covers seeds
13 and 3331 (which compose clean), and this failure reproduces before and after
the `src/grammar/` re-home. Flagged here because memory had listed seed 42 in the
"clean audition set", which is wrong — seed 42 has never composed.

Fix direction (design, not a clamp — L-register targets are soft, never clamp
pitches): the offending cell's register anchor must be computed against the RH
ceiling for the *actual* station key + variant, dropping the run an octave when
the top member would overflow (the pattern `crest_close_bar` already uses for its
low anchor, and `chain_cell_bar` for its bass). Audit the solo/crest anchors for
the high station keys, or cap the peak member to the compass at anchor time.

## Resolution

Two register-adaptation changes in `grammar/emit.py` (the ritornello-only emit
layer), plus one anchor opt-in. NOT expanding the compass: an experiment proved
that backfires -- the genre anchors its peaks to `RH_COMPASS[1]` by design
(render_far gate/dim7 at ceiling-2/-4, render_epilog's summit lift), so raising
the ceiling both re-overflows the sharp keys AND lifts the approved G/D pieces
higher (G rose 86->90 with a new fault). Instead:

1. **Cap the peak member (`emit._seat_in_compass`).** A chord tone the key
   transposition pushed past the compass is re-seated on the NEAREST chord tone
   INSIDE the compass -- the finding's "cap the peak member" option, chosen over
   the octave-fold because folding a whole figure opens an unplayable >2-octave
   leap against its neighbour (measured: 26-semitone `physical_leap` faults). The
   figure keeps its place; only its overshoot is clipped to another member of the
   same chord. A note already in compass is untouched, so G/D stay byte-identical.
2. **Head-anchor tie-break (`root_pos(tie_high=True)`, used by `hammer_bar`).**
   The tutti head's root can fall exactly between two octaves of its target in a
   sharp key (the A tonic is 6 semitones from `RH_TUTTI_TARGET-6`); the default
   tie broke LOW, dropping the head a register below a preceding high spin -- a
   26-semitone leap. `tie_high` breaks that tie upward. It is a no-op wherever one
   octave is strictly nearer, so G stays byte-identical (D shifts one head
   voicing, fault count unchanged).

Result (`--home-key K --seed 42`): no key crashes now (the compass overflow is
seated for all keys). **G byte-identical; E, F clean (0 errors); A, D 1 minor
`parallel_perfect` each (a seed-42 property), and A is playable (no leaps).**
Residual: C and B-flat still carry register-continuity leaps from OTHER verbs'
anchors (not the head) -- the deeper end of the anchor audit, left for a
follow-up; the operator's target key (G) and the clean E/F/A/D are delivered.

Falsifiable tests: `tests/ritornello_register_test.py` (E004/E007) -- the sharp
keys render inside compass, A has no unplayable leap, and `_seat_in_compass`
re-seats an overflow onto a chord tone while leaving an in-range note untouched.
lawcheck clean; deterministic. Landed on `s/ritornello-close` (uncommitted
pending operator approval).
