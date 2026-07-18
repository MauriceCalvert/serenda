## 2026-07-18 (17:19) — Episode hand-overlap smear + stretto downbeat (findings 0169/0170)

Fixed findings 0169 (episode voice-exchange smear in the F3-F4 keyboard hand-overlap)
and 0170 (bare downbeat at a post-episode stretto entry). Both ear-approved by the
operator (harpsichord audition, seeds 42 + 1000).

0169: `episode_planner_register._voice_register`'s consort centre-pull was applied to
the shared-body harpsichord, dragging RH down and LH up into their one overlap octave
where the exchange smeared. Gated the pull on DISTINCT physical bodies
(`Scoring.voice_bodies()`); keyboard hands now stay in their own tessiture, consort
byte-identical. Grounded in bach.db (two-part inventions: hands median 18 semitones
apart, never a sustained 2nd/3rd smear). Seed 42 episode muddy verticals 10 -> 0,
fault set byte-identical.

0170: the corpus overturned the finding's proposed paths (Bach rushes 16ths into the
barline; beat 1 of an off-beat entry always carries a fresh struck onset, 0/22 bare or
tied-over; R016 forbids the episode covering the next bar). Fix is entry-side: the
stretto LEAD strikes beat 1 (no entrance breath), the imitating voice keeps its delayed
breath. Verified on seed 1000 (post-episode strettos at bars 22 & 29: first note beat
1.5 -> 1.0), fault set byte-identical. Seed-42 repro is stale (stretto-delay criterion
@6f1953a made bar 22 an inversion).

Process note: master advanced 264f2f9 -> f58dc44 mid-session; the worktree was rebased
onto f58dc44 before verification (an earlier cross-checkout comparison had been
confounded by the drift). Tests: tests/episode_hand_register_test.py,
tests/entry_renderer_test.py::check_stretto_lead_strikes_the_downbeat.
