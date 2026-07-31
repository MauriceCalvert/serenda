---
id: 0209
slug: gait-is-measurable-without-voice-separation
severity: medium
disposition: superseded
scope: docs/Tier1_Normative/axes.md
rules: [E007, D014]
blocked_by: []
---

# Gait is measurable without voice separation — and separation makes it worse

Measured 2026-07-28 on `canonical.db`. Phase 3 (voice separation) was built to the
ruled design, measured against the axes it was meant to unblock, found not to unblock
them, and **written off** (operator ruling, same day): the code was discarded. What
survives is this measurement record and the `axes.md` §3a correction it forced, because
without them the same build is the queue's top item again.

**Update 2026-07-29 — the surface is gone, not just the pass.** The interim ruling
recorded below (*"`tVoice` stays defined and empty"*) is **SUPERSEDED**: the operator
excised the whole voice surface — `tVoice`, `tNote.voice`, `tEncoding.voices`,
`voice_stamp`, the `most_voices` selection rule, invariant 8 and phase 3 itself. The
argument is this finding's own §"What this leaves": an empty table still invites an
analyst to filter on "proper lines", and a docstring warning is a weaker guard than the
column not existing. Reasoning now lives in `canonical_corpus_spec.md` §4a; the absence
is gated by `canonical_rulings_test.py` with a planted-surface reject fixture.

The numbers below were taken on a corpus with `tVoice` populated by `track_mono`
(`staggered_share ≤ 0.05` claims a `(track, channel)` stream as a line). That corpus
no longer exists; the stream-level figures reproduce on the installed corpus, and the
line-level ones are recorded as the evidence for the write-off.

## 1. `axes.md` §3a's diagnosis was wrong: the blocker was the statistic, not `tVoice`

§3a recorded the gait measurement as failing because "with `tVoice` empty the
measurement aggregates every track, so bass and inner parts flood the count", and
concluded gait was blocked on voice separation. Measured, **gait discriminates today,
on whole encodings, with no voice separation at all** — once two things are fixed that
have nothing to do with voices:

1. **Normalise per encoding.** Pooling raw mean lengths across movements lets one
   long-note piece outvote ten others.
2. **Filter on `durationDoubt = 0`.** This is the corpus's own instruction to
   consumers (`canonical_corpus_population.md` §4d: "a consumer wanting only
   trustworthy durations filters on `durationDoubt = 0`"), and it was not being
   followed.

Normalised beat weight (1/2/3) over the 3/4 canonical encodings:

| reading | sarabande | menuet |
|---|---|---|
| `Duration`, all notes | 0.372/0.360/0.268 (n=12) | 0.418/0.285/0.298 (n=18) |
| `Duration`, `durationDoubt = 0` | 0.360/**0.391**/0.249 (n=11) | 0.406/0.290/0.304 (n=15) |
| raw gate, `durationDoubt = 0` | 0.359/**0.392**/0.248 (n=11) | 0.410/0.288/0.302 (n=15) |

The doubt-free sarabande carries its greatest weight on **beat 2**; the menuet does
not, and its profile barely moves. The gap on beat 2 is 0.391 vs 0.290. The raw gate
— an estimator that belongs to the note rather than to the stream — agrees to three
decimal places, which is independent corroboration that this is the music and not an
artefact of the IOI method.

**State the limit honestly: the per-piece majority vote does NOT separate** (sarabande
7:3:1 for beat 1, menuet 14:0:1). The discriminating statistic is the *aggregate*
normalised beat-2 weight, not a per-movement verdict. A gait classifier built on this
must be a population measure or carry a much larger sample.

Why the doubtful durations mattered so much: `Duration` is recovered from the IOI
along the `(track, channel)` **stream**, so a held note under a moving line in the
same stream gets the truncated value — `durationDoubt = 1` names exactly that
(`canonical_corpus_population.md` §4d). A sarabande's beat-2 weight IS a held note under moving
parts, so the tell is precisely what the doubtful population destroys. 3 of 12
sarabande encodings run over 50% doubtful; the median is 12.2%.

*(All 30 encodings are `grid_class = coarse` — perfectly grid-aligned, score-derived,
no performance rubato. That is not an obstacle: "agogic" here means the NOTATED
length, a half note against a quarter, which a quantised score preserves exactly. The
question was raised and is answered by the table above.)*

## 2. `track_mono` degrades the measurement it was meant to enable

Restricting the same statistic to lines phase 3 claims makes it worse, monotonically:

| line selection | sarabande weight | beat-2 votes |
|---|---|---|
| every note | 0.372/0.360/0.268 | 4 of 12 |
| top `track_mono` line | 0.398/0.314/0.287 | 1 of 8 |
| every `track_mono` line | 0.397/0.311/0.292 | 0 of 8 |

The cause is structural, not a threshold. `staggered_share` refuses a stream when a
pitch sounds across another onset — which is the definition of a held note under
moving parts, i.e. the sarabande tell itself. Measured per stream:

| source | upper stream | `s` | verdict | mean length 1/2/3 |
|---|---|---|---|---|
| English Suite No.1, Sarabande | trk/ch0 | 0.470 | refused | 0.088/**0.164**/0.066 |
| Suite in A BWV818, Sarabande | trk/ch0 | 0.616 | refused | 0.118/**0.235**/0.116 |
| Suite in Eb BWV819, Sarabande | trk/ch0 | 0.391 | refused | 0.111/**0.198**/0.176 |
| bwv808d, Sarabande | trk/ch0 | 0.435 | refused | 0.109/**0.202**/0.057 |
| French Suite No.2, Sarabande | trk/ch0 | 0.000 | **claimed** | 0.086/0.092/0.118 |
| Partita No.1 solo violin, Sarabande | all four | ≤0.012 | **claimed** | beat 1 longest |

`track_mono` keeps running-figure surfaces, solo-string lines and arpeggiated
*Doubles* — the repertoire with no beat-2 weight to find — and refuses the rest. This
is correct behaviour for a filter and wrong for this measurement.

Do **not** respond by loosening the threshold. The refused streams sit at
s = 0.39–0.62; admitting them would call a polyphonic hand one line, which is the
S/A/T/B unfalsifiability `canonical_corpus_spec.md` §4 exists to prevent.

## 3. The other axes do not need separation either — measured, not assumed

The next step was to stop asserting and measure the remaining blocked axes. Two
probes, both with a stated prediction, both refuting it.

**Surface (contour, archetype-bias, surface-rhythm).** These read a melodic interval
sequence, so the claim was that a merged two-line stream would zigzag between lines
and make them meaningless. Measured over all 5,049 streams of the canonical
encodings, on the top note of each chord:

| stream bucket | streams | notes | step share | leap share | zigzag | median \|int\| |
|---|---|---|---|---|---|---|
| claimed, s = 0 | 3,380 | 1,158,168 | 0.60 | 0.13 | 0.57 | 2.5 |
| claimed, s ≤ .05 | 883 | 514,207 | 0.59 | 0.13 | 0.57 | 2.4 |
| refused, .05–.2 | 379 | 175,828 | 0.58 | 0.15 | 0.57 | 2.4 |
| refused, .2–.5 | 263 | 180,158 | 0.56 | 0.17 | 0.58 | 2.6 |
| refused, > .5 | 144 | 72,725 | 0.59 | 0.16 | 0.56 | 2.8 |

**A refused stream is as line-like as a claimed one.** The prediction (refused streams
would step less and zigzag more) is flat wrong. The reason is that `staggered_share`
fires on **sustain**, not on interleaving: the typical refused stream is a melody plus
a held pedal or inner note, whose top-note reading is still a proper melody. Two full
lines genuinely interleaved in one channel are rare in this corpus.

**Counterpoint (time-offset, material-source, follower-transform).** Imitation
measured as the share of one part's interval 6-grams found in another part of the same
encoding; ground truth from titles.

| reading | fugue (n≈125) mean / >10% | dance (n≈100) mean / >10% |
|---|---|---|
| whole encoding, split in half (control) | 0.100 / 29% | 0.389 / 82% |
| per `(track, channel)` stream | **0.362 / 84%** | **0.209 / 35%** |
| per `track_mono` line | 0.314 / 83% | 0.291 / 45% |

The control is inverted, which is how one knows the metric is measuring something at
stream level. The stream reading separates fugues from dances cleanly (84% vs 35%).
The line reading is **worse on both sides** — it drops fugue discrimination and raises
the dance false-positive rate to 45% — and it loses 35 of 91 dance encodings entirely,
because fewer than two of their streams survive the filter.

## What this leaves

- **Gait, contour, archetype-bias, surface-rhythm and the three imitation-based
  counterpoint axes are all measurable on `canonical.db` today**, at the
  `(track, channel)` stream level with a top-note reading, and doubt-free durations
  where length matters. None of them was blocked on `tVoice`.
- **`track_mono` degrades every one of the three measurements taken.** That is the
  consistent result, not an accident of the gait probe: the filter selects a biased
  subpopulation (everything that never sustains), and a biased subpopulation is worse
  than the whole for every population statistic tried.
- **Phase 3 had no reader and would have been a trap for future ones.** `most_voices`
  decided 0 of 1,226 selections. Worse, a populated `tVoice` invites an analyst to
  filter on "proper lines" — which, measured three times, makes their answer worse and
  silently biases their sample. A warning in a docstring is a weaker guard than the
  column being empty. Hence the write-off.
- **Still unmeasured:** `idiom`, per-voice `density`, `lead`, `pitch-offset`. Nothing
  here says they need separation; nothing here says they do not.
- **The real separator has lost every justification that was offered for it.** It was
  §15's open problem; §15 no longer lists it (2026-07-29 — "closed by removal"). Build
  it when a consumer needs it and can show that lines beat streams — not before.
- ~~**`tVoice` stays defined and empty** (operator ruling 2026-07-28)~~ — **SUPERSEDED
  2026-07-29: excised entirely.** The 07-28 reading was that the table cost nothing and
  that spec §4's actuator-vs-inference distinction needed it. Both halves failed on
  reflection: §4's distinction is prose and is enforced *better* by there being nothing
  to count, and an empty column is not free — it is a standing invitation to the exact
  filter measured three times as harmful. It was the populated table that misled; the
  empty one was the next analyst's trap.

## Acceptance

Two things, neither of them a separator:

1. A test over `canonical.db`'s 3/4 dances asserting the doubt-free aggregate beat-2
   weight is higher for sarabandes than menuets, shipping the reject fixture that
   shape demands — a synthetic menuet-gait population the probe must NOT call a
   sarabande. Until then §3a's recipe is measured but not guarded.
2. Before anyone builds a separator: a measurement showing lines beat streams for the
   axis that wants them. That evidence did not exist for gait, contour,
   archetype-bias, surface-rhythm, or imitation — it was assumed, and it was false.
   **Discharged mechanically 2026-07-29**: the schema carries no voice surface and
   `canonical_rulings_test.py` fails if one reappears, so re-adding it now means
   re-adding the columns in the same commit as the measurement that licenses them.
   Item 1 is what keeps this finding open.

## Closed 2026-07-31 — SUPERSEDED by the excision of the gait axis

Acceptance item 1 was built, and building it is what closed this finding: by removing
the axis it existed to guard.

**What was built.** A probe to §3a's recipe — `gait_weight.py` (choose one part by mean
pitch, top note of each chord, drop the doubtful, profile the bar, normalise per
movement, aggregate) and `gait_corpus.py` (3/4 movements by `tMovementClass.occasion`,
metre-change movements excluded, notes from `vNoteStrict`) — guarded by 12 checks,
green, including the menuet-gait reject fixture this finding names.

**What it returned.** Written to §3a's recipe and predicting §3a's numbers, it gave
sarabande 0.351/0.342/0.307 against menuet 0.394/0.306/0.300. The ordering holds; the
magnitude does not. The separation is **0.036, not 0.101**, and the sarabande aggregate
peaks on beat **1**. Three readings were measured before concluding, and all three agree
on the direction and on the weakness.

**The ruling.** Three attempts at this axis — blamed on `tVoice`, then unblocked by
correcting the statistic, then re-measured — and none convincing. Gait was **excised
entirely** (operator, 2026-07-31): the axis, its closed set, §3a's measurement, and this
probe. axes.md §3a is now the excision record and carries the entry condition for ever
reopening it. The dance accent tell survives as an AUTHORED per-dance property in
`src/common/dance_readme.md`, realised by `src/figuration/gait_renderer*.py` — those
renderers are untouched and merely share the name.

Acceptance item 2 was already discharged mechanically, and nothing here reopens it: this
finding's §2 evidence against a separator stands independently of whether gait is an
axis, and it remains why `canonical_corpus_spec.md` §4a refuses one.

**Three escalations found on the way**, all filed rather than parked:

* **#0223** — `interpret_occasion._FORMS` normalises every spelling pair except
  menuet/minuet, against its own docstring.
* **#0224** — the §3a reconciliation; superseded alongside this finding.
* **#0225** — the beat anchor. `quantise_rebar` documents `bar` as FILE-ABSOLUTE while
  `canonical_quantise._origin` anchors bar 1 beat 1 at the movement's first onset; 5 of
  34 sarabandes start off the bar line. This one does **not** die with the gait axis:
  every beat-keyed Tier-2 statistic rides on that anchor.
