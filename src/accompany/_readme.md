# accompany

The **accompanying-line kit**: one line solved key area by key area against everything already placed. Built for the
trio continuo's accompany stage (`docs/Tier3_Design/trio_continuo.md` S3), whose stage, producers, support grid and
data were DELETED 2026-10-07 (parked by the operator 2026-10-04; the record is `trio_continuo.md` S11). What is left
is read by the partite's cantus variation (`composition_model/cantus_variation_render.py`, `cantus_joint.py`,
`cantus_ties.py`, `cantus_answer_rhythm.py`; docs/Tier3_Design/partite_genre.md).

- `accompany_grids.py` — when a walking line attacks: steady 8ths (or crotchets, `walk_grid(unit=...)`), a hard chord
  tone on every beat and pulled to the root at each harmony change.
- `accompany_line.py` — one line solved key area by key area, chained through the seams: each area closes, with a
  SOFT knot it does not sound, toward the next area's first seat, and the next opens on the pitch that knot took. The
  knot's window pays for the false relations over the next area's first attack (priced, never filtered: operator
  ruling 2026-10-07), and a line moving in 8ths is priced for an octave with a fixed line on two consecutive beats
  (`beat_octaves`, trio_continuo.md S9).
- `accompany_frame.py` — the key areas (runs of one `local_key` in the harmonic grid) and the seats (a chord's
  root or third nearest the line's anchor inside its compass; a KNOT's seat is the first member, in the line's order,
  that no line sounding over it holds in another form, else the first member -- `clear_seat`).

Opt-in extensions serve the cantus variation's walks: `walk_grid(unit=...)` walks crotchets as well as 8ths;
`Voicing.slot_relations` judges a false relation over each note's whole slot; `AreaGrid.avoid` adds degrees a
caller prices per onset (the prepared ties of a syncopated line, the doubled joint).

The solve itself is the accompanied canon's: `canon/canon_free_line.py` (the episode `CounterpointSolver`
against fixed lines, its rhythm grid supplied by the caller) over `canon/canon_free_neighbours.py`.
