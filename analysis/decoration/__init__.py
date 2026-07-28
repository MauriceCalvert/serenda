"""bach_clean decoration -- Tier 1 (deterministic, pure-Python). INERT since 2026-07-28.

The corpus this reads (``bach_clean.db``) and its design spec were retired with the
fork model; see ``docs/Tier3_Design/canonical_corpus_spec.md``. The decoration stack is
DEFERRED, not cancelled -- it re-keys from piece to MOVEMENT when the canonical corpus
lands (which retires #0192 by construction). Nothing here runs until then.

Precomputes the exact derived layers of the clean corpus keyed to the pristine notes
(spec deleted 2026-07-28; see canonical_corpus_spec.md): sonority slices,
vertical intervals + voice-leading motion, per-note melodic/metric/home-key-degree,
per-voice register spans, per-piece rhythm/density, and geometric figure/sequence
candidates. No RNG, no model judgment, no confidence -- re-running over the same
``bach_clean.db`` yields byte-identical decoration tables. All decoration lives in
parallel tables keyed to ``tNote``/``tTrack``/``tPiece``; ``tNote`` is never mutated.
"""
