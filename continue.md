# Continue: Composer compose-failure work (2026-12-02)

Resume from `master` (or `maurice`, which tracks it). Everything below is committed; nothing is pending in a worktree.

## What landed

- **Subject Tab / catalogue** (earlier): flat catalogue `data/counterpoint/subjects.yaml` v2 now holds 2-voice and 3-voice subjects (5,974 subjects; 2,278 with `devices: 0`, kept and displayed). The Subject tab lists subjects filtered by the left-pane selections (voice count, metre) with a loading bar and a message when none exist.
- **Register order** (`6e6db6376`): `keyboard_duo_4` declares `register_order: [soprano, alto, tenor, bass]`. Fixed `invention_017/018` "body median leaves its home window". Code: `src/common/formation_register.py`, `domain_formation.py`, `imitative_parts.py`.
- **Failure sweep fixes** (this commit), found by composing 54 random Composer selections one at a time:
  1. `solo` intricacy is not offered for pieces that cannot seat it (3-part imitative, organ toccata): `brief_intricacy.intricacy_choices(lines=)`, `composer_inputs.subject_lines`, refusal in `compose_brief`.
  2. Seven two-voice subject manifests now state `voice_count: 2`.
  3. Auto subject pins key and length only, never the subject stem (`composer_inputs.compose_brief`), so the seed's walk can redraw an uncertified subject.
  4. Weave march chunks follow the complex's model table: `src/weave/weave_march_copies.py`, used by `weave_next_block.next_block` and `weave_certificate.uncovered`.
  5. Toccata `call_bar` cycles its four forms (`manual_pedal_opening.CALL_FORMS`), ending a `literal_repeat` error.
  6. `tests/manual_pedal_test.py` reads its subject stems from the committed 3v manifest.

## Not fixed (the outstanding list)

1. **Invention at the body floor:** the W1 ruler refuses every draw (seeds 1801 and 9558, Klage, Cm, key areas `[3,8,8,7]`). Cause: at the minimum body length an 8-bar key area can only hold two 4-bar gaps, and two such areas in a row plus the arrival gap make three equal gaps. Fix lives in the key journey draw (`planner/key_planner_arrival_jitter.py`) or the floor (`imitative.minimum_body_bars`); neither knows the ruler (`planner/development_ruler.py`). Needs a design decision.
2. **Sinfonia Dm seed 4476, grail:** the march after a statement entry has no clean candidate (`leading_tone_dropped`, `parallel_perfect`). The certificate checks only fixed stations; the weave then refuses at execution.
3. **Fugue tour_de_force** can exceed 590 s (seed 6217, Bb).
4. **Canon:** frame `4-4_2bar_bar_3v` has no minor subjects; canon work is otherwise dropped (2026-09-30).
5. **Three tests in `tests/manual_pedal_test.py`** still fail: `check_running_manuals_echo_the_head_before_pedal_entry`, `check_repeated_notes_launch_the_subject_on_beat_two`, `check_fragmented_gestures_exchange_clipped_subject_answers`. They assume a subject head shape (`1/8, 1/16, 1/16`, octave echo) the current stems lack.
6. `tests/mine_sinfonia_weave_test.py` cannot be collected (missing module `mine_sinfonia_weave`), already so on master.
7. Older deferred items: the devices threshold gate (still the grail rung), the manifest path still serving Auto draws, 2-voice manifest-only rows and line frames not in the catalogue, 6/8 and 12/8 3-voice frames absent, re-collecting the 2-voice catalogue from all `test*` runs, merging or retiring the `compose-reliability` branch (it will conflict in `composer_preview.py` and `subject_source_dcp.py`).

## How to reproduce the sweep

The sweep script is not in the repo. It drew a random genre, affect, key, seed and intricacy, called `composer_inputs.compose_brief`, wrote `input.yaml`, then ran:

```powershell
.venv\Scripts\python.exe tools\compose.py <folder>\input.yaml --no-pdf --no-annotate --mechanical --out <folder>
```

Read `<folder>\batch_summary.txt`; a `FAILED` row or a nonzero errors column is a failure. One compose at a time, each under a timeout. A suite genre (sonata_da_chiesa) has no `batch_summary.txt` row of the usual shape, so read its `compose.log`.

## Resume checklist

1. Restart the Composer with `.\launch_composer.cmd` to pick up the changes.
2. Pick an outstanding item above; item 1 (invention) is the one closest to what you hit in the UI.
3. Work in a worktree: `wt.cmd <topic>`; commit needs your approval each time.
4. Nothing is pushed: `git push` is yours to run.
