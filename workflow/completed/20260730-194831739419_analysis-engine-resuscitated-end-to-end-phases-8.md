## 2026-07-30 (19:48) — Analysis engine resuscitated end to end: phases 8+9, invariants 13+14, tools/analyse.cmd

The analysis engine had no driver and half its stack was inert. It now runs start to finish under
one command, and every module it does NOT exercise is flagged with a measured reason.

## C -- decoration certified, and wired into the build

`certify_decoration.py` (invariant 13) gates the nine decoration tables, which certify had been
green-lighting unread: 2.1M rows nothing had ever checked. It checks what a column cannot state
about itself -- anchoring (every decorated note is live, non-junk, inside its stated movement's
canonical window, and its stream label IS the note's own), coverage (every sounding note
decorated; the per-stream rosters compared against the NOTES, not against tNoteDeco, since two
derived rosters agree whenever both are wrong the same way), withholding (the metric layer absent
exactly where the corpus refused a metre, the degree layer exactly where the catalogue states no
clean key, read back through the pass's own parse_key), and mel_doubt RECOUNTED from the given
onset order rather than range-checked -- a domain check on a boolean proves nothing, and that flag
is the whole doubt-forcing architecture.

`certify_fields` gained the 70 decoration column rules, folded in per PRESENT table so coverage
holds both before and after the pass. Three layer states: absent REPORTED (the pass is separately
invocable, so a corpus before it is real), partial FAILED, present checked.

Phase 8 is wired into build_canonical.cmd BEFORE certify -- the phase number is an identity, not a
position, the same reading tMovement.ordinal takes. 27 reject fixtures, one per clause.

Also: indices on every decoration table's `movement`. Without them a single movement's read scans
2.1M rows, so a loop over 1,226 movements is quadratic -- the layer would have been unusable at
the exact granularity it was designed for.

## D -- Tier 2 resuscitated as phase 9

src/analysis/interpret/ (31 modules, reading the deleted bach_clean.db) is now
src/corpus/tools/canonical/interpret_*.py (24 modules), re-keyed piece -> movement and voice ->
(track, channel) stream. Seven per-layer schema modules became one; eight *_build mains became one
driver. src/analysis/{decoration,interpret}/ deleted -- nothing else imported them.

Three things the re-key had to SETTLE rather than port:

  * tMeta.occasion does not exist. A movement's form is now READ from its own tMovement.title and,
    failing that, the catalogue work genre -- withheld when neither states one (418 of 1,226). A
    wrong occasion propagates into a confident wrong form type; an absent one drops the movement
    to the structural branch at honest low confidence. Tempo markings are not forms (operator
    ruling), so `allegro` left the ritornello set: 99 titles carry the word.
  * interpret_section takes a bar RANGE, not a max_bar. Bars are file-absolute, so the retired
    code split 1..max_bar and placed a combined-source movement's exordium inside a DIFFERENT
    movement -- well-formed rows whose only fault was the numbers.
  * Tier 2 reads the 'flagged' melodic-doubt policy and BRANCHES on it. 'strict' would withhold
    mel_interval on 27% of notes, and every melodic pass reads a None interval as a line end, so
    strict would have shredded each keyboard stream into fragments at every chord. The doubt drops
    a WINDOW instead.

`certify_interpret.py` (invariant 14) had to be a different KIND of gate: Tier 2 is calibrated, so
a check demanding a label would fail on every recalibration and get switched off. It checks
internal consistency -- home anchoring by PITCH CLASS (the corpus mixes Ab/G#), dominant implies a
leading tone, one final cadence, distinctiveness recomputed from df, one head per movement,
in-vocabulary classes (the domain rules built FROM the classifier's own frozensets so they cannot
drift), the withholding cascade downward only, one run_date per layer.

## B -- gesture repointed

vPiece.Tracks -> tEncoding.channels (the actuator count is the CHANNEL count; tracks is posterity
only) and InferPitch -> the catalogue key, falling back to the Tier-2 detected opening area. Both
replacements are better than what they replaced: selecting on tracks missed a 2-line keyboard
movement written as one type-0 track, and InferPitch was measured unreliable. Movements whose metre
the corpus refused are dropped whole -- a gesture rhythm histogram is metre-relative.

## E -- the driver

tools/analyse.cmd + analyse.py: 8 phases, fail-fast -- corpus identity (refuses a corpus phases 8
and 9 have not been run over), catalogue selection, piece digests, features, form, DETECT devices
(no model step), gesture region + mined grammar, and the model-leg payload. --coverage runs the
real phases under coverage.py and prints every src/analysis file at 0% against a declared FLAGS
table; UNDECLARED is empty and a non-empty list exits non-zero.

Two measurement holes had to be closed for that report to be honest: modules imported before
cov.start() read as 0% while being fully exercised (so every analysis import moved into its
phase), and a module NOTHING imports never appears in coverage's own file list at all (so the
roster comes from the filesystem and coverage only says which of them ran). The second is exactly
the failure the exercise exists to end.

The driver earned its keep on the first run: analysis/device/deco_context.py called the LEGACY
reader directly, so the entire device leg crashed on canonical.db.

## Verification

Certify GREEN on the real corpus, over a backup-API clone (never shutil.copyfile -- #0200): 259
columns declared (98 core, 70 decoration, 91 Tier-2), 0 violations, over 2,101,086 decorated notes
/ 7,079,583 verticals / 4,261,254 motions and 26,538 key areas / 696,154 harmony spans / 2,041,112
note roles / 3,890 cadences / 3,596 sections / 15,821 cells in 1,395,247 occurrences / 43,230
themes / 1,226 classifications. The withholding is visible rather than inferred: degree withheld on
207 movements, the metric layer on 24, Tier-2 coverage 1,202/1,190/1,190/1,202 of 1,226.

519 tests pass (tests/corpus + tests/analysis), lawcheck clean on every touched file, validate.py
OK. canonical.db itself was NOT rebuilt or written -- the operator hold stands.
