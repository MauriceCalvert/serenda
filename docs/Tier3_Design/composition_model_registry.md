# composition_model registry — the strategy refactor (delivered)

*Delivered 2026-06-22. The "strategy refactor" genre_pluralism.md §11
staged as the prerequisite to model #2 (periodic): convert the
`is_imitative` / `is_figuration` branch-in-place (built for the M1 prelude
probe) into A001-clean registry dispatch, so models 2–4 land on clean
rails instead of re-touching the invention path four times.*

---

## 1. What it is

A `composition_model` is **data-driven code** — a strategy object,
selected by registry dispatch on the model name, never an `if
composition_model == ...` chain. The closed model set lives in
[`src/composition_model/`](../../src/composition_model/):

- `base.py` — the `CompositionModel` ABC + the two shared carriers
  `ModelKnobs` (the subject/answer geometry a model contributes to the
  ResolvedBrief) and `PlanSections` (the sections + harmonic grid a model
  builds).
- `imitative.py`, `figuration.py`, `periodic.py`, `variation.py`, `sectional.py`,
  `ritornello.py` — the six concrete Form grammars (the "Form" axis of
  [genre_taxonomy.md](genre_taxonomy.md) S5.1; the genre-YAML field is `form:`,
  renamed from `composition_model:` in that plan's Phase 0). `sectional` is the
  Phase-4 addition: a sequence of typed blocks that contrast and return, carrying
  per-section idiom (`FigurationSpec.figure_family`).
- `__init__.py` — the `MODELS` registry, `VALID_COMPOSITION_MODELS`, and
  `get_model(name)`.

> **Above the Form axis: assembly.** A suite / partita is NOT a
> composition_model — it is a container that sequences movements, each its own
> (occasion, form, idiom) triple, in a shared home key. It lives in
> `src/assembly/` (`compose_suite`), orchestrating `compose()` per movement
> (genre_taxonomy.md Phase 5). No registry entry.

> **Fortspinnung is no longer a Form.** It was a fifth registered model; the
> genre_taxonomy.md Phase 1 migration retired it into an **idiom** on the
> figuration Form (honouring genre_pluralism.md §6 — "do not give fortspinnung a
> composition_model"). `FigurationModel` delegates its divergent seams to the
> tower object when `idiom == fortspinnung`; the tower is no longer in `MODELS`,
> so `form: fortspinnung` is now an error. The re-homing is byte-identical (the
> tower is not re-composed), pinned by the `fortspinnung_C_42` byte-identity
> guard.

> **The sixth Form: `ritornello`** (2026-07-08,
> [bwv1054_genre.md](bwv1054_genre.md)): the Bach concerto-allegro — a
> recurring five-limbed thematic frame alternating with travelling solo
> episodes, da-capo A B A′ architecture, a directly-built sub-bar
> HarmonicGrid, and exactly one engine cadence (the final PAC; interior
> landings are renderer-owned and elided per the house flow rule). Genre
> preset: `bwv1054` (occasion `concerto`); verified grammar:
> [bwv1054_grammar.md](bwv1054_grammar.md); machinery in `src/ritornello/`;
> the BWV-1054 dialect tables (cells, skeletons, program, bar programs) live
> in `data/ritornello/` — the code is a reusable concerto-allegro machine.

## 2. The three seams it dispatches

The §11 code review found the imitative coupling concentrated in three
seams. Each is now one `get_model(...).<method>(...)` call:

| Seam | Orchestrator | Strategy methods |
|---|---|---|
| **resolve** | `brief.brief_resolver.resolve` | `resolve_knobs`, `prepare_exordium`, `journey_labels`, `emit_warnings` |
| **plan** | `planner.formal_planner.plan` | `build_sections` (sections + invariant subset + harmonic grid) |
| **render** | `driver.compose` | `generate_pair`, `render_body` |

Everything else — the key/arc/cadence spine, the harmonic grid builder,
the cadence and episode renderers, humanisation, the checker, the final
`all_notes.sort` + writers — is genre-agnostic and untouched. The shared
plan invariants moved to [`planner/plan_invariants.py`](../../src/planner/plan_invariants.py)
(the "declarative registry each model subsets": predicate bodies are
shared code, the *selection* of which subset is the strategy's job);
`formal_planner` re-exports them for back-compat.

## 3. Why the output is byte-identical

The refactor is behaviour-preserving and was proven so: the composed note
stream (onset, pitch, duration, voice) hashes identically pre/post for
`invention`, `full`, `fugue`, and `prelude`. Two facts make this safe:

- **`render_body` order is not output-bearing.** `compose` re-sorts
  `all_notes` by `(onset, voice)` before writing, so only the *adaptive*
  episodes (which read prior music for the #0008 seam contract) are
  order-sensitive, and they still render last.
- The moved code (`render_exordium` → `exordium/exordium_section.py`, the
  validators, `_figuration_spans`) is verbatim, not rewritten.

## 4. Import direction (the one rule)

The orchestrators import the registry; **the strategies must not import the
orchestrators back.** This forced three relocations (plan invariants,
`render_exordium`, the L021 warning constants → `common/constants.py`) and
made three pre-existing CLI-only `from brief.brief_resolver import resolve`
imports lazy (`exordium_writer`, `subject_writer`, and `main()` bodies).
The library import graph is acyclic; only CLI `main()` paths reach the
resolver.

## 5. Adding a model (the dividend)

A new Form-axis grammar is now: **a new `CompositionModel` subclass + one
registry entry + a genre YAML.** No edits to resolver, planner, or driver.
The `composition_model_test` pins this — every registered strategy must
implement the full interface, so a half-built model cannot register, and
`get_model` rejects an unknown name with the known set.

*Next:* the periodic model (M2, the dances) is the first to land on these
rails. See [genre_pluralism.md](genre_pluralism.md) §8.
