---
id: 399
slug: checker-has-no-final-sonority-check
severity: medium
disposition: implemented
scope: checker
rules: [E007, E010]
blocked_by: []
---

## Problem

No piece-checker rule judges the final sonority. #0387's master bug ended sarabande Am/1022 on a bare
fourth (D5 over A2), and the checker reported 0 errors and 0 warnings. E010 therefore let an
unresolved ending through its gate.

#0387 added a render-time postcondition, `cadence_voice_geometry._assert_drawn_third`. It covers only
a close that drew a `third_quality` (a tenth close) on the cadence render path. It does not cover:

- retrieved finals, octave closes and open closes;
- the canon and weave closes;
- any later stage that moves a final note.

Nothing reads the finished surface's last sonority.

## Repro

Verified 2026-09-15 on `33f7155e`:

1. Compose (with the BLAS caps):
   `.venv\Scripts\python.exe tools\compose.py --genre sarabande --home-key Am --seed 1022 --no-pdf --out <dir>`
   Result: 24 bars, 0 errors, 0 warnings, ending C#5 over A2.
2. Copy `sarabande_Am_1022.note`, and in the copy change the last soprano row
   `17.25,73,0.75,0,24,1.00,C#5` to `17.25,74,0.75,0,24,1.00,D5`.
3. Run `.venv\Scripts\python.exe tools\check_piece_cli.py <copy>`.
   Result: `0 hard fault(s)`.

The CLI passes no harmonic grid. The driver path, which does, also reported 0 errors on the original
bug (#0387's repro).

## Fix sketch

A `final_sonority` fault, in its own module (for example `checker/piece_checker_final.py`).

**The sonority.** Take the notes sounding at the piece's last onset, held notes included. Read each
voice as its line (`theory.voice_line`), so a double-stop counts once, by its head. The lowest pitch
is the bass.

**The rule.**
- With a grid, the bass sits on the final slot's root.
- Every upper pitch is a unison/octave, a fifth, or a third (either quality, so a Picardy third
  holds) above the bass, compound intervals included.
- A fourth, sixth, second, seventh or tritone is refused.

**Corpus first.** Run the rule over real Bach through `analysis.proof.corpus_check`, as
`checker_bach_calibration.md` did, and count the movements it would refuse. Internal movements that
end on a half close, or on a bare octave, will show where the rule must bend.

**Tier.** An operator ruling: an error joins the E010 gate.

**Scope.** Piece level only. The two-voice gates (`certify_slice`, `counterpoint.certify`,
`subject_dcp_statement_gate`) call `check_piece` on fragments whose last note is not a close, so the
kind must stay out of them. Put it in the non-error set for those gates, or use a call-site flag;
never infer "is this a fragment" from the notes.

**Must-reject fixtures:**
- a bare fourth over the tonic bass (D5 over A2);
- a sixth above the bass (F5 over A2);
- a seventh (G5 over A2);
- a final bass off the root (C3 under A4).

**Holds:**
- an octave (A4/A2);
- a major tenth (C#5/A2) and a minor tenth (C5/A2);
- a fifth (E5/A2);
- a three-voice root triad;
- a final soprano that re-attacks over a held bass.

## The corpus calibration: design and predictions (written BEFORE it runs, 2026-09-16)

`output\f0399_measure\measure_final_sonority.py`. Slice: every canonical movement with at most 2
actuators (the texture the engine composes), through the sanctioned readers -- `select_movements`,
`partition_barrable`, `corpus_check.movement_notes`.

**What is NOT measured, stated first.** The rule's FIRST clause -- "with a grid, the bass sits on the
final slot's root" -- is not measurable on Bach at all. The harmonic grid is a planned engine
artefact and, as `analysis.proof.corpus_check` puts it, "Bach's did not survive him". Only the
INTERVALS above the bass can be calibrated here, so even a clean result does not validate the whole
rule; the root clause needs its own justification.

**The reading is the COLLAPSED stream, and that matters for this rule specifically.** The corpus
writes a trill as twenty-one alternating semiquavers. Uncollapsed, a movement ending in a trill would
read as its last semiquaver -- often the upper auxiliary -- which is not the sonority the music ends
on. `ornament_collapse` re-encodes such a run as one note at the run's onset, pitched at the
alternation's main note, which is the right reading of a final. A run it refuses to name passes
through untouched, so those movements are counted and printed rather than silently trusted.

**Exclusions, each counted:** unbarred movements (the rule needs no bars, but `movement_grid` refuses
them); multi-metre movements (`movement_notes` takes one metre and asserts otherwise -- pre-filtered
by query, since L001 forbids catching it); double-stopped movements (`simultaneity_refusal`).

**One sketch detail I am deliberately NOT following.** The sketch says to read each voice through
`theory.voice_line` "so a double-stop counts once, by its head" -- but `_chord_head` takes the LOWEST
member. On a FINAL sonority that would discard exactly the upper chord members that make an ending
complete: a two-voice piece closing with a double-stopped third would read as a bare note. Such
movements are refused whole here instead (they cannot enter the engine's note domain anyway), and
the head convention is flagged as a question the rule's author must answer before coding it.

**Predictions.**
- P1 **the headline, two-sided.** The rule refuses between 0% and 10% of judged movements. Above 10%
  it is over-strict for Bach and the finding's own "must bend" clause becomes the main result.
- P2 the ADMITTED classes dominate: unison/octave, third and fifth together are at least 90% of all
  upper pitches measured.
- P3 at least 5% of measured movements end with ONE pitch sounding -- a voice has already fallen
  silent -- and the rule must explicitly admit those rather than refuse them for having no interval.
- P4 the MAJOR third outnumbers the minor third above the bass (major-key finals plus the Picardy
  third).
- P5 **the falsifier.** If P1 misses, the rule as sketched cannot join the E010 gate, and the next
  step is to characterise WHICH endings it refuses -- half closes, open fifths, unresolved
  suspensions -- before any code is written. A refusal rate above 10% is a hard stop on the fix, not
  a threshold to tune.

Each is two-sided or names what would refute it, in reply to the same day's lesson from #0389's P5
and #0377's P1/P2: a prediction that cannot come out false measures nothing.

## The calibration RESULT (2026-09-16) -- P1 holds, but on a biased subset

Slice: 318 canonical movements with at most 2 actuators. **Excluded and counted: 33 unbarred, 2
multi-metre, 159 double-stopped.** 124 measured.

| | |
|---|---|
| movements judged (2+ pitches sounding at the end) | 96 |
| movements the rule would REFUSE | **7 (7.3%)** |
| movements ending on ONE pitch | 28 (22.6%) |
| movements carrying an uncollapsed ornament run | 42 |

Interval above the bass, over 96 upper pitches: unison/octave 87.5%, minor third 2.1%, major third
2.1%, fifth 1.0% (**admitted: 92.7%**); fourth 2.1%, major seventh 2.1%, major second 1.0%, minor
sixth 1.0%, major sixth 1.0% (refused: 7.3%).

The seven the rule would refuse: BWV 1075/1 canon (minor sixth), BWV 1080/22 canon (major second),
BWV 814/1 allemande (major sixth), BWV 815/4 gavotte and 815/5 air (major seventh), BWV 825/4
sarabande and BWV 897/1 prelude (fourth).

- **P1 HELD** -- 7.3%, inside the 0-10% band. The rule as sketched is not over-strict for Bach on
  this population, and the "must bend" clause is not triggered.
- **P2 HELD** (92.7% admitted), but weakly: unison/octave alone is 87.5% of it.
- **P3 HELD, and by a wide margin** -- 22.6% against a predicted 5%. More than a fifth of movements
  end with one voice already silent. The rule MUST admit these explicitly; a rule that demanded an
  interval would refuse a quarter of Bach outright.
- **P4 FAILED.** Major and minor thirds tie at 2 each. The prediction that major-key finals and the
  Picardy third would make the major third dominant is simply wrong at this sample size -- there are
  only four thirds in the whole population, which is itself the interesting number.
- P5 did not fire.

**The result is weaker than 7.3% makes it look, and this is the part that matters.**

1. **159 of 285 barrable movements -- more than half the slice -- were refused as double-stopped.**
   That is not a footnote. A final chord is exactly where a keyboard hand plays two notes at once, so
   the refusal is CORRELATED WITH THE THING BEING MEASURED: the excluded movements are
   disproportionately the ones with full-triad endings. What survived is the thin-textured tail, which
   is why unison/octave is 87.5% of all upper pitches and why only four thirds appear in 96 movements.
   The 7.3% is a refusal rate over a biased subset, not over Bach's finals.
2. **42 of 124 measured movements carry an uncollapsed ornament run**, so a third of the population may
   still hold raw ornament notes at the end -- the precise misreading the collapse exists to prevent.
   Whether any of those runs sits at the FINAL onset is not measured here.

**So P1 holding is not a green light.** Before this rule is coded, the double-stop exclusion has to be
addressed, because it removes the population the rule is really about. `theory.voice_line` is the
sketch's own answer and it does not work here: `_chord_head` takes the LOWEST member, which on a final
sonority discards the upper chord members that make the ending complete. The honest options are to
read the final sonority from ALL sounding pitches (not per-voice lines), or to measure the finals
directly from the corpus rather than through the engine's note domain. Either is a design decision for
whoever codes it, and it should be made before the tier ruling, not after.

## Why its own session

It adds a checker rule and a gate tier. That needs a Bach measurement of real finals, an operator
ruling on the tier, and wiring that stays out of the fragment gates.

## RE-MEASURED without the double-stop bias (2026-09-20): the rule survives, and P4 flips

The section above ends "before this rule is coded, the double-stop exclusion has to be addressed,
because it removes the population the rule is really about", and names the first honest option:
read the final sonority from ALL sounding pitches rather than per-voice lines. That is done.

`tools/mine_final_sonority.py --db <canonical.db> --max-actuators 2`, census
`src/analysis/harmony/final_sonority.py`, artefact `data/mined/_corpus/final_sonority.yaml`. The
sonority is every pitch sounding across the movement's latest onset, held notes included,
deduplicated, lowest taken as the bass. **No voice model is involved at all** -- which pitches sound
at an onset is a corpus fact, and the engine's `Note.voice` monophony (with the refusal that
enforces it) belongs to running `check_piece` over Bach, not to looking at a last chord. A double
stop is now two chord members instead of a reason to discard the movement.

| | 2026-09-16, per-voice lines | **2026-09-20, all sounding pitches** |
|---|---|---|
| movements measured | 124 | **312** |
| excluded as double-stopped | **159** | **0** |
| judged (2+ pitches at the end) | 96 | 249 |
| **refused** | 7 (**7.3%**) | 16 (**6.4%**) |
| ending on ONE pitch | 22.6% | 20.2% |
| admitted class share | 92.7% | **96.0%** |
| unison/octave share of upper pitches | **87.5%** | **54.7%** |
| minor third / major third | 2 / 2 | **30 / 68** |
| fifth | 1 | **77** |

**The bias was exactly what the finding predicted, and it was large.** Restoring the double-stopped
movements multiplies the thirds by twenty-five and the fifths by seventy-seven, and drops
unison/octave from 87.5% of all upper pitches to 54.7%. The excluded movements really were the ones
with full-triad endings.

**P4 flips from FAILED to HELD.** On the biased subset major and minor thirds tied at 2 each and the
prediction was recorded as simply wrong. Unbiased, the major third outnumbers the minor 68 to 30 --
major-key finals plus the Picardy third, as predicted. A prediction that failed only because of a
known bias, and holds once the bias is removed, is the strongest evidence available that this
population is the right one.

- **P1 HOLDS** at 6.4%, inside the 0-10% band, now on a population 2.5x the size and without the
  correlated exclusion. The "must bend" clause is not triggered.
- **P2 HOLDS** at 96.0% admitted, and no longer carried by unison/octave alone.
- **P3 HOLDS** at 20.2%. The rule MUST admit a single-pitch ending explicitly.

Refusals by interval, over 249 judged movements: major sixth 5, minor sixth 5, fourth 4, major
seventh 2, major second 1. No tritone and no minor seventh at all.

### The remaining caveat, and its control

169 of the 312 carry an ornament run the collapse pass declined to name, and whether such a run sits
at the FINAL onset is not measured. So the artefact reports the same shares over the 143 movements
with no unnamed run: **refused 6.0%, admitted class share 95.4%** against the headline 6.4% and
96.0%. The caveat is real and it is not what decides the rate.

### What is still owed before this is coded

Unchanged, and now the only blockers:

1. **The tier ruling** (operator): an error joins the E010 gate, a warning does not.
2. **The rule's FIRST clause is still unmeasurable** -- "with a grid, the bass sits on the final
   slot's root" reads a planned artefact, and Bach's did not survive him. It needs its own
   justification, not this measurement.
3. **The wiring** must keep the kind out of the fragment gates (`certify_slice`,
   `counterpoint.certify`, `subject_dcp_statement_gate`), which call `check_piece` on spans whose
   last note is not a close -- by call-site flag or non-error set, never by inferring "is this a
   fragment" from the notes.

The sketch's `theory.voice_line` suggestion should be dropped when it is coded: `_chord_head` takes
the LOWEST member, which on a final sonority discards exactly the upper chord members that make an
ending complete. Read the pitches, as this census does.

**No ratio here is a target** (operator, 2026-09-19).

## Resolution (2026-09-21) -- the interval clause, an E010 error, and it fires on nothing we write

Operator tier ruling 2026-09-21: **an error, joining the E010 gate.**

`src/checker/piece_checker_final.py` (23 SLOC). Every pitch sounding across the piece's latest
onset, held notes included, deduplicated, lowest taken as the bass; each upper pitch must be a
unison/octave, third (either quality) or fifth above it, compounds included. Wired unconditionally
into `check_piece`.

**Only the INTERVAL clause is implemented, deliberately.** The rule's other half -- with a grid the
bass sits on the final slot's root -- reads a planned artefact, Bach's grid did not survive him, and
this finding's own calibration section says it "needs its own justification". It is not written, and
the module says so. It is not missed: the sketch's own example of a bass off the root (C3 under A4)
is refused by the interval clause anyway, as a major sixth.

**The tier wiring needs no flag.** `final_sonority` joins `PIECE_ERROR_KINDS` and is deliberately
ABSENT from `TWO_VOICE_HARD_ERROR_KINDS`, which is a separate local literal for exactly this reason
("make them separate", operator 2026-08-28). The two-voice subject and seat gates filter by kind,
so a fragment whose last note is not a close never sees the fault -- and nothing infers "is this a
fragment" from the notes, which the finding forbids.

> **CORRECTION, 2026-09-21 (same day).** That paragraph enumerated the fragment gates BY HAND and
> the enumeration was incomplete, because it holds only for a gate filtering by an ALLOW-list. The
> ENTRY realisation gate (`planner.entry_planner_build._search_anchor_grid`) is a fragment gate too
> -- it calls `check_piece` on a two-bar entry -- and it filters by a DENY-list, so it DID see the
> fault. Errors are the first term of its ranking key, so a phantom ending error outranked every
> real quality term: it broke #0050's stretto re-delay
> (`formal_planner_test.check_irreducible_stretto_parallel_redelays_or_surfaces`), keeping a
> canonical delay that parallels over a parallel-free re-delay. Fixed by making the rule
> EXECUTABLE rather than enumerated -- `common.constants_piece.PIECE_ENDING_SCOPED_KINDS`, read by
> the entry gate -- so the next fragment gate cannot miss it. Nothing infers "is this a fragment"
> from the notes; the gate knows what it is holding.

**The admitted set is SHARED with the census that calibrated it.**
`common.constants.PIECE_FINAL_SONORITY_CLASSES` is read by both `piece_checker_final` and
`analysis.harmony.final_sonority`, so the rule and its Bach measurement cannot drift apart. The
mined artefact is byte-identical after the change, which is the proof they agree.

**The sketch's `theory.voice_line` suggestion is dropped**, as the calibration said it must be:
`_chord_head` takes the LOWEST member of a double stop, which on a final sonority discards exactly
the upper chord members that make an ending complete.

### What it costs us: nothing today

Swept over invention, duetto, sinfonia, prelude, minuet and sarabande x C x seeds 1000-1003 -- 24
pieces, six genres:

| | |
|---|---|
| pieces with a `final_sonority` error | **0** |
| total errors across the sweep | 1 (a sarabande, a different kind) |

Verified POSITIVELY rather than by absence: each piece's realised final sonority was read back and
judged, and every one is admitted. So the gate would have caught #0387 and refuses nothing we write
now -- which is what a floor should do.

> **CORRECTION, 2026-09-21 (same day).** It did cost something, and this sweep could not see it: it
> counted the fault at the PIECE level, where it was 0, while the damage was inside the entry
> realisation gate's candidate RANKING (see the correction above). The kind never reached a piece's
> error count, which is precisely why nothing caught it -- the only visible symptom was a red
> `formal_planner_test` and a `parallel_perfect` warning on the chosen surface.

### One observation, recorded not actioned

Our finals against Bach's, by interval above the bass:

| | unison/octave | major 3rd | minor 3rd | fifth |
|---|---|---|---|---|
| ours (24 pieces) | **75%** | 21% | 0% | 4% |
| Bach (312 movements) | 55% | 16% | 7% | 18% |

We close octave-heavier than Bach and almost never on a fifth, and no close is a minor third. That
is a colour difference, not a fault, and it is nobody's error today -- recorded here because the
measurement was in hand, not as work.

### Also fixed at this gate

`tests/final_coverage_test.py` was RED on master: `draw_retrieved_final` gained `tonic_pc` and
`compasses` in #0481's close fix and the test was never updated. It now passes a full-MIDI compass
per voice and says why -- `final_coverage.final_drawable` is deliberately compass-BLIND (it asks
whether the VOCABULARY holds a final), so the two agree exactly when the compass does not bite, and
making it inert keeps the test measuring what the predicate models.
