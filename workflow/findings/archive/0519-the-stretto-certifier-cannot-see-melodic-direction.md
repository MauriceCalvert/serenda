---
id: 519
slug: the-stretto-certifier-cannot-see-melodic-direction
severity: high
disposition: implemented
scope: subject_generator.subject_checker_voices.build_voice_events and subject_checker_pitch._assign_octaves; subject_dcp_stretto_offsets (the caller that has the contour and does not pass it)
rules: []
blocked_by: []
---

# The stretto certifier realises a register-normalised line, so it cannot judge melodic motion

## Problem

`subject_checker_voices.build_voice_events` turns a subject's DEGREES into MIDI through
`subject_checker_pitch._assign_octaves`, which chooses each note's octave to keep the line inside a
14-semitone window, targeting the previous note:

```python
target: float = centre if i == 0 else float(prev_midi)
best_octave: int = _best_octave_for_target(..., register=register, target=target, ...)
```

The leader is realised in `CHECKER_LEAD_REGISTER` (60, 74), the follower in `CHECKER_CS_REGISTER`
(43, 57). When the line would leave its window the octave flips, and a diatonic step DOWN comes out
as a leap UP of ten or eleven semitones.

For the VERTICAL this is harmless and deliberate -- `evaluate_stretto_offset` compares
`interval_st % 12`, and an interval class is register-invariant, which the module docstring states
as the reason the convention is safe. **For MELODIC motion it is not harmless, and nothing in the
module says so.**

## Measured

Over the committed `4-4_1bar_bar_2v` frame's own rows, comparing each realised pair against the
row's `subject_pitch_levels` -- the composer's true, direction-preserving contour:

| | true diatonic step-downs | read as a step down in the realised MIDI | BROKEN |
|---|---|---|---|
| leader register (60, 74) | 777 | 730 | **47 (6.0%)** |
| follower register (43, 57) | 777 | 749 | **28 (3.6%)** |

And the two registers **disagree with each other on 75 of 3,925 note pairs (1.9%)**: the same two
notes of the same subject read as a step down in one voice and as a leap up in the other.

## Why it matters now

#0511's fix -- admit a strong-beat dissonance that is a prepared SUSPENSION (operator ruling
2026-09-21) -- needs exactly one melodic fact: does the suspended voice resolve DOWN BY STEP. On
this data that question cannot be answered. A suspension test built on the realised MIDI would be
wrong on 6% of the step-downs it judges and self-contradictory on 2% of them, and the direction of
the error is not even consistent between the two voices.

It is not only #0511. Any rule the certifier might want that reads CONTOUR rather than harmony --
a leap bound, an approach test, a resolution test -- is unavailable for the same reason, and would
be silently wrong rather than refused. The existing gates happen to be harmonic, which is why this
has never bitten.

## The fix, and what must be measured first

**The contour already exists and is already stored.** Every manifest row carries
`subject_pitch_levels`, the composer's diatonic contour, and `subject_dcp_stretto_offsets.
viable_stretto_offsets` is called by code that has it. The certifier is simply never given it:

```python
def viable_stretto_offsets(
    subject_degrees: list[int], subject_durations: list[Fraction],
    answer_degrees: list[int], answer_durations: list[Fraction], ...)
```

So the fix is to thread the pitch levels through to `build_voice_events` and realise the line on
its OWN contour instead of re-deriving one -- which also makes the realised line the line the
composer wrote, rather than a normalised stand-in for it.

**Measure the blast radius before writing it** (the lesson #0504 paid for twice this session: a
name-based grep missed a caller and the first compose died on it). `build_voice_events` is called
by the stretto scorer, the inversion-stretto scorer and the answer-stretto scorer at least; a SHAPE
search, not a name search, over every call site and every construction of the degree/duration pair.

**Then re-measure the verticals.** Realising on the true contour moves the MIDI, and although the
interval CLASS is register-invariant in principle, the `_assign_octaves` normalisation currently
guarantees both voices sit inside a fixed window. Prove the certified set is unchanged for every
committed row before changing anything, or the fix silently re-certifies the library.

## Repro

A committed row, `subject_Am_57_39` of `4-4_1bar_bar_2v`: degrees `[5, 4, 3, 2, 4, 3, 2, 1, 1, 1]`
over pitch levels `[0, -1, -2, -3, -1, -2, -3, -4, 3, 3]` -- a plain descending scale, every step
down by one level.

```
.venv\Scripts\python.exe -c "import sys; sys.path.insert(0,'src'); from fractions import Fraction as F; from subject_generator.subject_checker_voices import build_voice_events, CHECKER_LEAD_REGISTER as R; e=build_voice_events([5,4,3,2,4,3,2,1,1,1],[F(1,8)]*8+[F(1,8),F(1,8)],F(0),'Am',R); print([x.midi for x in e])"
```

Its third and fourth notes are levels -2 then -3, a step DOWN that the composer wrote. Realised in
the leader's register they come out **60 then 71, a leap UP of eleven semitones**, because level -3
falls out of the (60, 74) window and the octave flips. Any test asking "did this voice resolve down
by step" reads a descending scale as an ascending leap.

The whole-population numbers are in *Measured* above; this is one of the 47.

## Related

- #0511: the finding this blocks. Its ruling (suspension only) stands; this is the price.
- #0509: the same module's other blind spot -- it compares SEMITONE classes, so a chain of
  diatonic tenths is invisible. Both are the same root cause wearing two faces: the certifier
  works in a realised MIDI that is right about harmony and wrong about line.


## STATUS 2026-09-21 -- the alignment gate's TAIL clause is fixed, and it was the largest rejector

Measured gate-by-gate over the committed frames' own rows (`tools/probe_stretto_gate.py`,
verified against the live certifier on 8,000+ offsets with zero disagreements, its prize counts
reproducing each manifest's own `prize_count`):

| refusal | `4-4_1bar_bar_2v` (2,514 delays) | `4-4_2bar_bar_2v` (4,621 delays) |
|---|---|---|
| align: straddle | 693 (27.6%) | **3,091 (66.9%)** |
| align: past_last_onset | **1,532 (60.9%)** | 1,399 (30.3%) |
| parallel | 27 | 70 |
| strong dissonance | 99 | 50 |
| viable | 157 (6.2%) | **8 (0.17%)** |

`_follower_onsets_aligned` refused 88.5% and **97.2%** of all candidate delays before a single
vertical was judged, so every gate this cluster names saw at most 3% of them. The TAIL branch
(`nxt is None` -- a follower onset past the leader's LAST onset, refused although no attack
remains there to be straddled) was never the rule the gate's docstring stated, and it is now
relaxed by operator ruling. The straddle rule and the half-span bound are untouched.

Effect on the committed rows, no re-sweep: prizes **33 / 13 / 0 / 0 / 0 -> 94 / 48 / 4 / 1 / 1**
across the five frames. **Every 2-bar frame is off zero**, which is W7's founding problem.
Corroborated on the corpus: Bach's own duetto subjects went from 2 of 23 self-delays admitted to
14 of 23, and all three now admit one (`data/mined/duetti/stretto_alignment.yaml`).

The manifests are now STALE -- they record certified sets the old gate produced -- so a re-sweep
and promotion is owed, and that is ear-gated (blind Bob on the `.note`, then the operator's blind
ranking). Full analysis: `docs/Tier3_Design/algorithmic_fingerprints.md` section 4, W7.

## Operator ruling 2026-09-21

**FIX IT, AND ACCEPT RE-CERTIFICATION.** Thread the composer's true contour (each row's own
`subject_pitch_levels`) into the certifier so it reads the line the composer wrote instead of a
register-normalised stand-in that turns a diatonic step down into a leap up on 6% of them.

Why the cost is already paid: the library is being re-swept anyway after the tail-clause relax
(W7, master 6093bbd7), so the ear cost is paid ONCE rather than twice. Fold this into that
re-sweep.

REFUSED, so they are not re-proposed: "fix only if nothing moves" (one changed row would abandon
the fix and kill the suspension ruling with it), and dropping the 2026-09-21 suspension ruling.

Note for the session: measure the blast radius by SHAPE, not by name -- #0504 was bitten twice by a
name-based grep missing a caller -- and prove the certified set for every committed row before
changing anything.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.

## Resolution -- implemented (s/f0519-stretto)

**The certifier now realises each line on the line's OWN composed contour.** The register is a
SEAT for the head, not a window the line is folded into.

- `subject_checker_pitch` is rewritten around the system's own realiser
  (`theory.harmony_scale.degrees_to_midi_with_octave`, the one the subject demo already SOUNDS):
  `seat_octave` places the head in the reference register nearest its centre -- the old `i == 0`
  rule, byte-for-byte, so no head moves -- and the contour places every other note. The
  window-fitting `_assign_octaves` / `_best_octave_for_target` and the duplicated `_parse_key` /
  `_degree_and_octave_to_midi` are gone; the module shrank from 126 lines to 33 statements.
- `pitch_levels` is a REQUIRED parameter of `build_voice_events`, `evaluate_stretto_offset`,
  `viable_stretto_offsets` and `viable_inversion_stretto_offsets` -- no default, so a caller
  cannot silently get a re-derived line. Every call site supplies the composed contour: the
  sweep and the richness rank from the pair, the answer's from
  `theory.harmony_degrees.answer_pitch_levels` (its documented single source of truth, #0056),
  the mirror's from `melodic_inversion`'s second return value, which two callers were discarding.
- `diatonic_positions` is added beside it: the line's absolute diatonic positions on the same
  seat. That is the unit #0509 needs and the semitone class cannot provide.

### The blast radius, measured not reasoned (the shape search this finding demanded)

`build_voice_events` has exactly three callers (`subject_dcp_stretto`, `tools/probe_stretto_gate`,
`tests/subject_checker_test`) and `subject_checker_pitch` exactly one. The offset walkers add
`subject_dcp_search`, `subject_dcp_stretto_rank`, `src/midi/subject_demo` and the probe.
**The compose path is not among them**: `pair_from_survivor` reads `stretto_offsets` /
`inversion_stretto_offsets` off the manifest ROW, so the certifier runs at SWEEP time only. No
composed piece changes until a re-sweep. Confirming compose (duetto C seed 1000): 48 bars, 819
notes, **0 errors**, 3 warnings -- the pre-existing seat-repeat / chord_not_stated set.

### The verticals: PREDICTED invariant, and they are

Every set the verdict reads -- `INVERTIBLE_CONSONANCE_ST` {0,3,4,8,9}, `WEAK_CONSONANCE_ST`
{0,3,4,5,7,8,9}, `_SEMITONE_ST` {1,11}, the tritone {6} -- is closed under `c -> 12 - c`. An
octave displacement of either voice maps a realised class to itself or its inversion, so the
CONSONANCE half of the gate cannot move. `PERFECT_INTERVALS_MOD12` {0,7} is NOT closed, and
`detect_parallel_faults` reads melodic direction off consecutive MIDI -- so the prediction was
that the parallel gate is the ONLY gate whose verdict can change.

Measured over all six committed frames, 36,284 candidate delays, 18 passes
(`tools/probe_stretto_gate.py`, re-verified against the live certifier at **0 disagreements**):
in **every one of the 18 passes** the rise in `parallel` refusals is exactly equal to the fall in
every other reason combined. Nothing else moved by a single offset.

| | parallel refusals | |
|---|---|---|
| total over all frames and passes | 8,889 | **9,474 (+585, +6.6%)** |

So the fold was HIDING real parallels more often than inventing false ones, and the gate is now
stricter. Certified sets, re-derived over the committed rows (the manifests on disk are NOT
touched):

| frame | self-stretto rows | mirror rows | prizes |
|---|---|---|---|
| `4-4_1bar_bar_2v` | 146 -> 138 | 307 -> 299 | 94 -> 92 |
| `4-4_1bar_bar_2v_line` | 99 -> 104 | 304 -> 292 | 48 -> 43 |
| `4-4_1bar_bar_3v` | 112 -> 105 | 236 -> 226 | 72 -> 70 |
| `4-4_2bar_bar_2v` | 12 -> 13 | 94 -> 81 | 4 -> 3 |
| `4-4_2bar_bar_2v_line` | 12 -> 11 | 76 -> 71 | **1 -> 0** |
| `4-4_2bar_bar_3v` | 4 -> 6 | 37 -> 33 | **1 -> 0** |

**The re-sweep and promotion this compounds is NOT done here and is ear-gated** -- it was already
owed from W7 (the manifests record the pre-W7 gate's certified sets) and it now owes this too.
Two 2-bar frames lose their only prize to real parallel motion the old reading could not see,
which is a result about the MATERIAL, not a reason to loosen the gate.

### Falsifiable fixtures shipped

`tests/subject_checker_test.py`: this finding's own repro (a descending Am scale must descend --
it used to read 60 then 71, a leap UP of eleven semitones); **rejects** a (degree, pitch_level)
pair describing two different lines; **rejects** levels not anchored on their own head; and the
diatonic-vs-semitone reading of one parallel-tenth chain (constant 16 diatonic, 27/27/28
semitones). `tests/subject_dcp_plumbing_test.py`: every consonance set is closed under
`c -> 12 - c` (adding the perfect fourth without its inversion fails it), and the direction
`detect_parallel_faults` consumes is the composed one.

### What this left divergent, measured after the fact (2026-09-21)

The Resolution above says "no composed piece changes until a re-sweep", which is true and is not
the whole story. **The committed library and the certifier now disagree, and the composer is still
handed the library's side.**

Measured on master by an independent audit, classified with `probe_stretto_gate.classify_offset`:
**49 recorded offsets would now be refused by the certifier, against 0 before this drain.** The
attribution splits, and the larger half is this finding's:

| cause | offsets refused |
|---|---|
| `parallel` -- THIS finding's contour change | **29** |
| `lockstep` -- #0509's fault | 20 |

By frame: `4-4_1bar_bar_2v` 25 refused over 25 rows that lose their stretto entirely,
`4-4_1bar_bar_3v` 17/17, `4-4_1bar_bar_2v_line` 7/7; the three 2-bar frames 0. All six
`subject_prizes.yaml` last changed at `fd28ee68` (2026-09-17), before any of this. Three invention
prizes are affected at delay 1/4: `prize_Am_71_05`, `prize_C_83_08`, `prize_C_29_26`.

This is the expected consequence of the operator's own ruling -- he ruled FIX IT AND ACCEPT
RE-CERTIFICATION, and named "fix only if nothing moves" as REFUSED -- so it is a debt, not a
regression to undo. The debt is tracked in #0496, #0497, #0500, #0509 and #0511, and the re-sweep
is ear-gated. It is recorded HERE because a reader of this Resolution alone would not have known
the library was left divergent by it.

The opposite direction (offsets now viable but unrecorded) is **254**, against 275 before the
drain -- pre-existing and slightly improved, not introduced here.

### One correction to the follow-up commit's message

`622586c1` states that `b716cb29 already dropped 519 from #0511's blocked_by`. That object is not
reachable from master; the edit that actually landed is in **`911f170d`**. The outcome is right --
#0511 is unblocked -- but the sha credited is wrong and cannot be corrected in place, so it is
corrected here.

### Correction to the divergence count above: it is 98, not 49 (2026-09-21)

The figure of **49** recorded above counted the SELF-stretto half only. Re-measured against the
live certifier while closing #0509 and #0511: the certifier refuses **98 of the 406 recorded
offsets**. The self half is exactly 49 and reproduces the audit's number, so the audit was right
about what it measured -- but `entry_planner_mirror` reads the MIRROR offsets too, and those were
never counted.

So the committed library's divergence from the certifier is twice what this Resolution first
stated, and the re-sweep debt is correspondingly larger. The debt itself is unchanged in kind and
still tracked in #0496, #0497, #0500, #0509 and #0511; the re-sweep remains ear-gated and is not
a code session's to promote.

One further correction, to this finding's own reasoning rather than its count: its correction 3
assumed "the leader is always the upper voice, by register construction". **That assumption became
false with this very change** -- measured, the follower sounds above the leader at **164 of 12,878
strong-beat points**. Orientation is now read from the realised MIDI per point, and
`tools/probe_stretto_gate.py`, which had restated the same wrong assumption in three modelled
variants, imports the live predicate instead.
