---
id: 361
slug: cadence-suspensions-are-never-tied
severity: medium
disposition: implemented
scope: cadence.cadence_voice_geometry
rules: [R015]
blocked_by: []
---

## Problem

The cadence renderer is the ONLY suspension producer in the system that never calls
`tie_suspensions`. Every cadence suspension -- the existing 4-3 and 7-6 as much as the new
9-8 -- is therefore RE-STRUCK on the beat rather than held over it, so the checker credits
it through the APPOGGIATURA branch of `_dissonance_justified` (attacked, resolves down by
step) and never through the suspension branch (sustained in). The spec says "suspension";
the surface carries an accented appoggiatura.

`theory/harmony_realise.tie_suspensions` exists precisely for this and merges the
re-articulated equal-pitch strong-beat pair into one sustained note. It is routed by three
renderers -- `entry/entry_renderer.py:89`, `episode/render_finalise.py:187`,
`exordium/exordium_span_assembly.py:57` -- and by `harmony_realise.py:106`. The cadence path
(`cadence/cadence_render_pipeline.py` -> `cadence_voice_geometry._insert_suspension`) is
absent from that list: `_insert_suspension` splits one note into (preparation, resolution)
halves and nothing downstream rejoins the preparation to the identical pitch preceding it.

Surfaced by Bob (isolated perceptual read, 2026-09-14) on `bourree_C_2010`, with no knowledge
of the change or the goal:

> "the A is *struck again* at the very moment the bass moves under it. A re-articulated
> dissonance does not lean; it collides." ... "Prepared in pitch, not in articulation --
> which is the half that the ear actually registers."

## Repro

From an external worktree:

```
.venv\Scripts\python.exe tools\compose.py --genre bourree --home-key C --consort harpsichord --seed 2010 --out output\tie
```

`output\tie\bourree_C_2010.trace` shows `[final s5 final_ninth tells=suspension-4-3 susp=9-8]`.
In `output\tie\bourree_C_2010.note` the cadence reads:

```
16,    69, 0.5,  0, 17, 1.00, A4      <- preparation, consonant 3rd over F2
16,    41, 0.5,  1, 17, 1.00, F2
16.5,  69, 0.25, 0, 17, 3.00, A4      <- SAME PITCH, RE-STRUCK, as the bass moves to V
16.5,  43, 0.5,  1, 17, 3.00, G2
16.75, 67, 0.25, 0, 17, 4.00, G4      <- resolves down by step
```

The two A4s are contiguous and equal-pitched: exactly the pair `tie_suspensions` merges
everywhere else in the system.

## Why it is its own session

The fix changes EVERY existing cadence suspension, not only the 9-8 -- so it moves
currently error-clean, ear-gated output across the four periodic dances and `prelude_arch`,
and it must be ear-gated before it lands (the harpsichord has no sustain, which is the
standing argument FOR re-striking; `realizer/spun_suspension.py` makes that argument in its
own docstring). Deciding it needs an A/B the operator listens to, not a code judgement.

Note the two readings genuinely conflict and the conflict is the work: `spun_suspension`
documents the re-struck preparation as "the idiomatic realisation" on a plucked keyboard,
while `tie_suspensions` documents tying as the single source of truth "so the gate verdict
and the rendered surface agree". Both cannot be right for the same figure.

## 2026-09-15 -- operator ruling: build the tie, blind A/B before anything lands

The operator ruled to BUILD the tie on a branch (`s/f0361-cadence-ties`) and hand him a BLIND
A/B before it lands. His ear decides; disposition stays `open` until his verdict.

**The doctrine conflict stays recorded, not resolved in code.** `realizer/spun_suspension.py`
(the spun downbeat suspension over a threaded support: re-struck, "the idiomatic realisation"
on a plucked keyboard) is deliberately UNTOUCHED -- a different figure. Only the cadence path is
routed through `tie_suspensions`. The A/B decides the doctrine FOR CADENCES; whichever way it
goes, the two producers then disagree on purpose or one follows the other in its own session.

### Analysis (settled before code)

**Which cadences carry a suspension.** Only a FINAL drawn from the family grammar. Every
interior slot is capped at the comma/light weights (`weight.yaml`, D017 loader guard), whose
gesture carries `suspension: false`. A retrieved running final (`continuous_flow` or a running
affect -- invention, duetto, sinfonia, prelude, every canon_engine genre) has
`suspension=None`; `canon` plans no cadence at all. So the template path with a suspension is
reached by the periodic dances (bourree, minuet, sarabande, hornpipe) and `prelude_arch` only.

**When `tie_suspensions` merges.** Three conditions, all read off the code: the soprano note
before the `_insert_suspension` split sits on the preparation pitch (after spelling), it is
contiguous, and the split onset is a strong beat by `theory.metre.is_strong_beat_onset`
(simple metre: sub-units 0, 2, 4...; compound: every dotted beat). Walking every suspendable
final template through that rule:

| template | 4/4 | 2/2 | 3/4 | 3/2 | 3/8 | 6/8 | 9/8 |
|---|---|---|---|---|---|---|---|
| `final_ninth` (6 -> 6 over V) | TIED | struck (weak half) | struck (beat 2) | struck | struck | TIED | TIED |
| `final_neighbour` + susp (1 -> 1) | TIED | struck | struck | struck | struck | TIED | TIED |
| `cadenza_finale` + susp | struck (prep 3 after 4) | struck | struck (beat 2) | struck | struck | TIED (3 -> 3) | struck |
| `cadenza_piana` + susp (4 -> 4) | struck (beat 2) | struck | struck | -- | -- | -- | struck |

"struck" = unchanged: either the preparation is a NEW pitch approached by step (composta,
finale 4/4, trillata -- an accented appoggiatura, not a suspension at all, so nothing to tie)
or the preparation lands on a beat the metre model calls weak. **The four periodic dances are
therefore NOT all affected: minuet and sarabande (3/4) and hornpipe (3/2) are predicted
byte-identical; bourree (4/4) and prelude_arch in 4/4, 6/8, 9/8 change.** (Triple-metre and
2/2 cadence leans stay re-struck because the shared tie only ties INTO a strong beat -- see
Outstanding question below.)

**Voice scope: the soprano only.** `_insert_suspension` writes the soprano line; the cadence
BASS lines deliberately re-strike the dominant on a strong beat (`cadenza_composta` 5-5,
`cadenza_doppia`'s doubled dominant, `cadenza_trillata`'s pulsing 5-5-5). Passing every voice
to `tie_suspensions` would merge those too, with or without a suspension -- a change the ruling
never named, and one that violates the tie's own premise (an equal-pitch strong-beat repeat IS
a suspension, true of the solver's lines, false of a template bass). So the tie is applied to
the soprano line, and only when `spec.suspension` is set.

**Ornament hazard.** `tie_suspensions` rebuilt the held note from five fields, dropping
`local_key` and `ornament`. Every existing caller ties before either field is set, so it never
bit; the cadence renderer is the first caller whose notes can carry an ornament sign at tie time
(`_assemble_notes` signs the cadential trill). The held note now keeps all its fields
(`dataclasses.replace`), and absorbing a note that carries a sign is refused (the sign would
silently vanish). Byte-identical for every existing caller.

### Prediction (written before implementing)

1. In a changed piece exactly ONE soprano note disappears -- the preparation re-struck at the
   final's dominant onset -- and the note before it lengthens by that duration. Every other note
   of the `.note` and `.mid` is byte-identical (the tie sits after spelling and before the R016
   assert, and nothing downstream reads the cadence's interior attacks: episodes see only the
   cadence's first/last verticals and boundary pitches, which do not move).
2. Repro, bourree C 2010: bar 17 `A4 (16, 1/2)` + `A4 (16.5, 1/4)` become one `A4 (16, 3/4)`,
   held from beat 1 through the bass move F2 -> G2 on beat 3; `G4` at 16.75 and `E4` at 17
   unchanged.
3. The checker credits the lean through the SUSPENSION branch of `_dissonance_justified`
   (the sounding note's onset precedes the dissonance) instead of the appoggiatura branch;
   `error_count` unchanged on every piece.
4. Byte-identical: every piece whose final is not one of the TIED cells above -- all minuets,
   sarabandes, hornpipes, every retrieved-final genre, every canon.
5. The `.human.mid` differs beyond the tie (humanisation consumes the note stream); not
   auditioned (WIP audition is the mechanical `.mid`).

### What was built (branch `s/f0361-cadence-ties`, uncommitted)

- `cadence/cadence_voice_geometry._tie_suspension` -- beside `_insert_suspension`, the producer
  it completes: when `spec.suspension` is set, the soprano line goes through
  `theory.harmony.tie_suspensions`; the other voices pass untouched. No second tie function.
- `cadence/cadence_render_pipeline.render_cadence` calls it after `_assemble_notes` (spelled
  notes, trill sign attached) and before `_assert_window` -- the same place the entry, episode and
  exordium renderers tie (after spelling, before R016).
- `theory/harmony_realise.tie_suspensions` -- the held note is lengthened with
  `dataclasses.replace` (keeps `local_key`, `ornament`), and absorbing a signed re-strike asserts.
- Tests: `tests/suspension_tie_test.py` (fields kept; signed re-strike refused; weak-beat repeat
  stays struck) and four `#0361` checks in `tests/cadence_renderer_test.py` (4/4 ninth held and
  credited as a suspension; must-rejects: 3/4 ninth stays struck, suspended composta keeps its
  bass G3 G3, an unsuspended template soprano repeat is never tied).
- Docs: `docs/Tier4_Specs/cadence_renderer.md` (Suspension insertion and tie -- the old claim
  that every template's preceding note sits on the preparation pitch was false: composta,
  trillata and the 4/4 finale prepare on a new pitch); `data/cadences/templates.yaml`
  (`final_neighbour`, `final_ninth` comments); `tie_suspensions` docstring (caller list);
  `tests/cadence_ninth_close_test.py` docstrings. 6/4 (drawn by no current genre) is a simple
  metre whose half-bar is strong, so it ties ninth, neighbour and finale too; the docs say so.
- NOT touched: `realizer/spun_suspension.py`, the checker, the planner, any template's notes.

### Seed survey on master (before composing the branch)

Read off master traces (`susp=`) and master `.note` files, all error-clean:
- bourree (4/4): C 2010 ninth, C 2011 neighbour 7-6, C 2013 ninth, Am 2012 ninth, Am 2013
  neighbour 7-6 -- each shows the equal-pitch pair at bar 17 beats 1 and 3 (TIED cell); C 2012
  piana (F4 F4 on beat 2) and C 2017 finale (prep E5 after F4) are struck cells; C 2016 aborts
  on master (#0362, pre-existing).
- prelude_arch: 92 seeds (C 1000-1091). Its finals carry a suspension ONLY when they draw
  `final_ninth` (neighbour/finale/piana never drew one -- the final's tension stays under 0.4),
  and its seed-drawn metre put those ninths in 3/4, 3/8 and 2/2 every time but one: C 1021,
  9/8 (A4 at bar 38 beat 1 re-struck on the second dotted beat over F2 -> G2). Blast radius on
  prelude_arch is therefore ~1 seed in 92.
- minuet C 1010/1011, sarabande C 1010/1011/1013, hornpipe C 1008-1011/1013 all carry a
  suspended final and all sit in struck cells (3/4, 3/2): the byte-identical controls.

### Confirmation (ONE compose of the branch, 18 pieces) -- every prediction held

Targeted tests first: 68 passed (`cadence_renderer_test`, `suspension_tie_test`,
`cadence_ninth_close_test`, `notation_ornament_test`, `cadence_family_test`, `rng_port_test`,
`subject_dcp_alteration_test`); lawcheck `--new-only` clean; M008 measured directly
(`cadence_voice_geometry` 60 statements, `harmony_realise` 34, `render_cadence` +1 statement in the
grandfathered pipeline module, now 80).

- **Changed, exactly as predicted (6):** `.note` differs by one merged note and nothing else.
  bourree C 2010 and C 2013 `A4 16 1/2 + A4 16.5 1/4 -> A4 16 3/4`; C 2011 `C5` likewise;
  Am 2012 `F4`; Am 2013 `A4`; prelude_arch C 1021 `A4 41.625 3/8 + A4 42 3/8 -> A4 41.625 3/4`
  (9/8, bar 38). The repro: bar 17's two A4s are one A4 held into the bass move, `G4` at 16.75
  unchanged.
- **Byte-identical `.note` AND `.mid` (12):** bourree C 2012 (piana), C 2014 (no susp), C 2017
  (finale); prelude_arch C 1004 (3/8 ninth), 1016 (3/4 ninth), 1026 (2/2 ninth); minuet C 1010
  (ninth), 1011 (neighbour 7-6); sarabande C 1010, 1011; hornpipe C 1009 (ninth), 1010
  (neighbour 7-6).
- **Checker:** errors 0 on all 18 both sides; warning counts identical. On bourree C 2010 the trace
  fault block is identical (the two pre-existing bar-18 warnings); the only trace deltas are the
  cadence span's note count (4 -> 3 in v0), the total (86 -> 85) and the dashboard scorer
  (smoothness, mean interval, tension_dtw) that one fewer note moves. The lean is now credited
  through `_justified_index`'s sustained branch (onset 16 < position 16.5).
- **Canons:** no collateral, by construction (retrieved finals / no cadences; `spec.suspension`
  is None, so `_tie_suspension` returns its input). No canon was composed or auditioned.

### Bob -> Chaz checkpoint (bourree C 2010, branch vs master)

Run inline by the session (no isolated evaluator was available to it), vocabularies kept apart.

BOB. Not broken -- different. In the master version the upper A is struck again at the instant the
bass steps up, so the clash arrives as a second blow from both hands at once. In the branch version
the A is held through the bass step and the clash forms under a sustained tone before the line
sighs down to G and settles on E; bar 17 becomes the only bar whose upper line broadens (long, short)
into the close instead of keeping the short-short-long treadmill of bars 13-16. Low confidence, it
needs imagined sound: on a plucked instrument the held A has decayed by the time the bass moves, so
the lean may be faint. Both versions share the same locked texture and the bass striking each root
twice in bars 13-16 -- the piece's real weakness, and identical in both.

CHAZ. Bob says the lean is struck in one, held in the other. Cause: `final_family.yaml` ninth close
(figure 9-8) -> `cadence_planner.build_cadence_spec` sets `suspension` -> `render_cadence` ->
`_insert_suspension` splits the degree-5 note; master emits the split pair, the branch merges it in
`cadence_voice_geometry._tie_suspension` (called after `_assemble_notes`). Bob says the held tone may
decay before the bass moves. Cause: no parameter models sustain; the `.mid` note-off is at 16.75 on
both sides and the Sforzando harpsichord ignores velocity -- no code lever, this is the ear gate.
Bob says bars 13-16 are locked. Cause: the periodic gait realisation upstream, byte-identical on both
sides; outside #0361.

### A/B delivered -- awaiting the operator's ear verdict

Delivered to `d:\downloads\serenda\f0361_tie_ab\`: five blind pairs (`piece_<tag>_x/y.mid`, the
master/branch assignment drawn at random per pair) and `listening_notes.txt` (the bar per pair, no
side revealed). Four bourree (C 2010 ninth, C 2011 neighbour, Am 2012 ninth, Am 2013 neighbour) and
prelude_arch C 1021 (9/8 ninth). Key: worktree `output\f0361-cadence-ties_ab_keys\key.md`.
Disposition stays `open` until the verdict.

### Outstanding question for the operator

If HELD wins, it wins only where the shared tie reaches: 4/4, 6/4, 6/8, 9/8. The minuet and
sarabande (3/4), hornpipe (3/2) and the 2/2 / 3/8 prelude_arch leans stay RE-STRUCK, because
`tie_suspensions` ties only into a beat `is_strong_beat_onset` accents and beat 2 of 3/4 is not one.
Holding those too is a separate decision (the metre model, or a cadence-owned rule) -- not built,
not proposed here. If RE-STRUCK wins, the branch is dropped and the renderer spec's corrected
description (composta/trillata/finale prepare on a new pitch) should still be kept.

## Resolution

**Operator, 2026-09-15: the blind A/B could not decide it** ("impossible to tell, many are dances, far
too simplistic to judge"). The difference is one held note at the lean into a close of a simple dance,
below what the ear separates at piece scale. **Ruled on principle instead: land the tie.** Every other
suspension producer (entry, episode, exordium, the statement realiser) already routes through the one
shared `theory.harmony.tie_suspensions`. Tying cadences too gives the system one suspension rule (A007),
and the checker then credits the lean through its suspension branch, which is what the cadence spec
calls the figure.

Landed as built on `s/f0361-cadence-ties` (see *What was built*):
- `cadence_voice_geometry._tie_suspension` ties the spelled soprano line whenever a suspension was drawn.
- `render_cadence` calls it before the R016 window check.
- `tie_suspensions` now keeps every field of the held note, and refuses to absorb a signed re-strike.
  Byte-identical for its existing callers: they stamp `local_key` only after the tie and set no ornament.
- Reach as measured: bourrée 4/4 finals drawing `final_ninth` or a suspended `final_neighbour`, and
  `prelude_arch` 1 seed in 92. Minuet, sarabande and hornpipe are unchanged.
- `realizer/spun_suspension.py` is untouched; its re-struck doctrine stays for the spun figure.
- Holding the weak-beat (3/4, 3/2, 2/2, 3/8) cadence leans is not built and not proposed.

Targeted tests 68 passed. Commit pending operator approval.
