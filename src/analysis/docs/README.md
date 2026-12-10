# Bach prelude device analyser — data, results & the grammar architecture

The reusable dataset **and** the working spine of the new composer architecture (operator
2026-07-13). The old grammar-engine (hardcoded figure bodies) was shelved as inert; this is
its replacement: **mine a genre's grammar into YAML, run it through one general executor.**
That is A002 (one engine) + A003 (rules are data) made real.

> **RESULTS WITHDRAWN — this document is METHOD ONLY.**
>
> Every measurement below was made against `bach.db`, which is retired read-only
> (canonical_corpus_spec.md §12). The Bach corpus is now `corpus/canonical.db`, rebuilt on the
> entity model with **re-keyed movement ids**: a `bach.db` piece id resolves to a *different*
> movement there, silently, because it is present. So the mined artefacts were not frozen for
> later reuse — they were **deleted**, and the corpus-provenance gate refuses any that survive
> elsewhere. The committed `analysis/discovery/` and `analysis/reference/` trees this document
> catalogued are gone.
>
> The **method** — the three categories, the analyser⇄executor duality, the round-trip gate —
> stands. Every **number** is struck through until it is re-measured against `canonical.db`.
> Do not quote one as current, and do not re-run the analyser pipeline against `bach.db`.

## Architecture (analyser ⇄ executor over one YAML contract)

```
corpus (canonical.db) ──ANALYSER──▶ grammar.yaml ──EXECUTOR──▶ notes
                        (decompiler)               (VM)          ▲
                                                                 └ PLANNER calls the executor
```
- **Analyser** = three moves: **decorate** (`analysis/device/device_probe.py`) → **detect or
  discover** figures/devices/rules (`analysis/device/detect.py` deterministically, or a model
  pattern-matching workflow) → **relations** (`analysis/device/device_relations.py`) →
  `grammar.yaml`.
- **Executor** = a VM with a fixed instruction set (figure-realization primitives, device
  harmony ops, rule constraint-checkers); the YAML binds discovered vocabulary to it with
  mined weights. One engine, genre-agnostic.
- **Round-trip** = the objective acceptance gate: `executor(grammar) → notes → analyser →
  grammar′`, and `grammar ≈ grammar′`. Proven end-to-end in `proof/` (no ear needed).

Specs: `docs/archive/device_analyser.md` (the 3-category method + naming scheme) and
`docs/Tier3_Design/grammar_yaml_schema.md` (the generative `grammar.yaml` contract).

## The three categories
- **FIGURE** — a short gesture (intra-bar): scale, arpeggio, trill, turn, neighbour, hold,
  suspension, subject.
- **DEVICE** — a sequencer (multi-bar): close, sequence.down/up, trade, pedal, modulate,
  solo, imitate, cadence.extended.
- **RULE** — a generative constraint (scoped `global` / `{phase}` / `{device}`):
  metricConsonance, roleBraid, subjectTail.

## Contents

Only the proof survives as committed data. The former `corpus_ids.json` (54 curated bach.db
piece ids), the worked `decorated_samples/`, the whole `discovery/` tree (`discovery_raw.json`,
`catalogue.json`/`.md`, `grammar.json`, the frontier map) and the `reference/` studies were
DELETED with the corpus rebuild — see the banner above.

- `../proof/` — the two-sided proof: `grammar_min.yaml` (a tiny hand-written grammar),
  `tools/analysis/grammar_executor.py` (minimal VM), `tools/analysis/roundtrip_cli.py` (recovers the
  grammar from the notes), `out.note`. It is corpus-independent — a hand-written grammar
  executed and recovered — which is why it survived the rebuild.

To rebuild the deleted inputs, DETECT a slice of `canonical.db`:
`python tools/analysis/analyse.py --name <label> [--catalog BWV --numbers ...]` writes
`data/mined/<label>/detected_raw.json` in the discovery schema, and every downstream tool
takes that path as a required argument.

## Headline results — WITHDRAWN (measured on the retired bach.db)

The three claims below were the analyser's findings over 54 `bach.db` preludes. They are kept
as the shape of the result the method produces — **not** as current measurements; the numbers are
struck through and must be re-derived against `canonical.db` before being quoted anywhere.

- Core vocabulary is small and **mostly mode-independent**: 3 near-universal rules
  (`metricConsonance` ~~53/54~~, `roleBraid` ~~49/54~~, `subjectTail`), ~8 figures, ~8 devices.
- **Mode is a weighting, not a separate grammar** — minor concentrates chromatic/suspension/
  Picardy; major concentrates continuous figuration.
- **Grammar relations** hold: a chronological phase arc (**state → develop → close**), a
  hierarchy (**rules govern ▸ devices contain figures ~~71%~~ ▸ figures**), a device Markov
  schedule (`D.close` → END at ~~96%~~), and a fixed figure-order inside each device.

## The schedule model (operator 2026-07-14 — locked)

The device schedule is **per SLICE** (`preludes`, 125 movements; `inventions`, 15), one
`<slice>.yaml` each, ONE executor — a new `DeviceScheduleModel(CompositionModel)`
(registry-dispatched like every Form; NOT the shelved `baroque_grammar`). It was per prelude
TYPE — imitative / solo-moto-perpetuo / fortspinnung / cadential-miniature / figural — until
2026-08-03; those five were the deleted classifier's buckets rather than categories of music, and
the five `prelude_*` genres that named them now share the `preludes` slice and differ by AFFECT.
`start` + `transitions` are the **full-empirical mined counts** (incl. END, not tidied), and
`span_bars` is that slice's own measured device LENGTHS, overriding the shared authored
`base_recipes.yaml` per device. Length is a single knob **R ∈ [0,1)** (repeatability: running
continue-chance ×R per transition; R→0 short, R→1 long, R=1 forbidden; auto-fixes device
coverage — no close-gate). A **λ ∈ [0,1]** dial interpolates a single BWV's degenerate schedule ↔
the slice aggregate: λ=0 = "in the mold of BWV X" (**form only** — subject/harmony stay
generated), λ=1 = full slice variety. See `docs/Tier3_Design/grammar_yaml_schema.md` §schedule.

## Roadmap (in order)
1. **Mine the figure realization recipes** — each figure's real pitch/rhythm params from its
   decorated instances (the `grammar.yaml` `figures:` recipes; currently hand-authored in the proof).
2. **Grow the executor** — add the `oscillate`/`suspend` primitives, real harmonic ops, and
   the **two-live-voice counterpoint core** (the rules as real constraints, not `16-vs-1`).
3. **Single-pass analyser + banalyser integration** — read→decorate→**detect**→relations→
   `grammar.yaml`, folded in beside `form_digest`/`opening`. DONE: it is phase 6 of
   `tools\analyse.cmd`, and the slice is addressed by catalogue rather than by a work-set file.
4. **Re-run discovery with a rule-SCOPE question** — the catalogue's rules were provisionally all
   `global`; some are phase/device-local (Picardy, suspension-chain).
5. **Widen genres** — run on Scarlatti sonatas, Corelli allegros, etc. (one YAML each). Scarlatti is
   UNBLOCKED (2026-10-08): `scarlatti.db` is built in the canonical schema and exposes `vMovement`
   (dcml_programme.md S7) -- pass `--db scarlatti.db`. Corelli and the rest stay blocked on the same
   cause: the engine's selection reads `vMovement`, which their legacy DBs do not have.

**0. Re-measure everything against `canonical.db`** — it precedes all of the above. Nothing in
this document is a live number until it does.

## Reproduce
- DETECT a slice: `python tools/analysis/analyse.py --name <label> [--catalog BWV --numbers ...]`
  → `data/mined/<label>/detected_raw.json`.
- Decorate one piece: `python tools/analysis/device_probe_cli.py <id> auto`.
- Relations: `python tools/analysis/device_relations_cli.py --discovery data/mined/<label>/detected_raw.json`
  (`--discovery` is required — there is no committed discovery left to default to).
- Proof round-trip: `python tools/analysis/roundtrip_cli.py`.
