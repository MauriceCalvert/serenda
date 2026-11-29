# The DETECT pass + single-pass `analyse.py` (Item 3) — design

> **RESULTS WITHDRAWN — this is the METHOD.** The acceptance numbers it quotes were measured
> over the `wtc_prelude` discovery mined from the retired `bach.db`; that committed discovery and
> its decorated `.txt` set were DELETED with the corpus rebuild. Re-run the gate against
> `canonical.db` before quoting a precision/recall figure. The detector designs and the
> round-trip contract are unaffected.

Operator 2026-07-15. Model DISCOVERY (Part 2) finds NEW vocabulary by pattern-matching; it is a
Workflow fan-out, one agent per piece — fine for 48 preludes, ruinous for 555 Scarlatti sonatas.
**DETECT** is its deterministic counterpart: given the CATALOGUED vocabulary, re-derive the
figure/device/rule labels over a decorated piece with **no model**. Discover a saturating *sample*
to extend the catalogue; DETECT the whole corpus. This is the Scarlatti-scale enabler.

## 1. The contract: DETECT emits the discovery schema (drop-in)

`device_relations.grammar(pieces, conn)` and `extract_type_grammars` already consume a
discovery JSON — a list of pieces, each `{piece_id, mode, tonic, voices, figures[], devices[],
rules[]}` where each item is `{name, bars, definition}` and `bars` is the voice-scoped string
`parse_voice_bars` reads. **DETECT emits exactly that schema**, so relations + per-type grammars
run unchanged on detected labels. DETECT is a deterministic substitute for the discovery step —
nothing downstream knows the difference. Since the committed model discoveries were deleted, it
is now the ONLY producer of that input in the tree; both consumers take its path as a required
argument.

## 2. Figures — reuse the item-1 partition (already built)

`figure_shapes.classify` is the figure detector. Over every voice-bar of a decorated piece it names
the figures present; aggregate the (voice, bar) cells per figure and format them back into a `bars`
string (`format_voice_bars`, the inverse of `parse_voice_bars`). Coverage and the confusion
profile are the item-1 numbers (~~95% on wtc_prelude~~ — withdrawn, see the banner). No new
figure logic — item 1 built it detect-ready on purpose.

**Consequence for the figure mine (#0293):** because DETECT *is* `classify`, a `detected_raw.json`
is `classify`'s own output. Any figure-mine gate that scores `classify` against that discovery is
therefore **circular** — the miner re-runs `classify` on the same cells and agreement is analytic
(recall 1.0, coverage 100%, zero residue by construction). The mine's `self_keep` recall/`passes`
gate was removed for exactly this reason; the note-level **confusion** table is the honest number,
and `currency` is the one mined distribution (the shape fields are classifier-diagnostics). See
`figure_recipe_mining.md` §2–§3.

## 3. Devices — structural detectors, ranked by feasibility (item-1 critique)

Over the decorated piece (which now carries the per-half-bar `harm N:M` labels —
`decorated_read` extended to keep them):
- **`D.sequence.down` / `.up`** — EASY. The bar-initial harmonic root falls / rises by a
  consistent interval across ≥ `SEQ_MIN_BARS` bars (read the root straight off `harm`). The SEARCH
  is `detect_seq_runs.sequence_runs`, which keeps each run whole — `(first_bar, length, step)` —
  and takes the floor as a parameter; `detect_seq` holds this pass's floor of 3 and expands the
  runs into the flat bar list the discovery schema wants. A MEASUREMENT can therefore look below
  the floor (`tools/research/mine_sequence_spans.py`) without moving it for the composer, which matters:
  five of every six constant-root-motion runs in these slices are two bars long and invisible here.
- **`D.pedal`** — a single bass scale-degree sustained or restruck across ≥ `PEDAL_MIN_BARS`.
- **`D.solo`** — a run of bars with exactly one sounding voice.
- **`D.close`** — the final cadence: a dominant→tonic `harm` motion in the last bars.
- **`D.modulate`** — a sustained shift of the `harm` key-area (a tonicisation held ≥2 bars).
  BUILT (`detect_modulate`, #0231 — it was the last of the deferred residue, and while it was
  missing every grammar mined through DETECT lost the key journey). A bar's key is the one that
  explains its `harm` chords; **home only has to explain the bar to keep it, an away key must also
  sound its own tonic triad** — the asymmetry is what stops a bare dominant bar reading as a
  modulation to the dominant. Measured against home, never against the previous area. The ≥2-bar
  threshold is confirmed against `tKeyArea`: 38.4% of the corpus's 25,210 key areas last exactly
  one bar.
- **`D.trade`** — HARD + ill-posed: the decorator tags running texture, not a literal
  carrier-swap, and a single-voice piece has no voice to swap to (grammar_yaml_schema.md:130).
  DETECT scopes it to a **decorator-observable running-texture marker** (≥2 voices each carrying
  the fastest subdivision, alternating bar-to-bar), and drops the ambiguous single-voice case to
  residue. A per-device DETECT-vs-model agreement number is reported so an ill-posed detector
  fails visibly, not silently.
- **`D.imitate`** — a subject-shaped head restated in another voice at a bar lag (basic; the real
  imitative core is deferred, as in the executor).

## 4. Rules — structural substrate detectors
- **`R.metricConsonance`** — chord-tone (`=`) on the strong sub-beats across the body.
- **`R.roleBraid`** — no held tone exceeds the hold-cap while another voice runs.
- **`R.motoPerpetuo`** — every body bar carries an unbroken stream of the fastest present
  subdivision in ≥1 voice.

## 5. `analyse.py` — the single pass
`read → decorate → detect → relations → grammar.yaml`, folded beside `run.py`/`form_digest`.
For one piece: `load_piece → device_probe.decorate → decorated_read.parse → detect.detect_piece
→ (discovery-schema dict)`. For a workset: map over its pieces, emit a `discovery_raw.json`
(byte-compatible with the model's), then `device_relations.grammar` + `extract_type_grammars`.
`total_bars` is ~7.5 s/piece — batch it with ONE `GROUP BY` query over the workset, never
per-piece (the Scarlatti cost driver).

## 6. Acceptance — the label-level round-trip (precision/recall)
`tools/analysis/detect_eval_workset.py --discovery <json> --decorated <dir>`: run DETECT over a decorated
set and compare to a discovery JSON (ground truth) — per-category, per-figure/device **precision &
recall** at cell granularity. This is the objective gate the ear-oracle problem does not block
(the label-level analogue of the executor round-trip). A detector below a stated floor is
reported, not tuned. Figures inherit the item-1 confusion; devices get their own agreement table.

Both paths are required: the committed model discovery this gate was first run against was
deleted with the corpus rebuild, so the gate has **no current score** until a ground truth is
re-established over `canonical.db`.

## 7. Scarlatti scale (the payoff, a follow-on run)

> 2026-10-08: the 555-sonata MIDI corpus this section planned for is RETIRED. `scarlatti.db` now holds
> the 69 DCML expert-annotated sonatas in the canonical schema (dcml_programme.md S7), with their
> harmony transcribed rather than detected -- the scale problem below no longer arises.
Not 555 model agents. `cluster` pieces by a cheap texture/feature signature → model-discover a
**saturating SAMPLE** per cluster (loop-until-dry: keep sampling until K rounds add no new vocab)
→ **author a detector per new recurring primitive (an explicit manual step, not automatic
detect-all)** → DETECT all 555 deterministically → cluster device-paths into types →
per-type grammar. DETECT reproduces only vocabulary with an authored detector; the residue
fraction is a first-class metric.

## 8. Modules (M008; pure core, IO shell)
`decorated_read` (+harm), `voice_bars_format` (or a `format_voice_bars` in `device_bars`),
`detect_figures.py`, `detect_devices.py`, `detect_rules.py`, `detect_texture.py`,
`detect_modulate.py`, `detect.py` (orchestrate →
discovery-schema piece), `tools/analysis/detect_eval_workset.py` (the P/R gate), `analyse.py` (the DB→grammar driver).
Each ships positive+negative tests (E004) and the P/R gate is the falsifiable acceptance.

## 9. Milestone vs follow-on
This item ships the DETECT machinery + `analyse.py` + the wtc_prelude P/R gate (the core, fully
testable). The 555-sonata Scarlatti RUN (needs the big DBs + the sample-discover loop) is the
documented next application, not part of the first landing.
