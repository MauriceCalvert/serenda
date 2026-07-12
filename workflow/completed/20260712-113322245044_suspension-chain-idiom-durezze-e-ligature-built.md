## 2026-07-12 (11:33) — Suspension-chain idiom (durezze e ligature) built

Implemented the `suspension_chain` idiom ("durezze e ligature"), previously a
legal-but-unbuilt entry in VALID_IDIOMS with no figure realisation.

WHAT: a new figuration family `suspension` (src/figuration/figuration_suspension.py)
rendering a descending 7-6 chain of PREPARED suspensions. Two voices fall through
the scale in parallel sixths, the upper syncopated half a bar behind, so every
downbeat hangs a diatonic seventh over the moved bass (the ligatura) resolving
DOWN a step to the sixth; the resolution is held across the next downbeat as the
following suspension. A linear device: like the pedal drone it drives its own
diatonic descent from the span key and does NOT voice per-bar grid roots
(harmonic_grid unused for pitch).

WIRING: added "suspension" to VALID_FIGURE_FAMILIES, "suspension_chain"->"suspension"
to IDIOM_FIGURE_FAMILY, and the family to figuration_renderer._FIGURE_FAMILIES.
suspension_chain was already legal on the figuration + sectional Forms in
legality.yaml, so no legality edit was needed. Reachable via
`compose --occasion prelude --form figuration --idiom suspension_chain`.

CORRECT BY CONSTRUCTION: each suspension is held across the strong beat and
resolves down a diatonic step (R015); resolutions are parallel sixths (imperfect,
so no parallel PERFECT, D013); the outer voices never cross (L004).

TWO NON-OBVIOUS DESIGN DECISIONS (both cost a compose-fix iteration):
1. Register floor. First cut gated the octave reset on the BASS physical floor;
   the upper voice dove to A2 and the span->cadence seam leapt 31 semitones
   (physical_leap, ceiling 24). Fix: seat the chain high (heads ~G4, absolute
   descent floor ~C4) so a span always ends near the cadence's template-fixed
   high register.
2. Anti-repeat. A plain octave sawtooth reproduced one 8-bar descent verbatim
   (literal_repeat hazard, and mechanical). Fix: cycle each reset segment's head
   degree (tonic/dominant/mediant -- all tonic-triad members, so every fresh
   downbeat is a consonant sixth), so consecutive segments fall through different
   pitch bands.

TESTS: tests/figuration_suspension_test.py (9, all pass) -- legality via the real
piece checkers, the resolution property validated DIRECTLY (the checker's pedal
exemption skips a dissonance over any whole-bar bass, so R015 cannot tell a good
resolution from a bad one in this texture), a falsifiable partner (a resolution
leaping UP is caught), no-crossing, no parallels, minor-key spelling, and the
plan's segment-head variety. Updated two stale sibling tests that used
suspension_chain as their "unbuilt idiom" example (figuration_test,
idiom_figure_family_test) to point at `batterie` (still unbuilt).

SWEEP: 12 major+minor keys compose with 0 errors / 0 warnings. lawcheck clean.

BOB: in short spans, exactly the aching durezze sound; heard as a whole 35-bar
prelude the uniform rhythm (one chord/bar) can tip into monotony -- it wants to be
a sectional COLOUR, not a whole piece. Some keys open with a stunted first chain
(tonic seats low). CHAZ: clean reuse of the figure dispatch, deterministic, R015
by construction. Debts: ignores intra-span grid modulation; segment length is
key-dependent (tonic-seat height governs the opening chain).

NOT committed -- awaiting operator approval (ruling 2026-07-03). Branch
s/suspension-chain off master @60b2478.
