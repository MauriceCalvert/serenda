## 2026-07-31 (17:23) — E17 ruled and built: the merged load pass, plus the E10/D3 collision (E19)

Branch `s/entity-model`, on top of @58610ca5 (deliverables 1 and 2).

## Ruled into ENT

**E17** — load, identify and segment are ONE per-file pass. The chain
`tNote -> tActuator -> tMovement -> tFile -> tWork` with `tFile.work` NOT NULL makes the
old phase order unexecutable: a note cannot be stored until its file has been identified
and segmented. Section 3 gains the merged pass; section 6 gains SPEC section 8's phase
table (which no longer describes the build) and retires POP section 1a's collision rule.

**E18** — the set a `preferred` movement is preferred WITHIN is the query
`(work, ordinal)`, not a stored fusion. E14 keeps the selection verdict, E2 abolishes the
cross-file movement identity it used to range over, and the two are compatible only
because the set is recoverable. Certify gates at most one preferred per set, and at least
one wherever the set is non-empty.

**E19** — found while BUILDING E17, predicted by neither document. E10 (an unsegmented
file is a file with one movement) collides with POP D3 (sub-movement letters are
residue). Under the old model D3's residue hid in the unsegmented report, which was a
reject; E10 abolishes that category, so those files take ordinal 1 and the catalogue then
titles four different English Suite movements "Prelude" -- finding 0217's disease with a
different vector, reaching all 53 such files.

  The discriminator took measuring. 573 files state no ordinal: 145 are their work's only
  file, and **375 are the same single-movement work encoded twice** (`bwv0781.mid` beside
  `2_Part Inventions ... BWV781.mid`). Ordinal 1 is CORRECT for all 520 -- they are
  movement 1, and the pair is E18's competition set with two members. Only the 53 letter
  files are a guess. The obvious rule ("the work has sibling files") would have refused
  375 files for nothing.

  Second half of the same ruling: an UNATTESTED ordinal may not reach the catalogue.
  `single` means "no source stated a position, so this file is movement 1" -- true of a
  one-movement work AND of a whole-work file the markers could not split, which are not
  the same claim. Guessing an ordinal and then using the guess to look up a title is how
  a whole suite gets named after its first movement.

## Built

  * `canonical_schema` / `canonical_constants` -- the ENT DDL and its rosters, each
    rendered into a CHECK and consulted by its writer so neither can drift.
  * `gm_instruments.yaml` + `instrument_map` -- E9's map as DATA, total over 0..127.
    Against the live program population it reproduces E9's predicted picture exactly:
    harpsichord 30.4%, organ 15.6% with the GM 16-20 family collapsed, then flute, oboe,
    violin, recorder, bassoon, cello, viola; 24.5% correctly unnamed.
  * `plan_actuators` -- the elision (E5/E6/E7). Identity is the (track, channel) PAIR.
  * `plan_metre` -- E13. Numerator-1 signatures refused as anacrusis markers (0220),
    tempo dropped entire, key not modelled as changing.
  * `plan_titles` -- E15's title order and E2's ordinal witness, with the track name's
    own claim audited rather than silently preferred.
  * `file_plan` (pure) + `file_writer` (imperative) + `load_pass` (the loop) -- E17.
  * `work_identify` rewritten: tComposer / tCatalog / tWork / tInstrument.
    `_family_work` deleted with its ruling (see 0218).

## Verified

Smoke run over the English Suite No. 2 set, the BWV 781 pair and the WTC anthology:

```
files 6  movements 6  actuators 9  notes 8227
refused: multi_work  Well_tempered Clavier, Book 1, BWV846-869.mid
         unpositioned x4  ... 4a.Sarabande / 4b.Sarabande 2 / 5a.Bourree 1 / 5a.Bourree
  807  6  filename   Bourree I   catalogue   English Suite No.2 in A_BWV807 - 6.Gigue.mid
```

That last row is finding 0217 corrected at source: the file is named `6.Gigue`, the
catalogue says BWV 807/6 is the first Bourree, and E15 ranks the catalogue above the
filename -- the one source that makes no checkable claim about what it names.

`tests/corpus/canonical_file_plan_test.py` -- 9 checks, one reject fixture per ENT
section 4 gate (E008): the anthology refusal names its span, the sub-movement letter is
refused rather than given ordinal 1, an unattested ordinal never reaches the catalogue,
an unsegmented file is one movement, actuator identity is the pair not the channel, and
an actuator whose file named no program carries no instrument.
`canonical_catalogue*` + `canonical_identify` -- 44 passed.

## NOT done, and the branch does not build end to end

Still on the old schema and therefore broken: `canonical_views`, `canonical_quantise`
and its five modules, `encoding_quality`, `canonical_select`, the 13 `certify_*` modules,
`canonical_build`'s phase chain, the `src/analysis/` repoint, and phases 8-9. Their test
batteries fail against the new schema, as E17 predicts. Deliverable 4 (the CLI end to
end + runbook) cannot run until they land.

The next module is `canonical_views`: the views are the seam that keeps phases 8 and 9
alive, so repointing them is what lets the downstream stop caring that tEncoding is gone.
