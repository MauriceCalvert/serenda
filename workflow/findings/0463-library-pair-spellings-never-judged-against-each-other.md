---
id: 463
slug: library-pair-spellings-never-judged-against-each-other
severity: medium
disposition: implemented
scope: subject_generator.subject_dcp_statement_gate, counterpoint.certify, the constructed countersubject (sg line frame), data/counterpoint/subjects
rules: [R014, D010]
blocked_by: []
---

# A library pair's stored subject and countersubject spellings are never judged against each other

## Problem

Every subject library row stores per-voice alterations (`subject_alteration`, `cs_alteration`: the raised
leading tone and the melodic-minor 6th). The pair gates realise those alterations
(`subject_dcp_statement_gate.realise_statement_notes`, `counterpoint.certify._derived_faults`), but they judge the
realised pair only on `PAIR_GATE_HARD_KINDS` (parallels, range, literal repeat, masked resolution, exposed 2nd over a
sustain, unprepared dissonance), through `check_piece` with **no harmonic grid**. The false relation (`cross_relation`)
needs a grid, isn't in the hard set, and `unwarranted_chromatic` is excluded outright (`TWO_VOICE_NON_ERROR_KINDS`:
"an abstract pair realises in one key"). So a pair whose countersubject raises a degree that the subject sounds
natural in the same bar, or at the same moment, is certified and promoted.

## Repro (committed data, no compose)

`4-4_1bar_bar_2v_line/subject_prizes.yaml`, row `subject_Am_2_206` (the subject every seed-1000 minor invention drew):

- subject degrees `1 2 3 4 5 6 2 5`, no alteration: the natural 6th (F in A minor) sounds at 5/8 to 3/4 of the bar;
- countersubject degrees `6 5 6 7 3 4 3`, `cs_alteration [0, 0, 1, 1, 0, 0, 0]`: the RAISED 6th (F#) sounds at 1/2 to
  3/4 of the bar.

The canonical statement sounds F against F# at the same time (beat 3.5), a diminished octave. The gate passes it,
because the moving voice's weak-eighth dissonance is legal and nothing reads the chromatic relation.

Reading the three committed 1-bar frames' YAML (minor rows only; a cross relation = the same degree with different
alterations in the two voices within the bar, which is one slot on these frames):

| frame | span | minor rows | cross relation in the bar | at the same moment |
|---|---|---|---|---|
| `4-4_1bar_bar_2v` | subjects | 250 | 93 | 5 |
| `4-4_1bar_bar_2v` | prizes | 38 | 12 | 0 |
| `4-4_1bar_bar_2v_line` | subjects | 228 | 71 | 15 |
| `4-4_1bar_bar_2v_line` | prizes | 25 | 7 | 0 |
| `4-4_1bar_bar_3v` | subjects | 147 | 54 | 3 |
| `4-4_1bar_bar_3v` | prizes | 14 | 4 | 0 |

(The 3-voice count reads subject against CS1 only.)

## Where it sounds

The build that baked the stored spellings into every restatement (#0462 §3.2, dropped) sounded this pair's clash at
every development and peroration entry of the D-minor invention (bars 3, 6, 12, 15, 30, 33, beat 3.5). Blind Bob
heard it. On master the restatements are spelled from the grid, one mode per slot, so they don't sound it. The stored
spellings still sound in the exposition, where the countersubject plays against the answer. Whether any listed row
sounds its cross relation there on master hasn't been measured.

The piece checker was blind to it as well. That was fixed on `s/sg-pair-spelling-blind` (2026-09-16):
`cross_relation` now reads the melodic-minor 6th (`grid_harmony_warrant.licit_raise_of`) and a raise in either voice.
So a compose that sounds one of these pairs reports it now, as a warning.

## What Bach does (measured 2026-09-16, answers question 1)

Over the 54 P1 exposition windows of #0436's countersubject mine (canonical.db; the countersubject is voice A after
the answer enters, judged against the answer; letters read in the C/A-minor transposition with sharp spelling), the
countersubject and answer spell one letter two ways:

| mode | windows | within the bar | at the same moment |
|---|---|---|---|
| minor | 23 | 8 (35%) | 1 (BWV 869, the chromatic B-minor fugue) |
| major | 31 | 5 | 1 (BWV 873, whose catalogue key is wrong, #0405) |

So the in-bar cross relation is Bach's ordinary practice (35% of minor windows, the library's own rate) and must
not be refused. The same-moment clash is rare, and it appears in a deliberately chromatic subject. Refuse the
same-moment clash only: the 23 same-moment listed rows. Script: `measure_cs_cross_relation.py`, in the main checkout's
`output\pruned_worktrees\f0438-construction-asserts\f0463\` beside its dependency.

## Open questions for the session

1. **What Bach does.** ANSWERED above. Measure the invention subject/countersubject pairs (data/mined first): does a melodic-minor
   line in one voice sound its raised 6th or 7th against the natural in the other within the bar, or at the same
   moment? Answer that before choosing between refusing the same-moment clash only and refusing the whole bar.
2. **Where the refusal lives.** The generators should prevent this at source (D010): the constructed countersubject's
   speller (`theory.leading_tone`) should not raise a degree the subject sounds natural against. The gate is only
   the proof, and it needs a fixture it must reject (`subject_Am_2_206`'s lines).
3. **The library.** Re-sweep and promote the affected frames, which needs the operator. Or, if Bach's measurement
   allows the in-bar cross relation, refuse only the same-moment rows.

## Resolution (2026-09-17, branch `s/sg-pair-spelling-blind`, with the tonal-answer correction)

**What landed.** Per Bach's measurement, only the SAME-MOMENT clash is refused: one letter, two spellings, sounding
together.
- `counterpoint.false_relation.simultaneous_false_relations` finds it on a realised pair: two voices overlapping in
  time on one diatonic degree in two pitch classes. It is grid-free, because a library pair realises in one key.
- It judges the two places the stored spellings SOUND:
  - `subject_dcp_statement_gate.statement_pair_faults`, the statement in the home key. The CS1-CS2 and S-CS2
    triple pairs reach it through the same function.
  - `counterpoint.certify.answer_profile`, the exposition's second entry.
- It is NOT in `certify._derived_faults`. A derivative at the tenth or twelfth drops the shifted countersubject's
  alteration, so the detector heard clashes that never sound: the first sweep with it there cut invertible-at-the-tenth
  from 3861 to 3629. The piece spells restatements from its grid, one mode per slot.

**Why not at source in the constructed countersubject (D010).** It was built there first, as an envelope veto, and
measured, then withdrawn.
- A note's minor spelling is only final once its successor is placed, so the walk vetoed candidates on a provisional
  raise.
- Every refusal re-routes the composer's shared draws: 207 of 511 line-frame countersubjects changed where about 15
  rows clashed.
- Invention refusals rose from 1 to 4 of 18 minor seeds (Am/Dm/Gm x 1000-1005), from episodes that no longer found
  a certified path.
- The statement gate already judges every constructed pair (`evaluate_pair` -> `_statement_clean`), so a clashing
  pair is dropped and its subject keeps its next constructed countersubject. `cs_build_envelope`'s docstring records
  this.

**Library re-swept and promoted.** All three 1-bar frames, the same chain as the tonal-answer sweep.
- **Invertible frame:** 3912 -> 3908 invertible; tenth 3861 -> 3851, twelfth 3881 -> 3875; grails 33 unchanged.
- **Line frame:** 22 of 515 rows changed countersubject, 21 minor and one major (the answer's own accidental
  against the countersubject). `subject_Am_2_206` is among them. The subjects and pairs collected (95736) are
  unchanged, and grails stay at 16.
- **Triple frame:** 292 -> 288 admitted.

**Verified.**
- `tests/pair_false_relation_test.py`: the row's own lines are refused, and the same lines spelled natural pass.
  An in-bar false relation that does not sound together also passes.
- Targeted gate, library and answer tests are green, 538. `exordium_recipe_test`'s fixture declared a tonal answer
  for a head with no dominant, which the tonal-answer rule now refuses; the fixture is corrected to real.
- Invention Am/Dm/Gm x seeds 1000-1005, before and after: seeds 1001-1005 are identical. Seed 1000 is error-clean in
  all three keys with no cross relation (1-2 each before), and nothing new is refused. Gm/1005's episode refusal and
  the 1-error seeds 1003-1005 are unchanged and not this change's.
