## 2026-09-02 (16:45) — Bar-23 register dip: seam-interpolated band frame for the arpeggio carrier (built, ear-gated)

Problem: D:\Downloads\bar23_register_problem_for_fable.md (invention seed 1000, prize_Am_10_05: bar 23
soprano tonic figure a fifth below the dominant figure it continued). Solution written to
D:\Downloads\bar23_register_problem_solution.md. Worktree s/bar23-register, 13 files, UNCOMMITTED,
ear-gated.

ROOT: the arpeggio carrier read `spec.opening_octave` (an octave NUMBER chosen for the skeleton's
opening degree) against each slot's chord ROOT, so every figure sat at that root's rung of a fixed
tonic ladder and the register jumped by the interval between roots (Bm oct 4: V at F#5, i at B4).
The same ladder put bar 13's iii figure below the bass (unison refusals -> joint-path fall-through)
and its I figures only sounded at E4 because `_fit_octave` lifted an E3 ladder out of the RH compass.
The crux ("what target gives B5 at bar 23 and E4 at bar 14") has no planner datum: the planned
register at bars 22-23 is B4 (R2 window 71); the C#6 peak was +14 above it. Resolution: bring the
DOMINANT into the band (F#4-A#4-C#5), tonic B4-D5-F#4 walks into bar 24's B4.

MODEL (corpus: BWV 784 b1-2 re-voices i/V inside one band; 779 b13-14 rise then stepwise descent;
772 b3-4 the band walks with the sequence): `counterpoint.arpeggiate` voices every chord member in
the seven-level band around a per-rep register frame; the support centres its cell on the band with
band-bounded continuity (+1 step hysteresis). `render_certified_arpeggio._register_frame`
interpolates each voice's OWN arrival pitch (last note before the episode) to its departure pitch
(first note in the next stamp) across the episode, clamped into the compass (`_fit_octave` deleted,
one authority); driver threads `arrival`/`departure` (driver_spans._voice_pitches_before/_within).
Free tail latent defect exposed + fixed: it rebuilt its frame from the planner octave assuming every
rep stores it; now continues from the previous rep's STORED octaves (byte-identical on the sinfonia
weaver anchor prize_Am_1013_08 base vs new).

GATE: seed 1000 0 errors (bars 22-23 soprano B4-D5-F#5 | E5-B4-G4 | F#4-A#4-C#5 | B4-D5-F#4 -> B4;
bass B3-C#4 x2, E3-F#3 x2, F#3-G3, B2-C#3 x2 -> B2); prize_Am_29_903 and prize_C_0_437 0 errors;
seeds 1004/1007 0 errors; 16 arpeggio fixtures + seam-contract tests green; lawcheck clean.
A/B renders (3 subjects, flac+mid+human.mid): d:\downloads\serenda\bar23_ab.

REVIEWS: Bob refused build 1 (plan-centre band: flat, cliffs at high entries) -> seams model. Bob on
the seams model: bar 23 cured and most old seam cliffs removed, but NOT fit as a replacement: new
intra-episode octave flips where a pitch class sits at the band's edge as the frame drifts (bar 8),
same-origin bass hops (17, 20), joint-path roaming (28-30 in that build). Chaz: three findings
applied (single authority, r=0 continuity from the voice's own arrival, augment-correct midpoint +
explicit rounding; constants local; dead param; docstrings). HARD STOP honoured: next step
(carrier-member continuity with hysteresis; joint-path register separately) is the operator's call
after the A/B. Design section: docs/Tier3_Design/episode_root_statement.md "Carrier register frame".
Pre-existing, not this change: sinfonia anchors prize_C_1010_13 / prize_C_1022_24 refuse on the base
tip ("weave: no subject in the frame's pool admits the itinerary").
