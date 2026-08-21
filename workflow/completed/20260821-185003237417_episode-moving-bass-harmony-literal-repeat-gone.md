## 2026-08-21 (18:50) — Episode moving-bass harmony: literal_repeat gone, chord_not_stated up

Replaced the episode grid's single held transposition-root triad
(_episode_bar_proto) with a MOVING-bass progression: one root per HALF-bar drawn
from the mined, genre-invariant root-motion grammar (plan_episode_progression ->
plan_grammar_progression, max_root_run=1, open close). Computed in the imitative
model (above planner+episode, so it can call the walker the episode layer must not
import) and stored on EpisodeSpec.harmonic_progression; the grid proto asserts it
present (no held-chord fallback, L021). _apply_dominant_prep updated to stamp both
half-bar protos of an episode prep bar.

Confirming compose, invention_C_1000 (=prize_C_7_21), seed 1000:
- literal_repeat 2 -> 0 (the bars 7/19-20 tile is GONE) -- the primary goal.
- masked_resolution 17 -> 5.
- chord_not_stated 15 -> 23 (+8, concentrated in episodes).
- total errors 35 -> 32.
- episode HR: 2.0 root-changes/bar (every half-bar), 0% whole-bar-static.

The chord_not_stated rise is the halved slot window making the "state every chord
tone" test twice as strict: a 2-voice figure often drops the THIRD in a half-bar
window. chord_not_stated is already in TWO_VOICE_NON_ERROR_KINDS (the system accepts
that 2 voices cannot state a full triad) -- it is the thin-harmony residual owned by
the sibling dcp-third sessions, now exposed at half-bar granularity, NOT a new
contrapuntal fault. Trade: a HARD fault (literal_repeat) + 12 masked_resolution for
8 soft 2-voice missing-third reports.

Audition A/B in D:\Downloads\serenda\episode_motion_C_1000\ (invention_C_1000.flac
= after; BASELINE_prize_invention_C_1000.flac = before). Awaiting ear + commit
approval. Not committed.
