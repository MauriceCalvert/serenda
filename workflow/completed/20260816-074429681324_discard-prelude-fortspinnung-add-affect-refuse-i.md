## 2026-08-16 (07:44) — Discard prelude_fortspinnung; add --affect; refuse invalid flag combinations

Follow-up to the restore logged earlier this session (d635cd7e). The operator ruled DISCARD on
the genre file, then ruled REFUSE on the silent-flag defect the replacement work exposed.

1. THE GENRE FILE IS REMOVED. Two reasons are the operator's own standing rulings: M010 culled
   data/genres/ from 50 files to 7 deliberately and this was an eighth duplicating the seventh;
   f7c46621 had already found the five prelude_* files "differ in schedule_type,
   default_affect, and nothing else -- five names for one genre". Beyond those: it could not
   compose on the VM without --borrow-mine preludes on EVERY run (#0292 Q3 forbids declaring
   the borrow in the file), and it did not deliver -- the fortspinnung texture did not survive
   the re-mine, for the reason d635cd7e's log records. That entry STANDS unedited: it is a
   true record of what was done and what it taught. Logs are a journal, not a document to
   revise.

2. --affect ADDED, because that is what the genre file uniquely bought. compose.py had --tempo
   but no --affect, which is the ONLY reason a genre FILE was needed to compose the prelude in
   Stolz. `_assert_affect` mirrors `_assert_home_key` for the stated reason: the resolver's own
   failure is a bare FileNotFoundError(<path>), which says a file is missing but not which
   names exist. Case-insensitive (the loader lowercases to find the file). No resolver change
   -- `resolve` already reads brief.get("affect", merged["default_affect"]).

   VERIFIED, prelude / C / 1001:
     no flag           -> Zaertlichkeit, Andante, 51 bpm, 833 notes  (control, unchanged)
     --affect Stolz    -> Stolz, Allegro, 81 bpm, running
     --affect Klage    -> Klage, MINOR, home Cm, Grave, 22 bpm, 868 notes
     --affect Nonsense -> refused, naming all eight affects
   Klage moving mode, key AND note count is what shows the flag is not cosmetic.

3. INVALID COMBINATIONS REFUSED (operator ruling 2026-08-16), AND THE DEFECT WAS WIDER THAN
   THE FLAG THAT EXPOSED IT. `compose.py briefs/x.yaml --affect Stolz` used to return the
   file's affect and say nothing. The source assert only ever tested genre/occasion, so --form
   and --idiom fell through the same gap and were silently dropped too: SIX flags, not one --
   --form, --idiom, --home-key, --affect, --realizer, --borrow-mine. INLINE_ONLY_FLAGS is now
   the single authority; the refusal names every offender at once plus the YAML key each maps
   to, so an operator who passed three gets one correction rather than three runs.

   Deliberately NOT refused: --seed/--tempo/--bars/--humanise/--out are RUN parameters injected
   per seed by compose_run, never brief fields, and brief-file-plus-seed-sweep is the ordinary
   way to run one. genre/occasion are absent from the list because they SELECT inline mode and
   the source assert already refuses them beside a file (D010: no second guard on a case
   construction prevents). Both exclusions are pinned by checks.

   An input that looks accepted and does nothing is the same disease as the inert `idiom:`
   axis, one layer up. That axis is untouched here and remains inert on device_schedule.

4. M008 SPLIT, forced by the hook and taken rather than worked around. The additions pushed
   tools/compose.py to 87 statements against the cap of 80, so the brief-building half moves
   to tools/compose_brief_args.py -- the third compose.py sibling, after compose_run.py (#0140)
   and compose_render_args.py (#0168), following the precedent rather than gaming the cap.
   compose.py keeps argument DECLARATION plus main; the new module owns namespace -> brief
   mapping and the three entry-point guards. The seam is clean: KEY_PC, AFFECTS_DIR and yaml
   serve only the moved half and went with it; resolve_vectors and GENRES_DIR stayed. The
   private names lost their underscore on export, matching how compose_run is imported.

ONE OBSERVATION CARRIED, NOT CHASED. Stolz and Zaertlichkeit produce IDENTICAL note content on
this genre+seed (45 bars, 833 notes, same scores) -- only the tempo marking moved. Both are
major, and with cell_source: mined the cell comes from the mined vocabulary, so the affect's
notes_per_bar and rhythmic_archetype never reach the surface. The affect is PARTLY inert on
device_schedule: mode and key_set flow, density and archetype do not. Same shape as the idiom
axis. Recorded for whoever picks up the inert-axis work; not a defect in this change.

Residual from the discarded genre: it pinned tempo_term Allegretto over Stolz's own Allegro on
the operator's 2026-08-02 ruling that Allegro was too fast. Not reproducible from the CLI --
but that ruling guarded against 130, and on the current engine Allegro derives 81 at this
density, below the 96 that 011 shipped at. The premise is gone, so nothing is carried forward.

Tests: tests/compose_affect_flag_test.py, 13 checks -- the flag landing, case-insensitivity,
the counter-fixture (absent flag must leave the key ABSENT, since writing one would silently
outrank every genre file), the reject fixture (an unknown affect must NAME the roster, not
merely throw), the refusal parametrised over all six inline-only flags, the
all-offenders-at-once message, and the run-parameters-still-legal guard against overreach.
The four compose test files run together: 28 passed. Smoke-tested after the split -- the
refusal fires on a real brief file and an inline compose still produces its piece.
validate.py OK, 297 findings.
