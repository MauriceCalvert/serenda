---
id: 0290
slug: one-chord-quality-per-degree-8-types-where-bach-uses-18
severity: high
disposition: implemented
scope: src/planner/formal_planner.py, src/planner/arc_planner.py, src/composition_model/figuration.py
rules: [D005, D016, E007]
blocked_by: []
---

# "Terribly scholarly" is ONE QUALITY PER DEGREE — 8 chord types where Bach uses 18 on the same roots

Operator verdict on the first `prelude` audition since the close artefact landed: *"both are terribly
scholarly"*, and *"prelude has an interior cadence at bar 9, eeurk"*. **#0289 chased the cadence.
This finding is what the cadence is sitting on**, and it is the larger of the two by a distance.

Read off the `.trace` harmonic grid (`--genre prelude --home-key C`, three seeds), one chord per bar:

| seed | the grid |
|---|---|
| **1000** | `I V vi IV ii V V I IV V V I` ‖ `I V vi IV ii V I V vi V I IV V V I` ‖ `I V V I IV V V I` |
| **1001** | `I IV vii iii vi ii V I` ‖ `IV vii iii vi ii V I` ‖ `IV vii iii V I` ‖ `IV V V I` … |
| **1002** | `I ii iii IV V vi I ii V I IV V V I` ‖ `I ii iii IV V vi I ii V I IV V V I` ‖ `I V I IV ii V V I I` |

Each seed walks ONE degree cycle until the bars are used up — 1001 is the descending circle of
fifths `I IV vii iii vi ii V I`, 1002 a scale-step ascent, 1000 a stock turn. `plan_figuration_
progression` says so in its own docstring: "One degree per bar", walking `cycle`, tonic-anchored at
both ends.

**Every numeral above carries its one diatonic quality and no other.** That is the finding; the
corpus comparison below is what established it, and it withdrew two louder claims on the way.

## The operator's question, answered: yes, the spans are closed units

> *"if the planner considered that the piece without separate cadence is 10 bars, we're up shit
> creek"*

**Confirmed by the grid, and the cadence layer is not what closes them.** Every span ends with the
same formula *in the harmony itself*:

```
seed 1000, bars  9-10.5   C:  IV  V | V  I
seed 1000, bars 22-23.5   G:  IV  V | V  I
seed 1000, bars 28-29.5   C:  IV  V | V  I
```

So deleting the interior cadence renderer — #0289's leading candidate, adding `broken_chord` to
`CONTINUOUS_FLOW_IDIOMS` — **leaves `IV V V I` sitting in the grid at bar 9-10 and still sounds like
an arrival.** The piece is authored as three closed blocks; the cadence only puts a hat on what the
harmony already did.

## PREMISE HALF-CORRECTED 2026-08-07 — the planner half is done, and it was not enough

§18 was built and proven: the planner now emits **7 qualities and 48.1% sevenths**, per-piece
profiles differ by seed, the byte-identity gate holds for every unadopted genre. **"The planner emits
root motion with no quality" is now false.**

**The symptom below survives anyway.** Seed 1003 draws a seventh on 11 of 24 chords and its `.note`
is BYTE-IDENTICAL to the pre-change run. The broken-chord figure re-derives a triad from scale
position and never reads `slot.chord_pcs` — `FIGURATION_CHORD_TONE_LADDER = (0, 2, 4, 7, 9)` is
1-3-5-8-10 by scale step, and a seventh is a rung on no shape. Filed as **#0291**.

So this finding's diagnosis was half right and one layer too high. It stays **open** because its
symptom — the sounding prelude is plain triads — is unchanged. What closes it is #0291, not §18.

## The grid IS the form, which is why this reaches the ear

`L1 Plan: 29 bars | 0 entries | 0 episodes | 3 cadences`. The figuration prelude has **no thematic
architecture at all** — no entries, no episodes. It is a harmonic grid with figuration poured over it,
so the grid is the whole of the piece's form and a defect in the grid has nothing above it to hide
behind.

It passes every existing check: **0 errors** at all three seeds. Nothing in the tree inspects chord
quality at plan level.

## MEASURED against the corpus, 2026-08-06 — and it corrected this finding twice

126 Bach preludes with a `tHarmony` reading, per-bar prevailing chord, against our three seeds:

| | Bach (126 preludes) | ours (seeds 1000/1001/1002) |
|---|---|---|
| chords per piece | median 37 | 35 / 70 / 37 |
| **distinct ROOTS** | **median 8**, p10 6, min 4 | **6 / 8 / 7** |
| **distinct (root, QUALITY)** | **median 18**, p10 11 | **6 / 8 / 7** |
| longest doubled run | median 0.059, p90 0.179 | 0.200 / 0.171 / 0.081 |

**Two claims this finding opened with are now WITHDRAWN.**

* **"Five chords, an impoverished vocabulary" — FALSE on roots.** Bach's median is 8 distinct roots
  and **54% of his preludes use 8 or fewer**. Our root count is dead normal. A small root vocabulary
  is not the defect and must not be "fixed".
* **"One formula run repeatedly" — OVERSTATED.** The 38% figure came from counting repeats in
  *relative numerals*, which counts a transposed restatement as a repeat; Bach's measure is absolute.
  Re-measured in absolute roots, ours is 0.081-0.200 against a Bach p90 of 0.179. **Elevated at the
  top end, not an outlier.** Repetition is a symptom, not the disease.

**THE DEFECT IS CHORD QUALITY — and "quality" means one precise thing.** `tHarmony.quality` is a
closed set of eight values naming the chord's internal interval structure and nothing else, measured
over all 162,461 harmony rows:

| `dom7` | `major` | `minor7` | `minor` | `major7` | `halfdim7` | `diminished` | `dim7` |
|---|---|---|---|---|---|---|---|
| 23.2% | 18.5% | 16.6% | 14.6% | 13.8% | 6.7% | 6.6% | 0.002% |

**60.3% of Bach's harmony is SEVENTH chords.** Plain triads are 33.1%.

**Our prelude's whole vocabulary is `I IV V ii vi` — five plain triads.** We generate from a third of
Bach's harmonic surface and omit the majority of it.

**An earlier draft of this paragraph called "applied dominants, sevenths, diminished, borrowed chords,
mixture" all qualities. Three of those five are not** (corrected 2026-08-06). Sevenths and diminished
are qualities. An **applied dominant** is a *relationship* — its quality is `major` or `dom7`. A
**borrowed** chord is a *source*. Both show up in this measurement as an off-diatonic quality on a
diatonic root (in C, root D as `major` rather than `minor`), which is why the (root, quality) count
catches them — but they are the cause, not the observable. Naming them as qualities would send the
fix looking for the wrong mechanism.

## It is NOT a representational limit — the plan can already say it

`HarmonicSlot` (`domain_harmony.py:11`) carries **`chord_pcs: frozenset[int]`**, an arbitrary
pitch-class set, so a four-note chord is expressible today. Its `numeral` field's own docstring says
**`"V/V" = secondary dominant`**, so applied dominants are already in the vocabulary. It also carries
`raised_natural_pcs` for exactly the chromatic case.

**Nothing asks for any of it.** `plan_figuration_progression` walks a degree cycle one root per bar,
and the quality follows from the degree. The gap is in the progression planner, not the schema — so
the fix does not need a data-model change, which makes it much cheaper than it first looked.

## Why the campaign could not see it

Both of the campaign's harmonic measurements are **quality-blind by construction**:

* **A2** asked for the *functional* vocabulary — T / PD / D. A function histogram cannot distinguish
  a diatonic `ii` from an applied `V/V`; both are PD.
* **A3** asked for *root-motion classes* — step / third / fifth / same. Root motion discards quality
  entirely; `C -> D minor` and `C -> D major` are the same measurement.

So the campaign measured harmony twice, at length, and **neither instrument could register the thing
that is wrong**. This is not an oversight of diligence; it is the abstraction choosing what could be
seen. It also explains why A3 came back empty: a transition table over quality-blind classes has
little sequential information *because the information is in the quality*.

## Repro

```
python tools/compose.py --genre prelude --home-key C --seed 1002 --out <dir>
grep "L2h Harmony bar" <dir>/prelude_C_1002.trace
```

Compare the first 14 chords with the next 14.

## Resolution shape

This is a **design** question about what a prelude's harmony is, not a bug with a site. Do not patch
the sequence generator.

1. **Chord QUALITY becomes a planned quantity.** Today the degree tuple determines it: `V` is major
   because it is `V`. Bach's 18 pairs over 8 roots is ~2.25 qualities per root, so the plan needs to
   be able to say *this* `V` is a seventh, *this* `ii` is an applied dominant of `V`, *this* `IV` is
   borrowed. **Measure the quality distribution per degree before choosing a mechanism** — the mine
   in this finding reports pairs but not which qualities attach to which scale degree, and that is
   the next measurement, not a guess.
2. **Do not widen the ROOT vocabulary.** Measured: our root count is normal and 54% of Bach's
   preludes use 8 or fewer. Adding roots would move us away from him.
3. **The chromaticism work is adjacent and already measured** — Bach's chromaticism is 75.9% modal
   mixture, and mixture is precisely a quality change on an existing root. That prior measurement and
   this one are the same finding seen from two sides.
4. #0289's cadence candidates stay valid but are **downstream**, and so is the span/journey question:
   both change how the blocks are punctuated, not what the chords are.

**Do not treat #0289's fix as addressing this.** The two must not be merged in the same breath, or a
second audition will be read as vindicating a change that did not touch the cause.

## Related

- **#0289** — the interior cadence. A symptom of this, and explicitly not the disease.
- The scattered-reprise finding — same class of blind spot (verbatim repetition invisible to the
  guards) at the note layer rather than the plan layer.

## Resolution

Closed 2026-08-07 on its own scope, which is the PLANNER.

`harmonic_planner_resolve._resolve` now DRAWS a quality per diatonic slot from the mined table
instead of taking the one triad its degree implies — `_drawn_chord`, gated on a `QualityContext`
whose mere presence is the adoption switch, so a model that has not adopted a profile is unchanged
down to the pitch class. The vocabulary has one home (`theory/chord_spelling.py`,
`QUALITY_TEMPLATES`) shared with the corpus identifier, so a mined table cannot be read back against
a different spelling than it measured. Seven qualities and 48.1% sevenths reach the grid, and the
profile differs per seed. The two dominant branches deliberately do not draw: `dominant_triad_pcs`
is the B2 leading-tone contract and a drawn `diminished` there would delete the leading tone.

**The finding's headline symptom is NOT fixed, and this closure does not claim it is.** The
sounding prelude is still plain triads, because the renderer discards the drawn quality — measured
by byte-identity, not argued. That is a defect one layer down, it was split out as **#0291**, and
#0291 is `wontfix` under the same 2026-08-07 VM ruling. So:

- the plan now says what Bach's grid says;
- the surface still does not;
- the route to the surface is the mined realizer, not a patch to the legacy figure engine.

**Premise correction, kept visible.** This finding said "the planner emits root motion with no
quality." That was true when filed and is now false. It is corrected here rather than deleted so
the claim is not re-raised from the same prose.
