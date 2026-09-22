## 2026-09-23 (01:28) — #0414 attempt 2: the pair decision in Bach's yield order -- fusion gone at the entries, reverted on neighbour joints

#0414 holding 2, attempt 2, per the coordinator's design and his OD-C ruling (tessitura_low is a soft
hint; a lead may visit below F2 at an entry, down to Bach's own entry floor). Built once, measured,
REVERTED on follow-on faults; the measurement tools are kept.

- Entry floor mined (new tools/mine_entry_register.py): inventions 38, Duetti 41 -- the lowest note
  the lower voice strikes in the first bar of a statement it leads (the whole subject if shorter).
  The shared analysis.form.subject_length_read replaces two hand copies (byte-identical artefacts).
- The pair decision: the grid unchanged; a seat sounding any vertical within a major third was
  re-decided among {as seated, lead one octave away (lower lead to the entry floor), partner one
  octave away}, ranked (errors, inversion, fusion, warnings, crossing, reuse, Bach's order).
- 0 errors in eight pieces. At the entries it matched Bach: inventions lower-led median vertical
  9 -> 20 (Bach 20), clearance 2 -> 10 (Bach 10), fused entries 10 -> 2 (the exposition bar 2s);
  duetto G/1005 lost its -19 at bar 23 and gained nothing; rep-joint overlap 88.5% -> 89.8%.
- Follow-on faults: +14 at invention C/1001 and G/1001 bar 21->22 (the dropped bass into a
  transform rep seated at its own octave), -14 out of G/1001's bar-19 cadence, -15 at duetto C/1001
  bar 28->29 (the raised partner into a mirror stretto), +15/+14 at G/1001 bar 27. E011 9.46%.
  Reverted before Bob. Diagnosis in #0414: the fusion cure is blocked on the transform rep and the
  certified exchange reading the entry's planned register.
