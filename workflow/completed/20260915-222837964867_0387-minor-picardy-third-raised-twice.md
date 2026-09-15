## 2026-09-15 (22:28) — #0387 minor Picardy third raised twice

Fixed #0387 (surfaced as the hard stop in #0346's A/B; blocks it). A minor Picardy tenth close
(final_neighbour / final_ninth, third_quality major) was raised twice on the driver path: the
harmonic grid's picardy_third MAJOR tonic slot already spells C#, then
cadence_voice_geometry._apply_picardy added a second semitone -> D, a fourth above the bass.
Exposure from the pure final draw, seeds 1000-1999, minor: 98 final_neighbour + 115 final_ninth
= ~21% of minor template finals (periodic genres + prelude_arch), on master.

Change (uncommitted, s/fix-picardy-double-raise): _apply_picardy deleted; the grid is the one
spelling authority on the grid path; the pre-grid rule _cadential_raise carries the Picardy third
(as cadence_redesign sec 7.4 designed); new postcondition _assert_drawn_third on both paths.
Docs: cadence_renderer.md, cadence_redesign.md, data/cadences/_readme.md, final_family.yaml.

Verified once: sarabande Am/1022 branch vs master differs ONLY in bar 24 soprano D5 -> C#5
(one .note line, one .mid note), 0 errors; sarabande Am/1003 (minor tenth) and C/1000 (major)
byte-identical .note + .mid. 61 targeted tests passed; lawcheck --new-only clean; M008
cadence_voice_geometry 54 -> 60.

Bob (inline, NOT isolated -- the isolated agent stopped without a verdict): the branch ending now
closes; master's hangs. Neither piece fit to present for pre-existing reasons. Chaz: the natural
approach 7 in triple-metre final_neighbour closes is a separate root -> filed #0393 (renumbered
from 0388 on a cross-branch collision). Checker gap noted in #0387 (0 errors on a final fourth).
