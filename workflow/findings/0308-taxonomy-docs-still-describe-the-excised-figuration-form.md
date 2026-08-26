---
id: 0308
slug: taxonomy-docs-still-describe-the-excised-figuration-form
severity: medium
disposition: wontfix
scope: docs/Tier1_Normative/definitions.md, docs/Tier3_Design/genre_taxonomy.md
rules: [D003, A003]
blocked_by: []
---

# The normative Form table lists three Forms that do not exist and omits three that do

Found while landing #0306 route A, which touched `definitions.md` § *Idiom*. The neighbouring
§ *Form* table is stale by an entire migration: it was written before T10 dissolved the
figuration Form and before the VM took the surface, and nothing re-took it since.

## Repro

```bash
grep -nE "^\| \`(imitative|figuration|periodic|variation|sectional|assembly)\`" \
  docs/Tier1_Normative/definitions.md
grep -nA 10 "^MODELS: dict" src/composition_model/__init__.py   # the closed set the doc cites
```

The table's six values are `imitative`, `figuration`, `periodic`, `variation`, `sectional`,
`assembly`. The registry it names as the closed set holds five — `canon`, `device_schedule`,
`imitative`, `periodic`, `ritornello`. So `figuration`, `variation` and `sectional` are listed
`[live]` and do not exist, while `device_schedule`, `canon` and `ritornello` are the Forms
every genre actually composes on and appear nowhere in the table. `legality.yaml` has carried the real roster since T1; the doc that says
it is the authority on the value list disagrees with it on half the values.

Three of the stale values are load-bearing elsewhere in the same doc set:

| site | what it asserts |
|---|---|
| `definitions.md` § Form table | `figuration` / `variation` / `sectional` are `[live]` |
| `definitions.md:459` | `fortspinnung` "was retired into an Idiom on the `figuration` Form" |
| `genre_taxonomy.md:176,180,315,333` | worked examples reading `--form figuration` |
| `genre_taxonomy.md:242` | the prelude row: Form `figuration`, idiom "seed-draw (brisé / fortspinnung / walking / chromatic)" |
| `annotation.md:142,163,337` | sample headers reading `Occasion prelude · Form figuration · Idiom fortspinnung` |
| `tools/composition_guide/digests.json` | the generated guide: a Form list naming `figuration`, `baroque_grammar` and `fortspinnung`, and a paragraph explaining that "on the figuration Form only, the idiom selects the figure family via `IDIOM_FIGURE_FAMILY`" |

Every one of those commands and headers is unreproducible today: `--form figuration` throws
at `vector_resolver.legal_forms`, because the Form left `legality.yaml` with its engine.

## Root cause

The excision was done in the code and the data (T1, T10) and recorded in the Tier3/Tier4
migration ledgers, which is where a *migration* is supposed to be recorded. What was never
done is the pass over the **normative** and **user-facing** docs that state the value sets. A
build ledger saying "T10 excised the figuration Form" does not repair a Tier1 table that still
lists it as `[live]` — a reader reaching for `definitions.md` because it is authoritative gets
a value list that the resolver rejects.

D003: a document asserting a surface the system does not have. A003: the doc claims
`legality.yaml` is the authority and then contradicts it in the next table.

## Why it is filed rather than fixed in flight

#0306 route A changed the *Idiom* axis on one Form. Rewriting the Form table means re-taking
the `[live]` status of every Form and every idiom against the registry and the rosters, and
re-writing four worked examples in `genre_taxonomy.md` plus three sample headers in
`annotation.md` — that is a survey, not an edit, and folding it into an idiom-axis change would
make that change unreviewable. `definitions.md` § *Idiom* was repaired in place at the same
commit because it was the section under the knife; the table below it was deliberately left.

## Fix sketch

1. Re-take the Form table from `src/composition_model/__init__.py` (the registry it already
   names as the closed set) crossed with `legality.yaml` `forms:` for reachability. Status
   becomes a fact about the roster, not a remembered tally.
2. Same for the Idiom table's status column — the § *Idiom* prose now says the roster is the
   authority and the column is an un-retaken 2026-07 tally, so the column is the debt.
3. Re-write the `genre_taxonomy.md` worked examples against a Form that resolves. Verify by
   running each one; an example in a design doc that throws is worse than no example.
4. `annotation.md`'s sample headers: regenerate from a real compose rather than hand-editing,
   so the sample cannot drift again silently.
5. `tools/composition_guide/digests.json` is GENERATED — regenerate it, never hand-edit it, and
   check its generator reads the registry rather than prose, or it will drift again by itself.

Do NOT fold in `docs/Tier4_Specs/vm_migration.md` or `vm_implementation.md`: those are build
ledgers, and their `figuration` references are correct as history.

## Status — findings-drain 2026-08-25 (core done; composition-guide regeneration remains)

**Normative fix landed and verified.** `definitions.md` is retaken end to end and now agrees with
the resolver:

- **§ Form table** re-taken from the `composition_model` registry: the seven live Forms
  (`imitative`, `canon`, `periodic`, `ritornello`, `device_schedule`, `prelude_arch`,
  `rondo_perpetuo`) are `[live]`; `assembly` is `[planned]` (placed in `legality.yaml`, no model
  class). The excised `figuration` / `sectional` / `variation` are named as removed. The
  `fortspinnung` line now says it is an Idiom, not a Form, and that both `form: figuration` and
  `form: fortspinnung` throw.
- **§ Idiom status column** re-taken to reachability (a Form dispatches on it): `dialogue`,
  `chordal`, `broken_chord`, `walking_bass`, `scalar`, `batterie` `[live]`; `fortspinnung`,
  `chromatic`, `pedal`, `suspension_chain` `[planned]` (vocabulary, no roster). Prose updated.
- **§ Occasion table** re-taken from `legality.yaml occasions:` (the same-class drift adjacent to
  the Form table): dead occasions (`toccata`/`fantasia`/`overture`/`rondeau`/the ground four)
  removed, new ones added (`fantaisie`, `concerto`, `duetto`, `sicilienne`, `florence`), every
  Default Form now one the resolver accepts.

**Verified by compose** (worktree, seed 42): `--occasion prelude --form figuration` throws at
`vector_resolver.legal_forms` ("Legal Forms for prelude: device_schedule, prelude_arch,
rondo_perpetuo"); `--genre prelude` composes 0-error, resolving to `device_schedule`, idiom null.

**Design/reference sites fixed** against the verified triple:
`docs/Tier3_Design/annotation.md` sample headers + token-example row (Form `device_schedule`,
Idiom `-`); `workflow/runbook.md` vector example (was `--form figuration`);
`docs/Tier3_Design/genre_taxonomy.md` banner extended to state its worked `compose.py` examples
are historical and throw, with the resolving substitute (the doc is already marked superseded by
the VM migration, so its body is not rewritten).

**REMAINING (kept open for this):** the generated composition guide
`tools/composition_guide/` -- `digests.json` (159 `figuration`, 115 `fortspinnung`, 4
`baroque_grammar` tokens) and the hand-authored `frag/06_forms.html` + `frag/15_figuration.html`.
This is an all-or-nothing regeneration: `build.py` assembles the guide from those fragments plus
`digests.json`, so the fragments must be rewritten and `digests.json` re-derived (and its own
generator located and pointed at the `composition_model` registry, per fix-sketch item 5) rather
than hand-edited. Deferred as a bounded regeneration task; nothing normative depends on it.

## Guide assessment — findings-remainder 2026-08-25 (composition-guide is a separate full re-harvest)

The fix-sketch item 5 premise is wrong: `tools/composition_guide/digests.json` is **hand-harvested,
never generated** (its `README.md`: "there is no extractor to re-run"), so there is nothing to
"regenerate". And the drift is far wider than the excised Forms: `composition_guide_paths_test`
fails on **79 missing paths** -- the entire pre-cull 48-genre roster (`allemande`, `fugue`,
`chaconne`, `gavotte`, the four `fantaisie_*`, the five `prelude_*` types, ...), wrong module paths
in the `forms` table, and the dissolved `figuration` section -- accumulated across many roster
migrations, and the table is ALSO missing the live `canon`/`duetto`. Making it correct is a manual
re-harvest of the whole 418KB guide against the current tree, plus the `frag/*.html` prose: a
separate, low-value (beginner "music4dummies" guide) content project, not a bounded regen, and
not the normative-doc defect this finding is titled for.

**Done here:** the one path my #0282 rename touched (`constants_prelude` -> `constants_phase_bank_arch`,
2 occurrences in the `forms` table) is fixed, so the rename leaves no dangling guide reference.

**Recommendation:** treat the guide re-harvest as its own tracked task (or wontfix given the guide's
low value and multi-migration debt). The load-bearing half of #0308 -- the Tier1 `definitions.md`
Form/Idiom/Occasion tables a reader trusts -- is DONE and integrated (master 3cdbc470).

## Resolution

WONTFIX — operator ruling 2026-08-26. After two days of diminishing-returns whack-a-mole
toward error-free pieces, the operator closed the entire open-findings queue and demoted the
harmonic-plan checks (`chord_not_stated` / `unrooted_arrival`) from error to warning:
"perfection is not reachable." No code change for this finding. Reopen only on an explicit
operator decision to resume this specific problem.
