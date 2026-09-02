## 2026-09-02 (13:20) — Ritornello Form cut entire (rename_hygiene Phase 3)

rename_hygiene.md Phase 3 (operator ruling: ritornello is CUT). Worktree
s/ritornello-cut off master 3f1d6a1b.

Blast-radius pre-step decided scope: src/grammar/ turned out to be a
~95%-ritornello engine (loaders hard-wired to data/grammars/ritornello/,
da-capo baked into the schema); the only general parts were 137 lines of
empty, unused, entangled bridge (grammar_registry + figure registry).
bwv1054/telemann_fantaisie are docs-only (no genre YAML, no code). No live
genre selects ritornello. Operator ruled FULL DELETE.

Removed: all of src/grammar/ (32 files), data/grammars/ritornello/ (5),
RitornelloModel + its MODELS registration, the E2 deep-grammar bridge
(domain_brief.grammar field + brief_resolver(_genre) threading +
base.render_body get_grammar dispatch), 6 ritornello_* tests + grammar_e2_test,
formal_planner length-table entries. Swept: legality.yaml (ritornello form +
concerto occasion), genre_taxonomy.md, definitions.md, planner_authority_specs.md,
data readmes, ~10 src comment/docstring drifts, composition_guide digests.json.
KEPT (per ruling / correctness): corpus-form vocabulary
(corpus/tools/canonical/interpret_*), bwv1054/telemann DESIGN docs, the
pinned-final cadence mechanism (force_template, general).

71 files, +52/-5022. Determinism: byte-identical (.note+.mid+.human.mid) on all
six live-genre anchors -- invention, minuet, canon, prelude, sinfonia(weaver),
duetto -- vs the master base; the cut is behaviour-neutral (no genre used the
grammar engine). Gates: lawcheck 0, validate OK, legality loads, targeted +
corpus interpret tests green (109). Pre-existing: composition_guide_paths_test
stays red on a full_prelude.py citation already stale on base HEAD (#0280/#0308,
orthogonal); all ritornello citations in the guide were cleared. #0282 Resolution
extended with the Phase 2-3 record.
