---
id: 497
slug: the-line-frames-curated-prizes-are-unreachable-by-any-draw
severity: high
scope: subject_source_dcp_select._select_row (the blind draw's population), the draw's row screen
disposition: implemented
rules: []
blocked_by: []
---

# Twelve of the invention frame's thirteen best subjects are in a list the draw never reads

## Problem

`_select_row` draws from `manifest["subjects"]` (the 500 ranked rows). A PINNED stem searches
`manifest["prizes"] + manifest["subjects"]` -- both. So the curated `prizes` list is reachable only
by `--subject`, never by any seed.

In the invention's own frame that is not a nuance, it is the whole developability of the genre:

| frame | prizes | also in `subjects` | **unreachable by any draw** |
|---|---|---|---|
| `4-4_1bar_bar_2v_line` (the invention's) | 13 | 1 | **12** |
| `4-4_1bar_bar_2v` (invertible) | 33 | 33 | 0 |
| `4-4_2bar_bar_2v_line` | 0 | 0 | 0 |

The invertible frame promoted consistently -- every prize is also a drawable subject. **The line
frame did not**, so its thirteen best rows sit outside the draw.

## Why it matters: the genre cannot develop its subject without them

`_meets_intricacy` is an ordered query over each row's stamped profile -- `rich` wants double
counterpoint at the tenth and twelfth, `tour_de_force` that plus a viable stretto, `grail` that
plus a viable MIRROR stretto. Counted over the DRAWABLE `subjects` of each frame:

| frame | mode | ordinary | rich | tour_de_force | grail |
|---|---|---|---|---|---|
| `4-4_1bar_bar_2v_line` | major | 272 | 145 | **6** | **0** |
| `4-4_1bar_bar_2v_line` | minor | 228 | 114 | **3** | **1** |
| `4-4_2bar_bar_2v_line` | major | 243 | 70 | **0** | **0** |
| `4-4_2bar_bar_2v_line` | minor | 257 | 105 | **0** | **0** |
| `4-4_1bar_bar_2v` (invertible) | major | 290 | 290 | 44 | 15 |
| `4-4_1bar_bar_2v` (invertible) | minor | 210 | 210 | 49 | 18 |

So for the invention as shipped -- line frame, `intricacy: ordinary` -- a seed draws from 500 rows
of which **none** in major can mirror-stretto and **six** can stretto at all. The thirteen rows
that can are the unreachable prizes. **And no 2-bar subject in ANY committed frame reaches
`tour_de_force`**: 2-bar development is a dead end until a frame is swept for it.

That is the mechanical cause of #0496 (the subject welded to its block, never in stretto, which
blind Bob called the single biggest obstacle to the piece being worth hearing). It is not a
planner defect and not W2's ledger: the ledger exhibits what the row certifies, and the row
certifies nothing because the draw cannot see the rows that do.

## Evidence that the material fixes the music

Pinning a prize costs nothing and changes what the piece can say. Five prizes, invention seed 1000,
1-bar, each `--subject`-pinned:

| subject | bars | errors | warnings | exhibition |
|---|---|---|---|---|
| `prize_C_10_555` | 37 | 0 | 2 | `[inversion@None bar 13, stretto@1/4 bar 33]` |
| `prize_Am_3_732` | 37 | 0 | 5 | `[inversion@None bar 13, stretto@1/4 bar 33]` |
| `prize_C_24_1000` | 37 | 0 | 4 | `[inversion@None bar 13, stretto@1/2 bar 33]` |
| `prize_Am_15_1023` | 37 | 0 | 11 | `[inversion@None bar 13, stretto@1/2 bar 33]` |
| `prize_C_74_2161` | 37 | 0 | 12 | `[inversion@None bar 13, stretto@3/8 bar 33]` |

Against the drawn subject's `[inversion@None bar 13]` -- one combination -- every prize gives the
exhibition a STRETTO as well, at no cost in errors, and `prize_C_10_555` halves the warnings.

## Fix sketch

The narrow repair is the promotion: the line frame's prizes must also be listed in `subjects`, as
the invertible frame's are, so a draw can reach them (`tools/dcp_promote_subjects.py`). Whether a
prize should additionally be WEIGHTED in the draw, and whether the invention should raise its
`intricacy` rung from `ordinary` so the draw is restricted to developable rows at all, are the
operator's -- raising the rung to `tour_de_force` would leave major with six subjects until the
frame is swept deeper.

The 2-bar dead end is separate and larger: no committed 2-bar frame has a single `grail` and at
most two `tour_de_force` rows, so a 2-bar invention cannot develop its subject whatever is drawn.
That is a sweep, and it is W7's.

## Repro

```
.venv\Scripts\python.exe -c "import yaml,pathlib; d=yaml.safe_load(pathlib.Path('data/counterpoint/subjects/4-4_1bar_bar_2v_line/subject_prizes.yaml').read_text(encoding='utf-8')); p={r['stem'] for r in d['prizes']}; s={r['stem'] for r in d['subjects']}; print(len(p), len(p&s), len(p-s))"
```

prints `13 1 12`.

## And the prize RANKING is blind to the one thing that makes the devices audible

Blind Bob on `prize_C_10_555` -- the highest-ranked C-major prize, pinned into invention C/1000
(`output/bob_grail_invention_C_1000.md`, 2026-09-20). He confirms the toolkit fires:

> bar 4 takes the first four notes alone and immediately repeats the shape a step higher ... bar 13
> states the subject genuinely inverted, with a free line above it ... bar 33 overlaps the subject
> with itself a crotchet apart at the octave; bars 3 and 7 are the same two lines with the hands
> exchanged -- double counterpoint at the octave, properly done. **That is a real toolkit and I
> will not pretend otherwise.**

And then refuses the SUBJECT:

> Four notes of shape plus two beats of a restruck unison -- half of it is padding, and the padded
> half is undevelopable. ... It kills the stretto. At bar 33 the entries are a crotchet apart at
> the octave. Against a subject with a moving tail that yields real contention; against this one it
> yields the head over a pedal E. **The device fires and produces no audible counterpoint.**

**He is exactly right, and it is measurable.** Over the thirteen prizes, the fraction of the
subject's duration spent in its trailing NON-MOVING run:

| stem | static tail | last two notes | final degree repeated | grail_quality |
|---|---|---|---|---|
| `prize_Am_15_1023` | **0.12** | 0.25 | no | 0.430 |
| `prize_Am_5_325` | 0.25 | 0.31 | no | 0.390 |
| `prize_C_67_2641` | 0.25 | 0.31 | no | 0.350 |
| `prize_C_74_2161` | 0.25 | 0.31 | no | 0.430 |
| `prize_Am_3_732` | 0.25 | 0.50 | no | **0.510** |
| ... | | | | |
| `prize_C_24_1000` | 0.38 | 0.31 | yes | 0.430 |
| **`prize_C_10_555`** | **0.62** | 0.50 | **yes** | 0.470 |

**The row I picked by grail_quality has the worst tail of all thirteen.** That is not bad luck:
`_meets_intricacy` and the grail rank score CERTIFIED CAPABILITY -- invertible at the tenth and
twelfth, a viable stretto, a viable mirror stretto -- and **a static tail makes those capabilities
EASIER to certify**, because a pedal is consonant against anything. The ranking therefore rewards
the very property that makes the devices inaudible when they fire. Bob's sentence is the test the
ranking does not apply.

Composed at seed 1000, all four moving-tailed prizes are error-clean and exhibit both devices, and
two are as clean as the static one:

| stem | bars | errors | warnings | exhibition |
|---|---|---|---|---|
| `prize_C_67_2641` | 37 | 0 | **2** | `[inversion@None bar 13, stretto@1/2 bar 33]` |
| `prize_Am_5_325` | 37 | 0 | **2** | `[inversion@None bar 13, stretto@1/2 bar 33]` |
| `prize_Am_15_1023` | 37 | 0 | 11 | `[inversion@None bar 13, stretto@1/2 bar 33]` |
| `prize_C_74_2161` | 37 | 0 | 12 | `[inversion@None bar 13, stretto@3/8 bar 33]` |

So a developable subject is available at no cost in faults: **`prize_C_67_2641`** for C major
(`scale(0, 1, 2)+seq(x2)+leap_fill+close(1/4)` -- it does not end on a hold at all) and
**`prize_Am_5_325`** for A minor.

**The selection criterion this yields, in Bob's terms and not a ratio:** a subject whose last half
does not stop moving. The static-tail fraction above is how to read that off a committed row; it is
a screen for choosing among rows, never a target to optimise.

## ATTEMPTED AND REVERTED, 2026-09-20 -- what was learned, and why the code is not in the tree

Built on `s/f0497-prizes` (`eb67a23a`, `8948a757`) and **reverted at the operator's instruction**
after the result was measured. The code is gone; the measurements below are the finding's, and the
next attempt starts from them.

### The root is confirmed, and it is not the promotion

Promotion copies a sweep's manifest VERBATIM, so nothing about the committed line frame is wrong.
The `subjects:` span is the ranked body CAPPED at `--manifest-limit` (500 of 4,095 survivors);
`prizes:` is the grail stratum emitted whole *so the cap cannot drop it*. The writer's comment
claims a prize "also appears, ranked, in `subjects:`" -- true only when the RANK floats it inside
the cap. An invertible frame groups rows by intricacy rung, grail first, so every prize does; a
LINE frame has no rung, so its prizes scatter over 4,095 rows and the cap keeps 1 of 13.

**So the library is the UNION of both spans, and the blind draw reads one of them.** Three of the
four readers already say so in place: `subject_dcp_layered` (operator ruling 2026-09-01 -- the
IDENTICAL defect, found and fixed once in the CS2 path and never propagated: reading `subjects:`
alone "would have starved" it of 1,716 grail subjects), the `_readme.csv` index, and
`_select_row`'s own pinned-stem lookup. The blind DRAW is the last reader taking a proper subset.
That part of the diagnosis stands and needs no re-derivation.

### What the repair measured

Union + a moving-tail screen (a trailing run restriking or holding ONE pitch for >= 1/2 the
subject's duration, refused from a blind pool):

| frame | major | minor |
|---|---|---|
| `4-4_1bar_bar_2v_line` (the invention's) | 272 -> 264 | 228 -> 224 |
| `4-4_1bar_bar_2v` | 290 -> 272 | 210 -> 202 |
| `4-4_1bar_bar_3v` | 241 -> 224 | 150 -> 142 |
| every `2bar` frame | unchanged | unchanged |

The union adds rows only on the line frame (+12); the screen refuses 4-7% of 1-bar rows and
nothing on any 2-bar frame (their tails top out at 0.34 against the 1-bar histogram's 0.62).
Grails reachable on the invention's frame: **6 major / 7 minor**, 5 / 7 after the screen. The
operator then ruled the invention's rung to `grail` (the line-frame rung guard in
`brief_resolver._resolve_invertible` was removed for it: its premise, that a line frame "never
selects for" the tenth and twelfth, does not reach the QUERY -- a line sweep certifies and stamps
every row, which is how these 13 prizes exist). At grail, seeds 1000-1006 C major: 6 composed, all
0 errors; 1001 refused on the 2-bar hole (no committed 2-bar frame holds a grail, and the length is
drawn 1-or-2 per seed at Bach's 4:2, so ~1 seed in 3 refuses). Seed 1003 drew `prize_C_67_2641`
BLIND -- slot 004's ear-approved subject -- 36 bars, 0 errors, 0 warnings.

### Why it was reverted: the premise of this finding's own evidence was wrong

**This finding's "Evidence that the material fixes the music" table is evidence about the PLAN, not
the piece.** Its `exhibition` column is the trace's `L1 Exhibition` line -- what the planner
SCHEDULED. Nobody checked it against the notes. When blind Bob read the realised surface of
`prize_C_24_1000` at seed 1000 -- the row whose ledger says `[inversion@None bar 13, stretto@1/2
bar 33]` -- he found the stretto's follower sounds two notes of seven and is cut at the barline
(**#0500**). So a row CERTIFIED strettable, SCHEDULED to stretto, with the ledger REPORTING it
fired, does not sound one, and no amount of better material changes that.

Bob also refused the piece for two reasons this finding never touched, both #0466: inter-hand
spacing of 24-36 semitones across bars 4-6 ("two people playing in different rooms"), and bars 3,
10 and 29 being one bar of counterpoint at three octave positions.

Measured cost of the screen, which is the other half of why it was reverted: the duetto draws the
INVERTIBLE frame at `grail`, where the screen removes exactly one row (`prize_C_10_07`, tail 0.625,
the twin of the row Bob refused), so its pool went 15 -> 14 and every seed re-indexed. Seeds
1000-1004: **4 of 5 clean on master, 2 of 5 with the screen** -- no new fault CLASS (the crashes are
#0472's open crossing gate and #0499), but a real yield loss, because the draw is
`(seed + offset) % len(pool)` and removing any row re-indexes every seed.

### What the next attempt must do differently

1. **Verify a scheduled device against the NOTES before believing any exhibition claim.** That gate
   does not exist, and its absence is what let this finding's evidence table be read as musical.
   See #0500.
2. The union half (prizes unreachable by a blind draw) is a correctness defect and stands on its
   own; it was never what Bob refused.
3. The screen half is superseded by **#0498**: two blind reads, two subjects, tails 0.25 and 0.375,
   one root -- the PAIR stalls, not the subject. Do not re-implement a subject-only tail screen, and
   do not tune its threshold.
4. Any pool change re-indexes every seed. Either land it with the crash findings (#0472, #0499)
   already closed, or measure the yield delta across seeds before committing, not after.


## The 2-bar dead end is EXPLAINED, not a sweep-depth problem (2026-09-20 drain)

This finding reads "no 2-bar subject in ANY committed frame reaches `tour_de_force`" as something a
deeper sweep would fix ("that is a sweep, and it is W7's"). **It is not.** Measured over the
committed library (#0503 carries the table): every row of a 2-bar frame records TWO distinct chords
in its `harmonic_skeleton` and every row of a 1-bar frame records ONE, because the length and the
harmonic rhythm fix it by construction -- and the certified strettos follow that split exactly:

| | 1-bar frames | 2-bar frames |
|---|---|---|
| rows with a certified stretto | 126 / 27 / 92 (5-24%) | **3 / 0 / 2 (0-1%)** |
| mean stretto quality | 0.89-0.93 | 0.70-0.76 |

`tour_de_force` and `grail` both require a viable stretto, and the viability test is a CONSONANCE
reading. A 2-bar subject moves between two harmonies, so its overlap is dissonant and it fails;
a 1-bar subject implies one harmony and is trivially consonant against a delayed copy of itself.
The rungs are unreachable in the 2-bar frames for the same reason the music is better there.

So sweeping those frames deeper will not populate them, and the experiment worth running instead is
a frame whose harmonic rhythm is finer than its bar (`4-4_1bar_half_bar_2v` -- supported by
`frame_dirname`, never swept). Recorded in #0503.

## The half-bar experiment was run, and the static tail is downstream of #0511 (2026-09-20)

`4-4_1bar_half_bar_2v` was swept and three duetti were composed off it. Blind Bob refused all three;
the full result is in #0503, and the frame should NOT be promoted. Two consequences for this finding.

**Its proposed experiment is spent.** The fork above -- sweep a frame whose harmonic rhythm is finer
than its bar -- was the right next step and it has been taken. It yielded 16 prizes, 46 rows with a
certified stretto and 109 with a mirror stretto, so the rungs ARE reachable there; the pieces were
still refused, for reasons no frame reaches.

**The static tail is a symptom of the gate, not of the ranking.** #0511 measures why a pedal tail
certifies so easily: `subject_dcp_stretto._check_verdict` rejects any offset whose overlap sounds a
2nd, 4th, 7th or tritone on a strong beat, so a held note -- which is consonant against everything by
construction -- is the safest tail a subject can have, and the one figure that would justify a
strong-beat dissonance (a prepared suspension) is refused outright. Raising the intricacy rung draws
MORE static tails because the rung is a query over exactly what that gate certified.

So the tail screen this finding calls for is worth having and is not the root. Read #0511 before
designing it: if the gate learns the preparation test, what a tail must avoid changes.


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

**FIX THE BUG ONLY.** The blind draw reads BOTH spans -- `manifest["prizes"]` as well as
`manifest["subjects"]` -- so the twelve hidden rows become reachable by a seed. Nothing else.

No tail screen, and NO raise to the intricacy rung. The previous attempt bundled all three and the
operator reverted it; this is the plain correctness defect in the picker, and it survives any later
re-sort of the library. The screen half is superseded by #0498 in this finding's own text.

Raising the rung is REFUSED here (not merely deferred): measured, roughly one seed in three then
refuses to compose at all.

Consequence, accepted: every seed lands on a different row than before, so all inventions change
and owe ONE listen. Before committing, measure the seed-by-seed yield -- the re-index can expose
the two open crash findings, and that must be seen before it ships, not after.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.


## Resolution

Implemented on `s/f0497-prizes`. **The blind draw now reads BOTH spans, and nothing else changed** --
the operator's 2026-09-21 ruling exactly: no tail screen, no raise to the intricacy rung.

`subject_source_dcp_select._library_rows` is the library: the `subjects:` span in its ranked order, then
each `prizes:` row that span does not list, deduped by `stem`. `_select_row` builds both its pin lookup
and its seed-indexed pool from it, so the draw and the pin see one identical set. Dedup is what keeps the
invertible frame honest -- all 33 of its prizes are listed verbatim in both spans, and an undeduped
concatenation would draw them at double weight. An unnamed row is refused there rather than collapsing
the whole prize span behind a `None` key.

**Measured pool delta, all six committed frames** (major / minor, before -> after):

| frame | major | minor |
|---|---|---|
| `4-4_1bar_bar_2v_line` (the invention's) | 272 -> **278** | 228 -> **234** |
| `4-4_1bar_bar_2v` | 290 -> 290 | 210 -> 210 |
| `4-4_1bar_bar_3v` | 241 -> 241 | 150 -> 150 |
| `4-4_2bar_bar_2v` | 303 -> 303 | 197 -> 197 |
| `4-4_2bar_bar_2v_line` | 243 -> 243 | 257 -> 257 |
| `4-4_2bar_bar_3v` | 134 -> 134 | 65 -> 65 |

**Only the 1-bar LINE frame moves**, by exactly the 12 rows this finding named. The blast radius is
therefore the INVENTION alone, and only on the seeds whose drawn subject length is 1 bar: the duetto
(invertible frame, `grail`) and the sinfonia (3-voice frame) draw pools that are unchanged row-for-row,
so their pieces are byte-identical. That is narrower than this finding predicted, and it is why the
duetto yield loss the reverted attempt measured (4 of 5 clean -> 2 of 5) does not recur: that cost came
from the TAIL SCREEN removing a row from the invertible pool, not from the union.

**Seed-by-seed yield, invention C major, seeds 1000-1039** (the ruling's pre-commit measurement):

| | composed | refused | error-clean |
|---|---|---|---|
| before | 39 / 40 | 1 (seed 1018, `no viable skeleton in any subject zone`) | **31 / 40** |
| after | 39 / 40 | 1 (seed 1036, the SAME class) | **35 / 40** |

Same refusal class, same refusal count, four more error-clean pieces; **neither open crash finding
(#0472's crossing gate, #0499's episode underfill) was exposed by the re-index.** Predicted before the
run and confirmed exactly: all 8 two-bar seeds drew the identical row and all 32 one-bar seeds re-indexed
onto a different one.

**The twelve rows are reachable.** Predicting from the pool arithmetic (major pool 278, the six added
prizes at indices 272-277, `draw_offset` 0 for a 2-voice genre) that seeds 1106-1111 land on them, the
compose drew `prize_C_10_555`, `prize_C_24_1000`, `prize_C_74_2161`, `prize_C_67_2641` and
`prize_C_83_3870` BLIND -- five of six, the sixth drawing a 2-bar subject from the untouched 2-bar frame
-- and all six pieces are error-clean. `prize_C_67_2641` is slot 004's ear-approved subject, now
reachable without a pin.

Falsifiers shipped in `tests/subject_source_dcp_test.py`: a prize outside the ranked cap is drawable by
seed, a prize inside it is not drawn twice, and an unnamed prize row is refused. Verified to FAIL against
the `subjects:`-only draw.

Doc drift closed in the same commit: `data/counterpoint/subjects/_readme.md` ("the listed order is the
reachable library" and the `_readme.csv` `listed` flag both said a compose draws only the ranked span),
`docs/Tier3_Design/sg_engaging_subjects_solution.md`'s density-neutrality note, and
`subject_dcp_readme._row_for_prize`'s docstring.
