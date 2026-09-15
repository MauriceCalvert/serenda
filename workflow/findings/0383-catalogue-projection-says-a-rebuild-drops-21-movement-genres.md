---
id: 383
slug: catalogue-projection-says-a-rebuild-drops-21-movement-genres
severity: medium
disposition: implemented
scope: corpus.tools.canonical.catalogue_coverage
rules: []
blocked_by: []
---

## Problem

`catalogue_agreement.cmd`, run read-only from the main checkout on 2026-09-15, reports agreement GREEN
but projects movement-genre coverage FALLING at the next rebuild:

```
PROJECTED after the next rebuild -- movement genre: 775 -> 754 of 1313 (57.4%); 41 unreachable (single ordinal, finding 0252)
0 movement(s) would newly gain one
AGREEMENT GREEN: every encoded ordinal of an enumerated work is named
```

So 21 movements that carry a genre in the built `canonical.db` (file dated 2026-08-25) get none from
`catalogue_coverage.project`, and no movement gains one. Neither input has moved since the build:
`docs/Tier6_Reference/bach_catalogue.yaml` was last committed at `69fc4630` (2026-08-03), and
`src/corpus/tools/canonical/catalogue_coverage.py` has no commit after that either. The 775 -> 754
figure is recorded nowhere in docs, `workflow/todo.md` or the findings.

The two readings need opposite fixes:

- **The projection is incomplete.** It models the build's genre join (`file_plan`) with #0252's two
  rules. If the build applies a third, the gate the catalogue-authoring workflow runs on reports a false
  baseline, as rule 2's omission once under-reported by 189 movements.
- **The rebuild really would strip 21 genres.** Something on the build path changed after the
  2026-08-25 build, and `build_canonical` would carry that data loss past certify without a word.

## Repro

From the main checkout:

```
tools\corpus\catalogue_agreement.cmd
```

Read the `PROJECTED` line. The 21 are the movements whose `tMovement` genre is set in `canonical.db`
while `catalogue_coverage._projected_genre` returns an empty genre for them.

## Why its own session

It is read-only corpus analysis over `canonical.db` (main checkout only), and it must be settled before
the next `build_canonical`: which reading is true decides whether the projection or the build is wrong.
The survey close-out that surfaced it only corrected the wrapper's exit-code comment.

## Analysis 2026-09-15

**Verdict: neither reading. The projection and the build agree; the 21 genres were written into
`canonical.db` OUTSIDE `build_canonical`, against the catalogue's own ruled refusal. The next rebuild's
775 -> 754 restores the ruled state.** Question for the operator at the end.

### The 21

All are the preferred, filename-numbered sections of the keyboard toccatas, each the sole movement of
its file, of a work the catalogue divides into no movements, carrying `genre = 'toccata'` = the work
genre: BWV 910/1-3, 911/1-2, 912/1-2, 913/1-4, 914/1-4, 915/1-3, 916/1-3.

### Why the projection is right (reading (a) is false)

- `file_plan._catalogue_genre` withholds exactly these: `if attested or divided or not sole_movement:
  return ""` -- a `filename` ordinal is attested. Its docstring (and #0252's Resolution) names this very
  family as the measured reason the `attested` gate exists: without it "BWV 910-916's toccata sections
  all become 'toccata'". `catalogue_coverage._projected_genre` models the same gate.
- `docs/Tier6_Reference/bach_catalogue.yaml` header, REFUSED: "The KEYBOARD TOCCATAS (BWV 910-916) ...
  Empty, whole family."
- Corpus-wide, of every `tMovement` row the join gives no genre, ALL are blank except these 21.

### Why the build did not change (reading (b) is false)

- The genre column is written by the LOAD pass only (`file_writer` INSERT). `tDerivation`: load ran
  **2026-08-03T17:58:17**; the 2026-08-25 file date is the `interpret` 3.0.0 pass alone. Every
  `tMovement` row carries derivation 1.
- The `attested` gate entered `file_plan.py` at `abe3df7a` (2026-08-02) and the genre join has not
  changed since: `file_plan.py` last touched at `69fc4630` (import move and marker terminator, not
  `_catalogue_genre`); `load_pass`, `work_identify`, `catalogue_parse`, `genre_vocabulary(.yaml)`,
  `source_*`, `bach_catalogue.yaml` -- no commit after `69fc4630`.

### Why the corpus value is out-of-band

- **The load cannot produce it.** Within BWV 915 the NON-preferred siblings with the identical join key
  (`bwv0915_01.mid` ord 1, `Toccata in G_BWV915 - 2.Fugue.mid` ord 2; filename, sole, undivided) are
  blank, while the preferred `Toccata in G_BWV915 - 1.Toccata.mid` and `bwv0915_02.mid` carry
  `toccata`. `_catalogue_genre` sees no preference; equal inputs cannot yield different genres. Every
  preferred filename section of 910-916 carries it; every non-preferred one is blank. Same cell,
  other works (BWV 571 `fantasia`, 1043, Anh 121): blank. So the writer was keyed to preferred toccata
  sections, i.e. after selection.
- **The certified build had them blank.** The 2026-08-03 straggler count for that build is 294 blank
  BWV-slice (`actuators <= 4`) genres, of which "Toccata 21" is one of the operator-ruled refusal
  clauses (log `20260803-181857`, `vocabulary.md` / `canonical_entity_model.md` quote 294). The live DB
  today: **273 = 294 - 21**, same load stamp.
- **No writer exists.** No SQLite trigger in the DB. No commit on any ref has ever carried an UPDATE of
  `tMovement.genre` (`git log --all -G`); code at the 2026-08-25 state writes `tMovement` only via
  `file_writer` INSERT and `canonical_select`'s `preferred` UPDATE. No untracked script in the main
  checkout and no session transcript contains one. The writer and its date (after 2026-08-03 18:18, by
  2026-08-25 18:01 at the latest) are not recoverable from the data.
- **Certify cannot see it**: invariant 16 checks the vocabulary, and `toccata` is a legal movement form.

### Done (uncommitted, worktree `s/f0383-catalogue-projection`)

The gate reported a fall it could not name, which is why this needed a session. `Coverage` now carries
`lost` and `changed` beside `gained`, and `catalogue_agreement_cli` prints all three with names (first
40, then a count). `catalogue_coverage_test.py` (new): parity between `_projected_genre` and
`file_plan._catalogue_genre` over all 64 gate combinations, with a model missing the `attested` gate as
the must-reject fixture (caught on #0383's exact input), plus the three directions. The docstring that
said "where the two disagree the CORPUS is right" is corrected. No build change, no DB write, no music
impact. Confirming run against the main DB, prediction written first and held exactly: `775 -> 754`,
0 gained, the 21 above named as LOST, 0 changed, AGREEMENT GREEN.

### Question for the operator

The live DB labels 21 BWV 910-916 sections `toccata`; the build and the catalogue refuse them.

- **(A) The refusal stands.** Nothing to fix: the next rebuild restores 754, and until then
  `--genre toccata` over the live DB includes 21 sections your ruling excluded (no committed
  `data/mined/` slice is a toccata slice, so nothing mined absorbed them). Close this finding.
- **(B) You now want them labelled.** Then it is authored at source -- movement records for
  BWV 910-916 in `bach_catalogue.yaml` and the REFUSED clause rewritten -- never a DB edit, which the
  next rebuild silently undoes.

## Resolution

**Operator ruling 2026-09-15: (A), the refusal stands.** Neither reading in the Problem was true. The projection
and the build agree. The 21 BWV 910-916 `toccata` genres in the live `canonical.db` were written outside the
build, against `bach_catalogue.yaml`'s "Empty, whole family" refusal. So `775 -> 754` at the next rebuild is the
ruled state being restored, not data loss, and no build or catalogue change is owed. Until that rebuild,
`--genre toccata` over the live DB includes these 21 sections.

What landed with this finding: `catalogue_coverage.Coverage` names every movement a rebuild would gain, lose or
change, and `catalogue_agreement_cli` prints all three. `tests/corpus/catalogue_coverage_test.py` proves the
projection matches `file_plan._catalogue_genre` over all 64 gate combinations, with a must-reject model missing
the `attested` gate. No DB write, no build change, no music impact. Targeted tests 18 passed. Commit pending
operator approval.

Not in this finding: certify has no invariant tying `tMovement.genre` to the build's own join, which is how an
out-of-band value certified GREEN. That changes the mandatory build gate and is filed separately.
