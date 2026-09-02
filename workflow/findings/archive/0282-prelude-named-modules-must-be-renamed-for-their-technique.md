---
id: 0282
slug: prelude-named-modules-must-be-renamed-for-their-technique
severity: medium
disposition: implemented
scope: src/common/constants_prelude.py, src/analysis/proof/prelude_pin.py
rules: [M009, A007]
blocked_by: []
---

# `prelude*.py` names a genre; rename each module for its technique

**Operator ruling 2026-08-06 (M009): no module is named for a genre.** `prelude` is a genre — it is
never an `idiom:` nor a `form:` in any genre file, and every genre calling itself a prelude declares
`idiom: broken_chord`. The technique is `broken_chord`; `prelude` names the piece.

This is the only conversion M009 requires. `arioso*.py` was examined and **cleared** — three genres
declare `idiom: arioso`, so it passes the criterion (see #0281).

## Repro

```
grep -rE "^(idiom|form):\s+prelude\b" data/genres/*.yaml     # no output: prelude is neither
grep -hE "^idiom:" data/genres/prelude*.yaml data/genres/wtc_prelude.yaml   # all broken_chord
ls src/**/prelude*.py src/common/constants_prelude.py
```

## The six modules, and what each actually is

| module | what it really names | note |
|---|---|---|
| `composition_model/prelude_arch.py` | a **phase-bank arch** — one invariant cell through HEAD → SPIN → GATHER → PEDAL over a single tonic-anchored arch | the model's own docstring says exactly this |
| `composition_model/prelude_derivation.py` | a **derivation ledger** — borrow and transform previous ideas, per-bar, with memory (ruling 2026-07-21) | also unrouted, see #0281's related list and `planner_authority_specs.md` §17, the *"no genre and no test"* item |
| `common/constants_prelude.py` | the **phase-bank arch's** bar budgets and harmonic stations | docstring opens "Normative WTC-prelude arch geometry"; it is the arch's geometry, not a genre's |
| `analysis/proof/prelude_pin.py` | the **pinned-cell divergence study** for that arch | pins one corpus movement's opening cell through the `GestureVocab` port |
| `figuration/fortspinnung/prelude.py` | the tower's per-step executor | **deleted by #0280** — do not rename it, it is going |
| `figuration/fortspinnung/full_prelude.py` | the tower's piece-scale planner | **deleted by #0280** — same |

**So the real work is four modules, not six.** Sequence this after #0280 or the last two are renamed
and then deleted.

## M009 governs the identifiers too, not only the filenames

The law is explicit that `form:` values and registry keys are code-side identifiers. So the rename
reaches further than `git mv`:

- `form: prelude_arch` in `data/genres/wtc_prelude.yaml` and the `MODELS` key in
  `composition_model/__init__.py` — the Form's name changes with its module.
- `prelude_derivation` likewise, including its entries in `formal_planner._LENGTH_DEBT_MODELS`,
  `_FORM_DEFAULT_MIN_BARS` and `_FORM_DEFAULT_BARS_RANGE`.
- `PreludeArchModel` / `PreludeDerivationModel` class names.
- The genre file `wtc_prelude.yaml` itself may keep its name — **it is a genre, and genres are
  allowed to be called preludes.** That is the whole point of the law: the genre keeps the musical
  name, the code takes the technical one.

## Naming is the judgement, and it is not mine to pre-empt

This finding deliberately does not fix the new names. `phase_bank_arch` / `derivation_ledger` are the
obvious readings of the two docstrings, but a name is a vocabulary act — `vocabulary.md` wins every
terminology disagreement, and whoever executes this should propose the names and have them ruled
rather than inherit a guess from a finding. What IS fixed is that the names must be technical and
must satisfy M009.

## Blast radius

`prelude_voicing_test.py` and its 15 siblings are **tower** tests and belong to #0280, not here —
only `prelude_arch_form_test.py` (the real Form) and `prelude_derivation_test.py` follow these
renames. **Beware the trap #0280 records: `prelude_arch_test.py` tests the TOWER's arch, not the
`prelude_arch` model.** Trace imports; do not rename by filename.

`planner_authority_specs.md` names both models in §4.2's debt set, §4.2's case-(b) list and §12's
ownership map. Those references move with the rename, in the same commit (doc drift is a defect).

## Related

- #0281 — M009's checker and technique registry; land it first if all three are done in sequence, so
  this conversion has something that can prove it worked.
- #0280 — deletes two of the six modules outright.

## 2026-08-15 -- SCOPE REPOINTED: four of the six are gone, and the Form rename already landed

The `scope:` line named two modules that no longer exist and a genre file that has been renamed, so
the finding overstated its remaining work by a wide margin. The table above is left verbatim as the
record of the six modules as they stood; here is the state today, checked file by file:

| module (as filed) | state today |
|---|---|
| `composition_model/prelude_arch.py` | **deleted, not renamed** -- `composition_model/__init__.py` records it among seven Form families excised under `vm_implementation.md` D3 |
| `composition_model/prelude_derivation.py` | **deleted**, same excision |
| `figuration/fortspinnung/prelude.py` | **deleted by #0280**, as this finding predicted |
| `figuration/fortspinnung/full_prelude.py` | **deleted by #0280**, same |
| `common/constants_prelude.py` | **LIVE.** One importer: `planner/harmonic_grammar.py` |
| `analysis/proof/prelude_pin.py` | **LIVE.** One importer: `tools/analysis/analysis_engine.py` |

**The identifier half of the rename is also already done.** This finding's §*M009 governs the
identifiers too* asks for `form: prelude_arch` and the `MODELS` key to change with the module. They
did: the `MODELS` registry carries no prelude key, and the genre now declares
`form: device_schedule`. `PreludeArchModel` / `PreludeDerivationModel` no longer exist. The genre
file `wtc_prelude.yaml` is now `data/genres/prelude.yaml` -- which is fine and needs no further
action, because this finding's own ruling is that **a genre may keep its musical name**; it is
dropped from scope for that reason, not because it was renamed.

**So the remaining work is two modules**, both still genre-named against M009, and neither is a Form:
`constants_prelude.py` (the arch geometry it was named for is deleted -- what `harmonic_grammar.py`
still imports from it should be established before naming it) and `prelude_pin.py` (the pinned-cell
divergence study). Each has exactly one importer, so the blast radius is now small.

The §*Naming is the judgement* rule stands unchanged: propose the names and have them ruled; do not
inherit a guess from this finding. The §*Blast radius* warning about `prelude_arch_test.py` is now
moot -- the model it warned you not to confuse is gone -- but check for orphaned tests of the four
deleted modules while you are here.

Disposition unchanged (**open**), on those two modules.

## 2026-08-25 (findings-drain) — RE-SCOPED again: prelude_arch is LIVE, and the roster grew

The 2026-08-15 update above is itself now stale. On current master (`605796c5`):

- **`composition_model/prelude_arch.py` is LIVE again** — `PreludeArchModel` is back in the
  `MODELS` registry (`name = "prelude_arch"`), it is the prelude's SECOND Form
  (`legality.yaml`: `prelude` `legal_forms: [device_schedule, prelude_arch, rondo_perpetuo]`),
  and `vm_migration.md` S5.6 re-introduced it deliberately. So the "deleted, not renamed"
  row is wrong today.
- **`constants_prelude.py` is LIVE with FOUR importers**, not the one the update claimed:
  `constants_figuration`, `composition_model/prelude_arch`, `planner/formal_planner`,
  `planner/harmonic_grammar_sampler`. Its content is *"Normative WTC-prelude arch geometry"* —
  the geometry of the live `prelude_arch` Form, so its name is entangled with that Form's.

The M009 checker (**#0281**, landed this pass) now enumerates the candidate set precisely
(single-word genre stems as `_`-split segments, allowlist-exempt). The **seven** genre-named
`src/` modules today — all grandfathered by the checker's not-retroactive gate, so none breaks
the build, and each is this finding's conversion work:

| module | genre word | what it is | note |
|---|---|---|---|
| `composition_model/prelude_arch.py` | prelude | the phase-bank arch **Form** | LIVE Form; MODELS key + `form: prelude_arch` + class `PreludeArchModel` |
| `common/constants_prelude.py` | prelude | that Form's bar/station geometry | renames WITH prelude_arch; 4 importers |
| `analysis/proof/prelude_pin.py` | prelude | the pinned-opening divergence study | importers: `theory/gestures*`, `tools/analysis/analysis_engine` |
| `analysis/device/prelude_suitability.py` | prelude | corpus suitability scan | E007: analysing the genre vs named for it |
| `planner/invention_journey.py` | invention | the invention's journey planner | new since the finding |
| `checker/duetto_attest.py` | duetto | attests double-counterpoint capabilities | new; duetto genre (bicinium) |
| `checker/duetto_attest_recover.py` | duetto | its recovery path | new |

## Resolution — PROPOSAL, awaiting operator ratification (disposition kept `open`)

Per this finding's own §*Naming is the judgement* and CLAUDE.md (`vocabulary.md` wins every
terminology disagreement), **the names are not mine to pick** — so no `git mv` was executed.
The renames are also identifier-deep (M009 governs `form:` values, `MODELS` keys and class
names), and executing a guessed name would force a second rename the moment it is re-ruled.
This pass therefore delivers the **proposal and the classification**; the mechanical
conversion + doc sweep follows a ruling.

Proposed technical names (each to be ratified or replaced by the operator):

- `prelude_arch` → **`phase_bank_arch`** (the finding's own reading of the docstring: HEAD →
  SPIN → GATHER → PEDAL over one tonic-anchored arch). **Biggest blast radius** — it is a live
  Form: `MODELS` key, `legality.yaml` (`forms:` + the prelude's `legal_forms`), the
  `PreludeArchModel` class, `planner_authority_specs.md` §4.2/§12. **Flagged for operator
  ratification first**, because it was re-introduced under this exact name post-migration and
  may be an intentional keep.
- `constants_prelude` → **`constants_phase_bank_arch`** (follows prelude_arch; 4 importers).
- `prelude_pin` → **`opening_cell_pin`** (it pins one corpus movement's opening cell + first
  bars through the `GestureVocab` port — a pinning technique, genre-blind).
- `prelude_suitability` → **E007 open**: is it *named for* the prelude genre (violation → e.g.
  `figuration_suitability`) or a corpus-analysis label (nearer the corpus-namespace exemption)?
  Left for the operator; I will not guess.
- `invention_journey` → **E007 open**: rename for the journey technique it implements, or is
  "invention" load-bearing here? Left for the operator.
- `duetto_attest` / `duetto_attest_recover` → **E007 open**: they attest the *duetto genre's*
  certified counterpoint capabilities — arguably the genre's private checker (violation) or a
  general double-counterpoint attestation (rename, e.g. `counterpoint_attest`). Left for the
  operator.

**Next action for whoever executes:** ratify/replace the four settled names and rule the three
E007-open ones, then do the `git mv` + identifier + doc sweep in one commit per M009, checking
for orphaned tests while there. `arioso_*` stays cleared (#0281).

## EXECUTED 2026-08-25 — the two handoff-scoped renames landed (disposition stays `open`)

Operator approved proceeding on the rename proposal. The two modules the handoff scoped
(`constants_prelude`, `prelude_pin`) are renamed for their technique; the wider set is left as
below, because it needs a naming ruling.

- `src/common/constants_prelude.py` -> **`src/common/constants_phase_bank_arch.py`** (the
  phase-bank arch's HEAD/SPIN/GATHER/PEDAL geometry). `git mv` + all four code importers
  (`composition_model/prelude_arch`, `planner/formal_planner`, `tests/prelude_arch_test`,
  `tests/theory_constant_single_home_test`) and every prose reference
  (`constants_figuration`, `harmonic_grammar_sampler`, `_readme.md`, `harmonic_grammar_campaign.md`,
  `vm_migration.md`) updated. The name deliberately diverges from the live `prelude_arch` Form
  (which keeps its grandfathered musical name): a genre may keep its name, its constants module
  may not carry the genre word (M009).
- `src/analysis/proof/prelude_pin.py` -> **`src/analysis/proof/opening_cell_pin.py`** (the pinned
  opening-cell divergence study). No code imports its symbols (it runs as a proof); the five prose
  references (`_readme.md`, `theory/gestures`, `theory/gestures_seed_build`, `analysis_engine`,
  `subject_generator_retirement.md`) updated.

Verified: both renamed files are M009- and M008-clean (measured directly, no genre segment, 10 /
41 statements); imports resolve; `prelude_arch_test` + `theory_constant_single_home_test` green
(19). One dangling `constants_prelude` token remains only in the GENERATED
`tools/composition_guide/digests.json`, deliberately untouched — it is regenerated under #0308.

**STILL OPEN — the five that need your ruling, NOT touched:**
- `composition_model/prelude_arch.py` (the live Form) — MODELS key + `form: prelude_arch` +
  `PreludeArchModel`; renaming it is identifier-deep and it was re-introduced under this name.
- `analysis/device/prelude_suitability.py`, `planner/invention_journey.py`,
  `checker/duetto_attest.py`, `checker/duetto_attest_recover.py` — the E007-open cases (rename for
  the technique vs a genre-analysis/genre-checker reading). See the proposal above.

## Resolution

WONTFIX — operator ruling 2026-08-26. After two days of diminishing-returns whack-a-mole
toward error-free pieces, the operator closed the entire open-findings queue and demoted the
harmonic-plan checks (`chord_not_stated` / `unrooted_arrival`) from error to warning:
"perfection is not reachable." No code change for this finding. Reopen only on an explicit
operator decision to resume this specific problem.

## Resolution — REOPENED and CLOSED 2026-09-02 (rename_hygiene.md, Phase 1)

Operator reopened via `rename_hygiene.md`. The five modules the 2026-08-25 update left open are
now all dispatched — each name RULED (E007) by the operator before any `git mv`:

- `checker/duetto_attest.py` → **`checker/device_attest.py`**, and
  `checker/duetto_attest_recover.py` → **`checker/device_attest_recover.py`** (E007: names its
  own vocabulary, "device attestation", general over grail devices — stretto + exchange). The
  genre-named public function `attest_duetto` → **`attest_devices`**; classes
  (`AttestationVerdict` / `DeviceVerdict`) were already technique-neutral. Importers swept:
  `publisher/publish.py`, `tests/duetto_devices_test.py`. Doc fixed: `bicinium_genre.md` §4.2
  cited a stale `analysis.proof.duetto_attest` path (the module lives in `checker/`) — corrected
  to `checker.device_attest` in the same commit.
- `planner/invention_journey.py` → **`src/imitative/imitative_journey.py`** (E007: it serves the
  whole imitative Form — invention / duetto / sinfonia — not the invention genre; renamed for the
  Form, a cleared technique word, and homed in the canonical `src/<f>/` package per the naming
  scheme). The dotted-path references (`planner.invention_journey.draw_route`) were swept in
  `composition_model/imitative.py`, `planner/journey_mode_balance.py`,
  `tests/journey_mode_balance_test.py`, the three genre YAMLs (invention/duetto/sinfonia),
  `bicinium_genre.md`, `harmonic_grammar_campaign.md`. The invention-**mined** provenance is
  deliberately KEPT: the data file `data/mined/inventions/invention_journey.yaml`, the miner
  `tools/mine_invention_journey.py`, and the `invention_dwell` / `INVENTION_JOURNEY_PATH` symbols
  denote invention-sourced data, not the Form.
- `composition_model/prelude_arch.py` → **operator ruled an INTENTIONAL KEEP** (M009-cleared).
  It was re-introduced under this exact name post-migration; the live Form (MODELS key,
  `form: prelude_arch`, `PreludeArchModel`, `legality.yaml`) stays untouched. Not a violation.
- `analysis/device/prelude_suitability.py` → **operator ruled a CORPUS-ANALYSIS keep** (M009
  corpus-namespace exemption). Offline mining scan, not on the compose path; name stays.

`constants_prelude` → `constants_phase_bank_arch` and `prelude_pin` → `opening_cell_pin` landed
2026-08-25 (recorded above). With the five above ruled and executed, the finding's whole scope is
resolved. Verified: lawcheck green, `validate.py` green, M006/M009 clean on the moved files,
targeted tests 30/30, and the refactor is byte-identical on the invention / duetto / sinfonia
compose anchors (pure rename, no behaviour change).

### rename_hygiene.md Phases 2-3 (2026-09-02) — same reopen, later commits

- **Phase 2 (M006):** `src/gait/*` prefixed `gait_*` (landed @`256a6739`). `device_schedule/`
  prefix-vs-merge and `metre_palette` home left for the operator (no live collision; metre_palette
  imports device_schedule privates so `common/` would invert layering).
- **Phase 3 (operator ruling: ritornello is CUT):** the ritornello Form was removed ENTIRE — the
  blast-radius pre-step found `src/grammar/` was a ~95%-ritornello engine with no other live
  consumer (bwv1054/telemann are docs-only), so on the operator's "full delete" ruling the whole
  `src/grammar/` package (32 files), `data/grammars/ritornello/`, `RitornelloModel` + its MODELS
  registration, the E2 deep-grammar bridge (`brief.grammar` field + `get_grammar` dispatch), the 6
  `ritornello_*` tests + `grammar_e2_test`, and the `formal_planner` length entries were deleted;
  `legality.yaml` (ritornello form + concerto occasion), `genre_taxonomy.md`, `definitions.md`,
  `planner_authority_specs.md` and the data readmes swept; corpus-form vocabulary
  (`corpus/tools/canonical/interpret_*`) and the bwv1054/telemann DESIGN docs KEPT for a future
  rebuild. 71 files, +52/−5022. Byte-identical on all six live-genre anchors (invention, minuet,
  canon, prelude, sinfonia, duetto) — no genre selected ritornello, so the cut is behaviour-neutral.
  Pre-existing note: `composition_guide_paths_test` stays red on a `full_prelude.py` citation that
  was already stale on base HEAD (#0280/#0308 fortspinnung-tower deletion, orthogonal to ritornello);
  all ritornello citations in the guide were cleared.
