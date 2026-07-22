"""bach_clean decoration -- Tier 1 (deterministic, pure-Python).

Precomputes the exact derived layers of the clean corpus keyed to the pristine notes
(spec docs/Tier3_Design/bach_clean_decoration_deterministic.md): sonority slices,
vertical intervals + voice-leading motion, per-note melodic/metric/home-key-degree,
per-voice register spans, per-piece rhythm/density, and geometric figure/sequence
candidates. No RNG, no model judgment, no confidence -- re-running over the same
``bach_clean.db`` yields byte-identical decoration tables. All decoration lives in
parallel tables keyed to ``tNote``/``tTrack``/``tPiece``; ``tNote`` is never mutated.
"""
