---
id: 0182
slug: rename-forces-to-instrumentation
severity: low
disposition: implemented
scope: src, data, docs
rules: [A007]
blocked_by: []
---

# Rename A2: `forces` → `instrumentation`; package `src/forces/` → `src/playability/`

Behaviour-preserving term rename per `d:\downloads\rename.md` §A2 and `vocabulary.md`
§5: the mix-free voice→instrument assignment the planner sees is **instrumentation**,
not "forces". The trap is that `forces` collides with the English verb
("forces a clang", "brute-forces", "the rule forces a step") and with "enforces" /
"reinforces" — so this is NOT a blanket sweep.

Separately (operator decision, 2026-07-22): the `src/forces/` package is the
**playability** clamp (`playability*.py`, `breath.py`), not the instrument assignment,
so it is renamed to `src/playability/` — its own naming question, ratified in this pass.

## Resolution

- **Concept** `forces → instrumentation`: full rename in the vetted concept-only files
  (`driver_scoring.py`, `brief_resolver_instrument.py`, `suite_composer.py`,
  `playability_vertical_veto.py`, `domain_brief.py`, `build_header.py`,
  `brief_resolver_test.py`); high-confidence patterns elsewhere (`brief.forces`,
  `.forces`, `forces=`, `forces_raw`, `forces:` annotation, `scoring_from_forces`,
  `genre_has_forces`, `_resolve_forces`, the `"forces"` brief/genre dict key). The
  English-verb "forces" was left intact by construction. The brief/genre input key is
  now `instrumentation:`; `Brief.instrumentation` is the field.
- **Package**: `git mv src/forces → src/playability`; import prefix `forces.<module> →
  playability.<module>` (note the module `playability.py` now resolves as
  `playability.playability` — mechanically correct; a later tidy could flatten it).
  `git mv tests/forces_playability_test.py → instrumentation_playability_test.py`.
- Caught a def/call split (`scoring_from_forces` def vs `scoring_from_instrumentation`
  callers) that `compileall` misses; reconciled.

`compileall` clean; targeted tests pass (216 across the touched suites); compose of
`gavotte`/`bourree`/`bwv1054`/`minuet`/`fortspinnung` is **byte-identical** `.note` vs
the pre-rename master baseline. No `forces:` YAML key existed in data (the concept lived
only in code), so no data value changed. Relates to
[[0180-definitions-conflicts-vocabulary-hierarchy-forces]], A1 (0181), A3 (0183).

Follow-up (not this finding): `src/playability/playability.py` could be flattened into
the package `__init__` to remove the `playability.playability` redundancy.
