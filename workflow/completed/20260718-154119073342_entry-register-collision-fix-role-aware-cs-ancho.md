## 2026-07-18 (15:41) — Entry register-collision fix: role-aware CS anchor + crossing tiebreaker (s/stretto)

Operator auditioned invention_C_42 (the journey-alignment delivery) and reported register
collisions by ear: bass rising into the soprano (bars 7,8,17,18), soprano collapsing into the
bass (bars 12-16).

Root cause: `_fit_and_assign` anchored the counter voice UNCONDITIONALLY below the lead
(`target = lead_first_pitch - cs_anchor`), and the development realisation gate had no penalty
for the two voices colliding. So when the bass LED the subject (the answer) the soprano CS was
dragged below it (bar 12 collapse), and when the soprano led, the bass CS was free to climb
into it (bars 7-8, 17-18). Voice proximity is not a piece_checker fault, so the piece passed 0
errors while failing the ear.

Fix (entry register only): (1) the CS now anchors DIRECTIONALLY by role -- above the lead when
it is the upper voice, below when lower (`entry_planner_lines._fit_and_assign`, param renamed
`cs_anchor_below` -> `cs_anchor`); (2) a register-collision tiebreaker
(`entry_planner_crossing.muddy_crossing_count`, new module reusing the checker's
`_verticals_for_pair`) ranks fault-equal grid candidates by clean separation, after
errors/warnings, ignoring clean octave crossings so the octave stretto is untouched
(`entry_planner_build._search_anchor_grid`).

One follow-on fault, caught and root-fixed: the tiebreaker pushed a ricercar Dm 1000 stretto
follower to octave 2 for a cleaner internal separation, breaking a seam the entry grid cannot
see (episodes are planned after entries) -> a 26-semitone physical_leap. Root: a STRETTO's
vertical is the canon's device, not a free register choice, so the tiebreaker exempts stretto.

Verified: invention C 42 muddy verticals 22 -> 9, and all 9 residual are in EPISODES (every
subject entry clean); bars 7-8 bass now octave 3 below the soprano, bars 12-14 soprano octave
4-5 above the bass; 0 errors; octave stretto preserved. Across genres muddy dropped
invention 22->9, fugue 38->26, ricercar 32->21, fughetta 26->24. Tests green
(imitative_seam_leap 6/6 incl. the ricercar seam regression, sg_double_counterpoint,
formal_planner, episode_*, fugue_entry_overlap); lawcheck clean on the 3 register-fix files
(crossing 7, lines 67, build 72 SLOC); validate.py OK.

Operator APPROVED the entry register fix by ear. The residual episode smears (bars 16,21,25)
and the free-tail rhythm (bar 21->22) are a separate, deeper subsystem -- root-caused and filed
as findings 0169 (episode voice-exchange smear in the F3-F4 hand-overlap) and 0170 (free-tail
rhythm at the entry seam) for a focused follow-up. Operator directed: bank this approved work
first.
