---
id: 208
slug: canonical-code-comments-cite-retired-section-form
severity: low
disposition: open
scope: src/corpus/tools/canonical
rules: []
blocked_by: []
---

# Canonical code comments cite spec/design sections in the retired `Sn` form

## Repro

```bash
grep -rn "\bS[0-9]" --include="*.py" --include="*.yaml" src/corpus/tools/canonical tests/corpus
```

*(Path corrected 2026-08-01: the finding was filed against `gestures/tools/canonical`
and `gestures/tests`, both removed by the import-root collapse.)*

116 occurrences across the canonical build code, its yaml rule files and the test
battery — `spec S8`, `S10.5`, `design S7`, `(S14)` and so on. Measured 2026-08-01:
84 under `src/corpus/tools/canonical/`, 32 under `tests/corpus/`.

## Why it is wrong

The two canonical-corpus documents retired the `Sn` citation form on 2026-07-28: a
section of the spec is now `SPEC §n`, a section of the population design `POP §n`, and
an invariant `inv n`. Both documents state that convention in their Ownership block.
A reader following `S8` from a docstring finds no heading of that name in either file.

The `canonical_corpus_spec.md Sn` form — filename-qualified, so unambiguous — was
already swept to `section n` in the same commit that landed the convention. The residue
is the unqualified form.

## Why it was not fixed in that commit

The residue is **not** mechanically substitutable. Some occurrences name spec sections
(`spec S8`), some name the population design's own sections (`design S7`), and many are
bare (`S14`) with the target implied by context. A blind rewrite would point a third of
them at the wrong document — worse than the current, visibly-stale form.

## Fix

Read each site, resolve it to `SPEC section n` or `POP section n` (ASCII in code — the
`§` glyph stays out of source), and fix the several that turn out to cite a section
whose content has since moved between the two documents. One pass, one commit, then
`python -m pytest gestures/tests/canonical_*.py` to prove nothing that asserts on a
message text broke (today nothing does).

## Resolution (2026-08-01)

**73 `Sn` citations rewritten across 29 files** under `src/corpus/tools/canonical/`,
comments and docstrings only. 50 resolved to `SPEC section n`, 18 to `POP section n`,
5 turned out to name a gate that no longer exists (below). Each site was read against
`docs/Tier3_Design/canonical_corpus_spec.md` and
`docs/Tier3_Design/canonical_corpus_population.md` and the target heading confirmed to
exist and still cover the claim; nothing was substituted mechanically. Sub-numbered
loader citations became clause references (`S8.5` -> `SPEC section 8 clause 5`), which is
what SPEC section 8 actually numbers.

**Five citations pointed at gates the 2026-07-31 entity-model rewrite of SPEC section 10
DELETED, not moved.** Each is now named as retired in the comment rather than repointed
at a same-numbered but unrelated invariant:

- `S10.2` (old invariant 2, *Partition* over `tEncoding` tick windows) —
  `certify_types.py`, `certify_fields.py`. Its "a total-coverage gate would force windows
  to be invented over interstitial noise" argument has no home today; the entity chain
  made the question unaskable. The untitled-stub rule it was cited for now rests on POP
  section 1b + SPEC section 9, gated by invariant 11's reject fixture (SPEC section 11).
- `S10.5` (old invariant 5, *Derivation* — stale stamps and operator-pin immunity) —
  `operator_pins.yaml`, `selection_rules.yaml`. It went with `certify_agreement.py`
  (SPEC section 10 invariant 8 says so; finding 0222). **Nothing enforces operator-pin
  immunity today** and the comments now say so.
- `S10.6` (old invariant 6, *Agreement* — `gate_constant` identical across a source's
  encodings) — `selection_rules.yaml`. Also gone with `certify_agreement.py` and
  `tEncoding`; no code checks `gate_constant` agreement any more (verified by grep).

**What the finding got wrong.**

- `scope:` and the repro cited `gestures/tools/canonical` / `gestures/tests`. Both were
  removed by the import-root collapse; the code is `src/corpus/tools/canonical/` and the
  battery is `tests/corpus/`. Front-matter and repro corrected.
- "107 occurrences" was low. Measured 2026-08-01 before the change: 84 in
  `src/corpus/tools/canonical/**`, 32 in `tests/corpus/` — 116.
- "fix the several that turn out to cite a section whose content has **moved** between
  the two documents" mis-states the residue. Nothing had moved between SPEC and POP. The
  broken citations name gates that were **deleted outright** on 2026-07-31, which is a
  different and worse defect: repointing them by number would have silently attached the
  comment to an unrelated live invariant.

**Deliberately not done.**

- **Five in-code string literals** still carry the old form, because this change was
  scoped to comments and docstrings and a message string is executable code:
  `canonical_dbio.py:26` (`spec S0`, an assert message), `certify_fields.py:527`
  (`untitled catalogue stubs (legal, S10.2)` — a certify REPORT line naming a retired
  invariant), `midi_load/source_reader.py:71` (`S8.9`) and `:83` (`S8.3`), and
  `selection_engine.py:94` (`spec S14`). Nothing asserts on these texts, so the sweep is
  safe whenever it is authorised.
- **`tests/corpus/` was not touched** (32 occurrences remain); it was outside this
  change's file set.
- `interpret_class.py:6` and `interpret_occasion.py:4` were owned by a concurrent change.
- Four citations of **other** documents (`vocabulary S6` in `certify_fields.py` and
  `decorate_spans.py` x2; `axes.md S3a` in `quantise_duration.py`) were left alone. Only
  SPEC and POP retired the `Sn` form; it is still the live project-wide convention for
  other documents (e.g. `src/output/spelling.py` cites `notation_output.md S4`), so
  rewriting four of several hundred would have created noise, not clarity.

**Doc drift found in the documents themselves** (not fixed here — outside this change's
file set):

- `canonical_corpus_spec.md` section 6 clause 4 still says an operator pin is immune to
  recomputation "(inv 5)". Invariant 5 is now the one-preferred-reading-per-set gate; the
  pin protection is unenforced.
- `canonical_corpus_population.md` line 101 still writes `(SPEC §10.2)` — the same
  retired partition invariant, in the document that declared the convention.

**No reject fixture, and none is owed.** This change adds no checker and no executable
behaviour: E007 has nothing to bite on. `tests/corpus/` was run to prove the comment
edits broke nothing — **433 passed**, the same count as before the change.

## Parent close-out 2026-08-01 -- the in-code strings swept, three files deferred

Two additions to the resolution above.

**The five in-code STRING literals are swept**, not left. They were flagged for a decision
because a message string is observable output, so editing one is a behaviour change -- but
the change makes each message TRUE, nothing in `tests/corpus/` asserts on any of these texts,
and one of them was actively misleading: `certify_fields.py:527` printed `"(legal, S10.2)"`
**in the certify report**, citing an invariant the entity-model rewrite deleted and whose
number a live, unrelated invariant now uses. It now names the retirement instead of a number
that reads correctly and says something false. The other four are assert messages in
`canonical_dbio`, `source_reader` (x2) and `selection_engine`.

The two files another change owned (`interpret_class.py`, `interpret_occasion.py`) are swept
too, now that change has landed.

**Three files are DEFERRED, deliberately: `certify_decoration.py` (111 statements),
`certify_interpret.py` (98) and `source_names.py` (81).** All three carry a pre-existing M008
violation, and the pre-commit hook lints every STAGED file -- so landing six comment fixes in
them obliges splitting three modules, one of which is the certify gate that guards corpus
integrity. That is the trap
[#0216](0216-eight-tools-scripts-keep-dead-syspath-bootstraps.md) names as a class and the
same call taken at [#0211](0211-m006-unenforced-outside-src.md), where a 117-statement script
split was kept out of a commit about a basename. Six visibly-stale citations are a smaller
cost than a hurried split of the corpus's own gate. Their statement counts were verified
UNCHANGED by the comment edits (111/111, 98/98, 81/81) -- M008 excludes comments by
construction -- so the violation is genuinely pre-existing and not caused here.

**Still open, therefore:** those three files, the four cross-document citations
(`vocabulary S6` x3, `axes.md S3a`) that are correctly left because only SPEC and POP retired
the form, and the 32 occurrences under `tests/corpus/`. Disposition stays **open**.
