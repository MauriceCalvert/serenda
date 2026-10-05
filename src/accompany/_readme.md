# accompany

The **accompany stage** (`docs/Tier3_Design/trio_continuo.md` S3): the parts a formation names OUTSIDE its
`eligible` set — parts that never lead and never state the subject, each naming its producer with
`accompany:` (`common/constants_formation.ACCOMPANY_KINDS`) — composed once, after the thematic core's body is
rendered and its close stamped, before the breaths and the checker (`driver.compose`). On every formation that
names none it returns nothing, so every other piece is unchanged.

- `accompany_stage.py` — `accompany_parts`: refuses a core note inside the body of an accompanied part, finds
  where the continuo enters (the first bar line once every lead has sounded), and runs the producers in order
  (the support, then the walk checked at every 8th against it).
- `accompany_producers.py` — the two producers and their registers: `walk` (anchored on its part's drawn home,
  the formation's `bound`: Bach's trio-bass compass position), `support` (midway between that home and the lower
  lead; no Bach target).
- `accompany_grids.py` — when each attacks: the walk in steady 8ths, a hard chord tone on every beat and pulled to
  the root at each harmony change; the support once per beat, every attack a hard chord tone (a common tone at
  most twice running), resting on a beat neither lead attacks.
- `accompany_line.py` — one line solved key area by key area, chained through the seams: each area closes, with a
  SOFT knot it does not sound, toward the next area's first seat, and the next opens on the pitch that knot took. The
  knot's window is kept clear of the false relations over the next area's first attack, and a line moving in 8ths is
  priced for an octave with a fixed line on two consecutive beats (`beat_octaves`, trio_continuo.md S9).
- `accompany_frame.py` — the key areas (runs of one `local_key` in the harmonic grid) and the seats (a chord's
  root or third nearest the line's anchor inside its compass; a KNOT's seat is the first member, in the line's order,
  that no line sounding over it holds in another form -- `clear_seat`).

Three opt-in extensions, all off by default so the trio continuo is unchanged, serve the cantus variation's
walks (docs/Tier3_Design/partite_genre.md): `walk_grid(unit=...)` walks crotchets as well as 8ths;
`Voicing.slot_relations` judges a false relation over each note's whole slot; `AreaGrid.avoid` adds degrees a
caller forbids per onset (the prepared ties of a syncopated line).

The solve itself is the accompanied canon's: `canon/canon_free_line.py` (the episode `CounterpointSolver`
against fixed lines, its rhythm grid supplied by the caller) over `canon/canon_free_neighbours.py`.
