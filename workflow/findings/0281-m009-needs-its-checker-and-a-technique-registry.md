---
id: 0281
slug: m009-needs-its-checker-and-a-technique-registry
severity: medium
disposition: implemented
scope: workflow/tools/lawcheck/, data/lawcheck/, docs/Tier1_Normative/laws.md
rules: [M009, E007]
blocked_by: []
---

# M009 has a law entry and no checker

**Operator ruling 2026-08-06: no module is named for a genre.** The law is written
(`laws.md` M009); nothing enforces it. Until it does, the ruling stops the two known families only
because two findings name them, and the eighth `arioso_*.py` will arrive unremarked.

## The rule, and the one judgement it cannot make

A genre is data — one file in `data/genres/` — and composes by selecting techniques. Code names
techniques. **The criterion is the ruling's own: a technique is a technique precisely because it is
usable in more than one genre.**

The checker can find CANDIDATES mechanically: the genre stems of `data/genres/*.yaml` cross-checked
against module stems under `src/`. It cannot decide whether a word names a technique or a genre —
`fortspinnung.yaml` and `canon.yaml` are genres *named after techniques*, which is the legal
direction and indistinguishable from the illegal one by any syntactic test. **That classification is
a named review-gate (E007)**, precisely as `data/lawcheck/r1_units.yaml` is for L028, and this finding
must not invent a heuristic to avoid it.

## Repro

```
.venv\Scripts\python.exe -c "from pathlib import Path; \
  g={p.stem.split('_')[0] for p in Path('data/genres').glob('*.yaml')}; \
  print(sorted({m.as_posix() for m in Path('src').rglob('*.py') for s in g if s in m.stem}))"
```

Prints the candidate set. Today the only TRUE POSITIVES are the six `prelude*` modules. Everything
else in it is legal: `arioso_*` (7), the `dialogue` family (4), `canon/*`, `figuration_pedal*`,
`surface_continuo` and `fortspinnung*` all name techniques. Plus substring artefacts —
`plan_invariants` matching `aria`, `canonical_reader` matching `canon` — which are why a naive
substring rule is not the checker.

**The criterion is auditable from the genre files, and the audit is the seed for the registry:**

```
for t in arioso dialogue fortspinnung canon pedal continuo broken_chord prelude; do
  grep -lE "^(idiom|form):\s+$t\b" data/genres/*.yaml
done
```

dialogue 9 genres, broken_chord 13, arioso 3, fortspinnung 3, canon 1, pedal 1, continuo 0,
**prelude 0**. But read the law's wording: *usable* in more than one genre, not *used*. `canon`,
`pedal` and `continuo` sit at 0–1 and are techniques regardless; the count is evidence for the
review-gate, never a substitute for it. A checker that derived the allowlist from these counts would
be wrong about three entries on day one.

## What to build

1. `data/lawcheck/technique_names.yaml` — the allowlist, schema-versioned, one entry per technique
   with a one-line justification. Where the technique is used by two or more genres, cite them (the
   criterion made auditable); where it is used by one or none, say WHY it is still a technique, since
   that is the case the count cannot carry. Seed: `fortspinnung`, `canon`, `pedal`, `continuo`,
   `dialogue`, `arioso`, `broken_chord`.
2. `workflow/tools/lawcheck/check_m009.py` — the per-file checker. Candidate set from
   `data/genres/*.yaml` stems; a violation is a module whose stem contains a genre stem that is NOT
   in the technique allowlist. Match on stem SEGMENTS (split on `_`), never raw substring, or
   `canonical_reader` is a canon violation and `plan_invariants` is an aria one.
3. Registration in `lawcheck_run.py` — the import line and the `_CHECKERS` entry, both, or
   `check_every_per_file_checker_is_wired` fails (and is the reason it will).
4. Fixtures in `lawcheck_test.py`, including the ones it must REJECT: a module named for a genre in
   the allowlist-free case, and — the falsifier that matters — a module named for a TECHNIQUE that
   also has a genre YAML, which must PASS. Without that second fixture the checker is one allowlist
   lookup away from flagging all of `src/canon/`.
5. **Not retroactive**, via `gitdate` as M006/M008 do — but note finding #0279: `gitdate.is_new`
   fails open on an untracked file, so this checker will be silent on new modules until the commit
   that adds them lands. Measure with `check_m008._statement_lines`' sibling discipline: verify by
   hand, not by a green run.

## Scope note

M009 governs `form:` values and registry keys as well as filenames. Whether the checker reaches those
(they live in `data/genres/*.yaml` and `composition_model/__init__.py`, not in module names) is a
design decision for this session; the law is stated broadly and the checker may land narrowly, so
long as the gap is written down rather than assumed closed.

## Related

- #0282 — convert `prelude*.py` (6 modules, 2 of which #0280 deletes anyway). The ONLY conversion
  M009 requires today.
- #0279 — the fail-open that makes a green lawcheck run untrustworthy on new files.
- **No arioso finding exists, deliberately.** `arioso*.py` was reported as a violation and is not
  one: three genres declare `idiom: arioso`, so it passes the criterion. The mistake is recorded here
  because the checker's first run will re-raise those seven modules as candidates, and whoever reads
  the output should know they were examined and cleared rather than missed.

## Resolution

Implemented 2026-08-25 (findings-drain pass). M009 now has a checker and a technique
registry, both landed together.

- **`data/lawcheck/technique_names.yaml`** — schema-versioned allowlist, one entry per
  technique with a per-entry justification. Seeded per the finding: `canon`, `dialogue`,
  `broken_chord`, `fortspinnung`, `pedal`, `continuo`, `arioso`. Each justification cites the
  genres that declare it where two or more do (the criterion made auditable), and says WHY it
  is a technique where the count is 0–1. Only `canon` currently coincides with a single-word
  `data/genres/` stem, so it is the one load-bearing entry today; the rest document the
  vocabulary and future-proof the allowlist.
- **`workflow/tools/lawcheck/check_m009.py`** — the per-file checker (28 statements, under the
  M008 cap; measured directly, not trusted to the grandfather gate). Candidate set = the
  **single-word** `data/genres/*.yaml` stems, matched against a module filename's `_`-split
  SEGMENTS. A compound genre-preset file (`prelude_arch`, `violin_rondo_perpetuo`) contributes
  no key — its atomic genre word is already a single-word stem where it is a genre (`prelude`),
  and a non-genre first word (`violin`, an instrument) must not become one. A candidate segment
  the allowlist declares a technique PASSES. Gated on `src/` and NOT retroactive via `gitdate`
  (as M006/M008), so the existing genre-named modules are grandfathered.
- **Wiring** — `import check_m009` + the `_CHECKERS` entry in `lawcheck_run.py`;
  `check_every_per_file_checker_is_wired` stays green.
- **Fixtures** (`lawcheck_test.py`, all green — 132 pass): the two the finding mandated —
  `check_m009_rejects_a_genre_named_module` (a `src/…/minuet_helper.py` must REJECT) and
  `check_m009_passes_a_technique_named_module_that_also_has_a_genre_yaml` (`src/canon/
  canon_cells.py` must PASS, the falsifier that stops it flagging all of `src/canon/`) — plus
  the segment-not-substring guard (`canonical_reader`, `plan_invariants` PASS), the
  test/non-src exemptions, and the grandfather gate.
- **`laws.md` M009** updated to name the concrete checker + registry and record the scope gap.

**Scope decision (the finding left it open):** the checker reaches the **filename** only. M009
also governs `form:` values and registry keys (`data/genres/*.yaml`,
`composition_model/__init__.py`) and package-directory names; those are not filenames and are
**out of this checker's reach today** — written down in the module docstring and the law text
rather than assumed closed, per the finding's instruction.

The `arioso` non-finding is recorded in the registry too: `arioso` is not a single-word genre
stem, so `arioso_*.py` is never a candidate; the entry keeps it legal if `arioso` ever gains a
genre file, and is the record that those modules were classified, not missed.

The one conversion M009 requires on the existing tree (the genre-named `prelude*` / new
`invention_journey` / `duetto_attest` modules) is **#0282**, which the grandfather gate leaves
to that finding rather than breaking the tree here.
