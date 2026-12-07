# M5, PHRASING: what the corpus can say about how the line groups, and what it can never say

> **SUPERSEDED 2026-09-25 by `docs/Tier3_Design/cello_prelude_passage.md`.** The cello prelude composes on
> the violin's passage engine (C1), and the rules layer that commissioned this study was deleted with the
> weave (that design's §5.5). The phrasing MEASUREMENTS here stay the corpus record the rewrite cites; no
> code reads them. M5 itself stayed a design: `tools/mine_cello_prelude_phrasing.py` and `phrasing.yaml`
> were never written. Of the inputs it names, `texture.yaml`, `cells.yaml` and `shape.yaml` (and their
> miners) went with the weave (commit 6444376cb); `arc`, `figures`, `register`, `chains`, `strands` and
> `plan` remain in `data/mined/cello_preludes/`, their miners in `tools/research/`.

> Its own Tier-3 design. `cello_prelude.md` S22 is the POOLING SETTLEMENT and is a different
> document; the rules-layer master that commissions both is `cello_prelude_rules_layer.md`.

*Written to be folded into `cello_prelude.md` as section 22. Bar numbers 1-based; positions are
(bar − 1) / bars; tick figures are ppq 384 unless stated. Every number tagged **[MEAS]** below was
re-derived against `corpus/canonical.db` (built 2026-09-17, the stamp in
`data/mined/cello_preludes/provenance.json`) while writing this section.*

---

## 1. Verdict

**Phrasing can be mined, but only as GROUPING — where the line's joints fall, and how the line behaves
approaching and leaving one. It cannot be mined as ARTICULATION.** The corpus holds no slur, no bowing,
no accent, no dynamic and no fermata, and the one field that looks like articulation — `release_tick` —
is a **constant 95% scaling of the notated length** in this slice, so it carries the written note value
and nothing else.

The second half of that verdict is load-bearing, because the obvious phrasing mine is the wrong one.
*Breath* is the natural first hypothesis and it is **refuted by the data, not by taste**: across the 193
bars of the core family (BWV 1007/1008/1009) there are **four** silences of a semiquaver or more, and BWV
1007 has **zero** — its 654 onsets sit on an unbroken 96-tick grid, 651 of 653 inter-onset intervals
identical. **[MEAS]** Bach did not write breath into this repertoire, so a mine cannot find it and a
generator cannot imitate it.

What is left is real and is what the engine needs: **in a continuous single line, phrasing is carried by
the figure and the register between harmonic joints, never by silence.** That is measurable from what
`tNote` holds, and most of the evidence channels are already mined — M5 is predominantly a JOIN over
`arc.yaml`, `figures.yaml`, `register.yaml`, `chains.yaml` and `strands.yaml`, plus a small set of new
per-span shape statistics read from the notes.

---

## 2. What `canonical.db` actually holds per note [MEAS]

`tNote` is thirteen columns and nothing hides behind them:

```
tNote (ID, actuator, midiNote, velocity, onset_tick, release_tick,
       rawOffset, Offset, Duration, bar, beat, durationDoubt,
       derivation, quantise_stamp)
```

Its only optional companions are `tNoteJunk (note, reason)` and `tNoteReleaseDoubt (note, doubt)`.
`tNoteDeco` adds derived melodic facts (`mel_interval`, `leap_or_step`, `contour`, `beat_strength`,
`on_beat`, `degree`, `inflection`, `pitch_class`) and `tNoteRole` a Tier-2 role label. **There is no slur
table, no articulation column, no dynamic relation, no ornament mark and no `tEvent`** — the live DB has
33 tables and none of them is one. Articulation was not elided for later recovery: MIDI `control_change`
(126,568 rows), `pitch_bend`, `channel_pressure` and the rest of the transport went with `tTrack` at the
entity-model reversal and **are not recoverable without a rebuild** — and a rebuild would not produce
articulation either, because the sources do not carry it.

### Velocity is one value

| movement | distinct velocities |
|---|---|
| BWV 1007–1012/1 | **`[127]`**, every note, all six **[MEAS]** |

`texture.yaml` already records this as `onset_spread.<work>.distinct_velocities_in_the_movement`. The
comparator BWV 1006/1 has five values (100 ×1438, 75 ×166, 90, 95, 85) — a sequencer's accent scheme on a
different source, not Bach's dynamics, and it must not be read as one.

### The gate is a 95% scaling of the notated length, and nothing else

Gate lengths in this slice cluster on a handful of values, and each is the same fixed fraction of a
notated duration: **[MEAS]**

| notated (ticks) | value | gate written | ratio |
|---|---|---|---|
| 48 | 1/32 | 48 | 1.000 |
| 96 | 1/16 | **92** | 0.958 |
| 192 | 1/8 | **183** | 0.953 |
| 288 | dotted 1/8 | **274** | 0.951 |
| 384 | 1/4 | **365** | 0.951 |
| 576 | dotted 1/4 | **548** | 0.951 |
| 768 | 1/2 | **730** | 0.951 |
| 1152 | dotted 1/2 | **1095** | 0.951 |
| 1536 | 1/1 | **1460** | 0.951 |

The per-pair modal shortfall `ioi − gate` is **4 ticks** (BWV 1007/1008/1009/1011) or **9** (1010) — i.e.
5% of a semiquaver or of a quaver. That is `quantise_gate`'s *articulation constant*, and the module
already says what it is worth: *"the fingerprint of the writing tool"*.

**The consequence that decides this whole design: because the shortfall is a RATIO, it scales with the
note.** A whole-bar chord in BWV 1008 (bars 59–62, three notes each, notated 1152 ticks) is gated at
1095, leaving a 57-tick hole before the next downbeat. **A gate-derived "breath" therefore fires wherever
the note is long — which is exactly where a phrase ends — and would confirm any breath hypothesis by
construction.** It is a restatement of *long note*, never evidence of a rest.

### The two-actuator hazard

Every one of these movements has **two** actuators, and the second is not empty:

| movement | actuator 1 notes | actuator 2 notes | durationDoubt |
|---|---|---|---|
| BWV 1007 | 631 | 30 (bars 33–36, the bariolage) | 3 |
| BWV 1008 | 647 | 2 | 6 |
| BWV 1009 | 945 | 88 | 5 |
| BWV 1010 | 786 | 74 | **828 of 860** |
| BWV 1011 | 979 | 435 | 33 |
| BWV 1012 | 1151 | 276 | **757 of 1427** |

Reading IOIs **per actuator** manufactures rests: on actuator 1 of BWV 1007 the interleaved bariolage
produces **40 apparent notated rests in bars 33–36**; on the merged line there are **zero**. **[MEAS]**
M5 must read the merged movement line, junk excluded, co-onset unisons deduplicated as `register.yaml`
already does (`parts[].duplicates`).

---

## 3. The silence measurement, stated once so it is never re-litigated [MEAS]

Two independent axes agree.

*Gate axis* (`arc.yaml`'s own `_silences`, floor 1/16 whole note):

| | 1007 | 1008 | 1009 | 1010 | 1011 intro | 1011 fugue | 1012 | 1006 |
|---|---|---|---|---|---|---|---|---|
| silences | **0** | 1 | 3 | 1 | **0** | 2 | 6 | **0** |

*Notated axis* (`ioi − Duration` on the merged line, `durationDoubt = 0` only):

| | 1007 | 1008 | 1009 | 1010 | 1011 | 1012 |
|---|---|---|---|---|---|---|
| notes followed by a notated rest | **0** | 1 | 3 | *unmeasurable* | 50 | *unmeasurable* |
| pairs skipped as doubtful | 0 | 0 | 1 | **814 of 846** | 22 | **743 of 1413** |

Three conclusions, all binding on M5:

1. **The core family has four silences in 193 bars.** Silence is not a phrasing channel here.
2. **BWV 1011 is the exception** (50 rests, sizes 1/8 up to 3/2) and it is a French-overture introduction
   — a different genre wearing the word *prelude*. `arc.yaml` already splits it `1011 intro` /
   `1011 fugue` and the family list already excludes it (`summary.out_of_family`). M5 keeps that split.
3. **BWV 1010 and 1012 cannot answer the rest question at all**, because 96% and 53% of their notes carry
   `durationDoubt = 1`. That is a *refusal to state*, and M5 must emit it as one — never a zero.

The onset grid says the same thing for BWV 1007 more bluntly: 651 of 653 inter-onset intervals are
exactly 96 ticks. **There is no rhythmic surface to phrase with.**

---

## 4. What CAN be measured

Six channels, each derived from `midiNote` + `onset_tick` + `bar`/`beat` + the harmony already mined.

| # | channel | source | grain |
|---|---|---|---|
| C1 | **harmonic arrival** — graded cadence, half cadence, tonicisation, key-region entry | `arc.yaml`; already unified by `texture.yaml` `form_events.<work>` as `bar:beat (pos) kind: detail` | bar:beat |
| C2 | **bass event** — pedal start/end, bass function change | `arc.yaml` pedals; `strands.yaml` `bass_functions` | bar |
| C3 | **figure change** — family change, stable-passage start, exact-period region edge | `figures.yaml` `change_points`, `stable_family_passages`, `exact_period_regions` | bar (half-bar tile beneath) |
| C4 | **rhythm break** — an IOI ≥ 2× the bar's currency; a 32nd-note run start; a note-value run start | `figures.yaml` stream breaks / `bar_periods`; recomputed on the merged line | bar:beat |
| C5 | **register event** — per-bar lo/hi/median moving ≥ an octave; entry into the apex or nadir band | `register.yaml` `per_bar`, `apex`/`nadir` `band_bar_runs` | bar |
| C6 | **restatement** — a passage return or an opening return | `figures.yaml` `passage_returns`; `arc.yaml` `opening_returns_m4` | bar |

And, *inside* a span, four shape statistics nothing currently computes:

- **density** — onsets per bar, and its trend across the span's half-bar windows;
- **arch** — the series of per-window highest seats, classified `climb` / `arch` / `retreat` / `static`
  by its turn structure;
- **width** — each window's span in semitones, and whether the last window is narrower than the span's
  mean (the *thinning* the operator ruled the invention wants);
- **seam** — the interval from a span's last note to the next span's first, and the two notes' scale
  degrees. **In a corpus with no rests, the seam is the only place a joint can be heard**, and it is a
  pitch event.

---

## 5. What must NEVER be claimed, and the reason

| claim | why it is unavailable |
|---|---|
| slurs, bowing, legato/staccato, phrase marks | no column, no relation, no `tEvent`; never loaded |
| dynamics, accents, `sf`, terraced levels | `velocity` is the single value 127 in all six movements |
| a breath, a lift, a bow change | the gate is a 0.95 ratio; a gate "gap" restates note length |
| tempo, rubato, ritardando, agogic stretch | tempo is dropped entire from the corpus (E13) |
| fermata, caesura, pause | no event of any kind survives the load |
| ornament notation (trill sign vs written-out) | ornaments are literal notes; only a heuristic IOI run separates them, and `strands.yaml` already owns that heuristic and its thresholds |
| a rest in BWV 1010 or BWV 1012 | 814 of 846 and 743 of 1413 note pairs are `durationDoubt = 1`; the honest output is *withheld* |
| "Bach breathes every N bars" | four silences in 193 core bars; there is no distribution to fit |
| a phrase length read off register turns alone | turns run **1 per 1.5–2.5 bars** at the half-bar grain and **1 per 1.7–4.0 bars** at the bar grain — the figure's own oscillation; `plan.yaml` `negative_results.bar_lows_direction_persistence_not_above_chance` already records BWV 1007 at 0.412 against a 0.52 chance baseline **[MEAS]** |

The last row is the trap to name loudest: register turns *look* like gestures and are not. A joint rule
built on them alone is fitting noise.

---

## 6. What is already mined that is phrase-adjacent

| fact | file | key path |
|---|---|---|
| silences from the gates | `arc.yaml` | `summary.silences.<work>`; per part `parts.<work>.silences`; per phase `parts.<work>.phases[].silences` |
| stream breaks (IOI ≥ 2× currency) | `arc.yaml` | `parts.<work>.stream_breaks` (BWV 1007: `['22: ioi 3/16', '29: ioi 1/8']`) |
| the floors that define both | `arc.yaml` | `meta.parameters.silence_min_whole_notes: 1/16`, `stream_break_factor: 2` |
| **phases** — a bar-level segmentation with its reasons | `arc.yaml` | `parts.<work>.phases[]` → `name`, `bars`, `opened_by`, `keys`, `bass_pedal`, `figure_classes`, `onsets`, `lo`/`hi`, `ends_with_cadence` |
| cadences, half cadences, tonicisations, key regions | `arc.yaml` | `parts.<work>.regions[].cadences_inside`, `summary.interior_home_cadences`, `summary.half_cadences`, `validation.hand_read_arrivals.rows` (26 hand-read arrivals, 23 found) |
| figure family change points **with their coinciding reasons** | `figures.yaml` | `movements.<work>.sections[].figures.change_points[]` → `{from, to, at: [reasons]}` |
| stable figure passages | `figures.yaml` | `…figures.stable_family_passages` (BWV 1007: 9 passages over 42 bars) |
| the figure's self-similarity unit | `figures.yaml` | `…unit.{lag_whole_notes, bars, bar_coverage}`; per-bar `bar_periods.{exact, shape}`; `exact_period_regions` |
| tile runs (exact / shape / contour / class) | `figures.yaml` | `…figures.runs.<kind>.{runs, max, mean, histogram}` |
| the half-bar seam's transposition | `figures.yaml` | `…refit.{tile_pairs, exact_repeat, shape_kept_refit, shape_changed, slot_moves, examples}` |
| per-bar register, 4-bar windows, apex/nadir bands | `register.yaml` | `preludes[].parts[].register.{per_bar, windows_4_bar, apex, nadir}` |
| the form-event inventory, already unified at bar:beat | `texture.yaml` | `form_events.<work>`, `form_event_counts.<work>` |
| texture-change inventory by kind | `texture.yaml` | `texture_change_counts.<work>` — `figure_family, unit, note_value, rhythm_break, silence, multistop, register_leap` |
| **the coincidence test, with a circular-shift null already built** | `texture.yaml` | `alignment_whole_part.<change_kind>.<event_set>.{<work>, pooled}` → `coincident`, `within_1_bar`, `p_as_close`, `p_as_coincident`; and `alignment_body_without_close_window` |
| per-bar chord roots (hand-read) | `chains.yaml` | `hand_roots`, `hand_chain_links`, `hand_two_chord_bars` |
| the bass strand and its functions | `strands.yaml` | `passages`, `bass_functions`, `voice_leading_pairs` |
| the beat-grain cell vocabulary | `cells.yaml` | `vocabulary`, `vocabulary_by_cell`, `bar_pattern_vocabulary`, `bar_lowest_cell` |
| arrivals as a plan layer | `plan.yaml` | `g5_bass`, `g6_climb`, `g9_openings`; **and the negatives** in `negative_results` |

The already-measured headline: **figure-family changes sit nearer independent form events than their own
spacing explains** — pooled over the three core preludes, 40/77 coincident and 68/77 within a bar, with
`p_as_close = 0.023` against 221,154 circular-shift combinations. **The joints are real and already
demonstrated.** What is missing is not evidence that joints exist; it is a *segmentation* built from them
and a description of what the line does between them.

---

## 7. The gap M5 fills: nobody occupies the 2–4 bar band

| layer | grain | who owns it |
|---|---|---|
| the cell | one notated beat (4 semiquavers) | `cells.yaml` |
| the tile / figure unit | **half a bar** (`unit.bars: 1/2`, `tile_whole_notes: 1/2`) | `figures.yaml` |
| **the phrase** | **2–4 bars** | **nothing** |
| the phase | ≥ 3 whole notes, i.e. ≥ 3 bars of 4/4, typically 4–10 — `_MIN_PHASE_WHOLE = 3`, `_MIN_PHASE_SHARE = 1/16` | `arc.yaml` |
| the section | exordium / body / conclusion | `arc.yaml`; also Tier-2 `tSection` at confidence 0.4 |

`arc.phases` is the nearest thing and is deliberately coarser: BWV 1007 gets 8 phases over 42 bars (mean
5.25 bars), and its boundary floor of 3 whole notes forbids anything shorter. It is also *priority-ranked
and thinned* (`_PRI_BLOCK` … `_PRI_FIGURE`, one boundary per bar, fences at the floor) — it answers
*where does the FORM turn*, not *where does the LINE group*.

Tier-2's own labels do not fill the gap either: `tCadence` finds **1** cadence in BWV 1007 and **2** in
BWV 1009, and `tSection` carries `confidence 0.4`. **M5 must not read them.** The `[READER]` tag already
rules the Tier-2 chord reader not design-grade; the hand-read grid in `chains.yaml` is the harmonic
authority here, as it is for `shape.yaml` and `cells.yaml`.

---

## 8. The design — M5, `tools/mine_cello_prelude_phrasing.py` → `phrasing.yaml`

### 22.7.1 Population, inputs, axis

- **Population:** the preferred movement 1 of BWV 1007, 1008, 1009 (the family; `arc.yaml`'s
  `summary.family_parts`), selected by catalogue (`tMovement → tFile → tWork`), never by id. BWV 1010 and
  1012 are **secondary**, and every statistic depending on a notated length is *withheld* for them by
  name (§22.2). BWV 1011 is read as its `intro` / `fugue` split and is out of family. BWV 1006 is the
  comparator.
- **Inputs, reused and never re-derived,** each asserted to carry this corpus's stamp and the same
  movement ids: `arc.yaml`, `figures.yaml`, `register.yaml`, `chains.yaml` (hand roots), `strands.yaml`,
  `texture.yaml`. Shared definitions are **imported from the sibling tools** — `_SILENCE_MIN`,
  `_BREAK_FACTOR`, `_CLOSE_BARS`, `_PEDAL_BLOCK_BARS` from `mine_cello_prelude_arc`; `_FAMILY_OF`,
  `_STEP_MAX`, `_FLOURISH_IOI` from `mine_cello_prelude_figures`; `_OCTAVE` from
  `mine_cello_prelude_register` — and asserted equal to the values the input files record. Never
  restated.
- **Notes:** `MovementGrid` / `movement_grid` from `analysis.io.canonical_grid` for bar and beat; the
  merged movement line (**both actuators**, `tNoteJunk` excluded, co-onset unisons deduplicated); IOI on
  the merged onset set only.
- **The gate is not read.** `gate_constant` is computed during quantise and **never persisted**, so a
  consumer cannot even discover which regime a movement is in. `Duration` + `durationDoubt` is the
  corpus's own answer and is the only length M5 reads. A rest is `ioi − Duration > 0` with
  `durationDoubt = 0`; a doubtful pair yields **withheld**, never zero.

### 22.7.2 The joint

A **joint candidate** is a bar (with a half-bar refinement where its evidence is sub-bar) at which one or
more of C1…C6 fires. The evidence is *not* summed into a score.

- **Tolerance window** `W ∈ {0, 1}` bars — channels within W of each other count as coinciding.
- **Threshold** `K ∈ {2, 3, 4}` distinct channels.
- The mine **sweeps the full 3 × 2 grid** and publishes, for every cell: the joint list, the phrase-length
  distribution it induces, and the null result. It **selects nothing.** Where the six cells disagree, the
  file says so in a `target: none` field with the scatter beside it, exactly as `mine_canon_register.yaml`
  records its refusal to average a 27-semitone spread. Choosing a cell is the operator's, through Bob.
- **Null:** the circular shift `texture.py` already implements — shift the joint positions by every whole
  number of bars 1…bars−1 modulo the part length, events held fixed; report `p_as_close` and
  `p_as_coincident`; pool across the three preludes over every combination of per-prelude shifts. Whole
  bars preserve metric position, so the null does not reward the trivial bar-line alignment. **A cell
  whose joints do not beat this null is reported as failing it and is not used.**
- **C3 is excluded from the independent set whenever the statistic under test is a figure statistic**,
  for the same reason `texture.py` separates `PHASE_BOUNDARY_TEXTURE`: measuring the figure against a
  joint the figure defined is circular.

### 22.7.3 The phrase record

For each span between consecutive joints, under each sweep cell:

| key | what it is |
|---|---|
| `bars`, `length_bars`, `at`, `end_at` | position, as every sibling file writes it |
| `opened_by` | the channels that fired, verbatim, the way `arc.phases[].opened_by` reads |
| `onsets`, `onsets_per_bar` | density |
| `density_trend` | sign of the onsets-per-window trend across its half-bar windows |
| `window_tops`, `window_lows` | per half-bar window highest / lowest seat |
| `arch` | `climb` / `arch` / `retreat` / `static`, from the turn structure of `window_tops` |
| `width_mean`, `width_last`, `narrows` | per-window semitone span; `narrows` = `width_last < width_mean` |
| `figure_classes`, `family` | from `figures.yaml`, already per bar |
| `root_path` | the hand-read roots crossed (`chains.yaml`) |
| `degree_first`, `degree_last` | scale degree of the span's first and last note in the bar's local key |
| `seam_interval`, `seam_direction` | last note of this span → first note of the next |
| `rest_after` | the notated rest, or **`withheld`** when `durationDoubt = 1` |

Per prelude: the length distribution (`mean`, `median`, `histogram`), the `arch` distribution, the
`narrows` share, and the seam-interval histogram.

### 22.7.4 Output file

`data/mined/cello_preludes/phrasing.yaml`, with the sections every sibling carries: `meta` (measure,
tool, slice, movement_ids, corpus stamp, `interpret_version`, inputs with their asserted stamps,
parameters, notes), `validation`, `claims`, `negative_results`, per-prelude `parts`, and `summary`.
A measurement, never a gate: **exit code 0 always.**

Re-run: `.venv\Scripts\python.exe tools\mine_cello_prelude_phrasing.py --db corpus\canonical.db`

### 22.7.5 Validation, and the fixtures it must be able to fail

Per CLAUDE.md § *Testing*, a validator ships with fixtures it must reject. For a measurement tool that
means claims it must be able to **fail**:

1. `hand_read_joints` — an independent hand read of the joints in BWV 1007 (all 42 bars) and BWV 1009, as
   `arc.yaml`'s `validation.hand_read_arrivals` does with its 26 rows. The mine reports `found` /
   `not_found` per row **and is never fitted to them**. A cell that recovers 4 of 12 says so.
2. `silences_agree` — the gate axis (`arc.yaml`'s `summary.silences`) and the notated axis
   (`ioi − Duration`) must agree movement by movement, and the tool asserts it. They do today: 0 / 1 / 3
   for BWV 1007 / 1008 / 1009 on both. **[MEAS]**
3. `merged_line_vs_per_actuator` — the tool computes the rest count both ways and records the difference.
   It must reproduce **40 → 0 for BWV 1007** (§22.1); if it does not, the merge is broken.
4. `withheld_reported` — BWV 1010 and BWV 1012 must appear with `rest_after: withheld` on ≥ 50% of spans,
   never with a zero.
5. `null_beaten` — every published joint set carries its `p_as_close` / `p_as_coincident`. A cell that
   does not beat its null is published **with that fact**, not dropped.

### 22.7.6 Refusals the tool encodes

- It does not read `release_tick`, `velocity`, `tCadence` or `tSection`.
- It emits no articulation, dynamic, tempo or breath field of any kind — there is no key in the schema
  for one, so a later reader cannot invent it.
- It refuses a movement whose metre map is unusable rather than defaulting (`movement_grid` already
  asserts this).
- On a doubtful length it withholds; it never substitutes 0.

---

## 9. What this gives the generator

This is the point of contact with §21.9's synthesis — *keep the cell as the generator, make the strands
weights on it rather than targets it must hit.*

A phrase record supplies **three weights and one gate**, all of them outputs the cell chain is steered
toward rather than pitches it must strike, so nothing can fail and nothing has to be placed:

1. **`arch`** weights the window-to-window motion of the cell chain across the span (the `window_motion`
   hook §21.9 names), so a span climbs, arches or retreats as a whole instead of each window drawing
   independently.
2. **`density_trend` + `narrows`** weight the last window of a span toward fewer distinct seats and a
   narrower span — *thinning at the joint*, the operator's standing ruling, and the only way a joint can
   be heard in a surface with no rests.
3. **`seam_interval`** weights the first cell of the next span against the last note of this one, which
   is where the grouping actually becomes audible.
4. **The joint is where the cell chain is permitted to RESET** — to stop refitting the previous tile and
   state a new shape. `figures.yaml` already measures the cost of getting this wrong: BWV 1007 has 83
   tile seams of which 50 are `shape_changed`, so shape change on its own is not a joint, and a generator
   that resets at every seam produces the gravel Bob heard (immediate-repeat rate 0.155 for the weave
   against Bach's 0.026).

---

## 10. What the goal requires that this does not address

Stated before proposing, per CLAUDE.md § *Designing*.

1. **It does not produce phrasing as a performer means it.** The operator said "phrasing"; a cellist
   means slur, bow, breath and shaped dynamics. **The corpus holds none of that, and M5 cannot
   manufacture it.** If audible articulation is what he wants, the lever is the **humanisation and render
   path** (`docs/Tier5_Guides/humanisation.md`; the Philharmonia patch already switches short-bow vs
   sustained per note on keys 25/24) — **not a corpus mine**, and a different session with a different
   authority. M5 tells that path *where the groups are*; it cannot tell it how to bow them.
2. **It does not settle the phrase's grain.** It publishes a 3 × 2 sweep and refuses to pick. Picking is
   an ear judgement, and the operator judges B alone.
3. **It measures three preludes' worth of joints.** BWV 1007/1008/1009 give roughly 193 bars; at a 2–4
   bar phrase that is 50–95 spans, and per-`arch`-class counts will be small. Every distribution must
   carry its n, and anything under ~10 is **[WEAK]**.
4. **It does not explain why a joint is where it is.** Coincidence of channels is not causation, and the
   null only says the joints are not spaced at random.
5. **It does not touch the binding constraint Bob named.** His verdict was *"there is no figuration"* — a
   within-window defect, not a between-phrase one. M5 makes a correct surface group correctly; it does
   not make an incorrect surface correct. **It must not be built before the cell/weight synthesis, or it
   will be measuring joints in gravel.**
6. **BWV 1010 and 1012 stay half-dark.** Their `durationDoubt` rates mean the notated-length channel is
   withheld for them, and no amount of care recovers it short of a re-import from a better source.

---

## 11. Build order

| step | what | gate |
|---|---|---|
| 0 | §21.9's synthesis lands (cell as generator, strands as weights) | Bob on the surface |
| 1 | M5's reader: merged line, grid, input stamps, the §22.7.5 assertions | assertions 2 and 3 pass |
| 2 | Channels C1–C6 as a joint-candidate list per prelude | hand-read row 1 reported, not fitted |
| 3 | The K × W sweep + the circular-shift null (reuse `texture.py`'s) | assertion 5 |
| 4 | The phrase record and its per-prelude distributions | assertion 4 |
| 5 | `phrasing.yaml` written; §22.4's refusals restated in `meta.notes` | `validate.py`; measure the module's statement count directly before trusting lawcheck (M008, per CLAUDE.md § *Testing*) |
| 6 | Fold this section into `cello_prelude.md` as §22; add `phrasing.yaml` to §0's data list | doc drift is a defect — same commit |
