## 2026-07-27 (23:06) — src/ dead-code sweep: two orphan modules, seven functions, seventeen constants

Vulture (2.16, newly installed -- NOT in requirements.txt) plus a purpose-built
module-reachability pass over `src/` (AST import graph, entry points = modules
carrying a `__main__` guard). 586 lines deleted, 20 files touched.

**Dynamic-dispatch audit first**, because static dead-code analysis is only worth
running if the code is statically legible. It is: 5 `getattr` sites in all of
`src/`, every one with a literal or declared-field attribute name; zero `eval`,
`exec`, `__import__`, `import_module`, `__subclasses__`. The registries
(`composition_model.MODELS`, `grammar.registry`) dispatch on YAML strings but bind
their targets by static import, so vulture sees them as live. One PEP 562 module
`__getattr__` (`src/tracer.py`), single string key, documented -- a vulture false
positive, not a hazard.

**Deleted whole modules** (zero importers anywhere in the repo):

- `src/common/tempi.py` + `src/common/tempi_vocabulary.py` (270 lines) -- the
  bpm-to-word direction that finding 0065 explicitly REJECTED in favour of
  `planner.tempo`, then left in the tree "unwired/untouched".
- `src/episode/span_builder.py` (177 lines) -- `build_episode_specs`,
  `build_transform_schedules` and the `EpisodePlan` dataclass, referenced by
  nothing outside the file.

**Deleted functions** (definition + any dead re-export, verified by repo-wide
grep across .py/.yaml/.md): `voice_short`, `realise_pattern`,
`_cs_tessitura_compass`, `_resample_pre_attack_pls`, `_adjacent_voice_pairs` (the
leftover of the removed spacing ceiling), plus `_VOICE_SHORT` and the imports that
became dead with them.

**Deleted constants** -- 17, each confirmed at exactly def + facade re-export and
nothing else: `NOTE_CSV_DECIMALS`, `PIECE_FAULT_SEVERITIES`,
`CADENCE_DOPPIA_MIN_TENSION`, `CADENCE_TRILLATA_MIN_TENSION`,
`CADENCE_STRENGTH_FINAL`, `FIGURATION_LEAD_ROLE_DEFAULT`, `GAIT_BASS_NOTE_RANGE`,
`HARPSICHORD_LH_LOW/HIGH`, `SAFE_STEP_INTERVALS`, `SAFE_LEAP_INTERVALS`.

**Two flagged constants were WIRED, not deleted**, because "unused" was the wrong
diagnosis: `DynamicMode`/`ArticMode` (`humanisation/target.py`) were `Literal`
aliases duplicated by `_VALID_*` frozensets while the fields typed `str` -- the
spec (`performance_render.md`) already said the fields carry the aliases, so the
annotations now do (A007). `CONSONANT_SEMITONES` (`exordium_checker.py`) was
shadowed by an inlined set literal in `_is_consonant`; the constant is now read
(no magic numbers) and trimmed to the mod-12 classes it is tested against.

**Three were left alone and FILED as #0199**: `KAD_MIN_NOTES`, `FORT_MIN_NOTES`,
`MIN_INDEPENDENCE_THRESHOLD` are demanded by live specs
(`subject_architecture.md`, `subject_scorer.md`, `rules.md`) and consumed by no
code. That is an unenforced constraint, not cruft -- deleting it would silently
retire the requirement, so the operator picks implement-or-retire.

**Doc drift fixed in the same commit**: `src/common/dance_readme.md` pointed at
`tempo_words`, now at `planner.tempo.derive_tempo_bpm`; the "per hand assignment"
comment in `sg_constants_tables.py` now says right hand (the LH bounds are gone).

**Verification.** Every one of the 647 `src/` modules imports clean (0 failures).
Vulture's `src/` count falls 95 -> 62, and the residue contains NO unused
function/method/class except the tracer false positive and two facade re-exports
that are genuinely consumed. 128 targeted tests pass (annotation vocab/build/sink/
engrave, piece_checker, target, tempo_term, theory_constant_single_home,
humanisation). Lawcheck clean, `validate.py` clean. One confirming compose
(invention C seed 42): 32 bars, 284 notes, 0 errors -- the two episode organum
fallbacks are pre-existing (#0069/#0054), unrelated to this sweep.

**The residue is deliberate, not missed.** The 62 remaining `src/` findings are
~35 dataclass fields that are declared-but-never-read (`km_types`, `cells_types`,
`domain_subject`, `plan_types`, `analysis_context_types` -- an abandoned scoring
surface) plus unused locals. Deleting a scoring field is a design decision, not a
cleanup, so it is not in this sweep.

**Integration note.** `master` advanced 3 commits DURING this session (034f9a5,
including a parallel dead-code delete in `gestures/`, #0196), so this branch needs
a rebase before the ff. Master edited 3 of the same files; only
`thematic_transform.py` will conflict, trivially -- master fixed an accent inside
`realise_pattern`'s docstring, this branch deletes the function. The finding was
renumbered 0197 -> 0199 because master now holds 0197 and 0198.
