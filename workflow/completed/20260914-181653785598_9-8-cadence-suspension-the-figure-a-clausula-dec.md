## 2026-09-14 (18:16) — 9-8 cadence suspension: the figure a clausula declares

The 9-8 suspension has been an accepted value in CADENCE_SUSPENSION_TYPES, domain.md and
grammar.md since the cadence redesign, and no code path could ever return it and no template
could sound it. This lands the missing geometry and makes the declared figure honest.

ROOT CAUSE (one cause). The suspension TYPE was drawn by the planner (`suspension_for`, by
tension band) AFTER and INDEPENDENTLY of the template draw, while the SOUNDED figure is fully
determined by the template's soprano-degree-over-dominant: degree 7 gives a 3rd (4-3), degree 3
a 6th (7-6), degree 2 a 5th (a consonant 6-5, no ache at all -- cadenza_finale 4/4 says so in
its own YAML comment). Two authorities, never reconciled: the label lied, and 9-8 was
unreachable because no clausula put degree 5 over the dominant.

The docstring on `_insert_suspension` deferred the distinction to "when the HarmonicGrid lands
(post-v1)". It landed: HarmonicSlot carries chord_pcs. That caveat is stale.

WHAT LANDED.
  * `final_ninth` (templates.yaml, 9 metres): soprano 6-5-3 over the shared 4-5-1 bass. It
    lands on the TENTH, not the octave, and that is forced: a 9-8 resolves onto the octave
    above the bass, so a land_1 continuation takes both voices 5 -> 1 into consecutive octaves.
    Landing on 3 moves the soprano down a third against the bass's rising fourth.
  * The preparation is REAL, not synthesised: the soprano's degree 6 already sounds a consonant
    third over the subdominant, and `_insert_suspension` re-strikes that same pitch over the
    dominant. Registered in CADENCE_TEMPLATES_SELF_PREPARED (#0053) -- load-bearing here, since
    a stamped dominant prep would displace the very bass the preparation is measured against.
  * `SopranoClose.figure` / `CadenceDraw.suspension_figure`: a clausula DECLARES the figure it
    sounds, and that wins over the tension guess. Every pre-existing close declares nothing and
    keeps the old behaviour byte-identical.
  * The trace prints `susp=<figure>` beside the tells. The TELL string was deliberately left
    alone: `data/cadences/policy.yaml` gates realisation on `suspension-4-3` (requires_tell,
    min_strength), so it is a policy KEY, not a label -- renaming it would change realisation
    selection. Printing the figure is the honest surface.

VERIFIED. 69 targeted cadence tests green (6 new, each shipping the case it must reject --
including the land_1 form proven to make consecutive octaves). `final_ninth` draws 8/40 in 3/4
and 6/30 in 4/4, ~20% as predicted (tenth voicing 40% x two land_3 candidates). Every ninth
piece error-clean. Read off bourree_C_2010 bar 17: A4 over F2 (consonant 3rd, prepared) ->
A4 re-struck over G2 (compound 9th, dissonant, STRONG beat) -> G4 over G2 (octave, resolved
down by step) -> E4 over C3 (major tenth). The 3/4 case leans on beat 2, the 4/4 on beat 3;
both error-clean, the strong-beat one accepted via R015's appoggiatura branch.

BLAST RADIUS, stated plainly: only finals that draw the TENTH voicing can change, and only
their final cadence. land_3 previously had one candidate and now has two, so roughly half of
tenth finals (~20% of all finals) now draw the ninth instead of the plain neighbour-tenth.
Octave closes -- 60% -- are untouched.

BOB (isolated, 2026-09-14, bourree_C_2010): FAILS the piece, and is right to. Most of his
verdict is the genre's pre-existing texture -- locked attack points on beats 1 and 3, a bass
that re-strikes its own root in 12 of 18 bars, bars 15-16 a verbatim copy of 6-7, an
unprepared register spike at bar 9. His one finding ON this change: "a re-articulated
dissonance does not lean; it collides ... prepared in pitch, not in articulation". CHAZ
locates it: the cadence renderer is the ONLY suspension producer that never calls
`tie_suspensions` (entry, episode and exordium all do). Filed as #0361 -- it moves every
existing cadence suspension, so it needs its own ear gate.

OUTSTANDING -> DRAINED. #0361 (cadence suspensions never tied). #0362 (3 seeds in 30 abort
the bourree compose; reproduced identically on clean master, so pre-existing, not mine).

EAR GATE OPEN: d:\downloads\serenda\ninth_9_8 -- matched A/B pairs, harpsichord consort,
bourree 2010 (ninth) vs 2002 (plain tenth), minuet 1010 (ninth) vs 1009 (plain tenth).
