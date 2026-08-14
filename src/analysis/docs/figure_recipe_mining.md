# Figure-recipe mining (Item 1) + the DETECT bridge (Item 3) — design v2

> **RESULTS WITHDRAWN — this is the METHOD, not a current measurement.** Every figure in §7
> (and the probe counts quoted in §1a/§1b/§2a) was measured over the `wtc_prelude` discovery
> mined from the retired `bach.db`. That discovery and its decorated `.txt` set have been
> DELETED with the corpus rebuild, so the run is not even reproducible as it stands: re-mine
> against `canonical.db` before quoting any number here. The partition design, the free-vs-
> restated param split and the three falsifiability gates are unaffected.

Operator 2026-07-15. The device analyser mined the *relations* (schedule, hierarchy,
figure-order) but the `figures:` recipes stay skeletal: the live `base_recipes.yaml` binds each
figure to a realisation primitive (`{realize: broken_chord}`) and nothing else. The generative
`grammar.yaml` schema (`docs/Tier3_Design/grammar_yaml_schema.md` §figure-recipe) says a figure
recipe carries mined **currency / contour / pitch_source / motion / span_beats**. **Item 1
mines the params that are genuinely free of the figure's own definition** from the decorated
corpus, and ships the deterministic figure classifier item 3's DETECT reuses.

This is an **analysis deliverable**, not a composer change: it emits a regenerable
`runs/wtc_prelude/figure_recipes.yaml` + evidence sidecar. It does **not** overwrite the live
`data/grammars/device_schedule/base_recipes.yaml` — wiring richer recipes into the executor
changes the sound and is ear-gated (operator: don't merge ear-gated texture changes).

> **v2 supersedes v1** after a 4-lens adversarial critique (2026-07-15). The critique killed
> v1's independent-predicate filters (they double-attributed notes), its orthogonality claim
> (most params merely restated the filter), its pooled mining (hid a real bimodality), its
> "deterministic reproduction" claim (25% of pieces carry un-housed `V.x` figures), and its
> span/provenance framing. The record of what changed is in §7.

## 1. What a figure instance *is*: a per-cell PARTITION, not a bag of filters

A discovery JSON labels each figure with a **`bars` field** scoping it to bars and,
in the majority, to a *voice* (`S:1-2,5,8`; `1-34` = voiceless). A figure is a **short intra-bar
gesture**, coarser than a bar, so several figures share a bar. v1 ran an independent predicate per
figure — and a single note satisfied several at once (in single-voice BWV846 the half-note frame
was claimed by **both** `F.hold` and `F.arpeggio`; 30% of arpeggio-attributed notes were frame
tones — probed). Independent predicates do **not** isolate.

**v2: each cell's notes are PARTITIONED by a deterministic precedence — every note is claimed by
exactly one figure (the highest-precedence predicate that fires), or is left explicitly
`unclaimed`.** Precedence runs most-specific → least (the least-specific `hold` mops up only what
nothing else took):

| # | figure (primitive) | claims a note/run when… |
|---|---|---|
| 1 | `F.suspension` (suspend) | it is a tone **held across a strong beat, dissonant vs the sounding bass, resolving down by step** — recomputed from the tokens + the bass line, NOT by re-reading the decorator's `s` flag (§1a) |
| 2 | `F.hold` (hold) | rhy denominator ≤ `FRAME_DENOM` (4 = quarter or longer) — the sustained frame |
| 3 | `F.osc_axis` (oscillate) | a single pitch recurs on alternate grid positions against a moving partner — **any interval** (bariolage / broken-third): mines `axis_interval` (§1b) |
| 4 | `F.trill` (oscillate) | a fast (rhy ∈ {16,32}) narrow 2-pitch alternation, \|Δ\| ≤ `STEP_SEMITONES` |
| 5 | `V.turn` (oscillate) | a closed 4-note circle: C, C±a, C, C∓b returning to C (a,b ∈ 1..2) |
| 6 | `V.neighbour` (oscillate) | X, X±(1..`STEP_SEMITONES`), X — a single step-away-and-return |
| 7 | `F.arpeggio` (broken_chord) | in the **figuration band** (rhy ≥ 8): a run of ≥ `RUN_MIN` chord-tone (`=`) notes with a leap \|Δ\| ≥ `LEAP_SEMITONES` |
| 8 | `F.scale` (scale) | figuration band: a run of ≥ `RUN_MIN` stepwise (\|Δ\| ≤ `STEP_SEMITONES`) notes of one direction |

Voice scope: a voice-prefixed cell restricts to that voice's notes; a voiceless cell partitions
*all* voices' notes in the bar (precedence still yields one owner per note). The figuration band
floor (rhy ≥ 8) is what stops a sustained frame tone leaking into `arpeggio`/`scale`; `hold`
(rhy ≤ 4) and the figuration figures are therefore disjoint by note-value **and** by precedence.

### 1a. Suspension: bounded by the source (an offset-free `.txt`)
The critique's fix — recompute suspension independently of the decorator's `s` flag — needs each
note aligned to the bass note *sounding under it*, i.e. **offsets**, which the committed `.txt`
does not carry. So the item-1 `.txt` mine uses the decorator's `s` flag as the suspension signal
(honestly semi-circular) and emits suspension as **evidence only** (n, `s`-flag provenance, the
single-voice blind spot — single-voice pieces carry zero `s` flags because the lone voice is
treated as the bass, `is_upper` always false; probed), **not** a confident mined recipe. The
independent vs-bass recomputation joins beat-valued `span` as the **item-3 refinement over the
DB** (where `rawOffset` gives true vertical alignment). This bounds the claim to what the source
supports rather than overstating it.

### 1b. The oscillate family covers the corpus's real oscillation
v1's `trill`/`neighbour` (\|Δ\| ≤ 2) rejected the corpus's dominant oscillation idiom — bariolage
and broken-third have \|Δ\| ≥ 3 (probed: 867 bar1 ±3, 861 bar7 axis-82 vs 79/77/75, 858 bar4
axis-66 vs 70..77). `F.osc_axis` fires on axis-recurrence regardless of interval and mines an
`axis_interval` distribution; `V.x.bariolage` (9 pieces), `V.x.osc-brokenint`, `V.x.brokenthird`
bind to it. Schema §1a already says `oscillate` covers bariolage — v2 makes that true.

## 2. Mined params — `currency` ONLY; the shape fields are classifier-diagnostics (#0293)

> **REDUCED TO HONEST SIGNAL (#0293).** v2 mined per figure "the free param(s)" — but a later
> measurement showed the SHAPE fields (`contour`, `direction`, `axis_interval`, `notes_per_run`,
> and the `V.turn`/`V.neighbour` lengths) carry **no slice signal**: they are pinned by
> `classify`'s own constants (`RUN_MIN`, `LEAP_SEMITONES`, `_TURN_MAX`, `_NEIGHBOUR_MAX`), so two
> repertoires measured 10× apart in size return the same numbers. Only `currency` (the rhy_denom
> mix) is genuinely free of the shape predicate and separates the slices. So the mine now emits
> **`currency` as its one mined distribution**, plus the note-level **`confusion`** table (§3); the
> shape fields are relabelled **`evidence.classifier_diagnostics`** — reported for diagnosis, never
> a distribution the realizer picks from. `figure_recipes.build` implements this.

The v1 "filter fixes class, params are free" claim was already false for most param×figure pairs
(`pitch_source` is tautological once a filter keys on `=`; `currency` is censored to {16,32} for
trill and {≤4} for hold; `arch` is impossible for a one-direction scale). #0293 goes further: the
shape params that survived that cut still only restate the segmenter.

| figure | MINED distribution | `evidence.classifier_diagnostics` (pinned by classify — NOT mined) | other evidence |
|---|---|---|---|
| `F.arpeggio` | `currency` | `contour{up,down,arch}`, `notes_per_run` | pitch_source=chord_tones |
| `F.scale` | `currency` | `direction{up,down}`, `notes_per_run` | motion=step |
| `F.trill` | — | `axis_interval`, `notes_per_run` | `currency_censored` {16,32} |
| `F.osc_axis` | `currency` | `axis_interval`, `notes_per_run` | — |
| `V.turn` | — | `axis_interval`, `notes_per_run` | `currency_censored` |
| `V.neighbour` | — | `axis_interval`, `notes_per_run` | `currency_censored` |
| `F.hold` | — | `notes_per_run` | `currency_censored` {≤4}; frame degree |
| `F.suspension` | — | — | `currency_censored`; s-flag provenance |
| `F.subject` | — | **none** (schema: `state_subject` takes no params) | maj/min cell counts only |

- **currency** `{denom: weight}` — rhy-denom histogram over the figure's claimed notes, top-k,
  integer, **sum 100** — but **subdivision-relative** (§2a).
- **contour** `{up,down,arch}` / **direction** `{up,down}` — per claimed run.
- **notes_per_run** `[lo,hi]` — the exactly-observable run length in notes (see §2b for why the
  beat-valued `span_beats` is deferred).
- A recipe below `MIN_CELLS` (=8) is **withheld** (params blank, provenance `insufficient_n`).
  Every recipe stamps `n = (cells, pieces, runs)`.

### 2a. currency is subdivision-relative (don't average a bimodal population)
Per-piece dominant fast note-value is multimodal: 31 pieces 16th-dominant, 12 8th-, 4 32nd-, 1
64th- (probed over all 48). A pooled currency `{16:65,8:30,32:5}` describes no real prelude — it
averages a 16th population and a distinct 8th population. v2 keeps ONE shared figure vocabulary
(matching `base_recipes.yaml`'s architecture) but emits currency **both pooled and split by the
piece's prevailing subdivision**, and documents that the executor conditions currency on the
target piece's base subdivision rather than applying the pooled mean. Per-type figure recipes are a
future refinement (noted, not built).

### 2b. span_beats (in beats) is DEFERRED; notes_per_run is emitted instead
The critique argued span is directly measurable from the tokens' per-note rhy. **On inspection it
is not, from this source:** the committed decorated `.txt` token is `PITCH:DEG:RHY:FLAGS` — it
carries note *values* but **no offset**, so rests are invisible and a run's true onset span is
not recoverable (summing durations both double-counts flattened polyphony *and* ignores rests).
The beat-valued `span_beats` therefore needs the offset-bearing source (the corpus DB's
`rawOffset`), which is the item-3 detect-over-DB path — not the `.txt` mine. Item 1 emits
`notes_per_run` `[floor(p25), ceil(p75)]`, the **exactly-observable** run length in notes, which
the executor combines with the mined `currency` to get a beat span at generation time. D014
escalation: a finding is filed for beat-valued `span_beats` from `rawOffset` (item-3 refinement).

## 3. Falsifiability — the confusion + partition gates (E007/E004)

> **#0293 — the `self_keep` recall gate was REMOVED.** It asked what fraction of a figure's
> labelled cells the partition claims for it. But the discovery a mine is scored against is
> produced by `figure_shapes.classify` (the DETECT pass IS `classify` over every voice-bar), and
> the miner then re-runs `classify` on the same cells — so agreement is **analytic**: recall came
> back 1.0 for every figure, `passes` always `True`, coverage 100% with zero residue. A gate that
> cannot fail is not a gate, and emitting `passes: true` against it stated evidence that was never
> gathered. `MIN_SELF_KEEP` and `figure_gates.self_keep` are gone; the note-level **confusion**
> table (gate 2 below) does the honest work and is what the mine reports.



Constants are fixed **before** seeing results and live at minimal reach (L002). A "melodic step
= ≤2 semitones" constant already exists three times in `common/` (`PIECE_STEP_MAX_SEMITONES`,
`SMOOTHNESS_STEP_SEMITONES`, `HUMANISATION_STEP_SEMITONES`, all =2) — so `figure_run` **reuses**
`common.constants.PIECE_STEP_MAX_SEMITONES` (aliased `STEP_SEMITONES`) rather than adding a
fourth duplicate. (`device_labels.py:123`'s grandfathered inline `2` is pre-existing debt in a
pre-M008 file; hoisting it into all three domain owners is a cadence/humanisation-touching
refactor out of scope here — noted as a candidate finding, not fixed, to keep the decorator
byte-identical.) `FRAME_DENOM`=4, `RUN_MIN`=3, `LEAP_SEMITONES`=3, `MIN_CELLS`=8 are
module-private where used (`MIN_SELF_KEEP` was retired with its gate, #0293).

1. **Cross-selectivity confusion table.** Each figure's own share of the notes in its own cells,
   and where the rest go — the honest, and much less flattering, number (`F.arpeggio` claims 41%
   of the notes in its own cells, 26% unclaimed). This is the reported gate; the **turn/neighbour**
   pair is a required-to-separate entry.
2. **Partition consistency (voiceless multi-figure cells).** The union of claims covers the cell
   with **no note double-claimed** — the direct check that v1's double-attribution is gone.

Unit tests (E004 positive+negative × technical+musical): synthetic stepwise-16th run ⇒ `scale`
claims all, currency {16:100}; chord-leap run ⇒ `scale` claims none; a real `F.scale` cell ⇒
`direction` mined, 16-dominant currency; a drone (one repeated pitch) ⇒ **no** scale/arpeggio
claimed (rejects the "everything is a scale" degenerate).

## 4. Modules (M008 ≤80 SLOC/module, ≤30 SLOC/function; A008 pure core)

Under `analysis/device/`, pure (no RNG, no IO in the core; frozen dataclasses L022):
- `decorated_read.py` — **pure** `parse(text:str) -> DecoratedPiece(piece_id, tonic, mode,
  bars:{bar:{voice:[Tok]}})`, `Tok(midi, deg, rhy_denom, dotted, offset, flags, chordtone)`.
  File-open lives in the driver (A008). Reads the committed decorations (the exact bytes
  discovery labelled; no DB, no re-decorate drift).
- `device_bars.py` (extended, its existing home for bar parsing) — `parse_voice_bars(s) ->
  list[(voice|None, bar)]`, the ONE correct voice-aware parser (tolerates `S:1,17 A:3`, `B2:`,
  `17 A:3`); `parse_bars` is redefined as its bar-set projection (L017) — a **bug fix**: the old
  regex dropped bars on those formats. Committed ripple measured **zero** (no device
  path/classification changes); the regenerable relations (hierarchy/figure_order) gain a few
  correctly-parsed figure bars. The three messy strings ship as accept-fixtures; the old
  dropped-bar behaviour as the reject-fixture. (No separate `figure_cells.py` — bar parsing stays
  in its one home.)
- `figure_run.py` — shared run-extraction + predicates (step/leap/chord-tone/held) + the constants.
- `figure_shapes.py` — the partition classifier `classify(cell_toks, bass) -> {figure:[runs],
  unclaimed:[...]}` with the §1 precedence. **This is the item-3 figure-DETECT contract** (§5).
- `figure_shapes_osc.py` — the oscillate family (osc_axis/trill/turn/neighbour) if `figure_shapes`
  would exceed 80 SLOC.
- `figure_recipes.py` — aggregate the one mined field `currency` + the classifier-diagnostics (§2)
  → `emit()` the yaml + evidence sidecar.
- `mine_figure_recipes.py` — driver: IO, run the gates, compute coverage, write outputs.

## 5. Coverage contract + the Item-3 (DETECT) bridge

**DETECT reproduces only figures with an authored detector; everything else is `residue`, and the
residue fraction is a first-class metric** (not the false "deterministic reproduction" claim).
The classifier's top-level contract is `classify(...) -> partitioned labels with precedence` —
so it works from-scratch (apply the whole precedence, one owner per note), not only as a
within-cell isolator. The v1 gap (isolate-in-known-cell vs decide-from-scratch) is closed by the
precedence being the arbitration rule.

- **The `.x` tail (27% of figure labels):** bind the recurring ones where a primitive fits
  (`V.x.bariolage`→`F.osc_axis`); for the rest emit a logged `TODO(primitive)` and count it in
  the coverage denominator (schema §4: never silently drop).
- **Executor-binding gap:** `V.neighbour`/`V.turn` are real corpus figures but have no binding in
  `base_recipes.yaml`. Item 1 mines their recipes regardless (analysis deliverable); whether they
  fold into `oscillate` or get their own primitive is a composer/item-3 decision (ear-gated) —
  flagged, not resolved here.
- **Item-3 gate (deferred to item 3):** a whole-piece DETECT precision/recall vs the model's
  cells — the round-trip acceptance number. Item 1 ships the classifier + the three within/near
  gates; item 3 adds this whole-piece gate.
- **Device detectors, ranked by feasibility (item 3):** `D.sequence.down/up` **easy** (each
  decorated bar already carries `harm N:M` — root motion read directly); `D.pedal` medium;
  `D.close` medium (cadence bars); `D.trade` **hard + ill-posed** — the decorator tags running
  texture, not a literal carrier-swap, and single-voice pieces have no voice to swap to, so it is
  scoped against a decorator-observable texture marker or dropped to residue, with a per-device
  DETECT-vs-model agreement number in the acceptance criteria.
- **Scarlatti scale:** cluster → model-discover a saturating SAMPLE (loop-until-dry) to extend
  the NAME catalogue → **author a detector per new recurring primitive (an explicit manual
  step)** → DETECT all 555 → cluster device-paths → per-type grammar. `total_bars` is ~7.5 s/piece
  → one `GROUP BY` batch, never per-piece.

## 6. Deliverables (item 1)
`runs/<label>/figure_recipes.yaml` (the reduced recipes: `currency` + `evidence`) +
`figure_recipes.evidence.json` (per-figure n, the note-level confusion table, coverage %,
subdivision split; the `self_keep` recall/`passes` fields were removed, #0293). Regenerable via `python tools/analysis/mine_figure_recipes.py
--discovery <discovery.json> --decorated <dir>` — both are required arguments, because the
committed `analysis/discovery/<workset>/` tree a `--workset` name used to resolve against is gone.

## 7. Results — WITHDRAWN (wtc_prelude, 48 preludes, measured on the retired bach.db)

*Kept as the shape of the output and the confusion structure the method exposes. Every number
below is struck through: it describes a corpus generation that no longer exists.*

~~**Coverage 95%**~~ (~~1940~~ covered / ~~92~~ residue cells; residue = the small `V.x` tail:
`reit-stepdown` ~~34~~, `reiter-note` ~~29~~, …). Subdivision histogram
~~`{16: 31, 8: 12, 32: 4, 64: 1}`~~ pieces — the bimodality currency is relative to. Cell-recall
(gate 1) against the model's voice-specified labels — **recall column withdrawn**, the
verdict/note columns record what the method found confusable:

| figure | recall | verdict | note |
|---|---|---|---|
| F.suspension | ~~1.00~~ | pass | (evidence-only recipe; `s`-flag scoped) |
| F.hold | ~~0.99~~ | pass | frame tones, currency {4,2,1} |
| F.trill | ~~0.93~~ | pass | fixed from ~~0.18~~ — narrow-long trills were mis-routed to osc_axis |
| F.osc_axis | ~~0.84~~ | pass | bariolage housed (axis_interval {5,9,3,7}) |
| F.scale | ~~0.80~~ | pass | leans descending ~~58/42~~ |
| F.arpeggio | ~~0.58~~ | **borderline** | → osc_axis (Alberti/murmuring split) + short-run unclaimed |
| V.neighbour | ~~0.48~~ | **below** | narrow-oscillation family confusion (turn↔neighbour↔trill) |
| V.turn | ~~0.43~~ | **below** | idem — the critique predicted this |
| F.subject | n/a | excluded | no shape-predicate (schema) |

The three sub-floor figures were reported, not tuned over the bar (E007): `arpeggio` is a
more-discriminating split than the model's single label, and `turn`/`neighbour`/`trill` form
one confusable narrow-oscillation family at the model's coarse label granularity. The mined
params are musically sound (trill oscillates 1–2 semitones at 32nd/64th; arpeggio is
arch-shaped 16ths; bariolage spans 4th–6th; suspension is dissonant, chordtone 31%).
`span_beats` is deferred to finding **#0166** (needs `rawOffset`); `notes_per_run` ships instead.

## 8. What v2 changed (critique ledger)
- Independent filters → **precedence PARTITION** (one owner/note) + figuration rhy-floor
  [musical-honesty H1, statistical H2, item3 H1].
- Emit **only free params**; restated values are flagged evidence [statistical H1].
- Added **`F.osc_axis`** for bariolage/broken-third [musical-honesty H2].
- **Coverage % contract** + `.x` tail housed/TODO'd; dropped "deterministic reproduction"
  [musical-honesty H3, item3 H2].
- Suspension recomputed **independently** of the `s` flag; single-voice blind spot stamped
  [laws M5].
- `F.subject` params **dropped** (schema) [musical-honesty M5].
- beat-valued `span_beats` **deferred** (the `.txt` has no offset; needs `rawOffset`);
  `notes_per_run` (exactly observable) emitted instead — a correction to the critique, which
  assumed offsets were recoverable [refines musical-honesty M4, laws L6, item3 M5].
- `parse_bars` unified via `parse_voice_bars` = **bug fix**, ripple measured zero, regression
  fixtures [laws H1, item3 M4].
- Gates: near-boundary reject fixture per filter, `MIN_CELLS` withholding, partition-consistency
  gate [statistical M4, laws H2]. (The `self_keep`/`MIN_SELF_KEEP` recall gate was later removed as
  circular — #0293; the note-level confusion table is the reported gate.)
- `STEP_SEMITONES` **reuses** the existing `PIECE_STEP_MAX_SEMITONES` (no 4th duplicate) [laws
  M4]; `decorated_read` pure, IO in the driver [laws M3]; `figure_shapes` pre-split [laws M3].
- currency **subdivision-relative**, multimodality emitted not averaged [statistical H3].
