---
id: 368
slug: inversion-entry-sounds-an-uncertified-countersubject
severity: medium
disposition: implemented
scope: planner.entry_planner_lines
rules: [D012]
blocked_by: []
---

# An inversion entry sounds the countersubject against a subject it was never certified with

## Problem

Bob, blind, on `compose --genre invention --seed 1` (G major, 34 bars, 0 errors, 2026-09-15): at every
inversion entry -- bars 9, 18, 21, 27 -- the two voices rub a step apart on consecutive semiquavers on
beat 3 (bar 9: F♯5 over G2, then G5 over F♯2; parallel 9ths in bar 18; parallel 7ths then 9ths in bar
21). His words: the countersubject was built for the upright subject and does not fit the flipped one.

It does not depend on the subject drawn. The same brief on the pre-2026-09-15 1-bar library (a
different subject) plans the same four inversion entries at the same bars, and the checker reports
parallel perfects inside three of them:

```
bar 9  beat 3.5   parallel octaves  E5/E4 -> F#5/F#4
bar 9  beat 4.75  parallel fifths   D5/G4 -> E5/A4
bar 21 beat 3.5   parallel octaves  G5/G3 -> A5/A3
bar 27 beat 3.5   parallel octaves  E5/E3 -> F#5/F#3
bar 27 beat 4.75  parallel fifths   D5/G3 -> E5/A3
```

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre invention --seed 1 --out <dir>
```

Read the `.trace`: `L2 Entry bar 9 G inversion voice=0` (and 18, 21, 27), then the fault list.

## Root

- `planner.entry_planner_lines._line_for_voice` gives the non-lead voice `pair.cs1_*` under
  `inversion`, and `entry.entry_renderer_treatments._emit_inversion` sounds that line under
  `_inverted_degrees(pair)` -- the subject melodically inverted.
- The DCP library certifies S x CS1 (`invertible_at`, double counterpoint: the voice exchange) and
  S x inv(S) (`inversion_stretto_offsets`, the mirror stretto). Nothing certifies CS1 x inv(S). So
  every inversion entry sounds a vertical combination no gate ever checked. #0009 named the mechanism
  in 2026-06 (cs1, built contrary to the subject, moves largely parallel to the inverted subject).
- `planner.entry_planner_build._build_entry` renders the treatment across the anchor grid and keeps
  the least-faulty anchor, AS planned (no treatment fallback, operator ruling 2026-08-24). E010 gates
  errors only, so these parallels pass as warnings, and the stepwise 7th/9th exchanges Bob hears are
  not checker faults at all.

## Open questions for the fix session

- Where the guarantee belongs. Certify CS1 x inv(S) at the sweep, as a profile field the planner
  queries before it schedules `inversion` (the way `inversion_stretto_offsets` gates the mirror
  stretto), or solve a counter-line for the inverted subject. Not a planner substitution to another
  treatment: fallback is a sin.
- D012 says parallel fifths/octaves are reported as errors; the checker tiers these as warnings.
  Confirm the tier before designing against it.
  **Answered 2026-09-15 by #0396:** the checker tiers win. Parallels at inversion entries stay
  warnings, so the fix must be designed on its own merits, not to clear an error.

## More evidence (2026-09-15, a different library and subject)

Bob, blind, on invention C/1000 composed from a trial line-frame library (worktree
`serenda-wt\subject-library-repair`, since pruned; the output is kept in the main checkout at
`output\pruned_worktrees\subject-library-repair\step4_line_ab\invention_C_1000`, subject `prize_C_10_484`, 0 errors):
the inversion entries fall again at bars 9, 18 and 21 (trace `L2d Entry bar N: treatment=inversion`). The inverted
subject holds its last note over the countersubject's fourth note, making a 9th or 7th at beat 3.5, and re-strikes it
on beat 4. In D minor (bar 21) this becomes B♭ against A. His diagnosis matches the root above: the upright pairing is
consonant, and the inverted one was never checked against the countersubject. So it recurs across three libraries
and two subjects.

## What Bach sets against an inverted subject (measured 2026-09-16)

The two-part inventions (canonical.db, BWV 772-786). The subject head is voice A's first K attacks and the
countersubject head is voice A's attacks from the answer's entry at the same offsets. An inverted statement is K
attacks with the head's rhythm and its negated diatonic steps (tolerance TOL steps per interval). At the statement's
offsets, the other voice is classed as the countersubject upright, the countersubject inverted, or free:

| K, TOL | inverted statements | countersubject upright | countersubject inverted | free | other voice not attacking |
|---|---|---|---|---|---|
| 5, 0 | 3 | 0 | 0 | 3 | 0 |
| 4, 0 | 11 | 0 | 0 | 11 | 0 |
| 5, 1 | 23 | 1 | 0 | 19 | 3 |
| 6, 1 | 4 | 0 | 0 | 2 | 2 |

For comparison, UPRIGHT statements are accompanied by the upright countersubject 8 to 12 times (K 5/4, TOL 0/1).
Bach accompanies an inverted subject with free counterpoint. He does not use the countersubject, upright or
inverted. So the first fix option above (certify CS1 x inv(S) at the sweep and gate the treatment on it) would
certify a combination Bach does not write. The corpus supports the second: a counter-line solved against the
inverted subject, the way an episode's free voice is. That changes what every inversion entry sounds, so the choice
is the operator's.

This is also the fault blind Bob heard in every seed-1000 minor invention (continue_sg.md item 1): the "parallel
octaves in the descending-scale episodes at beat 2.5, bars 9, 18, 21, 24, 27" are these inversion entries (trace
`L2 Entry bar 9 Dm inversion`; checker `parallel_perfect` warnings at bars 9, 18, 21, 24 and 27, beat 2.5, in
invention Dm 1000 on `a7f4beaa`).

Scripts (main checkout): `output\pruned_worktrees\f0368-bach-inversion-measure\`,
`measure_inversion_accompaniment.py` (exact) and `mia2.py K TOL` (tolerant).

## Resolution (2026-09-17, branch `s/inversion-free-counter`)

**Ruling taken (operator delegated the decision, 2026-09-17: "make sensible decisions yourself").** The corpus
supports the second option, and it was built: an inversion entry sets a FREE COUNTER-LINE, constructed against the
inverted subject, never the countersubject.

**`counterpoint.inversion_counter`.**
- **The subject it works on** is the renderer's mirror: degrees about the first degree, pitch levels negated. The
  line is built against it by the line frame's own composer (`cs_build_compose`: Bach's countersubject figures,
  inside the envelope that keeps the pair gate and the octave inversion clean).
- **Where it lands:** on a degree consonant with the inverted subject's last note.
- **Certification:** as a pair would be, octave-invertible (`certify.invertibility_profile`). The counter voice may
  be seated above a lower-led inverted subject.
- **Determinism:** the draw is seeded by the subject's own lines in its mode's canonical key. The planner and the
  renderer therefore read one line in every key (A005).
- **Capability, not substitution:** a pair against whose inversion nothing constructs admits no inversion entry
  (`treatment_for`), as a pair without a certified offset admits no stretto.

**Readers.** `entry_planner_lines._line_for_voice` (the counter voice's degrees and pitch levels, which its octaves
are fitted over) and `entry_renderer_treatments._emit_inversion` (degrees and durations). The woven sinfonia's
inversions are its own path (`weaver_station`), and sinfonia C/1000 is byte-identical.

**Verified.**
- `tests/inversion_counter_test.py` checks three things. The line certifies against the inverted subject. The
  countersubject FAILS that certification (the teeth: the combination the old entry sounded). Am, Dm and Gm get one
  line.
- Targeted tests are green: 147 across entry planner, renderer and harmony windows.
- **Invention Am/Dm/Gm x seeds 1000-1005 against master:** `parallel_perfect` warnings 71 -> 3. Warnings fall on
  seeds 1001-1005 (e.g. Am/1003 16 -> 4). Errors are unchanged, and nothing new is refused (Gm/1005's episode
  refusal is master's).
- **Seed 1000 gains `chord_not_stated`** at bars 9/18/24/27. The entry-window chooser ties iv with VI on coverage and
  keeps iv, whose root never sounds. The same warnings stood on master before #0463 with the old countersubject.
  Filed #0467.
- **Duetto C/1000, Dm/1001 and invention G/1, C/1000:** 0 errors.
- **Blind Bob, Dm/1001 bars 8-22:** the inversion entries are "the best bars in the passage ... the mirrored line
  and its counter-line fit, and both hands are clearly heard", no parallels. The passage is NOT FIT for what lies
  between the entries: downbeat octaves, an entry-seam parallel, and rocking episode basses (evidence added to
  #0466).
