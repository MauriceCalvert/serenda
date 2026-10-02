## 2026-10-02 (13:05) — T1d.1: the drawn homes reach the weave window; station roles move to T2

Lane C, T1d.1 (nvoice_parts.md S3.4; design output/nvoice_parts/t1/design.md S17). Dark.

The drawn part homes reach the weave window. `driver_weave._weave_body_substituting` draws them once per piece on
`brief.seed` (the one compose site with both the scoring and the seed on the woven path; a substitute re-draws the
material, never the homes), traces `L2w Home` per drawn part, and threads `homes` through
`weave_realise.realise_notes` -> `complex_from_scoring` -> `register_dicts` -> `weave_register.window`: a `bound` /
`mined` part's centre is its drawn home (refused without homes, never the band midpoint), every other part keeps the
planning-band midpoint. The seed-blind subject register gate reads both ends of each drawn bound
(`part_home_draw.bound_end_homes`) and admits a row only where both admit it (S3.4's two-end rule; the arch check
reads no centre, so both agree -- pinned). New constant `HOME_KINDS_DRAWN`.

T1d.2 (per-station roles, the entry rest, the co-run veto pair, the two checker kinds) MOVED to T2's start: every
one is keyed on a `rotation` genre, which only T2 builds -- built now they would have no reader (#0380).

Tests: weave_register_homes_test (4, one must-reject), driver_weave_test (the draw once on the seed, traced, kept
across a substitution), the existing weave/gate tests re-pointed: 35 green.
Q1 N2,I,X,DA,CN,B,CS,SD: 546 identical, none differ.
