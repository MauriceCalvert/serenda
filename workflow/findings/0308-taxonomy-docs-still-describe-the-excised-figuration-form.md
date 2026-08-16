---
id: 0308
slug: taxonomy-docs-still-describe-the-excised-figuration-form
severity: medium
disposition: open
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
