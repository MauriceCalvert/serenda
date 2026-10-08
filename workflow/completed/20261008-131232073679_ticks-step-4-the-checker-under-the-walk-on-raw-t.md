## 2026-10-08 (13:12) — Ticks step 4: the checker under the walk on raw ticks; walk -8-9%, every episode identical

Step 4 of the profile-led Ticks migration (ticks_duration.md S6): the checker under the walk on raw ticks. piece_checker_timeline._walk_ticks is the int-native core (the Ticks-taking _sounding_index_walk wraps it); _pair_vertical_indices, the applicator's verticals_for_pair and beat_octaves' grid_verticals_for_pair build int position sets and walk on them, boxing only the verticals they return; metric_members keys and orders by .ticks; _final_pitches and check_pitch_field take their max over ints. Ticks.__rmul__ is the class's int fast path (3 * beat hit the mixin's generic path, 964k calls); weave_ep_content._figure builds its bass notes on ints.

Measured on the walk alone (walk_run dryrun on the step-3 captures, reverted vs patched): fugue4 C 1 30.2 -> 27.6 s, sinfonia C 2 58.2 -> 53.3 s, every episode's status, digest and trace identical. Over steps 1-4: 42.3 -> 27.6 s and 96.0 -> 53.3 s. Dark-walk four-seed compose screen bit-identical. Gates: 1105 checker/weave/walk/identity tests, lawcheck --new-only green.

The profile's remaining top is not the time type: weave_ep_nodes.moved (dataclasses.replace per note per seat octave, 11 of 74 s), the walk loop's call count, weave_ep_bits._treated. Fraction is off the top.
