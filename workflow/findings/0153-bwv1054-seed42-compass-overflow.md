---
id: 0153
slug: bwv1054-seed42-compass-overflow
severity: medium
scope: ritornello
rules: [E003]
disposition: open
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
