---
id: 410
slug: episode-dwell-ignores-the-voice-apex
severity: medium
disposition: implemented
scope: weave
rules: []
blocked_by: []
---

## Problem

The episode dwell tone is chosen anywhere in the dwell voice's PLANNING BAND, with no reference to the
register arch every entry honours, and with no continuity between copies beyond "nearest the previous
dwell". Two consequences, both audible:

1. **It can sit above the voice's own apex, and above the lead.** `weave_dwell.dwell_candidates(band=
   cx.bands[voice], ...)` reads the planning band; entries instead seat through `weave_place.seat_to_apex`
   against `cx.apex` (`weave_register.planned_apex`). On `flute_harpsichord` the harpsichord right hand's
   band ceiling is 84 while its arc apex is 78, so a dwell may land on C6 = 84 -- six semitones above the
   apex the arc planned for that voice, and above the flute, which is the lead.
2. **The dwell voice stops being a line.** Between copies the dwell jumps as far as the band allows:
   D4 -> C6 (22 semitones) into bar 17, A5 -> F3 (28) into bar 19, A3 -> B5 (26) into bar 20.

Bob, reading the score blind (2026-09-16): "the middle voice is not a voice ... at bar 17 beat 3 it
materialises on the highest note in the piece, far above the lead ... Mute it in bar 18 and you remove the
piece's top sound. That is not support." He fails it on recessive prominence for bars 17-22 and on direction.

This is the mirror of #0400, which fixed the band a bound hand plans in: with the low half of the keyboard's
union band gone, the dwell no longer sinks under the bass -- it floats to the ceiling instead. #0400's own
defect (the right hand pedalling under the left) is measurably gone; this one is the band's other end.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre sinfonia --home-key C --seed 1000 --subject prize_C_1010_13 --consort flute_harpsichord --no-pdf --out output\sinfonia_fh_handband
```

Checker: 0 errors, 0 warnings (the crossing checks do not reach a distinct-body pair, and nothing bounds a
dwell to the apex). `.note`: track 1 holds C6 at bar 17 beat 3, B5/A5 through bars 18 and 20-22, while track 0
(the lead) runs below it; 6.25 whole-notes of the piece have the flute under the right hand, most of it dwell.

## Coverage

Every woven genre: the dwell law is shared by `weave_episode.episode_notes` and `weave_stretto.stretto_notes`.
The stepped wind trio hides it (its bands are narrow and its apexes near their ceilings); a consort whose
band is wider than its apex exposes it.

## Impact

The support voice becomes the top sounding line for up to a whole note at a time, above the voice carrying
the subject, and reads as filler rather than a line. The register arch the arc planner computes is not
honoured by the one voice that holds still.

## Fix sketch

Two candidates, to measure before choosing: (a) clamp `dwell_candidates` to the voice's planned apex, the
bound entries already respect (`planned_apex`), so the dwell cannot exceed the arc; (b) additionally bound
the step between consecutive dwells so the held voice stays a line. Needs an ear check: the dwell is also
what keeps the harmony sounding under a two-voice episode, so a clamp must not strand it below the texture.

## Resolution

Built on branch `s/f0410-dwell-apex` (2026-09-16), **ear-gated**: it moves two of the three approved trio
anchors, so it lands only on the operator's blind A/B (`d:\downloads\serenda\f0410_dwell_ab`; the key is
preserved in the main checkout at `output\pruned_worktrees\f0410-dwell-apex\f0410_ab_key.md`).

**Operator verdict 2026-09-16: "f0410_dwell_ab accepted".** Landed after rebasing onto master `ee72785b`, with
the two changed C anchors re-baselined in the same change (`weaver_algorithm.md` §12, last entry).

**Corpus fact** (`tools/mine_sinfonia_dwell.py`, the 15 keyboard Sinfonias BWV 787-801; a HOLD is an inner
note of a crotchet or more while both outer voices attack inside it; 303 holds, all 15 pieces):
- a hold of a dotted crotchet or longer starts UNDER the treble in 129 of 129 cases, by at least a minor third
  (median a fifth); mid-hold the treble dips under it in 5-7% of holds, by 1-7 semitones;
- never under the bass: 0 of 260 at its onset, 0 of 303 at any instant;
- a median 10 semitones under its voice's highest note (4 of 303 at it), and at the line's own local register
  (median 0 from the inner notes a bar either side, p10-p90 -4..+4);
- the line moves into a hold by a median step and never by more than an octave (302 of 302 approaches).

**Root.** `dwell_candidates` read the dwell voice's whole planning band and ordered only by distance to the
previous dwell; it knew neither the voice's register POSITION (the middle voice) nor its register PLAN (the
apex). When the nearby octaves faulted, the first-fit walked octave by octave to whatever the gate admitted:
on the repro's 17.3 copy the only consonant tone in the band was C6. And a copy whose every candidate faulted
was emitted WITHOUT its dwell -- a rest named by the gate, which the approved `prize_C_1010_13` (6.1, 17.3)
and `prize_C_1022_24` (24.1, and its whole bar-27 stretto) carried.

**Built.** `weave_dwell`: `dwell_lane` (from the lower weaving voice's attack up to the upper's, inside the
band, no higher than the planned apex; unison lawful), `dwell_candidates` over the lane and within an octave
of the device's previous dwell (order unchanged), `dwell_note` (the first gate-clean lawful dwell, else None).
`episode_notes` and `stretto_notes` return None when a copy holds no lawful dwell; `march_candidates` skips the
model, `stretto_entries` leaves the delay out of the table, `stretto_candidates` asserts a tabled delay
deploys its dwell, and the Example A demonstration asserts each of its fixed devices holds one. Not imposed:
the corpus's third margin under the treble and its any-instant bass bound (they would re-draw Example A's
stretto and `prize_C_1022_24`'s bars 17 and 22, none of which this finding reports).

**Predictions and outcome** (one confirming batch, before/after in the same checkout; written out in the
since-pruned worktree's `output\f0410_predictions.md`, kept in the main checkout at
`output\pruned_worktrees\f0410-dwell-apex\f0410_predictions.md`):
- Example A demonstration byte-identical: HELD. `prize_Am_1013_08` `.note`/`.mid` byte-identical: HELD.
- Repro (`flute_harpsichord`): dwells above the apex 78: 6 -> 0; above the flute at their attack: 8 -> 0;
  under the left hand at their attack: 1 -> 0; largest step between consecutive dwells: 26 -> 9 semitones; no
  copy without its dwell; flute under the right hand 6.94 -> 3.88 whole-notes; 0 errors, 0 warnings; no subject
  substitution: all HELD. One mid-copy dip remains (21.3: the flute's cell under a held E4), as the lane allows.
- `prize_C_1010_13` and `prize_C_1022_24` change, at the refused episodes named in advance: HELD.
- MISSED: "bars 1-4 byte-identical" in the three changed pieces -- a surprise, so no iteration followed.
  (1) Duration-only clip moves in bars 2-4 of the two C anchors: `grammar_rest_pass` divides each voice's long
  cells over the whole surface, so a later change moves an earlier cell's clips. (2) The repro's bar-4
  statement changed order (S, CS2, CS1) -> (S, CS1, CS2): that first candidate passes its window gate on the
  unchanged exposition, so it had been refused only because no bars 5-6 march followed it cleanly; the new law
  re-realised such a march's dwell and it now does. (3) Detail: `prize_C_1022_24`'s 6.3 took F4, not E4/C4 --
  the consonance test is register-dependent.

**Listen.** Bob (isolated, the recomposed repro): not fit. He no longer reports the middle voice over the lead
in bars 17-22 or the 22-28 semitone leaps, and hears it "stay in the background in the episodes". Chaz: his
binding faults are outside this change -- entry material (bars 2, 7, 13, 16, 26 unchanged), the tonal plan and
cell material (#0411), the appended close (bar 30) -- except the middle voice's "no line of its own": its
dwells hug the floor of the lane while its entries seat at the apex, leaps of up to two octaves at the seams,
the lowest-first order this change kept. Filed as #0430. Detail: `docs/Tier3_Design/consort_hand_binding.md`
§10 and `docs/Tier3_Design/weaver_design/weaver_algorithm.md` §2.4 and §12.

**Tests.** `tests/weave_dwell_law_test.py` (lane, apex, floor, reach, crossed pair; episode, march stream and
stretto refusals on a complex whose dwell band lies above the texture), `tests/mine_sinfonia_dwell_test.py`
(hold detection with REJECTs: a silent bass, a chord tone, holds too far apart), and the existing weave
suites (`weave_realizer_test`, `weaver_search_test`, `weave_demud_test`, `driver_weave_test`).
