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

## Fixed since (2026-12-04 laptop, 2026-12-05 main, merged 2026-12-06)

- **Invention body floor:** the arrival draw is conditioned on `rigid_run` (adjacent key areas of one or two minimum blocks fix a run of equal gaps the W1 ruler refuses), and the body floor gains one bar of slack for journeys with two or more arrivals (`key_planner_arrival_jitter`, `imitative_reservation`). Seeds 1801 and 9558 compose. Operator ruling: an invention must demonstrate the devices of its subject, so a grail one is a little longer.
- **Invention exchange spans** (laptop, 2026-12-04): an invention owing exchange panels walked them at their shortest mined span on every attempt (`development_exchange.exchange_walk`), so all 64 redraws laid out one entry list (seed 9558: gaps 4,4,4 against Bach's bound of 2). Exchange panels now draw their spans on the span stream like every other panel (`development_draw._attempt`). Both invention fixes are kept (operator, 2026-12-06).
- **Sinfonia Dm seed 4476, grail** (laptop, 2026-12-04): the march dropped the minor dominant's leading tone on its own, so the certificate now reads each gap's opening march like a fixed station (`weave_certificate._dead_march`, `plan_execute.md` S7.3.4) and refuses the subject before weaving. The 2026-12-05 shortcut (`certify` running the executor, `CERTIFICATE GAP` warning) is removed (operator, 2026-12-06). After the merge, invention Cm Klage 9558 composes in 13 s (36 bars, 0 errors) and sinfonia Dm 4476 grail in 29 s (28 bars, 0 errors).
- `tests/manual_pedal_test.py` reads head size and head cells from the manifest, 32 pass; `tests/mine_sinfonia_weave_test.py` collects again (the miner moved to `tools/research`).

## Not fixed (the outstanding list)

1. **Fugue tour_de_force** (seed 6217, Bb) exceeded 590 s. Three levers, none re-timed end to end. (a) The weave gate ran the whole 30-kind checker per candidate (12,660 calls, 132 of 200 s); `check_piece(kinds=)` now runs only the groups the gate reads, 10.4 to 4.9 ms per call. (b) LENGTH: after the rename from `fugue4` the genre drew its body from Bach's 143 fugues of every kind (155-182 bars); `fugue.yaml` now authors `body_bars_range: [30, 40]`, and an authored range outranks a mined table of the same name (`genre_length.draw_debt_body_bars`). (c) THE EXECUTOR: every candidate runs a window `check_piece`, nested again in the lookahead and the rest pass. The operator ruled a redesign; the draft is `plan_execute.md` S7.3.5 (the atlas step measured no-go), awaiting his review.
2. **Canon:** frame `4-4_2bar_bar_3v` has no minor subjects; canon work is otherwise dropped (2026-09-30).
3. Older deferred items: the devices threshold gate (still the grail rung), the manifest path still serving Auto draws, 2-voice manifest-only rows and line frames not in the catalogue, 6/8 and 12/8 3-voice frames absent, re-collecting the 2-voice catalogue from all `test*` runs, merging or retiring the `compose-reliability` branch (it will conflict in `composer_preview.py` and `subject_source_dcp.py`).

## How to reproduce the sweep

The sweep script is not in the repo. It drew a random genre, affect, key, seed and intricacy, called `composer_inputs.compose_brief`, wrote `input.yaml`, then ran:

```powershell
.venv\Scripts\python.exe tools\compose.py <folder>\input.yaml --no-pdf --no-annotate --mechanical --out <folder>
```

Read `<folder>\batch_summary.txt`; a `FAILED` row or a nonzero errors column is a failure. One compose at a time, each under a timeout. A suite genre (sonata_da_chiesa) has no `batch_summary.txt` row of the usual shape, so read its `compose.log`.

## Resume checklist

1. Restart the Composer with `.\launch_composer.cmd` to pick up the changes.
2. Pick an outstanding item above; item 1 (fugue tour_de_force) is the one closest to what you hit in the UI.
3. Work in a worktree: `wt.cmd <topic>`; commit needs your approval each time.
4. Nothing is pushed: `git push` is yours to run.
