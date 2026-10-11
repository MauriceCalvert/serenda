# analysis / pattern

Point-set pattern discovery and onset context for the Scarlatti studies (W4-01 chord placement, W4-03 scorecard;
`docs/Tier3_Design/scarlatti_grips/studies/`). Everything reads one movement's onsets from `scarlatti.db` -- or one of
our pieces' `.note` -- through `pattern_points.py`, so both sides are measured by one definition.

- `pattern_points.py` — the ONSETS (one staff's notes at one tick: pitches, line pitch, its diatonic level in the
  local key) and the POINTS `(tick, staff, level)` every other module reads.
- `pattern_sia.py` — exact SEED patterns by SIA / SIATEC and the weighted cover; the staff never translates.
- `pattern_partial.py` — FUZZY occurrences of a seed by partial matching, each with its similarity.
- `pattern_agree.py` — W4-01 Part A: does chording follow the material? Aligned onset pairs and their chord agreement.
- `pattern_context.py` — W4-01 Part B: each onset's context as discrete features read from the score.
- `pattern_context_hands.py` — the other staff around an onset (split from `pattern_context.py`, M008).
- `pattern_mine.py` — the context miner: which feature conjunctions make a chord likelier or rarer than its base rate.
- `pattern_outcome.py` — outcomes besides the chord the miner and scorecard ask about (a leap, by the previous step).
