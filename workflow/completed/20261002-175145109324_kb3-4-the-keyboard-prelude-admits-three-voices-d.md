## 2026-10-02 (17:51) — KB3.4 -- the keyboard prelude admits three voices (dark census)

KB3.4: the keyboard prelude admits three voices -- N from the consort, its texture, frame and R10 per formation.

- The voice-count ruling (nvoice_parts.md S2.5) built: a genre FILE states exactly one of voice_count (fixed: a brief
  never overrides it) or voice_counts (declared: N is the consort's part count, a brief's voice_count checked, never
  obeyed) -- brief/brief_voice_count.py. The per-formation keys (texture, register_slice, metre_exclude) are projected
  on the consort's formation (brief/brief_formation_keys.py); a declared genre writes each as a map. resolve_texture
  asserts the preset names the formation (HandoffPolicy.formations' first production reader).
- prelude.yaml: voice_counts [2, 3]; its maps cover keyboard_2, duo_2, one_player_2 (the 2v rows, unchanged) and
  keyboard_3: runner_companions_3v (new: rotation law, yield hard / echo report), preludes_3v, R10's 4/4.
- Docs: axes.md S6/S8, vocabulary.md S4, grammar.md (genre BNF, FORMATION_MAP), data/genres/_readme.md, S2.5 as built,
  prelude_voices.md's stale prelude3 line.

Gate: targeted tests green (brief_voice_counts 12 new incl. must-rejects; texture resolver 48; close coverage 22;
...); lawcheck clean (the voice-count rules split for M008); Q1 byte-identical (543 + 297 files; three sinfonia
stderr logs differ by master's new weave logging only). One critique folded (MAJOR: set SD's prelude on duo_2).

The dark census (m1w\output\nvoice_parts\kb3\census_kb34.out, harpsichord3_free, seeds 1-24, plans only): every
seed draws 4/4; 20 plans build past `plan` with EVERY part taking a turn; 4 refused at `plan` by name (3x
every_part_turn: the middle gets no 2-bar turn; 1x the rotation law: no part can take over at an event); hand-offs
held (yield) 67 of 75 = .89; secondary roles C 141 / H 86 / T 3. All 20 then stop at `register` by name: the
register script does not seat secondaries yet (presence: "seat C sounds but is not scripted", 17), plus a co-run
panel (1) and two register-DP refusals -- KB3.8's three-row script and fill 3.
