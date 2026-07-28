# Bach prelude device analyser — data, results & the grammar architecture

The reusable dataset **and** the working spine of the new composer architecture (operator
2026-07-13). The old grammar-engine (hardcoded figure bodies) was shelved as inert; this is
its replacement: **mine a genre's grammar into YAML, run it through one general executor.**
That is A002 (one engine) + A003 (rules are data) made real.

**Freeze note (2026-07-28, canonical_corpus_spec.md §12):** `bach.db` — the corpus every
diagram and id below refers to — is retired read-only, and every artefact mined from it
(discovery JSONs, catalogues, grammars) is FROZEN: usable as it stands, never
re-mined. Regeneration happens against `gestures/corpus/canonical.db` once it lands,
with re-keyed movement ids and a corpus-provenance stamp. Do not re-run the analyser
pipeline against `bach.db`.

## Architecture (analyser ⇄ executor over one YAML contract)

```
corpus (bach.db) ──ANALYSER──▶ grammar.yaml ──EXECUTOR──▶ notes
                    (decompiler)               (VM)          ▲
                                                             └ PLANNER calls the executor
```
- **Analyser** = three moves: **decorate** (`analysis/device_probe.py`) → **discover**
  figures/devices/rules (model pattern-matching, a workflow) → **relations**
  (`analysis/device_relations.py`) → `grammar.yaml`.
- **Executor** = a VM with a fixed instruction set (figure-realization primitives, device
  harmony ops, rule constraint-checkers); the YAML binds discovered vocabulary to it with
  mined weights. One engine, genre-agnostic.
- **Round-trip** = the objective acceptance gate: `executor(grammar) → notes → analyser →
  grammar′`, and `grammar ≈ grammar′`. Proven end-to-end in `proof/` (no ear needed).

Specs: `docs/Tier3_Design/device_analyser.md` (the 3-category method + naming scheme) and
`docs/Tier3_Design/grammar_yaml_schema.md` (the generative `grammar.yaml` contract).

## The three categories
- **FIGURE** — a short gesture (intra-bar): scale, arpeggio, trill, turn, neighbour, hold,
  suspension, subject.
- **DEVICE** — a sequencer (multi-bar): close, sequence.down/up, trade, pedal, modulate,
  solo, imitate, cadence.extended.
- **RULE** — a generative constraint (scoped `global` / `{phase}` / `{device}`):
  metricConsonance, roleBraid, subjectTail.

## Contents
- `corpus/corpus_ids.json` — the 54 curated keyboard preludes (WTC mode-balanced + little
  preludes; organ/chorale/fugue excluded). bach.db piece ids.
- `decorated_samples/decor_784_Am_invention.txt`, `decor_780_Fm_invention.txt` — worked
  Part-1 decorations (the two pieces walked through by hand).
- `discovery/discovery_raw.json` — per-piece discovered figures/devices/rules + `.x` frontier.
- `discovery/catalogue.json` / `.md` — the aggregated catalogue (each item: total, maj, min).
- `discovery/grammar.json` — the **relations**: chronology, hierarchy, device→device
  schedule (Markov), figure-order-within-device. Emitted by `device_relations.py`.
- `proof/` — the two-sided proof: `grammar_min.yaml` (a tiny hand-written grammar),
  `grammar_executor.py` (minimal VM), `roundtrip.py` (recovers the grammar from the notes),
  `out.note`. `python analysis/proof/roundtrip.py` prints a PASS ledger.
- `reference/bach_2voice_texture_analysis.json`, `fortspinnung_machinery_study.json` — prior
  analyses kept for reuse.

## Headline results
- Core vocabulary is small and **mostly mode-independent**: 3 near-universal rules
  (`metricConsonance` 53/54, `roleBraid` 49/54, `subjectTail`), ~8 figures, ~8 devices.
- **Mode is a weighting, not a separate grammar** — minor concentrates chromatic/suspension/
  Picardy; major concentrates continuous figuration.
- **Grammar relations** hold: a chronological phase arc (**state → develop → close**), a
  hierarchy (**rules govern ▸ devices contain figures 71% ▸ figures**), a device Markov schedule
  (`D.close` → END at 96%), and a fixed figure-order inside each device.

## The schedule model (operator 2026-07-14 — locked)

The device schedule is **per prelude TYPE** (imitative / solo-moto-perpetuo / fortspinnung /
cadential-miniature / figural), one `grammar.yaml` each, ONE executor — a new
`DeviceScheduleModel(CompositionModel)` (registry-dispatched like every Form; NOT the shelved
`baroque_grammar`). `start` + `transitions` are the **full-empirical mined counts** (incl. END,
not tidied). Length is a single knob **R ∈ [0,1)** (repeatability: running continue-chance ×R
per transition; R→0 short, R→1 long, R=1 forbidden; auto-fixes device coverage — no close-gate).
A **λ ∈ [0,1]** dial interpolates a single BWV's degenerate schedule ↔ the type aggregate: λ=0 =
"in the mold of BWV X" (**form only** — subject/harmony stay generated), λ=1 = full type
variety. See `docs/Tier3_Design/grammar_yaml_schema.md` §schedule.

## Roadmap (in order)
1. **Mine the figure realization recipes** — each figure's real pitch/rhythm params from its
   decorated instances (the `grammar.yaml` `figures:` recipes; currently hand-authored in the proof).
2. **Grow the executor** — add the `oscillate`/`suspend` primitives, real harmonic ops, and
   the **two-live-voice counterpoint core** (the rules as real constraints, not `16-vs-1`).
3. **Single-pass analyser + banalyser integration** — read→decorate→**detect**→relations→
   `grammar.yaml`, folded in beside `form_digest`/`opening`; `corpus_ids` → a workset yaml.
4. **Re-run discovery with a rule-SCOPE question** — the current catalogue's rules are
   provisionally all `global`; some are phase/device-local (Picardy, suspension-chain).
5. **Widen genres** — run on Scarlatti sonatas, Corelli allegros, etc. (one YAML each).

## Reproduce
- Decorate: `python -m analysis.device.device_probe <id> auto`.
- Relations: `python -m analysis.device.device_relations_cli --workset bach_prelude --discovery analysis/discovery/bach_prelude/discovery_raw.json`.
- Proof round-trip: `python analysis/proof/roundtrip.py`.
