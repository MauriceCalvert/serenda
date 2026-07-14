# BaroqueGrammar — Verb Contract & Validation Harness (implementation spec)

Operator mandate 2026-07-13: **stop writing feature code.** The grammar is *visibly inert* —
14 named verbs, the prelude uses 8, they collapse to ~4 behaviours (two nearly identical), so
the output is wall-to-wall semiquavers against wall-to-wall quavers over a barely-varying cell.
We rebuild **bottom-up on known-good components**: every verb must prove, by a **falsifiable
unit test grounded in Bach**, that it produces the distinct musical event it promises. Unit
tests first, then integration. No feature work until the ledger is green.

The load-bearing idea: **the verbs' distinct promises ARE the piece's variety.** A prelude that
STATES a figure, SEQUENCES a fragment that travels, TRADES it between hands, STANDS on the
dominant, then LIQUIDATES into the cadence has *events*. Our verbs don't keep those promises, so
there are no events. Enforcing the contract is the cure for "boring" — not an arc bolted on top.

---

## 1. Principles

- **Falsifiable.** Every test ships at least one fixture it MUST reject (E007; "a validator that
  never fails proves nothing"). A promise with no rejecting fixture is not in the contract.
- **Bach-grounded.** Each promise's threshold is *measured on the corpus*, not invented. Harmony/
  form/currency promises measure `gestures/corpus/bach.db` (CLAUDE.md: analysis on the DB); a pure
  gesture/contour promise may measure the `.note` samples. The unit test asserts the verb's output
  falls in the measured Bach band; no fabricated numbers (operator: benchmarks must be verifiable).
- **Observable at the note level.** A promise is a property of the *rendered two-voice Notes* (or,
  where structural, the `FigurationSpec`), computed by a pure **measure function**. The same measure
  runs on engine output (the test) and on corpus pieces (the Bach band) — one definition, no drift.
- **Deterministic (A005).** Verb bodies and rendering are pure; tests pin the cell and seed. A verb's
  output is a function of `(cell, phase params, key, bars)` only.
- **Known-good only.** A verb may appear in a composed piece only once its unit test is green. No new
  feature (arc, contrast, new family) is written until every prelude verb passes.

---

## 2. The verb contract

The Prelude line uses nine verbs. For each: the **promise** (the distinct event it must produce),
the **measure** (computed on the span's rendered Notes / spec), the **Bach reference** (corpus
behaviour the band comes from), and the **reject fixture** (a negative the test must catch). The
five out-of-family verbs (ANSWER, COMBINE, GROUND, CONTRAST, BREATHE) are out of scope until their
families exist and MUST throw loudly meanwhile (already enforced; keep the throw test).

Notation: a *statement* = one laying of the cell's `intervals` from an anchor. `lead` = the
16th-carrying voice; `peer` = the other. A span's `progression` = its per-bar root degrees.

### STATE — *birth: state the cell as a recognisable identity*
- **Promise.** The cell is stated verbatim and stays an IDENTITY, not a sequence: statement #1's
  diatonic interval sequence equals `cell.intervals`, and the statement anchors do NOT march
  monotonically (it is register-stable, re-anchored to the chord — you can recognise the figure).
- **Measure.** `states_cell(notes, cell)`: segment the lead into cell-length statements; assert
  `statement[0].intervals == cell.intervals`; assert the anchor series is non-monotonic (‖ not a
  descending run). Returns `(states: bool, monotonic_descent: bool)`.
- **Bach reference.** Opening subject/figure statements state the subject verbatim (measure the
  opening of corpus pieces: the first statement reproduces the head contour).
- **Reject fixture.** A lead built from a *different* contour (a plain arpeggio) → `states` False.

### SPIN — *fortspinnung: sequence a fragment so it travels*
- **Promise.** A DIRECTED SEQUENCE that DEVELOPS and TRAVELS: ≥`SPIN_MIN_RESTATEMENTS` successive
  statements of a fragment, each transposed by a consistent diatonic step (monotonic anchor
  descent/ascent), AND the harmony MOVES across the span (≥2 distinct progression roots, directed —
  not one chord tiled).
- **Measure.** `is_sequence(notes, cell)`: count statements that are transposed copies (same
  intervals) with a consistent-sign anchor step; `travels(spec)`: distinct directed roots in
  `progression`. Promise = `restatements ≥ K ∧ travels`.
- **Bach reference.** Fortspinnung = a sequenced fragment over moving harmony (measure real Bach
  sequence passages: restatement count K and root motion per unit; the descending-fifths / rosalia
  chain length — corpus-measured, see the dialogue-rework doc's harmony findings).
- **Reject fixture.** A STATE span (register-stable, one repeated root) → `is_sequence` False.
- **Current verdict.** PARTIAL — descends within a bar but re-seats each bar (not a cross-statement
  sequence) and the harmony does not modulate. Fails `travels`.

### SWAP — *carrier-swap: trade the same figure to the other voice*
- **Promise.** The 16th-carrying (lead) voice INDEX differs from the immediately preceding span's,
  while the material (cell contour) and the harmony are INVARIANT (SWAP does not also develop).
- **Measure.** `busy_voice(notes)` (higher 16th density) differs across the seam; `same_material`
  (cell unchanged) and `same_progression` hold.
- **Bach reference.** Carrier-swap: the running figure alternates voices every few bars, material held.
- **Reject fixture.** A SWAP that keeps the same busy voice, OR that also transposes the material
  (a develop) → fails invariance.
- **Current verdict.** FAIL — flips `lead_role` (busy voice ✓) but also runs the descending develop
  body, so the material is NOT invariant.

### RESTATE — *block return: bring the stated material back*
- **Promise.** States the cell (as STATE does) in the RETURN locus: statement #1 intervals ==
  `cell.intervals`, register-stable, in the recap key (home for the rounded-binary reprise; the
  foreign key for the relaunch). Recognisable as the same figure returning.
- **Measure.** `states_cell` True + `from_key` == the promised locus.
- **Bach reference.** Recap / block return restates the opening material.
- **Reject fixture.** A RESTATE whose contour ≠ the cell → fails.
- **Current verdict.** PASS on "states the cell" (shares STATE's body). A shared body is legal here —
  a recap *is* a restatement; the promise is met. (Distinctness from STATE is structural — first
  vs return — not textural, so this is acceptable.)

### TRANSIT — *retransition: carry to the dominant and STAND on it*
- **Promise.** The span PROLONGS and ARRIVES on the dominant of the target: its last bars sit on V
  (root degree 5 of home, leading tone raised), and it sets `dominant_locked`. It is NOT another
  descending spin in home.
- **Measure.** `stands_on_dominant(spec, grid, key)`: the span's final region/chord is V of home
  with the raised leading tone present; `dominant_locked` set.
- **Bach reference.** A retransition stands on the home dominant before the recap (measure corpus
  retransitions: a V pedal / V prolongation of N bars pre-recap).
- **Reject fixture.** A span ending in tonic, or in the away key → fails.
- **Current verdict.** FAIL — shares SPIN's body; region resolves to home; never reaches/stands on V
  (the "fudged retrans" flagged at the outset).

### GATHER — *approach: a held pedal on the degree*
- **Promise.** A sustained pedal tone on degree 5 (dominant) or 1 (tonic) held across the span (the
  bass restrikes/holds the one pedal pitch; the figure spins above).
- **Measure.** `is_pedal(notes, degree)`: the bass voice sits on the pedal pitch-class for ≥`PEDAL_FRAC`
  of the span; `pedal_degree` == the promised degree.
- **Bach reference.** Pedal points (dominant then tonic) in the run-up to a close.
- **Reject fixture.** A moving bass (no held pedal) → fails.
- **Current verdict.** PASS (the one verb that keeps its promise today) — confirm with a test.

### CLOSE — *the sole arrival: an authentic cadence at the locus*
- **Promise.** A cadence in the `locus` key: a V→I (authentic) / half / phrygian per `strength`,
  landing the tonic at a terminal home close, with the raised third (Picardy) at a minor final.
- **Measure.** `is_cadence(notes, grid, locus, strength)`: the penult→final harmony is the promised
  cadence in the locus; the final sonority is the tonic (or V for a half cadence).
- **Bach reference.** Cadence figures (measure the corpus cadence approach).
- **Reject fixture.** No V→I / wrong locus → fails.
- **Current verdict.** PARTIAL — defers to a `CadenceSpec`; the terminal cadence renders, interior
  cadences are elided. Test the terminal; interior is a later item.

### INTENSIFY — *energy: a signed change of rhythmic currency*
- **Promise.** The rhythmic currency (onset density) changes by the signed factor with material and
  harmony held: diminution raises it (a subject in 32nds / faster), augmentation lowers it.
- **Measure.** `currency_ratio(span, prev_span)`: onsets-per-bar this span vs the reference; sign
  matches `sign`, magnitude near `factor`.
- **Bach reference.** Cadential 32nd flourish (rare, one voice, last ~2 bars) / augmentation
  (corpus-measured — the dialogue-rework doc's currency findings).
- **Reject fixture.** Unchanged currency under INTENSIFY → fails.
- **Current verdict.** ABSENT — no body (throws). Not even in the sentence.

### LIQUIDATE — *dissolution: fragment into a shrinking cadence figure*
- **Promise.** The referent reduces to a FRAGMENT (fewer distinct notes / the head repeated) and the
  currency COLLAPSES into the close: the two-stage collapse — one voice runs 16ths (80–100%) while
  the partner thins (a ≥~40-pt density split), then both crash onto a sustained tonic.
- **Measure.** `liquidates(notes)`: distinct-pitch count drops vs the developed material; penult-bar
  density split ≥ threshold; final bar sustains.
- **Bach reference.** Cadential liquidation (corpus-measured: the penultimate labour-split + the
  final whole-note tonic — the dialogue-rework doc's currency findings).
- **Reject fixture.** Full material sustained into the close → fails.
- **Current verdict.** ABSENT — no body (throws); the sentence goes GATHER→CLOSE with no liquidation.

---

## 3. The measurement layer (Level 0)

`analysis/grammar_verb_measures.py` (new, pure, no engine imports): the measure functions above,
each taking a two-voice Notes list (+ the cell / spec / grid as needed) and returning a scalar or
bool. The SAME functions run:
- on **engine output** — inside the unit tests, and
- on **corpus pieces** — a one-off `analysis/grammar_verb_bach_bands.py` that runs each measure over
  the relevant `bach.db` slice and prints the Bach band; the bands are then frozen as constants in
  the measures module (with the corpus + method recorded, per the no-fabrication rule).

Reuse what exists: `tools/texture_gate.py` (density/interlock/coverage bands) and `tools/bach_ruler.py`
(interval/duration/pitch-class KL) are already corpus-grounded integration measures; the per-verb
measures are the missing *local* layer.

---

## 4. Test architecture

**Harness helper** `tests/_grammar_verb_harness.py`:
`render_verb(*, verb, cell, bars, from_key, lead_role, region=None, prev=None) -> list[Note]` —
builds a minimal ground/phase for one verb, deploys its body, builds the grid, renders through the
model's render path, returns the two-voice Notes for that span in isolation (deterministic).

**Level 1 — unit tests** `tests/grammar_verb_<verb>_test.py` (one file per verb):
- a `check_<verb>_keeps_its_promise` that renders the verb and asserts its measure is in-band;
- a `check_<verb>_rejects_<negative>` that feeds the reject fixture and asserts the measure fails
  (falsifiability);
- for pairs that must DIFFER (STATE vs SPIN; SPIN vs TRANSIT; SWAP vs the prior span), a
  `check_<a>_differs_from_<b>` asserting the distinguishing measure separates them.

**Level 2 — integration tests** `tests/grammar_prelude_integration_test.py`:
- compose a fixed piece (Am, a pinned seed); assert `texture_gate` all-pass and `bach_ruler` all
  features in-band (the existing corpus validators);
- assert **form-level promises in situ**: the STATE span and the SPIN span are measurably distinct
  textures; the TRANSIT span stands on V; the CLOSE span cadences; no verb throws.

**Falsifiability ledger.** Every check above either asserts in-band on good input or rejects a bad
fixture. The suite's red/green state is the honest, mechanical statement of the grammar's health.

---

## 5. Current audit (the red baseline)

| Verb | Promise kept? | Why |
|---|---|---|
| STATE | ~PASS | states the cell (rotated); confirm register-stability measure |
| RESTATE | PASS | states the cell in the return locus (shared body is legal for a recap) |
| SPIN | **FAIL** | descends within a bar but re-seats each bar and the harmony does not modulate — not a travelling sequence |
| SWAP | **FAIL** | swaps the busy voice but also develops (material not invariant) |
| TRANSIT | **FAIL** | identical to SPIN; resolves to home; never stands on V |
| GATHER | PASS | a held pedal (dominant/tonic) |
| CLOSE | ~PARTIAL | terminal cadence renders; interior cadences elided |
| INTENSIFY | **ABSENT** | no body; not in the sentence |
| LIQUIDATE | **ABSENT** | no body; not in the sentence |

Distinct behaviours today: *state-rotate*, *develop-descend*, *pedal*, *cadence* — and the first two
are the same running cell. That is the inertness, stated as a ledger.

---

## 6. Build order (bottom-up, no features until green)

1. **Level 0** — write `grammar_verb_measures.py`; run `grammar_verb_bach_bands.py`; freeze the bands.
2. **Level 1 red** — write every unit test against the contract. Run: the ledger above goes red where
   promised. This is the checkpoint — the failing suite is the agreed statement of work.
3. **Fix to green, verb by verb, easiest-first**, each on known-good foundations:
   GATHER (confirm) → STATE (confirm + register-stability) → **SPIN** (a real cross-statement
   travelling sequence + moving harmony) → **SWAP** (invariant material, swap only) → **TRANSIT** (a
   real V stand + `dominant_locked`) → **INTENSIFY** / **LIQUIDATE** (new bodies + sentence phases) →
   CLOSE (interior cadences).
4. **Level 2** — turn on the integration test; it stays green thereafter.
5. Only when the ledger is fully green do we return to musical shaping (arc, contrast) — now on
   components each proven to produce its promised event.

---

## 7. Conventions & where things live

- **Verb bodies:** `composition_model/grammar_deploy/verb_bodies_material.py` (STATE/RESTATE/SPIN/
  SWAP/TRANSIT), `verb_bodies_frame.py` (GATHER/CLOSE); registry + loud throw in
  `baroque_grammar/verb_contract.py`.
- **Renderer:** `figuration/figuration_spun_dialogue.py` (grammar family) + `figuration_spun_cell.py`
  (the per-bar note maker: `spin_bar_figure`, `spin_bar_descend`, `spin_bar_peer`); shared span
  orchestrator `render_spun_span` in `figuration_spun_gesture.py` (spun_gesture byte-untouched).
- **Sentence/phases:** `baroque_grammar/prelude_tree.py`; sizing `grammar_deploy/deploy_sizing.py`;
  tonal `grammar_deploy/deploy_tonal.py`.
- **Currency:** verbs work in *diatonic positions* (`pos_midi`/`PosMidi`), a bound `GestureCell`
  (intervals + coupled durations), and a per-bar `progression`; the two-voice register frame is
  `figuration/figuration_span_frame.py` (`_line_roles`, keeps voice 0 above voice 1, L004).
- **Measures/tests:** `analysis/grammar_verb_measures.py`, `analysis/grammar_verb_bach_bands.py`,
  `tests/_grammar_verb_harness.py`, `tests/grammar_verb_*_test.py`,
  `tests/grammar_prelude_integration_test.py`. Corpus DB (main checkout, gitignored):
  `gestures/corpus/bach.db`.
- **Determinism (A005):** all randomness is the single planner draw; measures and bodies are pure.
