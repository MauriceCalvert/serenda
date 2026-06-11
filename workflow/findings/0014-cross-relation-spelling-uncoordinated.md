---
id: 0014
slug: cross-relation-spelling-uncoordinated
severity: high
disposition: implemented
scope: planner/harmonic_planner.py, entry/entry_renderer.py, checker/piece_checker.py
rules: [R014, D012, L010]
blocked_by: []
---

# Per-line spelling generates cross-relations at minor-key entries

## Repro

`output/v1_2/invention_C_13.note` bars 17-18 (the Am inversion
entry; operator-flagged "odd dissonances", third listening
2026-06-11):

- 17.25 (bar 18 beat 2): voice 0 sounds G#3 (raised by spell_line â€”
  ascending under the grid's `Am V D` slot) SIMULTANEOUSLY with
  voice 1's C4 â€” the major/minor clash (C natural is no chord tone
  of E-G#-B and no suspension shape).
- 17.0 vs 17.5: voice 0 F#3 (melodic-minor 6th, licensed) followed
  half a beat later by voice 1's F natural 3 â€” a textbook
  cross-relation inside one bar.

No fault is reported: the semitone-class tables call C/G# consonant
(class 4), and no checker examines cross-relations (R014 class 4 is
listed in the relaxation order but never detected).

Bob's full read of the batch (third listening support) found the
same class in the EXORDIUM â€” the worst possible address: both A
minor pieces, bar 4 beat 1, the subject's F#5 (ascending melodic
minor, correctly spelled per line) sounding for half a bar against
the counter-line's held F natural 3 (onset 3.0 in
invention_Am_99.note and invention_Am_2026.note). A simultaneous
false relation in the exposition's fourth bar. The exordium spelling
path (driver.render_exordium -> spell_line per event line) has the
identical no-cross-voice-coordination defect.

## Cause

Three contributing mechanisms:

1. `spell_line` (harmonic_planner) decides raises PER VOICE LINE
   with no cross-voice coordination: one voice can take the
   ascending melodic-minor form while the other simultaneously
   sounds the natural form in the same slot.
2. The entry-bar grid heuristic (tonic opening half, dominant-rooted
   second half) declares a FUNCTIONING dominant over subject content
   that need not outline V at all â€” inverted subjects especially.
   The raised tones are then correct per slot but wrong against the
   fixed line.
3. Neither the entry realisation gate nor the piece checker detects
   cross-relations, so the candidate passed the gate.

## Proposed resolution (v1_3_plan items 4-6, pending ratification)

Spell each section's voices together (suppress a raise whose natural
pc sounds in the other voice within the slot window); derive
entry-bar slots from the sounding line's strong-beat degrees instead
of the I|V guess; add a `cross_relation` fault class with mutation
fixtures so the gate sees what the ear hears.


## Resolution

v1.3 N2+N3 (2026-06-11). spell_lines spells all of a section voices
together: a raise yields wherever another voice emits the natural pc
in the same slot window (OD-3: suppress), with a fixpoint cascade
removing any augmented second suppression would leave; wired into
episodes, entries, cadences and the driver exordium. Entry-bar grid
slots take the best-fit chord of the treatment-transformed lead
line strong-beat degrees instead of the I|V guess. The checker
gains the cross_relation fault class (warning tier) with mutation
fixtures. Verified on the repros: Am-99/Am-2026 bar 4 sound F-G-A
natural over the held F; C_13 bars 17-18 read Am iv PD and sound C
over G natural; zero cross_relation faults in generated output.
