---
id: 222
slug: orphaned-certify-family-and-reselect-are-unreachable-dead-code
severity: low
disposition: implemented
scope: corpus/tools/canonical
rules: [A007]
blocked_by: []
---

# Eight `certify_*` modules, `canonical_reselect.py` and `encoding_quality.py` are unreachable

## What

The entity-model repoint (this branch) wired `certify_fields`, `certify_decoration` and
`certify_interpret` into `canonical_certify.certify()` as invariants 11, 13 and 14. Eight
older `certify_*` modules were left untouched and are now provably unreachable, along with
one tool and one module that only they and it import:

| module | state |
| --- | --- |
| `certify_agreement.py` | not registered; references the retired `movement_segment` pass |
| `certify_counts.py` | not registered; recounts `tEncoding.notes`/`tracks`/`channels` |
| `certify_junk.py` | not registered |
| `certify_structure.py` | not registered |
| `certify_selection.py` | not registered; expects `only_encoding`, the writer produces `only_file` |
| `certify_loss.py` | not registered |
| `certify_recount.py` | not registered |
| `certify_determinism.py` | not registered |
| `tools/corpus/canonical_reselect.py` | **unimportable** — imports the vanished `select_canonical` and `encoding_quality.measure_quality` |
| `encoding_quality.py` | **unimportable** — imports the vanished `quantise_streams.source_shortfalls`; its only importer is `canonical_reselect` |

## Repro

```bash
.venv\Scripts\python.exe -c "import corpus.tools.canonical.encoding_quality"
```

fails with `ImportError: cannot import name 'source_shortfalls'`. And:

```bash
grep -rn "check_agreement\|check_counts\|check_junk\|check_structure" src tools tests
```

returns nothing outside the modules' own definitions — `canonical_certify.certify()` runs
exactly `_inv1_roster .. _inv10_no_vpiece` plus the three layer gates.

## Why this was not fixed here

Deliberately out of the repoint's scope, and **deletion is not obviously safe**. Being
unreachable proves these modules do not RUN; it does not prove that every rule they state
is covered by the surviving invariants. `canonical_certify`'s own docstring records the
principle that governs the decision — half the old battery checked failures the entity
chain now makes structurally impossible, and *"keeping them would have read as coverage"* —
but applying it needs a check-by-check read, not an import-graph argument.

`encoding_quality` is a different case: it is the retired per-ENCODING quality vector, whose
successor `movement_quality.measure_quality` is live and in the chain. It is dead by
succession rather than by neglect, and it goes when `canonical_reselect` does.

## Proposed resolution

For each of the eight, read its check list and confirm every rule it states is either
(a) structurally impossible under the entity chain, or (b) covered by an invariant that
runs. Delete on that basis, and register anything that survives the read. Retire
`canonical_reselect.py` with `encoding_quality.py`: `canonical_build.py` already exposes
`select_preferred(..., adopt=adopt)` behind `--adopt`, so a second selection entry point is
an A007 duplication that has already drifted once (`only_encoding` vs `only_file`).

---

## Resolution

**Operator ruling 2026-07-31: delete all of them, and accept the loss.** The check-by-check
read the finding asked for was done, the four rules that die with these modules were put in
front of the operator, and the ruling was made in full knowledge of them. Nothing was ported
and nothing was re-registered.

### Deleted

Under `src/corpus/tools/canonical/`: `certify_agreement.py`, `certify_counts.py`,
`certify_junk.py`, `certify_structure.py`, `certify_selection.py`, `certify_loss.py`,
`certify_recount.py`, `certify_determinism.py`, `encoding_quality.py`. Also
`tools/corpus/canonical_reselect.py`, and `canonical_dbio.window_notes` — the half-open
tick-window read, which joined `tNote -> tTrack -> tSource` (none of which the entity model
has) and whose only callers were four of the modules above.

A pre-deletion grep over `src`, `tools`, `tests`, `docs` and `*.cmd`, for every module name
AND every public name each defines (`check_derivation`, `check_window_provenance`,
`check_agreement`, `check_counts`, `check_junk`, `check_partition`, `check_note_marks`,
`check_windows`, `check_selection`, `check_ordinals`, `check_source`, `check_roster`,
`recount`, `Recount`, `check_determinism`, `measure_quality`, `QUALITY_PASS`,
`QUALITY_VERSION`, `reselect`, `window_notes`), found no live importer outside the deletion
set itself. **No test existed solely for any of them** — `tests/corpus/quality_test.py` tests
`corpus.pipeline.quality`, an unrelated module, and the surviving `measure_quality` importers
all name `movement_quality`, not `encoding_quality`. No test file was deleted.

### `--adopt` on `canonical_build.py`: removed, because it was inert

The reading holds against the source. `build()` calls `canonical_dbio.create_db`, which
asserts the target does not exist, then `canonical_schema.create_schema`, which asserts the
DB holds no table or view. Every `tMovement` row is therefore written by that same run's load
pass, and `file_writer` states outright that "`preferred` stays 0 until selection runs".
`canonical_select._candidates` reads `preferred` off the stored row, so
`previous = [c for c in candidates if c["preferred"]]` is always empty, the
`would_change`/`continue` branch is unreachable, and `adopt` is never read. `_write_winner`
cannot contaminate a later set either, since `_competition_sets` partitions the movements.
`build_canonical.cmd` never passed the flag.

The flag, its `build(adopt=...)` parameter and the dead `would_change` logging loop are gone.
In their place is an assert: a non-empty `would_change` in a from-scratch build means some
pass wrote `preferred` before selection, and the selector's response to that is to SKIP
writing the winner — which surfaces far away as a certify inv 5 failure. `select_preferred`
keeps its `adopt` parameter and its report-don't-swap branch, which are exercised by
`canonical_select_test.py` against a planted stored winner; its docstring now says plainly
that no entry point sets it.

**The finding's own A007 argument was WRONG, and is corrected here.** It proposed retiring
`canonical_reselect.py` on the grounds that `canonical_build.py` "already exposes
`select_preferred(..., adopt=adopt)` behind `--adopt`", making the second entry point a
duplication. Since `--adopt` on `canonical_build` could never fire, the two entry points were
**disjoint, not duplicates**: `canonical_reselect` was the only way to re-select over an
existing corpus, and the only way to adopt anything. It was deleted as unreachable dead code
(it imported `canonical_select.select_canonical` and `encoding_quality.measure_quality`, both
vanished), not as a duplication. There is now **no entry point that re-runs selection over a
built corpus**; restoring that capability means building a new tool.

### The four rules that are now permanently unchecked

Each verified against the source while doing this work.

**1. `tFile.sha256` is never re-verified against the file on disk.** `certify_fields` declares
it `_r("tFile", "sha256", domain="length(x.sha256) = 64")` — a length check and nothing more.
Invariant 3 (`_inv3_actuator_reread`) re-reads whatever is at `tFile.path` NOW and compares
`(track, channel)` pair counts, without ever asking whether it is the file that was loaded, so
a swapped source file either passes on the wrong evidence or reports a spurious elision
failure. What was lost is `certify_determinism._check_one`, which re-hashed the file before
comparing its rows. *Correction to scope:* that gate was **sampled**, not exhaustive — stride
50, offset 1, so roughly 38 of 1,884 sources per build. The corpus never had a full re-hash;
it now has none at all. Invariant 3 does still catch a file that has vanished from disk
entirely.

**2. Notes dropped outside every planned marker window are silently lost and uncounted.** The
bounds are built in `segment_plan.plan_marker_windows` (which `file_plan._windows` calls):
`bounds = [m.at_tick for m in markers] + [max_tick + 1]`, and window *i* is
`[bounds[i], bounds[i+1])`. The first window therefore opens at `markers[0].at_tick`, **not at
0**, so any note whose onset precedes the first marker matches no window and `plan_file` never
stores it — `mine = tuple(n for n in notes if tick_lo <= n.onset_tick < tick_hi)` sees it in no
iteration. `if not mine: continue` then drops a whole empty window with no reject row and no
counter. Invariant 3 cannot see either, because its span is `MIN`/`MAX(onset_tick)` **of the
stored notes**. There is now no file-side note denominator anywhere: `certify_loss.check_source`
held it, comparing `COUNT(tNote)` for the source against an independent recount of the file.
*Bound on the exposure:* only the marker-split path is affected. The filename, track-name and
`single` paths in `_windows` all use `(0, max_tick + 1)` and lose nothing.

**3. Nothing cross-checks the loader's junk / release-doubt CLASSIFICATION against an
independent implementation.** Whether a note should have been marked `percussion`,
`out_of_range`, `zero_duration`, `overlap_truncated` or `hanging` is decided by exactly one
implementation — `midi_load/note_pairing.py`'s `_junk_reason` and `NotePairer._close` — and
verified by none. `certify_recount._close` was the parallel decision and `certify_loss`
compared the per-reason counts; both are gone. *Stronger than first stated:* `certify_fields`
constrains `tNoteJunk.reason` and `tNoteReleaseDoubt.doubt` only to non-empty text, so the
stored values are not even checked against their vocabularies. A misclassification and an
invented reason string would both certify green.

**4. The corpus has no parser-independent reader.** Invariant 3 imports
`corpus.tools.canonical.midi_load.source_reader.read_source` — the loader's OWN parser — so it
is independent of the database but not of the reader: a parsing bug is reproduced identically
on both sides and cancels out. `certify_recount.py` called `mido` directly and re-implemented
the S8 pairing as a parallel automaton for exactly this reason; its docstring said so ("the old
loader failed invariant 1 on every count, and a self-referential check would have passed it").
That independence is gone.

### Documentation

`src/corpus/tools/canonical/_readme.md` (chain listing rewritten to the modules that exist),
`src/corpus/_readme.md`, `docs/Tier3_Design/canonical_corpus_spec.md` (§10 restated for the
gates that actually run, with 12 recorded as a gap rather than renumbered; the phase-5 row, the
`window_notes` note and §11's reject-fixture list brought to reality),
`docs/Tier3_Design/canonical_corpus_population.md` (§5 and the D7 adoption flag marked
superseded / unreachable), `docs/Tier3_Design/canonical_entity_model.md` (E14's "`tFile.path` +
`sha256` pin the files exactly" corrected — they do not), and
`canonical_select.py`'s docstring.
