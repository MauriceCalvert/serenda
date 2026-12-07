# Completing the analysis pipeline — a staged plan

*Written 2026-08-02 on `s/analysis-pipeline`, from a measured audit of the engine against
Bach's preludes. Every number here comes from a run or a query made on `corpus/canonical.db`
at commit `58beda9a`; nothing is estimated. Companion to
[analysis_harness.md](analysis_harness.md), which is the harness's governing spec — this
document is the work list, not a second spec.*

---

## 0. What "complete" means

The pipeline is complete when `banalyse <slice>` runs end to end over any genre-coherent
family and returns three things it can defend:

1. **Vocabulary** — mined recurring cells, with a distinctiveness label.
2. **Structure** — form, sections, cadence and tonal architecture, **read from what the corpus
   states** wherever it states it, and labelled with `method` + `confidence` wherever it is
   inferred.
3. **A grammar scaffold** — program and harmonic skeleton drafted from that evidence, with the
   surface figures left for authoring, and a route by which an authored grammar becomes a genre
   the composer can run.

The honesty gradient (`analysis_harness.md` §12) is not a limitation to be engineered away: the
corpus can falsify a proposed grammar and supply distributions; it can never generate the
abstraction. "Complete" means the pipeline delivers what is genuinely deliverable and says so
about the rest.

## 1. Where it stands — measured, not asserted

**The engine runs.** Three prelude slices, all eight phases GREEN, no crashes, no unbarred
drops, `tests/analysis/` 248 passed:

| slice | movements | time |
|---|---|---|
| `--genre prelude` | 16 | 13.3s |
| `--work-genre prelude` | 29 | — |
| `--work-genre prelude-and-fugue --ordinals 1` | 77 | 36.6s |

**What it reads.** Over the 77-movement run the engine executes 5,119 SQL statements. Ten touch
a decoration or interpretation layer; nine of those are phase 1's own `COUNT(*)` gate. The
corpus holds **359,829 rows** of Tier-1/Tier-2 fact about those 77 movements. The engine reads
**one** ([#0258](../../workflow/findings/archive/0258-tier2-layers-are-gated-then-never-read.md)).

**What it says instead.** 1,178 of 1,230 prepared movements carry a key the corpus states with
catalogue authority, and every one reaches the agent as `?` beneath the sentence *"the inferred
key is NOISE"* ([#0255](../../workflow/findings/archive/0255-harness-never-selects-the-movement-key-then-calls-it-noise.md)).
The bass fields are measured on the wrong stream in 33 of 77 preludes
([#0256](../../workflow/findings/archive/0256-rh-lh-split-ranks-by-busyness-so-the-bass-is-discarded.md)).
The cadence flag fires on 56% of windows and 25× more often in 3/2 than in 3/8
([#0257](../../workflow/findings/archive/0257-cadence-arrest-flag-is-metre-blind-and-fires-on-56-percent.md)).
The return marker reports a da-capo in 21 of 77 preludes
([#0259](../../workflow/findings/archive/0259-return-marker-invents-da-capo-returns-in-preludes.md)).

**The shape of the problem is one thing, not eight.** The harness re-derives, by heuristic, facts
the corpus already states — and then presents the derivation to the interpreting agent as
ground truth. Every stage below is a consequence of that.

---

## Stage 0 — Settle the corpus, then rebuild ONCE

**Why first.** Movement ids do not survive a rebuild, and the 2026-08-02 catalogue pass has
already changed what a genre slice returns without the corpus having been rebuilt: movement
genre is 192 today and **523 projected**. Every measurement in stages 1–6 is against ids and
genres the rebuild moves. Rebuilding twice is the waste; rebuilding before the corpus-side
findings land bakes them in.

| finding | what it is | needs |
|---|---|---|
| [#0261](../../workflow/findings/archive/0261-interpret-occasion-splits-compound-work-genres.md) | `_CONTAINERS` omits the compound genres, so 88 movements take the first half of `x-and-y`; 16 fugues are labelled `prelude` | code |
| [#0252](../../workflow/findings/archive/0252-single-ordinal-movements-can-never-carry-a-catalogue-genre.md) | 230 `single`-ordinal movements can never carry a catalogue genre — the whole invention/sinfonia/fugue/prelude tier | **operator ruling** |
| [#0253](../../workflow/findings/archive/0253-corpus-ordinals-do-not-index-the-work.md) | ordinals do not index the work for eight works: a foreign work under BWV 988, two numbering schemes in BWV 1080, a 5-note "Prelude" in BWV 995 | code + certify invariants |
| [#0254](../../workflow/findings/archive/0254-vocal-ordinals-and-four-misjoined-chorale-genres.md) | vocal ordinals; 4 of 25 `chorale` genres on the wrong music. The vocabulary half is already ruled (leave vocal families empty); the **ordinal half stands** | code |

**Ordering constraint, and it is real:** #0261 must land **before** #0252's rule 2. Rule 2 moves
`_CONTAINERS` onto `tMovement.genre`, the addressable column — if it lands against today's
table, 88 silent mislabels stop being an unread interpretation and become a `--genre prelude`
slice that contains fugues.

**Gate:** `canonical_certify` GREEN plus `tools/corpus/catalogue_agreement_cli.py` clean, and
the #0253 reject fixtures added as certify invariants — the current certify is GREEN with all of
#0253 present, so it is a gap in the gate as much as in the data.

**Size:** medium. **Blocked on:** one operator ruling (#0252 rule 1 vs rule 2).

---

## Stage 1 — The harness reads what the corpus states

The single highest-value stage, and the cheapest per unit of value.

1. **[#0255](../../workflow/findings/archive/0255-harness-never-selects-the-movement-key-then-calls-it-noise.md) — carry #0232's fix to phases 4, 5 and 8.** `corpus_key.stated_key` already
   implements the ruled precedence; `features()` and `form_digest.digest()` already hold the
   connection and the movement id. Delete the three "the key is noise" sentences in the same
   commit, and rewrite the dead `anchorOf` template to carry `(key, key_authority)` and nothing
   else. *Small — but not a one-liner; see the finding.*
2. **#0258 part 1 — make the phase-1 declaration true.** Either correct the assert message to
   say it is a build precondition, or add a table-level `FLAGS` equivalent measured the way
   `--coverage` measures the module list. Extend the gate to the full phase-8/9 table set: it
   currently returns GREEN on a corpus whose `tSection`, `tVertical` and `tMotion` are empty.
   *Small.*
3. **#0258 part 2 — the Tier-2 reporting phase.** A phase between 5 and 6 surfacing
   `tKeyArea` / `tCadence` / `tSection` / `tMovementClass` / `tHarmony` per movement, with
   `method` and `confidence` beside every value. *Medium–large.*

**OPERATOR DECISIONS, all three in this stage:**

- **Which key reader.** `vMovement.key` (per-movement, authority-tagged) versus
  `corpus_key.stated_key` → `tWork.work_key`. They disagree on 123 movements; 115 of those are
  the untrustworthy MIDI byte and only 8 are catalogue. `stated_key` is safe and costs 8
  movements their genuine per-movement key. `decorate_key.py:13-20` defers the same repoint —
  rule once, for both callers.
- **Tier-2 precedence.** The layers and the heuristics will disagree. Which wins, and is the
  loser deleted or shown alongside?
- **Reduction.** 424 harmony rows for one prelude is not a digest. Key-area path, per-window
  function summary, or nothing?

**A caution that belongs in the ruling.** Reading the Tier-2 layers buys **harmony and cadence,
not form**: `tSection` is a fixed template — 1,210 of 1,230 movements carry the identical
exordium/body/conclusion at confidence 0.4 — and `tMovementClass` is `method='authored-heuristic'`.
A reporting phase that drops `method`/`confidence` launders a heuristic into a fact, which is
#0257's defect one layer down.

---

## Stage 2 — The harness stops asserting what it has not measured

The governing rule, and it should be written into the harness spec: **every heuristic the digest
presents to the agent ships a measured fire rate, or it is not presented as a fact.**

1. **[#0256](../../workflow/findings/archive/0256-rh-lh-split-ranks-by-busyness-so-the-bass-is-discarded.md) — the hand split.** *Small–medium after the decision.*
2. **#0257 — the cadence/arrest flag.** Calibrate against bar length, or delete and let the
   Tier-2 `tCadence` layer answer once stage 1 wires it in. *Small.*
3. **#0259 — the return marker.** Same fork; deleting in favour of `tTheme` (58,294 rows,
   currently unread) is the coherent answer. *Small.*

**OPERATOR DECISION — what the `lh_*` fields mean.** "Assign the lowest actuator to LH" fixes the
label, not the model: on a three-actuator prelude the actuators are soprano/alto/bass and the
left hand plays alto+bass, so neither "lowest" nor "two busiest" is a hand. Three honest options:
refuse and throw where the texture is not two streams; rename to `bass_*` and drop the hand
metaphor; or declare roles per family. The declaration site §10.3 named — work-sets — has been
deleted, so this cannot be settled by pointing at the old ruling.

**Not on the table:** voice separation. It was built, run corpus-wide, measured to degrade gait,
contour and imitation, and excised @8e9d0d7. Nothing in this stage splits a stream — the corpus
gives the actuators and the defect is in choosing and labelling among them.

---

## Stage 3 — The vocabulary tier actually ships

Vocabulary is the one tier the honesty gradient calls genuinely extractable, and today it is
discarded at the write.

1. **[#0260](../../workflow/findings/archive/0260-phase-7-writes-two-numbers-of-the-grammar-it-mined.md)** — write the whole mapping through `save_grammar`; give
   `gesture_mine_cli` the slice flags #0228 missed; persist a `run.json` so a run directory is
   self-describing (it currently carries no run record at all, so `genre_bound`, `unbarred`, the
   corpus stamp and `grammar_pieces: 0` survive only in terminal scrollback). *Small.*
2. **Unfreeze the mining legs.** `figure_gates` / `figure_measure` / `figure_mine` /
   `figure_recipes` and `device_relations` / `extract_type_grammars` are deliberately unwired
   because each OVERWRITES an artefact composition runs on. The freeze was #0201/#0204 and both
   are now implemented — the type grammars were regenerated from `canonical.db` on 2026-08-01 —
   so the reason has changed and the declaration has not. *Medium.* **OPERATOR-GATED: this is
   the decision the engine's `FLAGS` list exists to keep in your hands.**
3. **The distinctiveness label.** `analysis_harness.md` §6 makes a per-class
   `genre-general` versus `distinctive-to-one-witness` label (TF-IDF over the set) a first-class
   output, and §12 makes it part of the `banalyser` contract. **It has never been built.**
   Without it a mined grammar can quote a single piece — the failure both prior analyses tripped
   on. *Medium.*

---

## Stage 4 — The interpretation leg

The deterministic engine stops at `args.json`; everything past it is agent work, and the sockets
are thinner than the spec claims.

1. **The lens catalogue is not form-typed in practice.** §5 specifies lenses "keyed by
   form-type" so a fugue set draws subject/answer/stretto and a ritornello draws frame/episode.
   `form.js` ships one general set. **There is no prelude lens** — nothing that asks about
   figuration type, harmonic rhythm, pedal preparation, or the relation between the prelude's
   figure and its own harmony. *Medium.*
2. **The payload carries no catalogue address.** `args.json` holds movement ids, which do not
   survive a rebuild. **The prelude-to-fugue relation is therefore inexpressible** — the agent
   cannot be asked how a prelude prepares its fugue, which for the WTC is the central question.
   Add `(catalog, number, ordinal)` to the projection. *Small.*
3. **There is no committed-dossier convention.** The `<name>_analysis/` folders were deleted
   with the corpus rebuild because every number in them addressed the retired `bach.db`. A
   committed result is a claim about a corpus generation and needs a corpus stamp to stay true.
   *RESOLVED: §15a — ruled 2026-08-02, re-homed 2026-08-04 into `data/mined/<slice>/`,
   stamped by the `provenance.json` beside it.*

---

## Stage 5 — Close the round trip

> **Note (2026-12-07):** the round trip is now a gate: `tests/analysis/roundtrip_gate_test.py`
> runs the executor, then `src/analysis/proof/roundtrip.py` recovers the grammar and returns a
> `Verdict`. The executor moved to `tools/analysis/grammar_executor.py` (commit 8de42a036);
> `src/analysis/proof/` now holds `roundtrip.py`, `corpus_check.py` and `grammar_min.yaml`.

`src/analysis/proof/` already holds the loop — `grammar_executor` runs a `grammar.yaml` into
notes, `roundtrip` recovers the grammar from those notes and compares. It is not in the engine
and not in any gate.

**Mining that cannot be executed back into notes, and recovered again, has proved nothing.**
Wire the round trip as the acceptance gate on any grammar the pipeline emits. This is the only
automated falsifier the pipeline can have — it does not judge musical value (the ear does), it
judges whether the mined grammar says what the notes say. *Medium.*

---

## Stage 6 — E2: the grammar becomes composable

> **Note (2026-12-07):** E2's bridge served only the ritornello Form, which was cut on
> 2026-09-02 together with `ProgramTable`, `SegmentParams` and the `data/grammars/` dispatch.
> `base.render_body` is now a straight delegate to `render_model_body`, and genre YAMLs name
> no `grammar:` (see the docstring in `src/composition_model/base.py`).

The far end. `analysis_harness.md` §13 records E1 as landed and E2 as outstanding, and E2 is
still outstanding — there is no `get_grammar` registry and `ResolvedBrief` has no `grammar`
field.

- Generalise `ProgramTable` from the A/B da-capo pair to **N named parts + a `performance`
  block** (A004: repeats are performance).
- Thread `bar_length` through the metre asserts (`sum == bars × bar_length`), which are hard
  4/4 today — so the skeleton layer cannot express a 3/4 sarabande or a 6/8 gigue.
- Add `grammar:` to a genre YAML and one `base.render_body` dispatch point.
- Lift the E1 residual genre-couplings (`SegmentParams`, the compass/register constants, the
  `tables` arity map) out of the shared modules.

*Large.* **Until this lands, an analysis result cannot become a genre the composer runs** — which
is the whole point of analysing.

---

## Acceptance

Two gates, in order:

1. **`banalyse the WTC preludes` at depth `full`** runs end to end and returns a dossier whose
   every structural claim traces either to a corpus layer (with its `method` and `confidence`)
   or to a heuristic with a published fire rate — and whose `genre_bound` and excluded-movement
   counts are stated.
2. **The ear.** A prelude composed from the resulting grammar, auditioned under the standing
   listening condition (Werckmeister III, A4 = 415, harpsichord), through the Bob → Chaz
   checkpoint. Faithfulness is what the pipeline can certify; value is the operator's.

---

## Operator decisions, collected

| # | stage | decision |
|---|---|---|
| 1 | 0 | #0252: complete-list join (rule 1) or work-genre inheritance (rule 2)? Rule 2 carries genre to 189 more movements with no authoring. |
| 2 | 0 | When to rebuild — the plan says once, after #0252/#0253/#0254/#0261. |
| 3 | 1 | Which key reader: `vMovement.key` or `stated_key` → `tWork.work_key`? |
| 4 | 1 | Tier-2 precedence against the digest heuristics; and what reduction of `tHarmony` an agent should read. |
| 5 | 2 | What `lh_*` means: refuse, rename to `bass_*`, or declare roles per family — and where the declaration lives. |
| 6 | 3 | Unfreeze the figure- and grammar-mining legs? |
| 7 | 4 | Where a committed dossier lives and what stamps it. |

## What this plan deliberately does not do

- **It does not re-propose voice separation.** Refused on measurement, @8e9d0d7.
- **It does not re-propose the subdivision-tree study.** [#0251](../../workflow/findings/archive/0251-subdivision-tree-shoehorn-and-the-trajectory-null.md) is `wontfix` with a named reopening
  condition — an A/B audition, never another measurement. A measurement-led figuration-depth
  study over the prelude family would be that work in a new hat.
- **It does not claim grammar can be extracted.** Stages 3–6 make the scaffold better-grounded
  and make it composable. The surface figures are still authored, and the ear is still the only
  oracle for whether they are any good.

## What consumes this plan

[harmonic_grammar_campaign.md](harmonic_grammar_campaign.md) — the rework of the figuration
genres' harmonic fabric (operator ruling 2026-08-02: *"all the others are endless circles of
fifths, these need to be reworked from the ground up"*). It waits on **Stage 0 and the single
rebuild, and on nothing else in this plan** — its rows measure against ids and genre slices the
rebuild moves.

**Corrected 2026-08-02:** this paragraph previously said the campaign "needs the cadence, key-area
and function layers this plan repairs". **This plan does not repair those layers.** Stage 0 fixes
the catalogue; stages 1-2 fix the *reader*; stage 1.3 surfaces the Tier-2 layers with `method` and
`confidence`, which exposes their confidence without raising it — as this plan's own stage-1
caution says, reading them "buys harmony and cadence, not form". Re-labelling `tHarmony.function`
and re-deriving `tKeyArea` are the campaign's own step 1 (its rows A1 and A2). The campaign reads
`canonical.db` by direct query and does not consume this harness, so it must not be scheduled
behind stages 1-6. Its section 2.2 still records what those layers measure today and cites #0255,
#0257 and #0258 as the reader-side account of the same underlying defect.
