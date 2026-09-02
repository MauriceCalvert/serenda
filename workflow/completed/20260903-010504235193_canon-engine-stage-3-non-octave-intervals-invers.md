## 2026-09-03 (01:05) — Canon engine Stage 3 — non-octave intervals + inversion

Continued the canon engine build (canon_engine_specs.md) through Stage 3: non-octave tonal
intervals and diatonic inversion (contrary motion), additive siblings of the octave engine.

BUILT
- canon/canon_compass.py (new): notional_compass(brief) derives the per-voice seat/gate band from
  the brief -- a keyboard's two-hand split, or a distinct-body consort's per-voice instrument
  compass (== the render gate's Scoring.voice_compass, so draw and render agree). Threaded through
  canon_engine.build_ctx/draw/solve. The octave keyboard canon is byte-IDENTICAL (verified by diff
  vs master).
- canon/canon_candidate.py: cell_images fast-path anchor gains the contour SIGN FLIP the inversion
  mirror needs (exact for tonal maps; a real map gates approximately via _real_semitones -- the
  shipped octave, unchanged). Direct case byte-identical.
- data/canon/presets/{third_above,contrary}.yaml + data/genres/{canon_third,canon_contrary}.yaml:
  a canon at the third and a contrary-motion canon, voice_count 2 on violin_cello (distinct bodies
  = Bach's two-instrument answer to a structural crossing, R-4).
- Fixtures: canon_compass_test.py; cell_images == full-mint for tonal direct + inversion in
  canon_solver_test.py. 13/13 green; full canon suite green.

GATE (E010 + invariant + Bob)
- canon_third C/1000: 10 bars, 0 err, 0 warn. canon_contrary C/1000: 10 bars, 0 err, 1 warn.
  Both strict (derivation invariant asserted). Deterministic.
- Bob (isolated, per .note): register separation FIXES the octave/keyboard fusion -- "two clear,
  followable lines". canon_contrary the strongest -- "each line has an arc... both go somewhere".

KEY FINDING (unanimous across operator + design + 3 Bob evals): the interval carries the pair's
VERTICAL harmony, but every canon is harmonically STATIC -- no accidental, no tonicisation, no
modulation. The next step is key_plan: journey (design 3.3/11.2): the dux composed span-by-span,
minted in each station's LOCAL KEY (self-consonance-safe for a non-octave tonal pair). It touches
the solver/mint/invariant/window gate -- an invariant-touching, ear-gated layer NOT built blind
overnight (a soft register/weight cost is a proven dead lever -- the mole-whack trap); left for
operator steer. Smaller open gap: the appended final's soprano is not compass-clamped (a narrow
treble overflows a high final -- fix at cadence_render_pipeline).

Audition: d:\downloads\serenda\canon_stage3\ (canon, canon_engine, canon_third, canon_contrary +
README). Docs updated: canon_engine_specs.md (status, 21 canon_compass, 22 next step),
canon_engine.md (status, 11.2, stage table), both _readme.md.
