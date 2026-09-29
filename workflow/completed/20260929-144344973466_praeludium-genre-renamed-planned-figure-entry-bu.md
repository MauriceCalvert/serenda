## 2026-09-29 (14:43) — Praeludium: genre renamed, planned figure entry built (his ear)

The operator renamed the genre `toccata_prelude` -> `praeludium` ("rename it Praeludium"; nothing toccata was in it)
and approved by ear all five figure-entry prototype pieces Bob had refused ("toccatas are all approved"). Both are
built, uncommitted in `serenda-wt\leapbass-gesture` on master `3fc606752`.

**The rename.** `data/genres/praeludium.yaml` and `docs/Tier3_Design/praeludium_figure_entry.md` moved by `git mv`; every
live name, docstring, q1 set and guide entry follows; historical records (workflow/completed and archive, the archived
findings, data/mined) keep the name they were written under. Note-neutral: praeludium seeds 1, 10, 12, 15, 23 were
identical to master's toccata_prelude before the entry was built.

**The planned figure entry** (`praeludium_figure_entry.md` §3 as built, §7):
- `planner/figure_entry_plan.py` -- the programme: per whole bar, the opening member (third or fifth) and a
  whole-octave shift the trajectory's own REGISTER_LEASH admits (`admitted_shifts`); a DP over the piece, state = last
  two entries, cost = barline moves, ties third then the trajectory's octave (integers, 1000:10:1); a fifth never after a
  fifth; no entry closing a hard literal loop over three bars (the checker's scanner).
- `planner/figure_register_trajectory.py` -- each spun bar's decision is one statement, `plan_bar_seats` / `BarSeat`
  (home, seats, chosen), read by the trajectory and the entry plan.
- `composition_model/device_schedule_entry.py` -- the stamp, sixth and last of `stamp_spans`: rows = whole bars of
  spun spans whose runner is above; candidates are the realizer's own raw geometry (`spun_bar.bar_raw_figure`,
  `figure_seat`, `spun_bar.entry_opening`), compass-checked; asserts the re-read seat equals the stamped trajectory;
  refuses a voice-led texture over the parallel family. Carried as `GaitVariant.figure_entries` (`FigureEntry`).
- The realizer reads it: `rotation_anchors` / `_bar_fig_notes` take an explicit `opening_offset`; `_spin_window`
  moves a named bar's FIGURE seat by the shift and opens it on the member; the second voice's seat is untouched.
- Texture preset key `figure_entry: rotation | voice_led` (constants_texture, TexturePreset, the loader's exact keys,
  all three presets; `voice_led` on leaping_bass_2v); grammar.md, definitions.md § Figure Entry.

**Measured.**
- praeludium seeds 1-90 (organ, 32 workers) against the prototype: 89/90 `.note` identical, all five approved pieces
  (G/1, F/10, A/12, G/15, D/23) among them. A/25 differs in bars 35-36 only: an exact tie (fifth-then-third vs
  third-then-fifth) the prototype's float costs broke by rounding; the integer costs break it by order.
- Q1 A,I,X,CN,CS,C,V,S,P13,R,AA,B, master vs build at 32 workers: 838 files identical; 5 differ only in refusal
  messages naming the checkout path (B/003, B/007 refuse on both trees).
- Errors in praeludium 1-90: one, C/46's bass loop (master's); F/10's gone.
- Gate: 38 targeted test files, 842 passed; lawcheck --new-only clean (entry_opening moved to spun_bar to keep
  spun_cell under M008's 80); validate OK. `device_schedule_stamps_test` re-stated: the entry stamp is last and returned,
  reads the texture's spans, and re-reads the trajectory's own pre-stamp spans, each probe with a must-reject body.
