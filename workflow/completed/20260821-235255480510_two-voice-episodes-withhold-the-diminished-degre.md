## 2026-08-21 (23:52) — Two-voice episodes withhold the diminished degree; 4.3 resolved

Constrain-the-walk fix for the chord_not_stated family on 2-voice invention
episodes (operator route, 2026-08-21). The episode grammar walk
(plan_episode_progression / assign_episode_progressions) now WITHHOLDS the key's
diminished-triad degree(s) -- vii in major, ii in minor -- when voice_count == 2.

Root cause: a root-position diminished triad has no omissible tone (the
root+dim-fifth tritone names its quality, so all three tones are essential;
checker.piece_checker_harmony._omissible_fifth), which two voices cannot state
across a half-bar. The moving-bass grammar walk was LABELLING half-bar vii/ii-dim
slots the two imitative lines never sound -> chord_not_stated (the target fault
4.3: "vii of C plans D F B, but B never sounds"). This is what Bach's two-part
inventions do: the diminished/dominant colour is an implied tritone between two
lines or a passing chord, never a spelled harmonic-skeleton root.

Rejected first: bass root-anchoring (v1 inert -- knots not at half-bars; v2
missed 4.3 -- bass there is the LEADER, no soft-knot path -- and net-regressed
via a bar-11 follow-on). "Bass arpeggiates a full diminished triad" is un-Bachian
(manufactures a functional bass). Constrain-the-walk is canonical.

Result seed 1000 (invention_C_1000): errors 25 -> 20. 4.3 GONE, whole diminished
family gone (vii at 4/7/8/17, ii-dim at 23/25). No follow-on faults. Remaining 20
are separate slices: dropped-third/root on statable major/minor triads (thin-
harmony residual), cadence 33-35 (cadence planner, not the walk), pre-existing
voice-leading (11.x, 19.2, 21.1). Episodes re-harmonise deterministically per
seed -- the piece sounds different; operator to ear-audition.

Files: planner/progression_planner.py (+_diminished_degrees, voice_count
threaded), composition_model/imitative.py, tests/harmonic_planner_test.py (new
falsifiable assertion), docs/Tier4_Specs/harmonic_grid.md. Tests 25 pass,
validate OK (306), lawcheck clean.
