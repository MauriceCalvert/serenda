---
id: 511
slug: the-stretto-certifier-refuses-every-suspension
severity: high
disposition: implemented
scope: subject_generator.subject_dcp_stretto._check_verdict (the strong-beat gate); every certified stretto and mirror-stretto offset in every frame; the duetto's peroration, the fugue when it ships
rules: []
blocked_by: []
---

# No certified stretto can contain a suspension, because the strong-beat gate rejects the offset

## Problem

Blind Bob has now refused four duetti in a row for one thing, in four different sets of words.

> **No suspension is possible, because there is no dissonance to prepare.** (#0503, the committed
> frame, `prize_C_21_20`)
> **There is no suspension anywhere in the stretto.** Nothing is prepared, held over, and resolved
> down. (the half-bar frame, `prize_C_16_12`)
> Six sonorities, six consonances ... **there is no dissonance at all, so nothing prepares and
> nothing resolves.** (the half-bar frame, `prize_C_3_04`)

#0503 read this as a property of the SUBJECT -- a line confined to one triad cannot disagree with
itself -- and proposed a frame whose subjects span two harmonies. That frame was swept, three
pieces were composed off it and Bob refused them all (see #0503). The property is not the subject's.
**It is asserted by the certifier, in four lines, and it applies to every subject equally.**

## Root

`subject_dcp_stretto._check_verdict`:

```python
if is_strong and interval_st in INVERTIBLE_CONSONANCE_ST:
    return False, 1, 0          # admitted
if is_strong:
    return True, 0, 0           # REJECT -- and the caller returns `reject` for the whole offset
```

`INVERTIBLE_CONSONANCE_ST` is `{0, 3, 4, 8, 9}` -- unison/octave, thirds, sixths. So on a strong
beat (`theory.metre.is_strong_beat_onset`: beats 1 and 3 of a 4/4 bar) the gate admits only
consonances, and one strong-beat dissonance anywhere in the overlap rejects the entire offset --
not costs it, rejects it.

A suspension is a dissonance on a strong beat. That is its definition. Run against the live gate:

| the dissonance a suspension sounds | interval class | verdict |
|---|---|---|
| 4-3 (perfect fourth) | 5 | **rejects the whole offset** |
| 7-6 (minor seventh) | 10 | **rejects the whole offset** |
| 7-6 (major seventh) | 11 | **rejects the whole offset** |
| 9-8 (major second) | 2 | **rejects the whole offset** |

So **no offset that would produce a suspension can ever be certified**, in any frame, for any
subject, at any delay. Bob is not describing a shortage of good material. He is describing the
gate's output, faithfully, every time.

## The system already knows better, in its own checker

`checker.piece_checker_dissonance._dissonance_justified` admits exactly what this gate refuses, and
names the three shapes: "suspension: the note SUSTAINS into *position* (attacked earlier) and
resolves DOWNWARD by step to a contiguous successor"; the appoggiatura; the accented
passing/neighbour. It is falsifiable, it is tested, and it takes the same inputs -- a voice's notes
and a position.

So the two halves of the system disagree about the same vertical: **the checker would pass a
realised suspension, and the certifier refuses the offset that would produce one.** The library can
only ever offer the surface the checker is happy with minus the one figure that makes a stretto
sound like counterpoint.

The gate is not wrong about UNPREPARED strong-beat dissonance -- that is a real fault, and species
counterpoint agrees. It is missing the preparation test that turns the same interval into the
central device of the style.

## Why this is the root of the cluster, not another sibling

`quality = consonant / total` and a hard strong-beat consonance gate together mean every property
that removes friction raises or preserves the score, and the one figure that creates friction
legitimately is refused outright. That single mechanism produces all four reported symptoms:

- **#0503** a subject of chord tones certifies easily -- it cannot sound a strong-beat dissonance.
- **#0497** a static tail certifies easily -- a pedal is consonant against anything.
- **#0498** the pair stalls together -- two stationary voices hold one interval.
- **#0509** a chain of parallel tenths certifies perfectly -- thirds and sixths are the admitted set.

Each was filed as a defect of the material or the ranking. All four are the gate's own shape
reflected in what survives it.

## What must be measured, and what the fix costs

**The measurement.** Bach's strettos, from the corpus: at how many strong beats does the overlap of
two subject statements sound a dissonance, and in how many of those is it prepared (the same pitch
tied or sustained from the preceding weak beat) and resolved down by step? The claim to test is that
the figure is common rather than incidental. Do not turn the result into a ratio target (operator,
2026-09-19) -- it decides whether the gate should admit a prepared suspension, not how many to aim for.

**The fix shape**, if the measurement supports it: `_check_verdict` gains the preparation test
`piece_checker_dissonance` already states -- a strong-beat dissonance is admitted when the voice
sounding it attacked earlier and resolves down by step to a contiguous successor, and rejected
otherwise. `evaluate_stretto_offset` holds both voices' `VoiceEvent` lists, so nothing new is needed
at the call site.

**The cost, stated plainly.** This ADMITS offsets that are refused today, so every frame's certified
set grows and the rungs move: `tour_de_force` and `grail` are queries over `stretto_offsets` and
`inversion_stretto_offsets`, so rows that are `rich` today can become prizes. Every frame needs a
re-sweep and a promotion, which is the operator's ruling, and the duetto's grail draw changes with
it. It is additive -- nothing certified today stops being certified -- which is the one thing in its
favour.

## Repro

No compose needed; the gate answers directly.

```
.venv\Scripts\python.exe -c "import sys; sys.path.insert(0,'src'); from subject_generator.subject_dcp_stretto import _check_verdict; print([(ic, _check_verdict(is_strong=True, interval_st=ic)[0]) for ic in (2, 5, 10, 11)])"
```

Every one returns `True` -- reject. For the audible form, any of #0503's three pieces.

## Related

- #0503: the frame experiment whose negative result led here; its own hypothesis is refuted there.
- #0497, #0498, #0509: the three siblings this explains.
- #0500: orthogonal -- it truncates the follower, which shortens the overlap this gate judges.

## Independently confirmed by the ear, down to the beat (2026-09-20)

Run 3 of the #0503 experiment pinned the frame's highest non-chord-tone subject (0.38 of its
sounding duration, with a C held from the tonic half across the bar's midpoint into the dominant
half) and removed the #0509 contour fault -- Bob: *"oblique then contrary throughout, no parallels
at all"*. He still refused it, and the reason is this gate read off the surface by someone who has
never seen it:

> in 48 bars of two-part counterpoint there is, so far as I can find, **exactly one dissonance that
> is prepared and resolved at a duration you could hear** ... [bar 44's compound major seventh] is
> the only dissonance of real duration in the piece, **and it is unprepared**.

The detail is the confirmation. That seventh sits on **beat 4**, which `is_strong_beat_onset` calls
weak in 4/4 (strong = beats 1 and 3), so the gate COSTS it (`_SEMITONE_COST = 4`) and admits it. Had
the same seventh been prepared -- tied from beat 3½ and struck on beat 3 -- it would fall on a strong
beat and the whole offset would have been rejected. **The gate admits exactly the unprepared form of
the dissonance and forbids the prepared one**, and that is what the surface sounds like.

His one-sentence root cause for the piece: *"it never displaces an entry and it never lets a
dissonance last long enough to need resolving -- so it fills the resulting vacuum by repeating bars."*

That is four blind refusals, on four different subjects across two frames, naming one thing.

## MEASURED against Bach (2026-09-20). The gate is not modelling his practice

The measurement this finding asked for is done, committed as a mine, and it is not close.

`tools/mine_strong_beat_dissonance.py --db <canonical.db> --slice <name>` censuses every
two-actuator movement of a slice at its metre's STRONG beats (`theory.metre.is_strong_beat_onset`),
and classes each dissonance by the three shapes the system's own
`checker.piece_checker_dissonance._justified_index` names. Artefacts:
`data/mined/{inventions,duetti}/strong_beat_dissonance.yaml`.

| | inventions (15 works) | **duetti, BWV 802-805 (4 works)** |
|---|---|---|
| sounding strong beats | 710 | 453 |
| **dissonant** | **145 (20.4%)** | **97 (21.4%)** |
| per-work dissonant share p10/p50/p90 | 0.098 / **0.1875** / 0.351 | 0.075 / **0.257** / 0.384 |
| suspension | 21 | **32** |
| appoggiatura | 50 | 19 |
| accented passing | 17 | 1 |
| unjustified (upper bound) | 57 | 45 |
| per-work suspension share p50 | 0.0 | **0.53** |

**Bach sounds a dissonance on about one sounding strong beat in five, and the gate rejects a
stretto offset for ONE.** Not costs it -- rejects the whole offset. There is no reading of these
numbers on which `_check_verdict`'s strong-beat rule describes the music it is selecting material
for.

**The duetti are the decisive row.** They are the duetto genre's own reference corpus
(`bicinium_genre.md`: the operator's target is BWV 803), they are two-voice throughout, and
**over half their strong-beat dissonances are SUSPENSIONS** -- the one shape that is a sustain,
and so the one the gate would have to admit as such. A median duetto puts a dissonance on a
quarter of its sounding strong beats and prepares half of them. Our duetto cannot certify a
single one.

`unjustified` is an UPPER bound: the census does not apply the checker's further exemptions
(its figuration gate below an eighth, its pedal rule, its arpeggiated tritone), so some of those
57 and 45 are verticals the checker would clear too.

### What the numbers settle, and what they do not

SETTLED: the strong-beat consonance gate is wrong as stated, and #0503's, #0497's and #0498's
symptoms follow from it rather than from the material. The fix shape above stands -- `_check_verdict`
gains the treatment test `piece_checker_dissonance` already implements, so the certifier and the
checker stop disagreeing about the same vertical.

NOT SETTLED, and deliberately not decided here: **how much of the checker's test to port.** The
suspension alone is the conservative move and the one the duetti most want (32 of their 97). Adding
the appoggiatura and the accented passing tone roughly doubles what is admitted in the inventions
(50 + 17 against 21) but neither is a sustain, so neither is what Bob has been asking for. That is a
musical call on a ruling that re-sweeps every frame.

**No ratio here is a target** (operator, 2026-09-19). These locate the defect; they are not a dial.

## The operator's ruling, and the fix design REFUTED before it was written (2026-09-21)

**Ruling: admit the SUSPENSION only** -- not the appoggiatura, not the accented passing tone.
The smallest change, the one the duetti most want, and the only one of the three that is a
SUSTAIN. That ruling stands. What follows is about how to implement it, not whether.

The obvious implementation is the one the section above sketched: give `_check_verdict` a
`suspended` flag and let a suspended strong-beat dissonance fall through to the weak-beat logic.
It was put to a four-lens adversarial review before being written, and **all four lenses refuted
it, two as fatal.** Three defects, the third structural.

### 1. FATAL -- no dissonance precondition, so it admits bare perfect fourths and fifths

`INVERTIBLE_CONSONANCE_ST` excludes the perfect fourth (5) and fifth (7) for INVERTIBILITY, not
for dissonance -- the module says so itself: *"a stretto does not fix which voice is lower, so the
fifth inverts to a fourth and is unsafe"*. A `suspended` bypass placed on the whole strong-beat
gate sends classes 5 and 7 past it into `WEAK_CONSONANCE_ST`, which counts them CONSONANT. There
is no suspension on a perfect fifth: nothing is prepared and nothing resolves. Measured over a
300k-offset sweep, **11 of the 17 offsets that flip from rejected to viable flip on a perfect
interval alone, two of them at quality 1.0** -- the planner's first pick. The worked example's new
top-ranked stretto is six sonorities, six consonances: the exact piece Bob refused, now carrying a
suspension credit.

**Correction:** the bypass must be gated on the interval being a SUSPENDABLE DISSONANCE first --
classes {1, 2, 10, 11} only. 5, 6 and 7 keep the unconditional strong-beat reject.

### 2. FATAL -- the detector reads melodic direction out of register-normalised MIDI

`build_voice_events` realises a line through `subject_checker_pitch._assign_octaves`, which picks
each note's octave to keep the line inside a 14-semitone window, targeting the previous note. The
leader gets `CHECKER_LEAD_REGISTER` (60, 74) and the follower `CHECKER_CS_REGISTER` (43, 57). So
the vertical interval CLASS is register-invariant and sound -- that is why the existing consonance
test works -- but **the melodic interval between consecutive events is not the composed one**: when
the line would leave the window the octave flips and a step down reads as a leap up.

Verified independently on the committed `4-4_1bar_bar_2v` frame's own rows, against each row's
`subject_pitch_levels` (the composer's true contour):

| | true diatonic step-downs | read as a step down in the realised MIDI | BROKEN |
|---|---|---|---|
| leader register (60, 74) | 777 | 730 | **47 (6.0%)** |
| follower register (43, 57) | 777 | 749 | **28 (3.6%)** |

And the two registers **disagree with each other on 75 of 3,925 note pairs (1.9%)** -- the same
figure is a suspension in one voice and not in the other, which is incoherent for a test whose
whole point is that either voice may carry it.

**The structural half:** `evaluate_stretto_offset` is given degrees and durations only. The
composer's `subject_pitch_levels` -- the direction-preserving contour, which every manifest row
already stores -- never reaches it. So the certifier **cannot see melodic direction at all**, and
no amount of care inside `_check_verdict` recovers it. Filed as **#0519**.

### 3. MAJOR -- "either voice suspended" admits both orientations, and only one is safe

The leader is always the UPPER voice, by register construction, so orientation is free information
the design did not use. `INVERTIBLE_CONSONANCE_ST` is closed under `c -> 12 - c` by construction;
the proposed admission is not. A 7-6 inverts to a 2-3 (both safe), but a 9-8 inverts to a 7-8 --
the seventh abandoned by the lower voice rather than resolved -- and class 10 on a strong beat is a
flat reject in that arrangement. The certificate "this subject strettos at 3/4" would be false in
half the arrangements it is issued for.

**Correction:** pass the two flags separately and admit only the two faces of the one figure --
`(class 10 and leader suspended)` or `(class 2 and follower suspended)`, with the same upper/lower
test for 11 and 1.

### 4. MINOR -- the borrowed clause loses the gates that make it safe

`piece_checker_dissonance`'s suspension clause has no preparation test and no consonance test on
the resolution; it is safe there because it sits behind a chord-context gate, a figuration gate, a
pedal exemption and an arpeggiated-tritone rule, and produces a per-piece diagnostic. Here it would
produce a certificate that freezes into the committed library and is drawn by every imitative
genre. A preparation test -- the suspended note consonant at its own attack -- should be added.

### Where this leaves the fix

**Not written.** Corrections 1 and 3 are small and settled. Correction 2 is not: it needs the
subject's pitch levels threaded into the certifier (#0519), which is a contract change across the
sweep and its callers, and the lesson of this same session is that a blast radius must be MEASURED
and not reasoned about (see #0504's own resolution). Implementing 1 and 3 without 2 would ship a
suspension test that is wrong on 6% of the step-downs it judges and self-contradictory on 2%.

The ruling is unchanged and the measurement above still stands. What changed is the price.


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

**And #0511's ruled fix admits ZERO offsets on the committed library.** With corrections 1 and 3
applied and the true contour threaded (#0519's fix, simulated in the probe from each row's own
`subject_pitch_levels`), it moves nothing in any frame; with the tail relaxed it adds two prizes
in the 1-bar frame, one in the 1-bar line frame, none in any 2-bar frame. The reason is upstream:
of 174 strong-beat points the consonance rule rejects across both frames, 85% have NEITHER voice
sustaining -- both strike together, which is not a suspension -- and the straddle rule had already
deleted every delay in which the FOLLOWER could suspend (`lower suspends` is 0 of 174). So this
finding's statement of the rule stands; its predicted COST ("every frame's certified set grows")
does not, and #0519's contract change need not be bought for it yet.

## Resolution -- implemented (s/f0511-stretto3)

**The strong-beat gate now admits a prepared SUSPENSION, and only that.** The operator's
2026-09-21 ruling is built as ruled, with all three of the adversarial review's corrections and
none of its shortcuts. `#0519` bought the missing half (the certifier reads the composed
contour), so the price the last section said was not yet worth paying is already paid.

`src/subject_generator/subject_checker_suspension.py` (new, 32 statements) is the whole rule:

- **Correction 1, the dissonance precondition.** Only classes {1, 2, 10, 11} can be admitted.
  The perfect fourth (5), the tritone (6) and the fifth (7) keep the unconditional strong-beat
  reject, so no bare perfect interval can reach the weak branch that counts it consonant.
- **Correction 3, the voice whose figure it is.** The 7-6 (class 10/11, UPPER voice suspended)
  and its inversion the 2-3 (class 1/2, LOWER voice suspended) are admitted together and
  nothing else; the 9-8 is refused, because it inverts to a seventh abandoned downward. Which
  voice is upper is read from the **realised MIDI at the point**, not from the register.
- **Correction 4, preparation.** The suspended note must have been an invertible consonance at
  its own attack.
- The resolution -- down by ONE diatonic step to the contiguous successor -- is read in
  `diatonic_positions`, the unit #0519 made available.

`_check_verdict` gains a `suspended` flag: an admitted suspension falls through to the WEAK
branch, so it is costed (and lowers quality) rather than rejecting the offset. Nothing is
counted consonant that was not before.

### The register assumption this finding made was itself wrong, and is now measured

Correction 3 was written as *"the leader is always the UPPER voice, by register construction"*.
That was true before #0519 and is not true now: the register seats a line's HEAD and the
contour goes where it goes. Measured over the six committed frames, **the follower sounds above
the leader at 164 of 12,878 strong-beat check points (1.3%), with 43 more at the unison.** The
implementation therefore reads orientation per point, and `tools/probe_stretto_gate.py` -- whose
suspension model carried the same register assumption -- no longer models the rule at all: it
**imports `admits_suspension`** from the certifier. Its `ruled`/`prepared`/`fourth` variant
machinery is deleted; those numbers are recorded above and were never a dial.

### Measured, and it is what the last section predicted, to the offset

Predicted before running from the corrected-orientation census, then confirmed by the live
gate: `--verify` reproduces the certifier at **0 disagreements over 36,284 candidate delays**
across all six frames, and the certified sets move by

| frame | self | answer | mirror |
|---|---|---|---|
| `4-4_1bar_bar_2v` | 513 -> 513 | 415 -> 416 | 414 -> **417** |
| `4-4_1bar_bar_2v_line` | 547 -> 550 | 383 -> 386 | 430 -> 435 |
| `4-4_1bar_bar_3v` | 417 -> 417 | 307 -> 307 | 315 -> 316 |
| `4-4_2bar_bar_2v` | 77 -> 79 | 64 -> 64 | 87 -> 89 |
| `4-4_2bar_bar_2v_line` | 54 -> 55 | 71 -> 72 | 66 -> 68 |
| `4-4_2bar_bar_3v` | 38 -> 38 | 25 -> 25 | 36 -> 37 |

**+25 viable offsets of 36,284 (0.069%), and not one offset lost** -- the change is strictly
additive by construction, since `suspended=False` is byte-identical to the old verdict and
`suspended=True` only arises where the old gate rejected. Rows: self-stretto 113/92/89/11/**11**/6
(+1, in `4-4_2bar_bar_2v_line`), mirror 296/292/222/75/64/31 (+9), **prizes unchanged at
73/43/59/1/0/0**.

So the STATUS section above stands corrected in one direction and confirmed in the other: the
ruled fix is not inert (it admits 25 offsets, not zero, once the tail relax and #0519 are both
in), but it is cheap -- it adds no prize, and it adds almost nothing to the divergence the
re-sweep already owes. The reason it is small is upstream and unchanged: of the strong-beat
dissonances the gate meets, **neither voice is sustaining at roughly three quarters of them**
(446 of 591 in the 1-bar frame, 418 of 646 in the 2-bar line frame) -- both voices strike
together, which is not a suspension at all. That is a fact about the MATERIAL's rhythm, which is
W7's subject, not about this gate.

### Falsifiable fixtures, mutation-tested

`tests/subject_dcp_plumbing_test.py` ships the figure and **six shapes it must reject**: a bare
perfect fifth and fourth held and resolved exactly like the suspension (correction 1); the 9-8
and the 7-8, i.e. the same class held by the wrong voice (correction 3); a dissonance struck as
a dissonance (correction 4); a resolution upward, by leap, or with no successor; and a note
struck at the point. The closure fixture now also requires `LOWER_SUSPENSION_ST` to be the exact
inversion of `UPPER_SUSPENSION_ST` and both to be disjoint from the consonances -- adding the
perfect fourth or the 9-8 fails it.

Five mutations of the rule were applied and **each is caught**: admitting class 5; dropping the
preparation test; inverting the resolution direction; swapping the orientation; and removing the
sustain guard. The last needed a fixture of its own (`_is_suspension` called directly with a
partner consonant at the attack), because through `admits_suspension` a note struck at the point
is dissonant at its own attack and the preparation test refuses it anyway -- the subsumption is
an accident of the admitted classes, not a property of the figure, and the module says so.

### The compose is unchanged, and that is the prediction, not a let-down

The certifier runs at SWEEP time only: the sole `src/` callers of `viable_stretto_offsets` /
`inversion_stretto_offsets` are `subject_dcp_search` (the sweep) and `midi/subject_demo`, while
composing reads the recorded offsets off the manifest row (`subject_dcp_render.pair_from_survivor`).
Confirming compose, duetto C seed 1000: **48 bars, 815 notes, 0 errors, 6 warnings, and the
`.note` is byte-identical** to the same compose off master in the same worktree. (#0519's
Resolution recorded 819 notes / 3 warnings for this piece; master has since moved -- `cab0d19b`,
the tonal answer -- and 815/6 is master's own current baseline, measured here, not a change of
mine.)

**The re-sweep and promotion this compounds is NOT done here and remains ear-gated**, as W7 and
#0519 already owed. The +25 offsets are added to that debt and are reported, not promoted; no
manifest was regenerated or touched.

### One thing this does NOT fix, and it is the reason Bob kept refusing

Bob's sentence was *"there is no dissonance at all, so nothing prepares and nothing resolves"*.
The gate no longer forbids the figure -- but the library's subjects still rarely offer one,
because at three quarters of the rejecting points both voices strike together. A stretto in
which a suspension can HAPPEN needs the two lines to be rhythmically offset where they meet,
which is #0500 (the follower is cut at the barline, so the overlap is short) and W7 (the
subject's note values). This removes the certifier's veto; it does not manufacture the material.
