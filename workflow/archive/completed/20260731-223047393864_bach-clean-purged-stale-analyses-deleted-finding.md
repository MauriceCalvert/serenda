## 2026-07-31 (22:30) — bach_clean purged, stale analyses deleted, findings 0190/0191 built, 0192/0203 wontfix

Five operator instructions, one branch (`s/bcref`). The 0198 and 0222 halves carry their own
log entries; this one covers the rest.

## bach_clean is gone from every live surface

`bach.db` stays as read-only history, untouched. `bach_clean` does not.

Deleted the `src/corpus/tools/bach_clean/` package and its test. It was kept in July for the
#0200 WAL-clone lesson, but the whole module is bound to the retired legacy schema: `add_columns`
adds `tPiece.name` and `tNote.voice` (both excised concepts), `_assert_clone_sane` counts `tPiece`
rows (canonical.db has none, and the name is deliberately poisoned), and nothing in the canonical
chain clones a DB at all -- `canonical_dbio.create_db` asserts the target does not exist. Its only
importer was its own test. The lesson survives in finding #0200.

Rewrote every remaining live reference so the sentence still makes its point without naming the
fork DB: `CLAUDE.md`, `canonical_corpus_spec.md` (4 sites), `workflow/todo.md`, `.gitignore`,
three package readmes, two module docstrings, one CLI example, and the `clean.db` fixture labels
in `piece_membership_test.py`. Open findings #0201 and #0204 were de-referenced without touching
their substance.

The boundary drawn, deliberately: `workflow/completed/`, `workflow/archive/`, `docs/archive/` and
findings with a closed disposition still say `bach_clean`, and must. They are the activity log and
closed records -- history, not statements about today's tree, and CLAUDE.md forbids hand-editing
them. Zero hits remain in `src/`, `tools/`, `tests/`, live `docs/`, data or scripts.

## Stale analysis results deleted; the load-bearing ones frozen

The corpus was rebuilt on the entity model, so every result derived from the old one is unreliable.
Operator ruled: delete the orphaned, freeze the rest.

Deleted 71 files -- `src/analysis/discovery/` entire (both worksets, 48 decorated WTC dumps, the
discovery JSONs and catalogues, all keyed to retired `bach.db` piece ids that
`analysis_engine.py` already declared dead), `src/analysis/reference/` (two frozen agent-run
JSONs), `data/gesture_grammar/` (mined and then orphaned -- its consumer was removed months ago),
`src/analysis/worksets/_readme.md` (describing six YAMLs and a module all deleted at ab336bd4),
and `src/analysis/docs/HANDOFF.md` (a session handoff naming a dead worktree and a dead branch
tip; nothing in it was still true).

KEPT, frozen: the five device-schedule grammars, `figure_recipes.yaml`, `src/corpus/vocab/*`
gesture vocabularies and `data/mined_subjects/`. All are stale, all are load-bearing -- deleting
them breaks five shipped genres, the VM realizer route, Fortspinnung head selection and the
melody core. They wait for a regeneration from canonical.db, as CLAUDE.md already says.

The deletions left CLI defaults pointing at paths that can no longer exist, which is a silent
trap rather than a broken command. `discovery_io.workset_dir` is gone; `--discovery` and
`--decorated` are now required arguments that assert their path exists and name the fix (L021).
This surfaced a latent bug in `device_relations_cli.py`: its default output was
`args.discovery.replace("discovery_raw.json", "grammar.json")`, so passing `detected_raw.json` --
the name the detect pass actually writes -- would have overwritten its own input.

Corrected the prose that stated results as current: the banalyser skill (its procedure sent the
operator to a deleted module and a retired dossier convention, so it was not executable as
written), and the four `src/analysis/docs/` papers, whose method survives and whose headline
numbers are struck through rather than quietly left standing.

## Findings 0192 and 0203 -- wontfix

Both describe defects in `bach_clean.db`, which no longer exists, so neither repro can be run.
Neither was fixed; both defect classes are closed by construction in the successor, which is why
the disposition is `wontfix` and not `implemented`.

0192 (`occasion='suite'` on 113 pieces): `suite` is not in `interpret_occasion._FORMS` at all, so
no title can yield it, and it IS in `_CONTAINERS`, so a suite work-genre yields `None`. Those
movements land in the verify tail counted by invariant 14 instead of polluting a per-genre
statistic -- the finding's own option (b), taken as the default.

0203 (`durationDoubt` NULL as an unnamed third state): canonical.db reaches the same end by
licensing the NULL against the fact that explains it -- `certify_fields` declares
`licence="x.quantise_stamp IS NULL"`, invariant 8 independently forbids a `Duration` without that
stamp, and the consumer rule is inverted so `durationDoubt = 0` is now the honest filter. The
finding's proposed `2` / `durationSource` column was NOT adopted, and deliberately: a licence
expresses the three states without adding a column whose value could itself go unwritten.

## Finding 0190 -- the three deferred tTheme roles

`interpret_theme_verify.py` (pure detectors) + `interpret_theme_build.py` (the writer, split out
of `interpret_vocabulary` for M008; `streams_of` stays put and is imported, so the one-read
property is preserved).

- **ritornello** -- an exact restatement entering at or within two whole notes after an interior
  cadence; one per seam. Offset-keyed throughout, so no bar-to-offset mapping is invented.
  `_return_marker` was not imported: A009 forbids `corpus -> analysis`, and an exact interval
  match is a stronger near-verbatim test than its 0.7 signature overlap anyway.
- **episode** -- the gaps no entry occupies and no cadence divides. The length threshold is the
  head's OWN length, not an authored constant: the subject is the only non-arbitrary yardstick for
  how long its absence must be to matter. That removed the one knob the finding said it needed.
- **countersubject** -- the lead's figure against the answer, emitted only if it recurs against a
  later entry in another stream, at 0.3.

One schema change: `tTheme.actuator` is nullable and NULL for exactly `episode`, because an
episode is the head's absence from the whole texture and naming one stream would be a location the
label does not have. Per #0203 that NULL is not left riding on an absence -- invariant 11's licence
permits it only there, invariant 14 requires it there, both falsifiable.

`ritornello` REFINES `subject` rather than adding a second row, so the roles stay a partition. The
role vocabulary is now exported from `interpret_theme` and both certify gates plus T6's entry query
are built from it; invariant 14's ref-span clause was widened from two named roles to every
non-head role, since naming roles is exactly how three new ones arrive unchecked.

## Finding 0191 -- the three structural scans

`interpret_form_scan.py` holds bass-ostinato and onset-bipartite. The third scan is not a scan:
head-recurrence in the home key IS the ritornello role above, so T6 counts those rows (A007). That
is why the two findings were done together.

The medial arrest is read in the scan at 2.5x the median duration -- half T4's 5.0 -- exactly as
the finding directs, so T4's gate stays calibrated for D017. All three are read only after every
occasion branch declines, at 0.55: above the `through_composed` fallback so a fired scan wins,
below the 0.6 verify-tail threshold so every one still gets a human read. Two of them also
corroborate a stated occasion by raising confidence and never by changing the label.

**Writing the reject fixtures found two real defects in the ostinato scan**, neither visible from
the positive case. Searching only the declared 3..8 window reported a held pedal as a three-bar
ground, because a period-2 pattern also agrees at 4, 6 and 8 -- fixed by searching from period 1
and taking the smallest agreeing period. And a flat one-note drift budget made every line agree at
period 1 (one note per bar, one differing note = 100% different), which with the first fix would
have refused every genuine ground as a pedal -- the budget is now capped below the lap's own
length. This is what E007 is for.

## Verification

531 passed, 26 skipped over `tests/corpus` + `tests/analysis`. 25 new checks, 17 of them rejects,
including both fixtures finding 0190 named by hand (a head stated once yields no ritornello;
wall-to-wall entries leave no episode). lawcheck exit 0 with everything staged, so M008 saw the
new modules. `validate.py`: 215 findings valid.

Not claimed: the new roles and scans have NOT been measured against the built corpus. They are
authored heuristics with fixture-level proof and are inert until phase 9 is re-run. How far they
actually move the ambiguous 71% is a rebuild and a count, not this commit.
