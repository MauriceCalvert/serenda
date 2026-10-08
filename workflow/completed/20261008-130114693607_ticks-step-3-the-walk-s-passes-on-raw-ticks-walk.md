## 2026-10-08 (13:01) — Ticks step 3: the walk's passes on raw ticks; walk 28-39% faster, every episode identical

Step 3 of the profile-led Ticks migration (ticks_duration.md S6): the walk's passes on raw .ticks ints. Frame on Ticks with half_set derived; Frame.slot and grid_harmony.slot_at bisect HarmonicGrid.start_ticks/end_ticks (derived int tuples); bar_index int arithmetic; hot loops in weave_ep_feats, weave_ep_sound, weave_ep_bits, weave_walk_faults, weave_walk_seat, weave_ep_sets, weave_ep_uppers, weave_run_admit read .ticks; memo keys on ticks. weave_ep_episode's trace costs summary read its fault set in kind order (was hash order).

Measured on the walk alone (walk_run capture + dryrun, reverted vs patched tree): fugue4 C 1 42.3 -> 30.4 s, sinfonia C 2 96.0 -> 58.3 s; every episode's status, notes digest and trace identical. Dark-walk four-seed compose screen bit-identical.

Surfaced and fixed in passing (pre-existing): the walk fixture's trailing slots overlapped a six-half-bar episode (weave_walk_frame_test seventh-leap check), the chord-quality test's grid of one slot twice, the builder sweep missing a_per_voice_reach. Gates: weave/metre/walk/identity 956, 143 importing test files green after those fixes, lawcheck --new-only green (grid_harmony carries five pre-existing L028 hits, untouched).

Next: step 4, the checker under the walk (check_piece is 97 of the walk's 175 profiled seconds).
