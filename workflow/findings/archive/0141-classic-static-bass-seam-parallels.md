---
id: 141
slug: classic-static-bass-seam-parallels
severity: medium
scope: src/figuration/fortspinnung/bass.py (render_bass / _broken_pitches / _seat_index)
rules: [D013]
blocked_by: []
disposition: implemented
---

# The classic broken/sparse static bass parallels the lead figure -- unvetoed arpeggio

The default `--genre fortspinnung` still throws `parallel_perfect` ERRORS. Surfaced
while implementing #0122 (the dialogue-answer + walking-engine seat vetoes): those
two seats are now vetoed, but the DEFAULT wrapper's faults come from a THIRD, un-
vetoed source that #0122 does not cover -- the classic broken/sparse STATIC bass in
`bass.py`.

`render_bass` (intensities `sparse`/`broken`/`running`) descends a fixed broken
chord: `_broken_pitches` seats via `_seat_index` (nearest anchor, or the pinned
pc) and then steps `direction=-1` rungs along the low chord-tone ladder. NEITHER
the seat NOR the descending steps look at the lead figure's simultaneous motion.
When the running 16th lead octave-doubles an arpeggiated bass tone and both
descend a step/fifth together, the pair forms parallel octaves/fifths.

The module docstring even CLAIMS the arpeggiation "measures clean (0 parallel
perfect 5th/8ve motions vs the soprano)" -- a doc/behaviour disagreement: it does
not, now that the shipped map rides these intensities under a moving lead.

## Repro (measured 2026-07-06)

`python tools/compose.py --genre fortspinnung --home-key F --seed 43` -> 4
`parallel_perfect` errors. A sweep of {C, Am, G, D, F, Em} x seeds {42, 43, 47}
finds parallels in nearly every key (F worst at 9 over 3 seeds), e.g. C seed 43:

```
parallel octave/unisons 117/8->235/16: 81/45 -> 74/38
```
voice 0 (lead figure) 81->74 over voice 1 (broken bass) 45->38 -- both octaves,
similar motion. The offending bass note is an INTERIOR arpeggio step, not the
seat, so #0122's seat veto (and the walking engine's interior veto) do not reach
it. Confirmed the walking-seat + answer-seat vetoes of #0122 leave these counts
unchanged.

## Fix (design, its own session)

Extend the D013 parallel-perfect veto to the classic broken/sparse bass, the way
the walking engine already vetoes its interior moves (`bass_engines._walk_indices`
`clean()`): each arpeggio pitch (seat AND steps) chosen against the lead sampled
at the common offsets, deferring a paralleling rung to the next legal chord tone,
with the nearest-target fallback when every candidate parallels (D012). The
descending-broken CHARACTER must survive (it is an auditioned texture, "great,
intense") -- so this is a select-among-legal change, ear-gated, not a rewrite. Fix
the `bass.py` docstring's false "0 parallel perfect" claim in the same change.
Prevention at source (D013), never a post-hoc repair.

## Resolution (2026-07-10)

Implemented exactly as designed, while closing the Vordersatz voice-leading debt.
`render_bass` now threads the running figure (`lead_mids`/`lead_durs`) and the
chord seam (`prev_bass`/`prev_lead`) into `_broken_pitches` (wired through
`bass_engines.render_accompaniment`), which voice-leads every arpeggio rung against
the lead with the same `is_parallel_perfect_pair` authority (L017) the walking bass
obeys:

- `_seat_clear`: the seat re-octaves to a rung of its own (pinned/root) pitch class
  that clears the seam, staying below the lead; if every octave parallels, a
  ROOT-POSITION step falls to another chord tone (an honest inversion) while a TRUE
  inversion keeps its pin (D012).
- `_interior_clear`: each descending step defers a paralleling rung to a wider or
  reversed chord-tone move, then any rung, with a REPEAT of the previous note
  (oblique -- never a D013 parallel) as the guaranteed-clean fallback. So a
  broken/sparse/running INTERIOR step can never parallel the lead by construction.

The `bass.py` docstring's false "measures clean (0 parallel perfect)" claim is
fixed in the same change. All None (no lead) is byte-identical -- the C audition
key and every currently-clean combo are untouched.

**Verification (the checker is the oracle).** A 16-combo x 2-seed sweep
(C,G,D,A,F,Bb,Am,Dm x 42,43): the Vordersatz region (bars 1-2) is now
parallel-clean in ALL 16; total whole-piece parallel errors dropped or held in
every combo, none rose. Classifying every RESIDUAL whole-piece `(0,1)` parallel by
its bass texture (via the plan's per-step intensity) found ZERO from the
broken/sparse/running static bass -- they are all from the DIALOGUE follower seam,
the `ornament` #0121 engine, or the ending close, each a separate path (cf. #131).
This finding's defect class is eliminated. Falsifiable guards:
`tests/fortspinnung_broken_bass_voice_leading_test.py` (unit, ships the paralleling
fixture the veto must reject + a byte-identity control) and
`fortspinnung_vordersatz_test.py::check_vordersatz_region_is_parallel_clean_across_keys`
(the acceptance sweep).
